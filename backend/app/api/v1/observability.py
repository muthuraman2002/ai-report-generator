from fastapi import APIRouter, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.core.dependencies import get_db
from app.core.security import Principal, get_current_principal

router = APIRouter(prefix="/observability", tags=["observability"])


@router.get("/traces/{workflow_id}")
async def traces(
    workflow_id: str,
    db: AsyncIOMotorDatabase = Depends(get_db),
    principal: Principal = Depends(get_current_principal),
):
    items = [
        item
        async for item in db.ai_traces.find(
            {"tenant_id": principal.tenant_id, "workflow_id": workflow_id},
            {"_id": 0},
        ).sort("created_at", 1)
    ]
    return {"workflow_id": workflow_id, "items": items}
