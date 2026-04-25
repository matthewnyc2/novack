from __future__ import annotations

import json
from pathlib import Path

from core.bus import create_bus
from providers.polymarket import normalize_market, register

FIXTURE = Path(__file__).parent / "fixtures" / "polymarket" / "btc_market.json"


def test_polymarket_normalizer_outputs_market_data_contract() -> None:
    raw_market = json.loads(FIXTURE.read_text(encoding="utf-8"))

    record = normalize_market(raw_market)

    assert record is not None
    assert record.provider == "polymarket"
    assert record.kind == "prediction_market"
    assert record.symbol == "BTCUSDT"
    assert record.market_id == "market-1"
    assert record.values["yes_bid"] == 0.4
    assert record.values["yes_ask"] == 0.44
    assert record.related_symbols == ("BTCUSDT",)
    assert "outcomePrices" not in record.to_dict()


def test_polymarket_register_uses_bus_boundary() -> None:
    raw_market = json.loads(FIXTURE.read_text(encoding="utf-8"))
    bus = create_bus()

    register(bus)
    result = bus.providers.run("polymarket", raw_markets=[raw_market])

    assert bus.providers.provider_names() == ("polymarket",)
    assert result.provider == "polymarket"
    assert len(result.records) == 1
    assert result.records[0].kind == "prediction_market"
