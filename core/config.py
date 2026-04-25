from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class ModuleConfig:
    enabled_providers: tuple[str, ...] = ("polymarket", "kalshi", "tradingview")
    default_symbol: str = "BTCUSDT"
    default_interval: str = "1h"
    provider_options: dict[str, dict[str, str]] = field(default_factory=dict)


def default_config() -> ModuleConfig:
    return ModuleConfig()
