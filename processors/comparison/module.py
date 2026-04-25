from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Literal

from core.types import MarketData

ComparisonState = Literal["aligned", "diverging", "insufficient_data"]
MarketDirection = Literal["up", "down", "neutral", "unknown"]


@dataclass(frozen=True, slots=True)
class ComparisonResult:
    state: ComparisonState
    crypto_direction: MarketDirection
    prediction_direction: MarketDirection
    confidence: float
    reason: str

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def _crypto_direction(record: MarketData) -> MarketDirection:
    if record.kind not in {"ticker", "candle"}:
        return "unknown"
    if "price_change_percent_24h" in record.values:
        change = record.values["price_change_percent_24h"]
        if change > 0:
            return "up"
        if change < 0:
            return "down"
        return "neutral"
    open_value = record.values.get("open")
    close_value = record.values.get("close")
    if open_value is None or close_value is None:
        return "unknown"
    if close_value > open_value:
        return "up"
    if close_value < open_value:
        return "down"
    return "neutral"


def _prediction_direction(record: MarketData, threshold: float) -> MarketDirection:
    if record.kind != "prediction_market":
        return "unknown"
    midpoint = record.values.get("midpoint")
    if midpoint is None:
        yes_bid = record.values.get("yes_bid")
        yes_ask = record.values.get("yes_ask")
        if yes_bid is None or yes_ask is None:
            return "unknown"
        midpoint = (yes_bid + yes_ask) / 2
    if midpoint > threshold:
        return "up"
    if midpoint < (1 - threshold):
        return "down"
    return "neutral"


def compare_market_views(
    crypto_record: MarketData,
    prediction_record: MarketData,
    *,
    prediction_threshold: float = 0.55,
) -> ComparisonResult:
    crypto = _crypto_direction(crypto_record)
    prediction = _prediction_direction(prediction_record, prediction_threshold)

    if crypto == "unknown" or prediction == "unknown":
        return ComparisonResult(
            state="insufficient_data",
            crypto_direction=crypto,
            prediction_direction=prediction,
            confidence=0.0,
            reason="One or both records do not contain enough normalized fields for comparison.",
        )

    if crypto == "neutral" or prediction == "neutral":
        return ComparisonResult(
            state="insufficient_data",
            crypto_direction=crypto,
            prediction_direction=prediction,
            confidence=0.25,
            reason="One or both records are neutral, so alignment cannot be determined strongly.",
        )

    if crypto == prediction:
        return ComparisonResult(
            state="aligned",
            crypto_direction=crypto,
            prediction_direction=prediction,
            confidence=0.75,
            reason="Crypto market direction and prediction-market implication point the same way.",
        )

    return ComparisonResult(
        state="diverging",
        crypto_direction=crypto,
        prediction_direction=prediction,
        confidence=0.75,
        reason="Crypto market direction and prediction-market implication point in opposite directions.",
    )
