import json
from datetime import datetime
from uuid import uuid4
from fastapi import APIRouter, Depends, Request
from fastapi.responses import StreamingResponse
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.core.config import get_settings
from app.core.dependencies import get_db
from app.core.security import Principal, get_current_principal
from app.schemas.chat import ChatRequest, ConversationCreate
from app.services.ai.model_gateway import ModelGateway
from app.services.security.prompt_guard import PromptGuard

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/conversations")
async def create_conversation(
    payload: ConversationCreate,
    db: AsyncIOMotorDatabase = Depends(get_db),
    principal: Principal = Depends(get_current_principal),
):
    conversation_id = str(uuid4())
    doc = {
        "_id": conversation_id,
        "tenant_id": principal.tenant_id,
        "created_by": principal.user_id,
        "title": payload.title or "New conversation",
        "created_at": datetime.utcnow(),
    }
    await db.conversations.insert_one(doc)
    return doc


@router.get("/conversations/{conversation_id}")
async def get_conversation(
    conversation_id: str,
    db: AsyncIOMotorDatabase = Depends(get_db),
    principal: Principal = Depends(get_current_principal),
):
    messages = [
        msg
        async for msg in db.messages.find(
            {"tenant_id": principal.tenant_id, "conversation_id": conversation_id},
            {"_id": 0},
        ).sort("created_at", 1)
    ]
    return {"conversation_id": conversation_id, "messages": messages}


@router.post("/{conversation_id}/stream")
async def stream_chat(
    conversation_id: str,
    payload: ChatRequest,
    request: Request,
    db: AsyncIOMotorDatabase = Depends(get_db),
    principal: Principal = Depends(get_current_principal),
):
    settings = get_settings()
    guard = PromptGuard()
    message = guard.validate_user_text(payload.message)
    model: ModelGateway = request.app.state.model_gateway
    await db.messages.insert_one(
        {
            "tenant_id": principal.tenant_id,
            "conversation_id": conversation_id,
            "role": "user",
            "content": message,
            "created_at": datetime.utcnow(),
        }
    )

    async def events():
        chunks: list[str] = []
        messages = [
            {"role": "system", "content": "You are a secure ERP reporting assistant. Use concise, grounded answers."},
            {"role": "user", "content": message[: settings.max_prompt_chars]},
        ]
        try:
            async for raw in model.stream_chat(messages):
                data = json.loads(raw)
                delta = data["choices"][0].get("delta", {}).get("content")
                if delta:
                    chunks.append(delta)
                    yield f"event: token\ndata: {json.dumps({'token': delta})}\n\n"
            final = "".join(chunks)
            await db.messages.insert_one(
                {
                    "tenant_id": principal.tenant_id,
                    "conversation_id": conversation_id,
                    "role": "assistant",
                    "content": final,
                    "created_at": datetime.utcnow(),
                }
            )
            yield f"event: done\ndata: {json.dumps({'ok': True})}\n\n"
        except Exception as exc:
            yield f"event: error\ndata: {json.dumps({'message': str(exc)})}\n\n"

    return StreamingResponse(events(), media_type="text/event-stream")
