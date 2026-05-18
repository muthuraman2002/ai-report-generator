from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from app.core.config import Settings


def create_mongo_client(settings: Settings) -> AsyncIOMotorClient:
    return AsyncIOMotorClient(settings.mongodb_uri, serverSelectionTimeoutMS=5000)


def get_database(client: AsyncIOMotorClient, settings: Settings) -> AsyncIOMotorDatabase:
    return client[settings.mongodb_database]


async def ensure_indexes(db: AsyncIOMotorDatabase) -> None:
    await db.conversations.create_index([("tenant_id", 1), ("created_by", 1), ("created_at", -1)])
    await db.messages.create_index([("tenant_id", 1), ("conversation_id", 1), ("created_at", 1)])
    await db.documents.create_index([("tenant_id", 1), ("created_at", -1)])
    await db.document_chunks.create_index([("tenant_id", 1), ("document_id", 1)])
    await db.ai_traces.create_index([("tenant_id", 1), ("workflow_id", 1), ("created_at", -1)])
    await db.audit_logs.create_index([("tenant_id", 1), ("created_at", -1)])
