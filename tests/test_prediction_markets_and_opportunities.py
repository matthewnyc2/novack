from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from app.core.config import AppConfig
from app.models import Candle, PredictionMarket, Ticker
from app.main import app
from app.providers.kalshi import KalshiProvider
from app.providers.polymarket import PolymarketProvider
from app.services.opportunities import OpportunityService, SymbolContext


FIXTURES = Path(__file__).resolve().parent / "fixtures" / "prediction_markets"


def _load_fixture(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


class TestPredictionMarketNormalization(IsolatedAsyncioTestCase):
    async def test_polymarket_normalizes_market_payload(self) -> None:
        provider = PolymarketProvider(AppConfig())
        raw_market = _load_fixture("polymarket_market.json")
        market = provider._normalize_market(  # type: ignore[attr-defined]
            raw_market,
            {"token-yes-123": {"BUY": 0.41, "SELL": 0.45}},
        )

        assert market is not None
        assert market.provider == "polymarket"
        assert market.market_id == "pm-abc123"
        assert market.url == "https://polymarket.com/event/bitcoin-above-70000-friday"
        assert market.yes_bid == 0.41
        assert market.yes_ask == 0.45
        assert market.midpoint == 0.43
        assert "BTCUSDT" in market.related_symbols
        assert market.is_active is True

    async def test_kalshi_normalizes_market_payload(self) -> None:
        provider = KalshiProvider(AppConfig())
        raw_market = _load_fixture("kalshi_market.json")
        market = provider._normalize_market(raw_market)  # type: ignore[attr-defined]

        assert market is not None
        assert market.provider == "kalshi"
        assert market.market_id == "KXBTC-26APR-70000"
        assert market.url == "https://kalshi.com/markets/kxbtc-26apr-70000"
        assert market.yes_bid == 0.41
        assert market.yes_ask == 0.45
        assert market.midpoint == 0.43
        assert "BTCUSDT" in market.related_symbols
        assert market.is_active is True


class TestOpportunityScoring(IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self.service = OpportunityService()
        self.context = SymbolContext(
            ticker=Ticker(
                symbol="BTCUSDT",
                last_price=67500.0,
                price_change_percent_24h=6.0,
                volume_24h=123456.0,
                quote_volume_24h=123456789.0,
                bid=67490.0,
                ask=67510.0,
                provider="binance",
                updated_at=datetime.now(UTC),
            ),
            candles=[
                Candle(
                    symbol="BTCUSDT",
                    interval="1h",
                    open_time=1,
                    close_time=2,
                    open=64000.0,
                    high=68000.0,
                    low=63900.0,
                    close=67500.0,
                    volume=1.0,
                    provider="binance",
                ),
                Candle(
                    symbol="BTCUSDT",
                    interval="1h",
                    open_time=3,
                    close_time=4,
                    open=67500.0,
                    high=68100.0,
                    low=67400.0,
                    close=67800.0,
                    volume=1.0,
                    provider="binance",
                ),
            ],
            recent_move_pct=5.9,
        )

    async def test_true_arbitrage_is_labeled_conservatively(self) -> None:
        market_a = PredictionMarket(
            provider="polymarket",
            market_id="pm-above",
            title="Will Bitcoin be above $70,000 on Friday?",
            url="https://polymarket.com/event/btc-above-70000",
            yes_bid=0.44,
            yes_ask=0.46,
            midpoint=0.45,
            volume=10000.0,
            liquidity=9000.0,
            close_time=datetime.now(UTC) + timedelta(days=2),
            related_symbols=["BTCUSDT"],
            is_active=True,
        )
        market_b = PredictionMarket(
            provider="kalshi",
            market_id="KXBTC-26APR-70000-BELOW",
            title="Will Bitcoin be below $70,000 on Friday?",
            url="https://kalshi.com/markets/kxbtc-26apr-70000-below",
            yes_bid=0.45,
            yes_ask=0.47,
            midpoint=0.46,
            volume=12000.0,
            liquidity=8500.0,
            close_time=datetime.now(UTC) + timedelta(days=2),
            related_symbols=["BTCUSDT"],
            is_active=True,
        )

        self.service._fetch_prediction_markets = AsyncMock(return_value=([market_a, market_b], []))  # type: ignore[method-assign]
        self.service._fetch_symbol_contexts = AsyncMock(return_value={"BTCUSDT": self.context})  # type: ignore[method-assign]

        opportunities, errors = await self.service.build(["BTCUSDT"], ["polymarket", "kalshi"])

        assert not errors
        assert opportunities
        assert opportunities[0].type == "True arbitrage"
        assert len(opportunities[0].markets) == 2

    async def test_low_liquidity_markets_are_downgraded(self) -> None:
        low_liquidity_market = PredictionMarket(
            provider="polymarket",
            market_id="pm-low",
            title="Will Bitcoin be above $70,000 on Friday?",
            url="https://polymarket.com/event/btc-above-70000",
            yes_bid=0.46,
            yes_ask=0.49,
            midpoint=0.475,
            volume=200.0,
            liquidity=250.0,
            close_time=datetime.now(UTC) + timedelta(days=2),
            related_symbols=["BTCUSDT"],
            is_active=True,
        )
        healthy_market = PredictionMarket(
            provider="kalshi",
            market_id="KXBTC-26APR-70000",
            title="Will Bitcoin be above $70,000 on Friday?",
            url="https://kalshi.com/markets/kxbtc-26apr-70000",
            yes_bid=0.41,
            yes_ask=0.44,
            midpoint=0.425,
            volume=10000.0,
            liquidity=9000.0,
            close_time=datetime.now(UTC) + timedelta(days=2),
            related_symbols=["BTCUSDT"],
            is_active=True,
        )

        self.service._fetch_prediction_markets = AsyncMock(return_value=([low_liquidity_market, healthy_market], []))  # type: ignore[method-assign]
        self.service._fetch_symbol_contexts = AsyncMock(return_value={"BTCUSDT": self.context})  # type: ignore[method-assign]

        opportunities, _ = await self.service.build(["BTCUSDT"], ["polymarket", "kalshi"])

        assert len(opportunities) == 2
        low = next(item for item in opportunities if item.markets[0].market_id == "pm-low")
        healthy = next(item for item in opportunities if item.markets[0].market_id == "KXBTC-26APR-70000")
        assert low.type == "Low-liquidity watch"
        assert low.score < healthy.score

    async def test_unmatched_market_is_ignored(self) -> None:
        unrelated_market = PredictionMarket(
            provider="polymarket",
            market_id="pm-unrelated",
            title="Will the Yankees win the World Series?",
            url="https://polymarket.com/event/yankees-world-series",
            yes_bid=0.31,
            yes_ask=0.35,
            midpoint=0.33,
            volume=5000.0,
            liquidity=7000.0,
            close_time=datetime.now(UTC) + timedelta(days=4),
            related_symbols=[],
            is_active=True,
        )

        self.service._fetch_prediction_markets = AsyncMock(return_value=([unrelated_market], []))  # type: ignore[method-assign]
        self.service._fetch_symbol_contexts = AsyncMock(return_value={"BTCUSDT": self.context})  # type: ignore[method-assign]

        opportunities, errors = await self.service.build(["BTCUSDT"], ["polymarket"])

        assert opportunities == []
        assert errors == []


class TestPredictionMarketRoute(IsolatedAsyncioTestCase):
    async def test_partial_failure_is_returned_with_market_results(self) -> None:
        client = TestClient(app)
        sample_market = PredictionMarket(
            provider="polymarket",
            market_id="pm-route",
            title="Will Bitcoin be above $70,000 on Friday?",
            url="https://polymarket.com/event/btc-above-70000",
            yes_bid=0.44,
            yes_ask=0.46,
            midpoint=0.45,
            volume=10000.0,
            liquidity=9000.0,
            close_time=datetime.now(UTC) + timedelta(days=2),
            related_symbols=["BTCUSDT"],
            is_active=True,
        )

        with (
            patch.object(PolymarketProvider, "search_markets", AsyncMock(return_value=[sample_market])),
            patch.object(KalshiProvider, "search_markets", AsyncMock(side_effect=RuntimeError("kalshi offline"))),
        ):
            response = client.get("/api/v1/prediction-markets", params={"query": "bitcoin", "providers": "polymarket,kalshi"})

        assert response.status_code == 200
        payload = response.json()
        assert len(payload["markets"]) == 1
        assert payload["markets"][0]["provider"] == "polymarket"
        assert len(payload["errors"]) == 1
        assert payload["errors"][0]["provider"] == "kalshi"
