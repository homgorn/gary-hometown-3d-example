# RealPhone Lab Telegram Bot (`bot/`)

Thin bilingual (`ru` / `en`) adapter around `realphone/` with SQLite credit ledger, idempotent **Telegram Stars (`XTR`)** payments, atomic refunds on failure, and 10-minute temp-file cleanup.

## Quick Start (EN)

```bash
pip install -r ../requirements-realphone.txt
pip install "aiogram>=3.15"
cp .env.example .env   # set TG_BOT_TOKEN from @BotFather
python -m bot.app
```

## Быстрый старт (RU)

```bash
pip install -r ../requirements-realphone.txt
pip install "aiogram>=3.15"
cp .env.example .env   # укажите TG_BOT_TOKEN от @BotFather
python -m bot.app
```

## Offline Tests

Core billing, idempotency, refund, free audit/preview, and TTL cleanup tests require **no Telegram token** and **no `aiogram` installation**:

```bash
pytest tests/test_bot_ledger_and_service.py -v
```
