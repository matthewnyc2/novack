from __future__ import annotations

from core.bus import Bus, create_bus
from core.config import ModuleConfig, default_config


def create_registry(config: ModuleConfig | None = None) -> Bus:
    selected_config = config or default_config()
    bus = create_bus()
    if "polymarket" in selected_config.enabled_providers:
        from providers.polymarket import register as register_polymarket

        register_polymarket(bus)
    if "kalshi" in selected_config.enabled_providers:
        from providers.kalshi import register as register_kalshi

        register_kalshi(bus)
    if "tradingview" in selected_config.enabled_providers:
        from providers.tradingview import register as register_tradingview

        register_tradingview(bus)
    return bus
