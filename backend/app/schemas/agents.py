from pydantic import BaseModel, Field


class AgentRunRequest(BaseModel):
    goal: str = Field(min_length=3, max_length=8000)


class AgentRunResponse(BaseModel):
    workflow_id: str
    status: str
    steps: list[dict]
