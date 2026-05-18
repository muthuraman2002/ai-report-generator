from datetime import datetime
from uuid import uuid4
from motor.motor_asyncio import AsyncIOMotorDatabase
from qdrant_client import AsyncQdrantClient
from qdrant_client.http.models import FieldCondition, Filter, MatchValue, PointStruct
from app.services.ai.model_gateway import ModelGateway
from app.services.rag.chunker import DocumentChunker
from app.schemas.rag import RagHit


class RagService:
    collection_name = "erp_documents"

    def __init__(self, db: AsyncIOMotorDatabase, qdrant: AsyncQdrantClient, model: ModelGateway) -> None:
        self.db = db
        self.qdrant = qdrant
        self.model = model
        self.chunker = DocumentChunker()

    async def ingest_text(self, tenant_id: str, user_id: str, filename: str, text: str) -> str:
        document_id = str(uuid4())
        await self.db.documents.insert_one(
            {
                "_id": document_id,
                "tenant_id": tenant_id,
                "created_by": user_id,
                "filename": filename,
                "status": "processing",
                "created_at": datetime.utcnow(),
            }
        )
        chunks = self.chunker.chunk(text)
        embeddings = await self.model.embed([chunk.text for chunk in chunks])
        points: list[PointStruct] = []
        docs = []
        for chunk, embedding in zip(chunks, embeddings, strict=True):
            chunk_id = str(uuid4())
            docs.append(
                {
                    "_id": chunk_id,
                    "tenant_id": tenant_id,
                    "document_id": document_id,
                    "text": chunk.text,
                    "chunk_index": chunk.index,
                    "created_at": datetime.utcnow(),
                }
            )
            points.append(
                PointStruct(
                    id=chunk_id,
                    vector=embedding,
                    payload={
                        "tenant_id": tenant_id,
                        "document_id": document_id,
                        "chunk_id": chunk_id,
                        "source": filename,
                    },
                )
            )
        if docs:
            await self.db.document_chunks.insert_many(docs)
            await self.qdrant.upsert(collection_name=self.collection_name, points=points)
        await self.db.documents.update_one({"_id": document_id}, {"$set": {"status": "ready"}})
        return document_id

    async def search(self, tenant_id: str, query: str, limit: int) -> list[RagHit]:
        embedding = (await self.model.embed([query]))[0]
        hits = await self.qdrant.search(
            collection_name=self.collection_name,
            query_vector=embedding,
            query_filter=Filter(
                must=[FieldCondition(key="tenant_id", match=MatchValue(value=tenant_id))]
            ),
            limit=limit,
        )
        chunk_ids = [str(hit.payload["chunk_id"]) for hit in hits if hit.payload]
        chunks = {
            doc["_id"]: doc
            async for doc in self.db.document_chunks.find({"_id": {"$in": chunk_ids}, "tenant_id": tenant_id})
        }
        return [
            RagHit(
                document_id=str(hit.payload["document_id"]),
                chunk_id=str(hit.payload["chunk_id"]),
                score=float(hit.score),
                text=chunks.get(str(hit.payload["chunk_id"]), {}).get("text", ""),
                source=hit.payload.get("source"),
            )
            for hit in hits
            if hit.payload
        ]
