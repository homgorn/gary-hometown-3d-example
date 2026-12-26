"""Environment-driven configuration for RealPhone Lab Telegram bot."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class StarsPack:
    pack_id: str
    credits: int
    stars: int
    label_en: str
    label_ru: str


DEFAULT_PACKS: tuple[StarsPack, ...] = (
    StarsPack("starter_25", 25, 150, "Starter · 25 HD exports (150 ⭐)", "Старт · 25 HD-экспортов (150 ⭐)"),
    StarsPack("creator_100", 100, 490, "Creator · 100 HD exports (490 ⭐)", "Креатор · 100 HD-экспортов (490 ⭐)"),
    StarsPack("studio_300", 300, 1290, "Studio · 300 HD exports (1290 ⭐)", "Студия · 300 HD-экспортов (1290 ⭐)"),
)


@dataclass(frozen=True)
class BotConfig:
    token: str = ""
    db_path: Path = Path("bot_data/realphone.sqlite3")
    temp_root: Path = Path("bot_data/tmp")
    temp_ttl_seconds: int = 600
    signup_bonus_credits: int = 3
    hd_photo_cost: int = 1
    video_cost: int = 5
    max_video_sec: float = 15.0
    public_web_url: str = "https://realphone.r00m.ru"

    @classmethod
    def from_env(cls) -> "BotConfig":
        return cls(
            token=os.environ.get("TG_BOT_TOKEN", ""),
            db_path=Path(os.environ.get("REALPHONE_DB_PATH", "bot_data/realphone.sqlite3")),
            temp_root=Path(os.environ.get("REALPHONE_TMP_DIR", "bot_data/tmp")),
            temp_ttl_seconds=int(os.environ.get("REALPHONE_TMP_TTL_SEC", "600")),
            signup_bonus_credits=int(os.environ.get("REALPHONE_SIGNUP_BONUS", "3")),
            hd_photo_cost=int(os.environ.get("REALPHONE_PHOTO_COST", "1")),
            video_cost=int(os.environ.get("REALPHONE_VIDEO_COST", "5")),
            max_video_sec=float(os.environ.get("REALPHONE_MAX_VIDEO_SEC", "15.0")),
            public_web_url=os.environ.get("REALPHONE_WEB_URL", "https://realphone.r00m.ru"),
        )
