from collections.abc import AsyncIterator
from typing import Any
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential
from app.core.config import Settings


class ModelGateway:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client = httpx.AsyncClient(
            base_url=str(settings.openai_base_url).rstrip("/"),
            timeout=httpx.Timeout(settings.ai_timeout_seconds),
            headers={"Authorization": f"Bearer {settings.openai_api_key.get_secret_value()}"},
        )

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=0.5, min=0.5, max=4))
    async def chat_json(self, messages: list[dict[str, str]], schema_hint: str) -> str:
        response = await self.client.post(
            "/chat/completions",
            json={
                "model": self.settings.llm_model,
                "messages": messages,
                "temperature": 0.1,
                "response_format": {"type": "json_object"},
                "extra_body": {"guided_json": schema_hint},
            },
        )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]

    async def stream_chat(self, messages: list[dict[str, str]]) -> AsyncIterator[str]:
        async with self.client.stream(
            "POST",
            "/chat/completions",
            json={
                "model": self.settings.llm_model,
                "messages": messages,
                "temperature": 0.2,
                "stream": True,
            },
        ) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if line.startswith("data: ") and line != "data: [DONE]":
                    yield line.removeprefix("data: ")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=0.5, min=0.5, max=4))
    async def embed(self, texts: list[str]) -> list[list[float]]:
        response = await self.client.post(
            "/embeddings",
            json={"model": self.settings.embedding_model, "input": texts},
        )
        response.raise_for_status()
        data: dict[str, Any] = response.json()
        return [item["embedding"] for item in data["data"]]

    async def close(self) -> None:
        await self.client.aclose()
