from __future__ import annotations

from core.registry import create_registry
from core.types import MarketData, ProviderResult


def test_registry_loads_expected_providers():
    bus = create_registry()
    names = set(bus.providers.provider_names())
    assert {"polymarket", "kalshi", "tradingview"}.issubset(names)


def test_providers_return_provider_result_and_marketdata():
    bus = create_registry()

    for name in bus.providers.provider_names():
        result = bus.providers.run(name)

        assert isinstance(result, ProviderResult)
        for record in result.records:
            assert isinstance(record, MarketData)
