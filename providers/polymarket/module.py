from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from typing import Any

from core.bus import Bus
from core.types import MarketData, ProviderCapability, ProviderDescriptor, ProviderResult

PROVIDER_NAME = "polymarket"


def _parse_float(value: Any, default: float = 0.0) -> float:
    if value is None or value == "":
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _parse_datetime(value: Any) -> datetime:
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=UTC)
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(float(value), tz=UTC)
    if value:
        try:
            return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        except ValueError:
            pass
    return datetime.now(UTC) + timedelta(days=7)


def _parse_prices(raw_value: Any) -> list[float]:
    if raw_value is None:
        return []
    if isinstance(raw_value, list):
        values = raw_value
    else:
        text = str(raw_value).strip()
        if not text:
            return []
        try:
            values = json.loads(text)
        except json.JSONDecodeError:
            values = [item.strip() for item in text.split(",")]
    parsed: list[float] = []
    for item in values:
        try:
            parsed.append(float(item))
        except (TypeError, ValueError):
            continue
    return parsed


def _related_symbols(raw_market: dict[str, Any]) -> tuple[str, ...]:
    text = " ".join(str(raw_market.get(key, "")) for key in ("question", "title", "slug", "description")).upper()
    symbols: list[str] = []
    for alias, symbol in (("BTC", "BTCUSDT"), ("BITCOIN", "BTCUSDT"), ("ETH", "ETHUSDT"), ("ETHEREUM", "ETHUSDT"), ("SOL", "SOLUSDT"), ("SOLANA", "SOLUSDT")):
        if alias in text and symbol not in symbols:
            symbols.append(symbol)
    return tuple(symbols)


def normalize_market(raw_market: dict[str, Any], price_map: dict[str, dict[str, float]] | None = None) -> MarketData | None:
    title = str(raw_market.get("question") or raw_market.get("title") or raw_market.get("slug") or "").strip()
    if not title:
        return None

    prices = _parse_prices(raw_market.get("outcomePrices"))
    midpoint = prices[0] if prices else _parse_float(raw_market.get("midpoint"), 0.5)
    spread = max(_parse_float(raw_market.get("spread"), 0.04), 0.0)
    yes_bid = round(max(0.0, min(1.0, midpoint - spread / 2)), 6)
    yes_ask = round(max(0.0, min(1.0, midpoint + spread / 2)), 6)

    slug = str(raw_market.get("slug") or raw_market.get("id") or title).strip()
    related = _related_symbols(raw_market)
    symbol = related[0] if related else ""
    return MarketData(
        provider=PROVIDER_NAME,
        kind="prediction_market",
        symbol=symbol,
        market_id=str(raw_market.get("id") or slug),
        title=title,
        timestamp=datetime.now(UTC),
        values={
            "yes_bid": yes_bid,
            "yes_ask": yes_ask,
            "midpoint": max(0.0, min(1.0, midpoint)),
            "volume": _parse_float(raw_market.get("volume24hr") or raw_market.get("volume")),
            "liquidity": _parse_float(raw_market.get("liquidity") or raw_market.get("liquidityNum")),
        },
        url=f"https://polymarket.com/event/{slug}" if slug else "",
        related_symbols=related,
        metadata={
            "close_time": _parse_datetime(raw_market.get("endDate") or raw_market.get("endDateIso")).isoformat(),
            "active": bool(raw_market.get("active", True)) and not bool(raw_market.get("closed", False)),
        },
    )


def normalize_markets(raw_markets: list[dict[str, Any]]) -> ProviderResult:
    records = tuple(record for raw in raw_markets if (record := normalize_market(raw)) is not None)
    return ProviderResult(provider=PROVIDER_NAME, records=records)


def register(bus: Bus) -> None:
    descriptor = ProviderDescriptor(name=PROVIDER_NAME, capabilities=(ProviderCapability.prediction_markets,))
    bus.providers.register_provider(descriptor, lambda raw_markets=(): normalize_markets(list(raw_markets)))
