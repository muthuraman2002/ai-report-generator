from typing import AsyncIterator
from fastapi import Request
from motor.motor_asyncio import AsyncIOMotorDatabase
from redis.asyncio import Redis
from qdrant_client import AsyncQdrantClient


async def get_db(request: Request) -> AsyncIterator[AsyncIOMotorDatabase]:
    yield request.app.state.mongo_db


async def get_redis(request: Request) -> AsyncIterator[Redis]:
    yield request.app.state.redis


async def get_qdrant(request: Request) -> AsyncIterator[AsyncQdrantClient]:
    yield request.app.state.qdrant
