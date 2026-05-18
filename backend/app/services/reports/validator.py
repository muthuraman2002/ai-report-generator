from typing import Any
from app.core.config import Settings
from app.schemas.reports import ReportValidationResult


ALLOWED_STAGES = {
    "$match", "$project", "$group", "$sort", "$limit", "$skip", "$lookup", "$unwind",
    "$addFields", "$count", "$facet",
}
BLOCKED_OPERATORS = {"$out", "$merge", "$function", "$accumulator", "$where"}


class AggregationValidator:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def validate(self, tenant_id: str, pipeline: list[dict[str, Any]], limit: int) -> ReportValidationResult:
        errors: list[str] = []
        sanitized: list[dict[str, Any]] = [{"$match": {"tenant_id": tenant_id}}]
        if len(pipeline) > self.settings.max_pipeline_stages:
            errors.append("Pipeline has too many stages.")
        for stage in pipeline[: self.settings.max_pipeline_stages]:
            if len(stage) != 1:
                errors.append("Each aggregation stage must contain exactly one operator.")
                continue
            operator = next(iter(stage))
            if operator not in ALLOWED_STAGES:
                errors.append(f"Operator {operator} is not allowed.")
                continue
            if self._contains_blocked_operator(stage):
                errors.append(f"Stage contains a blocked operator.")
                continue
            if operator == "$match":
                stage = {"$match": {"$and": [{"tenant_id": tenant_id}, stage["$match"]]}}
            sanitized.append(stage)
        sanitized.append({"$limit": min(limit, self.settings.max_report_rows)})
        return ReportValidationResult(valid=not errors, errors=errors, sanitized_pipeline=sanitized)

    def _contains_blocked_operator(self, value: Any) -> bool:
        if isinstance(value, dict):
            return any(key in BLOCKED_OPERATORS or self._contains_blocked_operator(item) for key, item in value.items())
        if isinstance(value, list):
            return any(self._contains_blocked_operator(item) for item in value)
        return False
