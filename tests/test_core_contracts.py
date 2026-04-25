from __future__ import annotations

from datetime import UTC, datetime

import pytest

from core.bus import BusRegistrationError, create_bus
from core.types import MarketData, MarketDataValidationError, ProviderCapability, ProviderDescriptor, ProviderResult


def test_market_data_requires_normalized_core_fields() -> None:
    record = MarketData(
        provider="polymarket",
        kind="prediction_market",
        symbol="BTCUSDT",
        market_id="btc-100k",
        title="Will BTC hit 100k?",
        timestamp=datetime.now(UTC),
        values={"yes_bid": 0.51, "yes_ask": 0.53},
        related_symbols=("BTCUSDT",),
    )

    payload = record.to_dict()

    assert payload["provider"] == "polymarket"
    assert payload["kind"] == "prediction_market"
    assert payload["values"]["yes_bid"] == 0.51
    assert payload["related_symbols"] == ["BTCUSDT"]


def test_market_data_rejects_raw_or_incomplete_provider_shapes() -> None:
    with pytest.raises(MarketDataValidationError):
        MarketData(
            provider="polymarket",
            kind="prediction_market",
            symbol="BTCUSDT",
            market_id="",
            title="Missing market id",
            timestamp=datetime.now(UTC),
        )


def test_bus_registers_provider_boundary_and_runs_handler() -> None:
    bus = create_bus()
    descriptor = ProviderDescriptor(name="polymarket", capabilities=(ProviderCapability.prediction_markets,))

    def handler() -> ProviderResult:
        return ProviderResult(provider="polymarket", records=())

    bus.providers.register_provider(descriptor, handler)

    assert bus.providers.provider_names() == ("polymarket",)
    assert bus.providers.run("polymarket").provider == "polymarket"


def test_bus_rejects_duplicate_provider_registration() -> None:
    bus = create_bus()
    descriptor = ProviderDescriptor(name="polymarket", capabilities=(ProviderCapability.prediction_markets,))
    bus.providers.register_provider(descriptor, lambda: ProviderResult(provider="polymarket", records=()))

    with pytest.raises(BusRegistrationError):
        bus.providers.register_provider(descriptor, lambda: ProviderResult(provider="polymarket", records=()))
