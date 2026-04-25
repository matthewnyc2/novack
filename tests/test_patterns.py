from __future__ import annotations

from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from app.main import app
from app.models import Candle
from app.models.patterns import Pattern
from app.providers.binance import BinanceProvider
from app.services.pattern_matching import match_pattern
from app.services.pattern_store import pattern_store


class PatternRouteTests(IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        pattern_store.clear()
        self.client = TestClient(app)

    def test_create_pattern(self) -> None:
        response = self.client.post("/api/v1/patterns", json={
            "name": "Close above 100",
            "symbol_scope": ["BTCUSDT"],
            "interval_scope": ["1h"],
            "conditions": [{"indicator": "close", "operator": "gt", "value": 100}],
            "forecast": {"expected_direction": "up", "expected_duration": 1},
        })
        assert response.status_code == 201
        payload = response.json()
        assert payload["name"] == "Close above 100"
        assert payload["conditions"][0]["indicator"] == "close"

    async def test_match_and_backtest_pattern(self) -> None:
        created = self.client.post("/api/v1/patterns", json={
            "name": "Close above 100",
            "symbol_scope": ["BTCUSDT"],
            "interval_scope": ["1h"],
            "conditions": [{"indicator": "close", "operator": "gt", "value": 100}],
            "forecast": {"expected_direction": "up", "expected_duration": 1},
        }).json()
        candles = [
            Candle(symbol="BTCUSDT", interval="1h", open_time=1, close_time=2, open=90, high=95, low=89, close=94, volume=10, provider="binance"),
            Candle(symbol="BTCUSDT", interval="1h", open_time=3, close_time=4, open=99, high=110, low=98, close=105, volume=10, provider="binance"),
            Candle(symbol="BTCUSDT", interval="1h", open_time=5, close_time=6, open=105, high=122, low=104, close=120, volume=10, provider="binance"),
        ]
        with patch.object(BinanceProvider, "get_candles", AsyncMock(return_value=candles)):
            match_response = self.client.get(f"/api/v1/patterns/{created['id']}/matches", params={"symbol": "BTCUSDT", "interval": "1h"})
            backtest_response = self.client.post(f"/api/v1/patterns/{created['id']}/backtest", json={"pattern_id": created["id"], "symbol": "BTCUSDT", "interval": "1h"})
        assert match_response.status_code == 200
        assert len(match_response.json()["matches"]) == 2
        assert backtest_response.status_code == 200
        assert backtest_response.json()["trade_count"] >= 1

    def test_sequence_conditions_use_lookback_offsets(self) -> None:
        pattern = Pattern(
            name="Volume then breakout",
            symbol_scope=["BTCUSDT"],
            interval_scope=["1h"],
            conditions=[
                {"indicator": "volume", "operator": "gt", "value": 50, "lookback": 3},
                {"indicator": "close", "operator": "crosses_above", "value": 100, "lookback": 1},
            ],
            forecast={"expected_direction": "up", "expected_duration": 2},
        )
        candles = [
            Candle(symbol="BTCUSDT", interval="1h", open_time=1, close_time=2, open=90, high=95, low=89, close=94, volume=80, provider="binance"),
            Candle(symbol="BTCUSDT", interval="1h", open_time=3, close_time=4, open=94, high=101, low=92, close=99, volume=10, provider="binance"),
            Candle(symbol="BTCUSDT", interval="1h", open_time=5, close_time=6, open=99, high=112, low=98, close=110, volume=20, provider="binance"),
        ]

        matches = match_pattern(pattern, "BTCUSDT", "1h", candles)

        assert len(matches) == 1
        assert matches[0].start_time == 1
        assert matches[0].trigger_time == 5
        assert matches[0].matched_conditions == 2
