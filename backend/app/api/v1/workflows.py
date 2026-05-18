from fastapi import APIRouter

router = APIRouter(prefix="/workflows", tags=["workflows"])


@router.get("/{workflow_id}")
async def workflow_status(workflow_id: str):
    return {"workflow_id": workflow_id, "status": "available", "message": "Workflow tracing is available in observability APIs."}
