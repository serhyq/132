"""Per-chat short-term conversation memory."""

from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass
from typing import Literal

Role = Literal["user", "assistant"]


@dataclass(frozen=True)
class ChatMessage:
    role: Role
    content: str


class ConversationMemory:
    """Stores the last N messages per chat as a sliding window."""

    def __init__(self, limit: int) -> None:
        self._limit = limit
        self._store: dict[int, deque[ChatMessage]] = defaultdict(lambda: deque(maxlen=limit))

    def append(self, chat_id: int, role: Role, content: str) -> None:
        if self._limit == 0:
            return
        self._store[chat_id].append(ChatMessage(role=role, content=content))

    def history(self, chat_id: int) -> list[ChatMessage]:
        return list(self._store.get(chat_id, ()))

    def clear(self, chat_id: int) -> None:
        self._store.pop(chat_id, None)
