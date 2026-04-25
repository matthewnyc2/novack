from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Literal

MarketDataKind = Literal["prediction_market", "ticker", "candle", "chart_reference"]


class MarketDataValidationError(ValueError):
    """Raised when provider data cannot be normalized into MarketData."""


class ProviderCapability(str, Enum):
    prediction_markets = "prediction_markets"
    candles = "candles"
    tickers = "tickers"
    chart_reference = "chart_reference"


@dataclass(frozen=True, slots=True)
class MarketData:
    provider: str
    kind: MarketDataKind
    symbol: str
    market_id: str
    title: str
    timestamp: datetime
    values: dict[str, float] = field(default_factory=dict)
    url: str = ""
    related_symbols: tuple[str, ...] = ()
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.provider.strip():
            raise MarketDataValidationError("provider is required")
        if not self.kind.strip():
            raise MarketDataValidationError("kind is required")
        if not self.market_id.strip():
            raise MarketDataValidationError("market_id is required")
        if not self.title.strip():
            raise MarketDataValidationError("title is required")
        if self.timestamp.tzinfo is None:
            raise MarketDataValidationError("timestamp must be timezone-aware")
        for key, value in self.values.items():
            if not isinstance(key, str) or not key:
                raise MarketDataValidationError("value keys must be non-empty strings")
            if not isinstance(value, int | float):
                raise MarketDataValidationError(f"value for {key} must be numeric")

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["timestamp"] = self.timestamp.astimezone(timezone.utc).isoformat()
        payload["related_symbols"] = list(self.related_symbols)
        return payload


@dataclass(frozen=True, slots=True)
class ProviderDescriptor:
    name: str
    capabilities: tuple[ProviderCapability, ...]
    version: str = "1"


@dataclass(frozen=True, slots=True)
class ProviderResult:
    provider: str
    records: tuple[MarketData, ...]
    errors: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "provider": self.provider,
            "records": [record.to_dict() for record in self.records],
            "errors": list(self.errors),
        }
