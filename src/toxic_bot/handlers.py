"""aiogram message handlers."""

from __future__ import annotations

import logging

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

from .config import Settings
from .llm import OllamaClient, OllamaError
from .memory import ConversationMemory
from .prompts import SYSTEM_PROMPT
from .safety import RateLimiter

logger = logging.getLogger(__name__)


WELCOME = (
    "Привет. Я Токсик. Пиши что угодно — отвечу так, что будет жалить ещё неделю. "
    "Команды: /reset — забыть наш разговор."
)

FORGOT = "Окей, делаю вид, что мы только познакомились. Снова."

RATE_LIMIT_REPLY = "Слишком много букв в минуту. Подыши, перечитай свою жизнь, потом возвращайся."

LLM_ERROR_REPLY = (
    "Мой мозг временно недоступен — видимо, не выдержал твоих сообщений. Попробуй позже."
)


def build_router(
    settings: Settings,
    memory: ConversationMemory,
    limiter: RateLimiter,
    llm: OllamaClient,
    bot_username: str | None,
) -> Router:
    router = Router(name="toxic")
    allowed = settings.allowed_user_id_set

    @router.message(CommandStart())
    async def on_start(message: Message) -> None:
        await message.answer(WELCOME)

    @router.message(Command("reset"))
    async def on_reset(message: Message) -> None:
        memory.clear(message.chat.id)
        await message.answer(FORGOT)

    @router.message(F.text)
    async def on_text(message: Message, bot: Bot) -> None:
        if message.from_user is None or not message.text:
            return

        if allowed and message.from_user.id not in allowed:
            logger.info("Ignored user %s (not in allowlist)", message.from_user.id)
            return

        if not limiter.allow(message.from_user.id):
            await message.reply(RATE_LIMIT_REPLY)
            return

        text = message.text.strip()
        if bot_username:
            text = text.replace(f"@{bot_username}", "").strip()
        if not text:
            return

        history = memory.history(message.chat.id)
        await bot.send_chat_action(chat_id=message.chat.id, action="typing")

        try:
            reply = await llm.chat(SYSTEM_PROMPT, history, text)
        except OllamaError:
            logger.exception("Ollama call failed")
            await message.reply(LLM_ERROR_REPLY)
            return
        except Exception:
            logger.exception("Unexpected error while generating reply")
            await message.reply(LLM_ERROR_REPLY)
            return

        try:
            await message.reply(reply)
        except Exception:
            logger.exception("Failed to send LLM reply to Telegram")
            return

        memory.append(message.chat.id, "user", text)
        memory.append(message.chat.id, "assistant", reply)

    return router
