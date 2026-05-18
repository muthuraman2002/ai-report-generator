from uuid import uuid4
from fastapi import APIRouter, Depends, File, Request, UploadFile
from motor.motor_asyncio import AsyncIOMotorDatabase
from qdrant_client import AsyncQdrantClient
from pypdf import PdfReader
from io import BytesIO
from app.core.dependencies import get_db, get_qdrant
from app.core.errors import AppError
from app.core.security import Principal, get_current_principal
from app.schemas.rag import RagSearchRequest, RagSearchResponse
from app.services.ai.model_gateway import ModelGateway
from app.services.rag.service import RagService
from app.workers.queue import JobQueue

router = APIRouter(prefix="/documents", tags=["rag"])
rag_router = APIRouter(prefix="/rag", tags=["rag"])


@router.post("/upload")
async def upload_document(
    request: Request,
    file: UploadFile = File(...),
    db: AsyncIOMotorDatabase = Depends(get_db),
    qdrant: AsyncQdrantClient = Depends(get_qdrant),
    principal: Principal = Depends(get_current_principal),
):
    if file.content_type != "application/pdf":
        raise AppError("Only PDF uploads are supported.", 415, "unsupported_file_type")
    raw = await file.read()
    reader = PdfReader(BytesIO(raw))
    text = "\n".join(page.extract_text() or "" for page in reader.pages)
    service = RagService(db, qdrant, request.app.state.model_gateway)
    document_id = await service.ingest_text(principal.tenant_id, principal.user_id, file.filename or "upload.pdf", text)
    queue = JobQueue(request.app.state.redis)
    await queue.enqueue("document_ingestion", {"job_id": str(uuid4()), "document_id": document_id})
    return {"document_id": document_id, "status": "ready"}


@rag_router.post("/search", response_model=RagSearchResponse)
async def search_rag(
    payload: RagSearchRequest,
    request: Request,
    db: AsyncIOMotorDatabase = Depends(get_db),
    qdrant: AsyncQdrantClient = Depends(get_qdrant),
    principal: Principal = Depends(get_current_principal),
):
    model: ModelGateway = request.app.state.model_gateway
    hits = await RagService(db, qdrant, model).search(principal.tenant_id, payload.query, payload.limit)
    return RagSearchResponse(hits=hits)
