"""Bot bootstrap: wires aiogram, Ollama client, memory, and rate limiting together."""

from __future__ import annotations

import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from .config import Settings
from .handlers import build_router
from .llm import OllamaClient
from .memory import ConversationMemory
from .safety import RateLimiter

logger = logging.getLogger(__name__)


async def run() -> None:
    settings = Settings()  # type: ignore[call-arg]
    logging.basicConfig(
        level=settings.log_level.upper(),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    bot = Bot(
        token=settings.telegram_bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    me = await bot.get_me()
    logger.info("Logged in as @%s (id=%s)", me.username, me.id)

    memory = ConversationMemory(limit=settings.history_limit)
    limiter = RateLimiter(per_minute=settings.rate_limit_per_minute)
    llm = OllamaClient(host=settings.ollama_host, model=settings.ollama_model)

    dp = Dispatcher()
    dp.include_router(
        build_router(
            settings=settings,
            memory=memory,
            limiter=limiter,
            llm=llm,
            bot_username=me.username,
        )
    )

    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await llm.aclose()
        await bot.session.close()
