"""Optional aiogram 3 Telegram bot entrypoint.

Requires: `pip install aiogram>=3.15` and env var `TG_BOT_TOKEN`.
Run: `python -m bot.app`
"""
from __future__ import annotations

import asyncio
from pathlib import Path

from realphone.presets import list_presets

from .config import DEFAULT_PACKS, BotConfig
from .i18n import t
from .ledger import InsufficientCreditsError
from .service import RealPhoneBotService, sweep_expired_temp_dirs


def build_dispatcher(config: BotConfig):
    try:
        from aiogram import Bot, Dispatcher, F
        from aiogram.filters import Command, CommandStart
        from aiogram.types import (
            CallbackQuery,
            FSInputFile,
            InlineKeyboardButton,
            InlineKeyboardMarkup,
            LabeledPrice,
            Message,
            PreCheckoutQuery,
        )
    except ImportError as exc:
        raise ImportError("Install aiogram>=3.15 to run the live Telegram bot.") from exc

    dp = Dispatcher()
    service = RealPhoneBotService(config)

    def preset_keyboard(lang: str) -> InlineKeyboardMarkup:
        rows = [
            [InlineKeyboardButton(text=p["name"], callback_data=f"preset:{p['id']}")]
            for p in list_presets(lang)
        ]
        rows.append(
            [
                InlineKeyboardButton(text="🇬🇧 EN", callback_data="lang:en"),
                InlineKeyboardButton(text="🇷🇺 RU", callback_data="lang:ru"),
                InlineKeyboardButton(text="⭐ Buy credits", callback_data="buy:menu"),
            ]
        )
        return InlineKeyboardMarkup(inline_keyboard=rows)

    def packs_keyboard(lang: str) -> InlineKeyboardMarkup:
        is_ru = lang.startswith("ru")
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text=p.label_ru if is_ru else p.label_en, callback_data=f"stars:{p.pack_id}")]
                for p in DEFAULT_PACKS
            ]
        )

    @dp.message(CommandStart())
    async def cmd_start(msg: Message):
        lang_hint = (msg.from_user.language_code or "en") if msg.from_user else "en"
        user = service.ledger.ensure_user(msg.from_user.id, default_lang=lang_hint)
        await msg.answer(
            t(
                user["lang"],
                "welcome",
                photo_cost=config.hd_photo_cost,
                video_cost=config.video_cost,
                max_sec=int(config.max_video_sec),
                balance=user["balance"],
                web_url=config.public_web_url.rstrip("/"),
            ),
            reply_markup=preset_keyboard(user["lang"]),
        )

    @dp.message(Command("privacy"))
    async def cmd_privacy(msg: Message):
        user = service.ledger.ensure_user(msg.from_user.id)
        await msg.answer(t(user["lang"], "privacy"))

    @dp.callback_query(F.data.startswith("lang:"))
    async def on_lang(cb: CallbackQuery):
        code = cb.data.split(":", 1)[1]
        service.ledger.set_lang(cb.from_user.id, code)
        await cb.answer(t(code, "lang_saved"))

    @dp.callback_query(F.data == "buy:menu")
    async def on_buy_menu(cb: CallbackQuery):
        user = service.ledger.ensure_user(cb.from_user.id)
        await cb.message.answer(
            t(user["lang"], "no_credits", have=user["balance"], need=config.hd_photo_cost),
            reply_markup=packs_keyboard(user["lang"]),
        )
        await cb.answer()

    @dp.callback_query(F.data.startswith("stars:"))
    async def on_stars_pack(cb: CallbackQuery):
        pack_id = cb.data.split(":", 1)[1]
        pack = next((p for p in DEFAULT_PACKS if p.pack_id == pack_id), None)
        if not pack:
            await cb.answer("Unknown pack", show_alert=True)
            return
        user = service.ledger.ensure_user(cb.from_user.id)
        title = pack.label_ru if user["lang"] == "ru" else pack.label_en
        await cb.message.answer_invoice(
            title=title,
            description=title,
            payload=f"pack:{pack.pack_id}:{pack.credits}",
            currency="XTR",
            prices=[LabeledPrice(label=title, amount=pack.stars)],
        )
        await cb.answer()

    @dp.pre_checkout_query()
    async def on_pre_checkout(query: PreCheckoutQuery):
        await query.answer(ok=query.invoice_payload.startswith("pack:"))

    @dp.message(F.successful_payment)
    async def on_paid(msg: Message):
        sp = msg.successful_payment
        _, _, credits_raw = sp.invoice_payload.split(":", 2)
        credits = int(credits_raw)
        granted, bal = service.ledger.grant_stars_payment(msg.from_user.id, credits, sp.telegram_payment_charge_id)
        user = service.ledger.ensure_user(msg.from_user.id)
        await msg.answer(t(user["lang"], "paid_ok" if granted else "paid_dup", credits=credits, balance=bal))

    @dp.message(F.photo)
    async def on_photo(msg: Message, bot: Bot):
        sweep_expired_temp_dirs(config.temp_root, config.temp_ttl_seconds)
        user = service.ledger.ensure_user(msg.from_user.id)
        with service.job_dir() as d:
            src = d / "in.jpg"
            preview = d / "preview.jpg"
            await bot.download(msg.photo[-1], destination=src)
            res = service.run_free_audit_and_preview(msg.from_user.id, src, preview)
            await msg.answer_photo(
                FSInputFile(preview),
                caption=res["report_text"][:950],
                reply_markup=preset_keyboard(user["lang"]),
            )

    @dp.message(F.document)
    async def on_document(msg: Message, bot: Bot):
        doc = msg.document
        if not doc or not (doc.mime_type or "").startswith("image/"):
            return
        user = service.ledger.ensure_user(msg.from_user.id)
        with service.job_dir() as d:
            src = d / (Path(doc.file_name or "in.png").name)
            out = d / "realphone_hd.jpg"
            await bot.download(doc, destination=src)
            try:
                res = service.run_paid_hd_photo(msg.from_user.id, src, out, preset_id="iphone14_day")
            except InsufficientCreditsError as exc:
                await msg.answer(
                    t(user["lang"], "no_credits", have=exc.have, need=exc.need),
                    reply_markup=packs_keyboard(user["lang"]),
                )
                return
            except Exception:
                await msg.answer(t(user["lang"], "job_failed", refund=config.hd_photo_cost))
                return
            await msg.answer_document(FSInputFile(out), caption=f"Preset: iphone14_day · Balance: {res['balance']}")

    return dp


async def main() -> None:
    from aiogram import Bot

    cfg = BotConfig.from_env()
    if not cfg.token:
        raise SystemExit("Set TG_BOT_TOKEN before launching bot.app")
    bot = Bot(token=cfg.token)
    dp = build_dispatcher(cfg)
    sweep_expired_temp_dirs(cfg.temp_root, cfg.temp_ttl_seconds)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
