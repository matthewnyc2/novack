"""Interface adapters for bridging the existing app and modular core."""

from interfaces.compat import candle_to_market_data, prediction_market_to_market_data, ticker_to_market_data
from interfaces.source_health import ProviderHealth, provider_health_from_registry, source_health_report

__all__ = [
    "ProviderHealth",
    "candle_to_market_data",
    "prediction_market_to_market_data",
    "provider_health_from_registry",
    "source_health_report",
    "ticker_to_market_data",
]
