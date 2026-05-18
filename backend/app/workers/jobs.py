import asyncio
import json
from app.core.config import get_settings
from app.core.logging import configure_logging, get_logger
from app.repositories.redis.client import create_redis

configure_logging()
logger = get_logger(__name__)


async def worker_loop(queue_name: str = "document_ingestion") -> None:
    redis = create_redis(get_settings())
    try:
        while True:
            item = await redis.brpop(f"queue:{queue_name}", timeout=5)
            if not item:
                continue
            _, payload_raw = item
            payload = json.loads(payload_raw)
            job_id = payload["job_id"]
            await redis.hset(f"job:{job_id}", mapping={"status": "completed"})
            logger.info("job_completed", queue=queue_name, job_id=job_id)
    finally:
        await redis.aclose()


if __name__ == "__main__":
    asyncio.run(worker_loop())
