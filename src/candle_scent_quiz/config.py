"""Configuration loader for candle-scent-quiz."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    """Application storage and widget origin URL."""

    db_path: Path
    site_url: str


def load_settings(db_path: str | Path | None = None) -> Settings:
    """Load quiz database and storefront widget URL settings."""
    load_dotenv()
    raw_db = db_path or os.getenv("SCENTQUIZ_DB_PATH", "data/scent_quiz.db")
    site_url = os.getenv("SCENTQUIZ_SITE_URL", "http://127.0.0.1:8000").rstrip("/")
    return Settings(db_path=Path(raw_db), site_url=site_url)
