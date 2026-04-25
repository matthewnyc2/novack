from __future__ import annotations

import os
from dataclasses import dataclass, field
from functools import lru_cache

DEFAULT_BINANCE_BASE_URL = "https://api.binance.com"
DEFAULT_POLYMARKET_GAMMA_BASE_URL = "https://gamma-api.polymarket.com"
DEFAULT_KALSHI_BASE_URL = "https://api.elections.kalshi.com"
DEFAULT_PROVIDER_TIMEOUT_SECONDS = 10.0
DEFAULT_PATTERN_DB_PATH = "data/novack.sqlite3"
DEFAULT_CORS_ALLOW_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]


def _split_csv(value: str | None, fallback: list[str]) -> list[str]:
    if not value:
        return list(fallback)
    items = [item.strip() for item in value.split(",")]
    return [item for item in items if item]


@dataclass(slots=True)
class AppConfig:
    binance_base_url: str = field(
        default_factory=lambda: os.getenv("BINANCE_BASE_URL", DEFAULT_BINANCE_BASE_URL)
    )
    polymarket_gamma_base_url: str = field(
        default_factory=lambda: os.getenv(
            "POLYMARKET_GAMMA_BASE_URL", DEFAULT_POLYMARKET_GAMMA_BASE_URL
        )
    )
    kalshi_base_url: str = field(
        default_factory=lambda: os.getenv("KALSHI_BASE_URL", DEFAULT_KALSHI_BASE_URL)
    )
    provider_timeout_seconds: float = field(
        default_factory=lambda: float(
            os.getenv("PROVIDER_TIMEOUT_SECONDS", str(DEFAULT_PROVIDER_TIMEOUT_SECONDS))
        )
    )
    pattern_db_path: str = field(
        default_factory=lambda: os.getenv("PATTERN_DB_PATH", DEFAULT_PATTERN_DB_PATH)
    )
    cors_allow_origins: list[str] = field(
        default_factory=lambda: _split_csv(
            os.getenv("CORS_ALLOW_ORIGINS"),
            DEFAULT_CORS_ALLOW_ORIGINS,
        )
    )


@lru_cache(maxsize=1)
def get_config() -> AppConfig:
    return AppConfig()
