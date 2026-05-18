from functools import lru_cache
from pydantic import AnyHttpUrl, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "AI ERP Reporting Platform"
    environment: str = "development"
    api_v1_prefix: str = "/api/v1"
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:5173"])

    jwt_secret: SecretStr = SecretStr("change-me-in-production")
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 60

    mongodb_uri: str = "mongodb://mongodb:27017"
    mongodb_database: str = "report_engine"
    redis_url: str = "redis://redis:6379/0"
    qdrant_url: str = "http://qdrant:6333"

    openai_base_url: AnyHttpUrl = "http://model-server:8000/v1"
    openai_api_key: SecretStr = SecretStr("local-open-source-model")
    llm_model: str = "Qwen/Qwen2.5-7B-Instruct"
    embedding_model: str = "BAAI/bge-large-en-v1.5"

    request_timeout_seconds: float = 30.0
    ai_timeout_seconds: float = 90.0
    max_upload_mb: int = 25
    max_prompt_chars: int = 8000
    max_report_rows: int = 1000
    max_pipeline_stages: int = 12

    default_tenant_id: str = "demo-tenant"


@lru_cache
def get_settings() -> Settings:
    return Settings()
