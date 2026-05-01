"""Runtime configuration loaded from environment variables / .env."""

from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    telegram_bot_token: str = Field(..., alias="TELEGRAM_BOT_TOKEN")
    ollama_host: str = Field("http://localhost:11434", alias="OLLAMA_HOST")
    ollama_model: str = Field("qwen2.5:7b", alias="OLLAMA_MODEL")
    history_limit: int = Field(10, alias="HISTORY_LIMIT", ge=0, le=100)
    rate_limit_per_minute: int = Field(20, alias="RATE_LIMIT_PER_MINUTE", ge=0)
    allowed_user_ids: str = Field("", alias="ALLOWED_USER_IDS")
    log_level: str = Field("INFO", alias="LOG_LEVEL")

    @property
    def allowed_user_id_set(self) -> set[int]:
        if not self.allowed_user_ids.strip():
            return set()
        return {int(x.strip()) for x in self.allowed_user_ids.split(",") if x.strip()}
