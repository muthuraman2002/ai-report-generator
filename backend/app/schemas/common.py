from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field


class ApiMessage(BaseModel):
    message: str


class WorkflowEvent(BaseModel):
    event: str
    workflow_id: str
    payload: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Page(BaseModel):
    items: list[dict[str, Any]]
    total: int | None = None
    limit: int
    offset: int
