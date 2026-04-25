from __future__ import annotations

from datetime import UTC, datetime

import pytest

from processors.odds_history import OddsSnapshot
from storage.local import append_odds_snapshots, read_odds_snapshot_dicts
from storage.local.odds_snapshot_store import iter_odds_snapshot_dicts


def _snapshot(market_id: str = "btc-up") -> OddsSnapshot:
    return OddsSnapshot(
        provider="polymarket",
        market_id=market_id,
        title="Will Bitcoin go up?",
        timestamp=datetime(2026, 4, 24, tzinfo=UTC),
        yes_bid=0.4,
        yes_ask=0.44,
        midpoint=0.42,
        volume=1000.0,
        liquidity=5000.0,
        related_symbols=("BTCUSDT",),
    )


def test_append_odds_snapshots_writes_jsonl(tmp_path) -> None:
    target = tmp_path / "odds" / "snapshots.jsonl"

    count = append_odds_snapshots(target, [_snapshot("one"), _snapshot("two")])
    rows = read_odds_snapshot_dicts(target)

    assert count == 2
    assert [row["market_id"] for row in rows] == ["one", "two"]
    assert rows[0]["provider"] == "polymarket"
    assert rows[0]["related_symbols"] == ["BTCUSDT"]


def test_append_odds_snapshots_appends_without_overwrite(tmp_path) -> None:
    target = tmp_path / "snapshots.jsonl"

    append_odds_snapshots(target, [_snapshot("first")])
    append_odds_snapshots(target, [_snapshot("second")])

    assert [row["market_id"] for row in read_odds_snapshot_dicts(target)] == ["first", "second"]


def test_read_missing_odds_snapshot_store_returns_empty_list(tmp_path) -> None:
    assert read_odds_snapshot_dicts(tmp_path / "missing.jsonl") == []


def test_iter_odds_snapshot_dicts_rejects_invalid_jsonl(tmp_path) -> None:
    target = tmp_path / "bad.jsonl"
    target.write_text("not-json\n", encoding="utf-8")

    with pytest.raises(ValueError, match="Invalid odds snapshot JSONL"):
        list(iter_odds_snapshot_dicts(target))
