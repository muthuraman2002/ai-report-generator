from datetime import datetime
from time import perf_counter
from typing import Any
from motor.motor_asyncio import AsyncIOMotorDatabase


class WorkflowTracer:
    def __init__(self, db: AsyncIOMotorDatabase, tenant_id: str, workflow_id: str) -> None:
        self.db = db
        self.tenant_id = tenant_id
        self.workflow_id = workflow_id
        self.started = perf_counter()

    async def record(self, stage: str, payload: dict[str, Any] | None = None) -> None:
        await self.db.ai_traces.insert_one(
            {
                "tenant_id": self.tenant_id,
                "workflow_id": self.workflow_id,
                "stage": stage,
                "payload": payload or {},
                "elapsed_ms": int((perf_counter() - self.started) * 1000),
                "created_at": datetime.utcnow(),
            }
        )
