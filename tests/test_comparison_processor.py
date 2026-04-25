from __future__ import annotations

from datetime import UTC, datetime

from core.types import MarketData
from processors.comparison import compare_market_views


def _ticker(change: float) -> MarketData:
    return MarketData(
        provider="binance",
        kind="ticker",
        symbol="BTCUSDT",
        market_id="binance:BTCUSDT:ticker",
        title="BTCUSDT ticker",
        timestamp=datetime(2026, 4, 24, tzinfo=UTC),
        values={"price_change_percent_24h": change},
    )


def _prediction(midpoint: float | None) -> MarketData:
    values = {} if midpoint is None else {"midpoint": midpoint}
    return MarketData(
        provider="polymarket",
        kind="prediction_market",
        symbol="BTCUSDT",
        market_id="btc-up",
        title="Will Bitcoin go up?",
        timestamp=datetime(2026, 4, 24, tzinfo=UTC),
        values=values,
        related_symbols=("BTCUSDT",),
    )


def test_compare_market_views_returns_aligned_when_directions_match() -> None:
    result = compare_market_views(_ticker(3.0), _prediction(0.62))

    assert result.state == "aligned"
    assert result.crypto_direction == "up"
    assert result.prediction_direction == "up"
    assert result.confidence == 0.75


def test_compare_market_views_returns_diverging_when_directions_conflict() -> None:
    result = compare_market_views(_ticker(-2.0), _prediction(0.64))

    assert result.state == "diverging"
    assert result.crypto_direction == "down"
    assert result.prediction_direction == "up"
    assert result.confidence == 0.75


def test_compare_market_views_returns_insufficient_for_neutral_direction() -> None:
    result = compare_market_views(_ticker(0.0), _prediction(0.62))

    assert result.state == "insufficient_data"
    assert result.crypto_direction == "neutral"
    assert result.prediction_direction == "up"
    assert result.confidence == 0.25


def test_compare_market_views_returns_insufficient_for_missing_prediction_values() -> None:
    result = compare_market_views(_ticker(1.0), _prediction(None))

    assert result.state == "insufficient_data"
    assert result.crypto_direction == "up"
    assert result.prediction_direction == "unknown"
    assert result.confidence == 0.0
