from qdrant_client import AsyncQdrantClient
from qdrant_client.http.models import Distance, VectorParams
from app.core.config import Settings


def create_qdrant(settings: Settings) -> AsyncQdrantClient:
    return AsyncQdrantClient(url=settings.qdrant_url, timeout=settings.request_timeout_seconds)


async def ensure_collection(client: AsyncQdrantClient, name: str, vector_size: int = 1024) -> None:
    collections = await client.get_collections()
    if any(collection.name == name for collection in collections.collections):
        return
    await client.create_collection(
        collection_name=name,
        vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
    )
