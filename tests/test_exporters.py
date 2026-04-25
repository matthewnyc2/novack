from __future__ import annotations

import json
from datetime import UTC, datetime

from core.exporters import records_to_csv, records_to_dict, records_to_jsonl
from core.types import MarketData


def _record() -> MarketData:
    return MarketData(
        provider="polymarket",
        kind="prediction_market",
        symbol="BTCUSDT",
        market_id="market-1",
        title="Will Bitcoin hit 100k?",
        timestamp=datetime(2026, 4, 24, tzinfo=UTC),
        values={"yes_bid": 0.4},
        related_symbols=("BTCUSDT",),
    )


def test_records_to_dict_exports_normalized_payload() -> None:
    payload = records_to_dict([_record()])
    assert payload[0]["provider"] == "polymarket"
    assert payload[0]["related_symbols"] == ["BTCUSDT"]


def test_records_to_jsonl_exports_one_json_object_per_line() -> None:
    payload = records_to_jsonl([_record()])
    parsed = json.loads(payload)
    assert parsed["market_id"] == "market-1"


def test_records_to_csv_serializes_nested_fields() -> None:
    payload = records_to_csv([_record()])
    assert "provider,kind,symbol" in payload
    assert "polymarket" in payload
    assert "yes_bid" in payload
