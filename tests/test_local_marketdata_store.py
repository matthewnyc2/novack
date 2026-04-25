from __future__ import annotations

from datetime import UTC, datetime

import pytest

from core.types import MarketData
from storage.local import append_market_data, read_market_data_dicts
from storage.local.jsonl_store import iter_market_data_dicts


def _record(market_id: str = "btc-1") -> MarketData:
    return MarketData(
        provider="polymarket",
        kind="prediction_market",
        symbol="BTCUSDT",
        market_id=market_id,
        title="Will Bitcoin go up?",
        timestamp=datetime(2026, 4, 24, tzinfo=UTC),
        values={"midpoint": 0.62},
        related_symbols=("BTCUSDT",),
    )


def test_append_market_data_writes_jsonl(tmp_path) -> None:
    target = tmp_path / "marketdata.jsonl"

    count = append_market_data(target, [_record("one"), _record("two")])
    rows = read_market_data_dicts(target)

    assert count == 2
    assert [row["market_id"] for row in rows] == ["one", "two"]
    assert rows[0]["provider"] == "polymarket"
    assert rows[0]["related_symbols"] == ["BTCUSDT"]


def test_append_market_data_appends_without_overwrite(tmp_path) -> None:
    target = tmp_path / "nested" / "marketdata.jsonl"

    append_market_data(target, [_record("first")])
    append_market_data(target, [_record("second")])

    assert [row["market_id"] for row in read_market_data_dicts(target)] == ["first", "second"]


def test_read_missing_store_returns_empty_list(tmp_path) -> None:
    assert read_market_data_dicts(tmp_path / "missing.jsonl") == []


def test_iter_market_data_dicts_rejects_invalid_jsonl(tmp_path) -> None:
    target = tmp_path / "bad.jsonl"
    target.write_text("not-json\n", encoding="utf-8")

    with pytest.raises(ValueError, match="Invalid JSONL"):
        list(iter_market_data_dicts(target))
