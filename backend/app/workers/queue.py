import json
from typing import Any
from redis.asyncio import Redis


class JobQueue:
    def __init__(self, redis: Redis) -> None:
        self.redis = redis

    async def enqueue(self, queue: str, payload: dict[str, Any]) -> str:
        job_id = payload.get("job_id")
        if not job_id:
            raise ValueError("payload.job_id is required")
        await self.redis.lpush(f"queue:{queue}", json.dumps(payload))
        await self.redis.hset(f"job:{job_id}", mapping={"status": "queued", "queue": queue})
        return str(job_id)
