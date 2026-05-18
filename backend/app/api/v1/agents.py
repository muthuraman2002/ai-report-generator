from fastapi import APIRouter, Depends
from app.core.security import Principal, get_current_principal
from app.schemas.agents import AgentRunRequest, AgentRunResponse
from app.services.agents.service import AgentService
from app.services.security.prompt_guard import PromptGuard

router = APIRouter(prefix="/agents", tags=["agents"])


@router.post("/run", response_model=AgentRunResponse)
async def run_agent(payload: AgentRunRequest, principal: Principal = Depends(get_current_principal)):
    plan = await AgentService(PromptGuard()).plan(payload.goal)
    return AgentRunResponse(workflow_id=plan["workflow_id"], status=plan["status"], steps=plan["steps"])
