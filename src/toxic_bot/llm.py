"""Thin async client for the Ollama chat API."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

import httpx

from .memory import ChatMessage


class OllamaError(RuntimeError):
    """Raised when the Ollama server returns an error or unexpected payload."""


class OllamaClient:
    def __init__(self, host: str, model: str, timeout: float = 300.0) -> None:
        self._host = host.rstrip("/")
        self._model = model
        self._client = httpx.AsyncClient(base_url=self._host, timeout=timeout)

    async def aclose(self) -> None:
        await self._client.aclose()

    async def chat(
        self,
        system_prompt: str,
        history: Iterable[ChatMessage],
        user_message: str,
    ) -> str:
        messages: list[dict[str, str]] = [{"role": "system", "content": system_prompt}]
        for msg in history:
            messages.append({"role": msg.role, "content": msg.content})
        messages.append({"role": "user", "content": user_message})

        payload: dict[str, Any] = {
            "model": self._model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": 0.9,
                "top_p": 0.9,
                "num_predict": 200,
            },
        }

        response = await self._client.post("/api/chat", json=payload)
        if response.status_code != 200:
            raise OllamaError(f"Ollama returned {response.status_code}: {response.text[:500]}")

        data = response.json()
        message = data.get("message") or {}
        content = message.get("content")
        if not isinstance(content, str) or not content.strip():
            raise OllamaError(f"Ollama returned empty content: {data!r}")
        return content.strip()
