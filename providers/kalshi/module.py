from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

from core.bus import Bus
from core.types import MarketData, ProviderCapability, ProviderDescriptor, ProviderResult

PROVIDER_NAME = "kalshi"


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


def _related_symbols(raw_market: dict[str, Any]) -> tuple[str, ...]:
    text = " ".join(
        str(raw_market.get(key, ""))
        for key in ("ticker", "event_ticker", "title", "subtitle", "yes_sub_title", "no_sub_title")
    ).upper()
    symbols: list[str] = []
    for alias, symbol in (
        ("BTC", "BTCUSDT"),
        ("BITCOIN", "BTCUSDT"),
        ("ETH", "ETHUSDT"),
        ("ETHEREUM", "ETHUSDT"),
        ("SOL", "SOLUSDT"),
        ("SOLANA", "SOLUSDT"),
    ):
        if alias in text and symbol not in symbols:
            symbols.append(symbol)
    return tuple(symbols)


def normalize_market(raw_market: dict[str, Any]) -> MarketData | None:
    title = str(
        raw_market.get("title")
        or raw_market.get("subtitle")
        or raw_market.get("yes_sub_title")
        or raw_market.get("ticker")
        or ""
    ).strip()
    if not title:
        return None

    yes_bid = round(max(0.0, min(1.0, _parse_float(raw_market.get("yes_bid_dollars")))), 6)
    yes_ask = round(max(0.0, min(1.0, _parse_float(raw_market.get("yes_ask_dollars"), yes_bid))), 6)
    midpoint = round((yes_bid + yes_ask) / 2, 6)
    ticker = str(raw_market.get("ticker") or raw_market.get("market_ticker") or title).strip()
    related = _related_symbols(raw_market)
    symbol = related[0] if related else ""
    close_time = _parse_datetime(
        raw_market.get("close_time")
        or raw_market.get("expiration_time")
        or raw_market.get("latest_expiration_time")
    )

    return MarketData(
        provider=PROVIDER_NAME,
        kind="prediction_market",
        symbol=symbol,
        market_id=ticker,
        title=title,
        timestamp=datetime.now(UTC),
        values={
            "yes_bid": yes_bid,
            "yes_ask": yes_ask,
            "midpoint": midpoint,
            "volume": _parse_float(raw_market.get("volume_24h_fp") or raw_market.get("volume_fp") or raw_market.get("volume")),
            "liquidity": _parse_float(raw_market.get("liquidity_dollars") or raw_market.get("open_interest_fp")),
        },
        url=f"https://kalshi.com/markets/{ticker.lower()}",
        related_symbols=related,
        metadata={
            "close_time": close_time.isoformat(),
            "active": str(raw_market.get("status", "")).lower() == "open",
        },
    )


def normalize_markets(raw_markets: list[dict[str, Any]]) -> ProviderResult:
    records = tuple(record for raw in raw_markets if (record := normalize_market(raw)) is not None)
    return ProviderResult(provider=PROVIDER_NAME, records=records)


def register(bus: Bus) -> None:
    descriptor = ProviderDescriptor(name=PROVIDER_NAME, capabilities=(ProviderCapability.prediction_markets,))
    bus.providers.register_provider(descriptor, lambda raw_markets=(): normalize_markets(list(raw_markets)))
