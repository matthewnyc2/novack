from __future__ import annotations

from datetime import UTC, datetime

from core.bus import Bus
from core.types import MarketData, ProviderCapability, ProviderDescriptor, ProviderResult

PROVIDER_NAME = "tradingview"
TV_INTERVAL_MAP = {
    "1m": "1",
    "5m": "5",
    "15m": "15",
    "1h": "60",
    "4h": "240",
    "1d": "D",
    "1w": "W",
}


def build_reference(symbol: str, interval: str) -> MarketData:
    normalized_symbol = symbol.strip().upper()
    normalized_interval = TV_INTERVAL_MAP.get(interval, "60")
    chart_symbol = normalized_symbol if ":" in normalized_symbol else f"BINANCE:{normalized_symbol}"
    return MarketData(
        provider=PROVIDER_NAME,
        kind="chart_reference",
        symbol=normalized_symbol,
        market_id=chart_symbol,
        title=f"TradingView reference for {chart_symbol}",
        timestamp=datetime.now(UTC),
        url="https://www.tradingview.com/",
        metadata={"chart_symbol": chart_symbol, "interval": normalized_interval, "theme": "dark"},
    )


def register(bus: Bus) -> None:
    descriptor = ProviderDescriptor(name=PROVIDER_NAME, capabilities=(ProviderCapability.chart_reference,))
    bus.providers.register_provider(descriptor, lambda symbol="BTCUSDT", interval="1h": ProviderResult(provider=PROVIDER_NAME, records=(build_reference(str(symbol), str(interval)),)))
