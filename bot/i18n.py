"""Bilingual RU/EN copy for the RealPhone Lab Telegram bot."""
from __future__ import annotations

COPY: dict[str, dict[str, str]] = {
    "en": {
        "welcome": (
            "RealPhone Lab — natural smartphone camera optics & quantitative realism audit.\n\n"
            "• Send any photo (JPG/PNG/WebP): FREE audit + watermarked preview.\n"
            "• Tap a preset for HD export ({photo_cost} credit).\n"
            "• Send a short video (≤{max_sec}s): phone optics & encoder ({video_cost} credits).\n\n"
            "Balance: {balance} credits\n"
            "Web studio (zero-upload): {web_url}/en/"
        ),
        "no_credits": "Not enough credits ({have}/{need}). Top up with Telegram Stars below:",
        "job_failed": "Processing failed — your {refund} credit(s) were refunded automatically.",
        "lang_saved": "Language set to English.",
        "paid_ok": "Added {credits} credits! Current balance: {balance}.",
        "paid_dup": "This payment was already credited. Current balance: {balance}.",
        "privacy": "Uploaded files are processed in temporary folders and automatically deleted within 10 minutes.",
    },
    "ru": {
        "welcome": (
            "RealPhone Lab — естественная оптика смартфона и количественный аудит реализма.\n\n"
            "• Пришлите любое фото (JPG/PNG/WebP): БЕСПЛАТНЫЙ аудит + превью с водяным знаком.\n"
            "• Выберите пресет для HD-экспорта ({photo_cost} кредит).\n"
            "• Пришлите короткое видео (≤{max_sec}с): обработка под камеру телефона ({video_cost} кредитов).\n\n"
            "Баланс: {balance} кр.\n"
            "Веб-студия (без загрузки на сервер): {web_url}/ru/"
        ),
        "no_credits": "Недостаточно кредитов ({have}/{need}). Пополните через Telegram Stars ниже:",
        "job_failed": "Ошибка обработки — {refund} кр. автоматически возвращены на баланс.",
        "lang_saved": "Язык переключён на русский.",
        "paid_ok": "Начислено {credits} кр.! Текущий баланс: {balance}.",
        "paid_dup": "Этот платёж уже был зачислен ранее. Текущий баланс: {balance}.",
        "privacy": "Загруженные файлы обрабатываются во временной папке и автоматически удаляются за 10 минут.",
    },
}


def t(lang: str, key: str, **kwargs) -> str:
    bucket = COPY["ru" if lang.lower().startswith("ru") else "en"]
    return bucket[key].format(**kwargs)
