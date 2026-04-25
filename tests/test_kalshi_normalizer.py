from __future__ import annotations

import json
from pathlib import Path

from core.bus import create_bus
from providers.kalshi import normalize_market, register

FIXTURE = Path(__file__).parent / "fixtures" / "kalshi" / "btc_market.json"


def test_kalshi_normalizer_outputs_market_data_contract() -> None:
    raw_market = json.loads(FIXTURE.read_text(encoding="utf-8"))

    record = normalize_market(raw_market)

    assert record is not None
    assert record.provider == "kalshi"
    assert record.kind == "prediction_market"
    assert record.symbol == "BTCUSDT"
    assert record.market_id == "KXBTC-100K-20260501"
    assert record.values["yes_bid"] == 0.31
    assert record.values["yes_ask"] == 0.34
    assert record.values["midpoint"] == 0.325
    assert record.related_symbols == ("BTCUSDT",)
    assert "yes_bid_dollars" not in record.to_dict()


def test_kalshi_register_uses_bus_boundary() -> None:
    raw_market = json.loads(FIXTURE.read_text(encoding="utf-8"))
    bus = create_bus()

    register(bus)
    result = bus.providers.run("kalshi", raw_markets=[raw_market])

    assert bus.providers.provider_names() == ("kalshi",)
    assert result.provider == "kalshi"
    assert len(result.records) == 1
    assert result.records[0].kind == "prediction_market"
