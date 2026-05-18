from typing import Any
from pydantic import BaseModel, Field


class ReportGenerateRequest(BaseModel):
    prompt: str = Field(min_length=3, max_length=8000)
    collection: str = Field(min_length=1, max_length=80)
    limit: int = Field(default=100, ge=1, le=1000)


class ReportRunRequest(BaseModel):
    collection: str
    pipeline: list[dict[str, Any]]
    limit: int = Field(default=100, ge=1, le=1000)


class ReportValidationResult(BaseModel):
    valid: bool
    errors: list[str] = Field(default_factory=list)
    sanitized_pipeline: list[dict[str, Any]] = Field(default_factory=list)


class ReportGenerateResponse(BaseModel):
    workflow_id: str
    collection: str
    pipeline: list[dict[str, Any]]
    validation: ReportValidationResult
    summary: str | None = None
