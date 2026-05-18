from pydantic import BaseModel, Field


class RagSearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=4000)
    limit: int = Field(default=5, ge=1, le=20)


class RagHit(BaseModel):
    document_id: str
    chunk_id: str
    score: float
    text: str
    source: str | None = None
    page: int | None = None


class RagSearchResponse(BaseModel):
    hits: list[RagHit]
