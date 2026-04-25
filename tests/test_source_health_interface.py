from __future__ import annotations

from core.registry import create_registry
from interfaces.source_health import provider_health_from_registry, source_health_report


def test_source_health_report_lists_registered_providers() -> None:
    bus = create_registry()

    report = source_health_report(bus)
    providers = {item.provider for item in report}

    assert {"polymarket", "kalshi", "tradingview"}.issubset(providers)
    assert all(item.status == "ready" for item in report)
    assert all(item.checked_at.tzinfo is not None for item in report)


def test_registered_provider_health_includes_capabilities() -> None:
    bus = create_registry()

    health = provider_health_from_registry(bus, "polymarket")

    assert health.provider == "polymarket"
    assert health.status == "ready"
    assert "prediction_markets" in health.capabilities
    assert health.metadata["version"] == "1"


def test_unknown_provider_health_is_explicit() -> None:
    bus = create_registry()

    health = provider_health_from_registry(bus, "freecryptoapi")

    assert health.provider == "freecryptoapi"
    assert health.status == "unknown"
    assert health.capabilities == ()
    assert health.last_error == "provider is not registered"
    assert "not present" in health.detail


def test_source_health_exports_serializable_payload() -> None:
    bus = create_registry()

    payload = provider_health_from_registry(bus, "kalshi").to_dict()

    assert payload["provider"] == "kalshi"
    assert payload["status"] == "ready"
    assert isinstance(payload["capabilities"], list)
    assert isinstance(payload["checked_at"], str)
