from __future__ import annotations

from core.registry import create_registry
from providers.tradingview import build_reference


def test_registry_loads_enabled_provider_modules() -> None:
    bus = create_registry()

    assert bus.providers.provider_names() == ("kalshi", "polymarket", "tradingview")


def test_tradingview_reference_wraps_existing_chart_flow_as_market_data() -> None:
    record = build_reference("BTCUSDT", "1h")

    assert record.provider == "tradingview"
    assert record.kind == "chart_reference"
    assert record.market_id == "BINANCE:BTCUSDT"
    assert record.metadata["interval"] == "60"
