from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone

from core.types import MarketData


@dataclass(frozen=True, slots=True)
class OddsSnapshot:
    provider: str
    market_id: str
    title: str
    timestamp: datetime
    yes_bid: float | None
    yes_ask: float | None
    midpoint: float | None
    volume: float | None
    liquidity: float | None
    related_symbols: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        payload = asdict(self)
        payload["timestamp"] = self.timestamp.astimezone(timezone.utc).isoformat()
        payload["related_symbols"] = list(self.related_symbols)
        return payload


def _value(record: MarketData, key: str) -> float | None:
    value = record.values.get(key)
    if value is None:
        return None
    return float(value)


def build_odds_snapshot(record: MarketData) -> OddsSnapshot:
    if record.kind != "prediction_market":
        raise ValueError("odds snapshots require prediction_market MarketData")

    yes_bid = _value(record, "yes_bid")
    yes_ask = _value(record, "yes_ask")
    midpoint = _value(record, "midpoint")
    if midpoint is None and yes_bid is not None and yes_ask is not None:
        midpoint = (yes_bid + yes_ask) / 2

    if yes_bid is None and yes_ask is None and midpoint is None:
        raise ValueError("prediction market record has no odds values")

    return OddsSnapshot(
        provider=record.provider,
        market_id=record.market_id,
        title=record.title,
        timestamp=record.timestamp,
        yes_bid=yes_bid,
        yes_ask=yes_ask,
        midpoint=midpoint,
        volume=_value(record, "volume"),
        liquidity=_value(record, "liquidity"),
        related_symbols=record.related_symbols,
    )


def build_odds_snapshots(records: list[MarketData] | tuple[MarketData, ...]) -> tuple[OddsSnapshot, ...]:
    return tuple(build_odds_snapshot(record) for record in records if record.kind == "prediction_market")
