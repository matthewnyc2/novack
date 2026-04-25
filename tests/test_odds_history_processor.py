from __future__ import annotations

from datetime import UTC, datetime

import pytest

from core.types import MarketData
from processors.odds_history import build_odds_snapshot, build_odds_snapshots


def _prediction(values: dict[str, float]) -> MarketData:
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


def test_build_odds_snapshot_uses_midpoint_values() -> None:
    snapshot = build_odds_snapshot(_prediction({"midpoint": 0.62, "volume": 1000.0, "liquidity": 5000.0}))

    assert snapshot.provider == "polymarket"
    assert snapshot.market_id == "btc-up"
    assert snapshot.midpoint == 0.62
    assert snapshot.volume == 1000.0
    assert snapshot.related_symbols == ("BTCUSDT",)


def test_build_odds_snapshot_derives_midpoint_from_bid_ask() -> None:
    snapshot = build_odds_snapshot(_prediction({"yes_bid": 0.4, "yes_ask": 0.44}))

    assert snapshot.yes_bid == 0.4
    assert snapshot.yes_ask == 0.44
    assert snapshot.midpoint == 0.42000000000000004


def test_build_odds_snapshots_filters_non_prediction_records() -> None:
    ticker = MarketData(
        provider="binance",
        kind="ticker",
        symbol="BTCUSDT",
        market_id="ticker",
        title="BTC ticker",
        timestamp=datetime(2026, 4, 24, tzinfo=UTC),
        values={"last_price": 67000.0},
    )

    snapshots = build_odds_snapshots([_prediction({"midpoint": 0.55}), ticker])

    assert len(snapshots) == 1
    assert snapshots[0].market_id == "btc-up"


def test_build_odds_snapshot_rejects_non_prediction_record() -> None:
    ticker = MarketData(
        provider="binance",
        kind="ticker",
        symbol="BTCUSDT",
        market_id="ticker",
        title="BTC ticker",
        timestamp=datetime(2026, 4, 24, tzinfo=UTC),
        values={"last_price": 67000.0},
    )

    with pytest.raises(ValueError, match="prediction_market"):
        build_odds_snapshot(ticker)


def test_build_odds_snapshot_rejects_record_without_odds() -> None:
    with pytest.raises(ValueError, match="no odds values"):
        build_odds_snapshot(_prediction({}))


def test_odds_snapshot_exports_serializable_payload() -> None:
    payload = build_odds_snapshot(_prediction({"midpoint": 0.62})).to_dict()

    assert payload["provider"] == "polymarket"
    assert payload["timestamp"] == "2026-04-24T00:00:00+00:00"
    assert payload["related_symbols"] == ["BTCUSDT"]
