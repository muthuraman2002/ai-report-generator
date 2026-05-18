import json
from typing import Any
from uuid import uuid4
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.core.config import Settings
from app.core.errors import AppError
from app.services.ai.model_gateway import ModelGateway
from app.services.reports.validator import AggregationValidator
from app.schemas.reports import ReportGenerateResponse, ReportValidationResult


class ReportService:
    def __init__(self, db: AsyncIOMotorDatabase, model: ModelGateway, settings: Settings) -> None:
        self.db = db
        self.model = model
        self.settings = settings
        self.validator = AggregationValidator(settings)

    async def generate(self, tenant_id: str, prompt: str, collection: str, limit: int) -> ReportGenerateResponse:
        workflow_id = str(uuid4())
        schema = await self._sample_schema(tenant_id, collection)
        content = await self.model.chat_json(
            [
                {
                    "role": "system",
                    "content": (
                        "Generate only safe MongoDB aggregation JSON. "
                        "Return {\"pipeline\": [...]}. Do not use blocked operators. "
                        "Always assume tenant filtering is enforced separately."
                    ),
                },
                {"role": "user", "content": f"Collection: {collection}\nSchema sample: {schema}\nTask: {prompt}"},
            ],
            schema_hint='{"type":"object","properties":{"pipeline":{"type":"array"}},"required":["pipeline"]}',
        )
        try:
            pipeline = json.loads(content)["pipeline"]
        except (json.JSONDecodeError, KeyError, TypeError) as exc:
            raise AppError("Model returned invalid aggregation JSON.", 502, "invalid_model_output") from exc
        validation = self.validator.validate(tenant_id, pipeline, limit)
        summary = None if not validation.valid else "Aggregation generated and validated."
        return ReportGenerateResponse(
            workflow_id=workflow_id,
            collection=collection,
            pipeline=pipeline,
            validation=validation,
            summary=summary,
        )

    async def run(self, tenant_id: str, collection: str, pipeline: list[dict[str, Any]], limit: int) -> dict[str, Any]:
        validation = self.validator.validate(tenant_id, pipeline, limit)
        if not validation.valid:
            raise AppError("Aggregation failed validation.", 400, "invalid_aggregation")
        cursor = self.db[collection].aggregate(
            validation.sanitized_pipeline,
            maxTimeMS=int(self.settings.request_timeout_seconds * 1000),
            allowDiskUse=False,
        )
        rows = [row async for row in cursor]
        return {"rows": rows, "count": len(rows), "pipeline": validation.sanitized_pipeline}

    async def validate(self, tenant_id: str, pipeline: list[dict[str, Any]], limit: int) -> ReportValidationResult:
        return self.validator.validate(tenant_id, pipeline, limit)

    async def _sample_schema(self, tenant_id: str, collection: str) -> dict[str, str]:
        doc = await self.db[collection].find_one({"tenant_id": tenant_id})
        if not doc:
            return {"tenant_id": "str"}
        return {key: type(value).__name__ for key, value in doc.items() if key != "_id"}
