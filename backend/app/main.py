from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import agents, auth, chat, observability, rag, reports, workflows
from app.core.config import get_settings
from app.core.errors import install_error_handlers
from app.core.logging import configure_logging, get_logger
from app.middleware.request_context import RequestContextMiddleware
from app.repositories.mongo.client import create_mongo_client, ensure_indexes, get_database
from app.repositories.qdrant.client import create_qdrant, ensure_collection
from app.repositories.redis.client import create_redis
from app.services.ai.model_gateway import ModelGateway

configure_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    app.state.mongo_client = create_mongo_client(settings)
    app.state.mongo_db = get_database(app.state.mongo_client, settings)
    app.state.redis = create_redis(settings)
    app.state.qdrant = create_qdrant(settings)
    app.state.model_gateway = ModelGateway(settings)
    try:
        await ensure_indexes(app.state.mongo_db)
        await ensure_collection(app.state.qdrant, "erp_documents")
    except Exception as exc:
        logger.warning("startup_dependency_unavailable", error=str(exc))
    yield
    await app.state.model_gateway.close()
    await app.state.redis.aclose()
    app.state.mongo_client.close()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)
    app.add_middleware(RequestContextMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    install_error_handlers(app)
    app.include_router(auth.router, prefix=settings.api_v1_prefix)
    app.include_router(chat.router, prefix=settings.api_v1_prefix)
    app.include_router(rag.router, prefix=settings.api_v1_prefix)
    app.include_router(rag.rag_router, prefix=settings.api_v1_prefix)
    app.include_router(reports.router, prefix=settings.api_v1_prefix)
    app.include_router(agents.router, prefix=settings.api_v1_prefix)
    app.include_router(workflows.router, prefix=settings.api_v1_prefix)
    app.include_router(observability.router, prefix=settings.api_v1_prefix)

    @app.get("/health")
    async def health():
        return {"status": "ok", "service": settings.app_name}

    return app


app = create_app()
