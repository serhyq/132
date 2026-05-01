# toxic-bot

Telegram-бот с характером язвительного стендап-комика. Отвечает максимально саркастично и колко на любое сообщение. Работает на [aiogram 3](https://docs.aiogram.dev/) + локальной [Ollama](https://ollama.com/).

## Что внутри

- **aiogram 3** — long-polling, без публичного URL.
- **Ollama** — LLM крутится локально. По умолчанию `qwen2.5:7b` (хорошо отвечает по-русски).
- **Память на чат** — последние 10 сообщений (настраивается).
- **Rate limit** — по умолчанию 20 сообщений в минуту на пользователя.
- **Allowlist** (опционально) — ограничить бота списком user ID.

## Быстрый старт (локально, без Docker)

1. Установи [Ollama](https://ollama.com/download), запусти и скачай модель:
   ```bash
   ollama serve &
   ollama pull qwen2.5:7b
   ```
2. Получи токен у [@BotFather](https://t.me/BotFather) (`/newbot`).
3. Склонируй репо и настрой окружение:
   ```bash
   git clone https://github.com/serhyq/toxic-bot.git
   cd toxic-bot
   cp .env.example .env
   # пропиши TELEGRAM_BOT_TOKEN в .env
   ```
4. Установи зависимости и запусти:
   ```bash
   pip install -e .
   toxic-bot
   ```

## Запуск через Docker

```bash
cp .env.example .env
# пропиши TELEGRAM_BOT_TOKEN в .env
docker compose up -d
docker compose exec ollama ollama pull qwen2.5:7b
docker compose logs -f bot
```

Если у тебя есть NVIDIA GPU и [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html), раскомментируй блок `deploy.resources` в `docker-compose.yml` — модель будет работать на GPU и отвечать в разы быстрее.

## Настройки (`.env`)

| Переменная | По умолчанию | Что делает |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | — | Токен от BotFather. Обязательно. |
| `OLLAMA_HOST` | `http://localhost:11434` | URL Ollama. В Docker — `http://ollama:11434`. |
| `OLLAMA_MODEL` | `qwen2.5:7b` | Модель. Любая, что есть в `ollama list`. |
| `HISTORY_LIMIT` | `10` | Сколько последних сообщений помнить на чат. `0` = без памяти. |
| `RATE_LIMIT_PER_MINUTE` | `20` | Лимит сообщений на пользователя в минуту. `0` = без лимита. |
| `ALLOWED_USER_IDS` | пусто | Через запятую: `123,456`. Пусто = открыто всем. |
| `LOG_LEVEL` | `INFO` | `DEBUG`/`INFO`/`WARNING`/`ERROR`. |

## Команды бота

- `/start` — приветствие.
- `/reset` — очистить контекст текущего чата.

## Поведение в группах

Бот отвечает на каждое текстовое сообщение — и в личке, и в группах. Если в группе кто-то его @-упомянул, бот сначала срежет упоминание из текста перед отправкой в LLM, чтобы оно не сбивало модель.

⚠️ В группах с активным трафиком это может создать спам. Telegram также может ограничить бота за слишком частые ответы. Если хочешь, чтобы в группах бот реагировал только на упоминание/реплай — отредактируй `on_text` в `src/toxic_bot/handlers.py` и добавь проверку `message.chat.type` + наличия упоминания/`message.reply_to_message`.

## Системный промпт

Промпт хранится в [`src/toxic_bot/prompts.py`](src/toxic_bot/prompts.py) — правь под свой вкус. Там же — список запрещённых тем (угрозы насилием, расизм/гомофобия/сексизм и т.д.); это и этический фильтр, и защита от бана в Telegram.

## Разработка

```bash
pip install -e ".[dev]"
ruff check .
mypy src
pytest
```

## Лицензия

MIT
