from __future__ import annotations

from datetime import UTC, datetime

from app.models.contracts import Candle, PredictionMarket, Ticker
from core.types import MarketData
from interfaces.compat import candle_to_market_data, prediction_market_to_market_data, ticker_to_market_data


def test_prediction_market_converts_to_market_data() -> None:
    market = PredictionMarket(
        provider="polymarket",
        market_id="btc-100k",
        title="Will Bitcoin hit $100,000?",
        url="https://example.com/market",
        yes_bid=0.4,
        yes_ask=0.44,
        midpoint=0.42,
        volume=1000.0,
        liquidity=5000.0,
        close_time=datetime(2026, 5, 1, tzinfo=UTC),
        related_symbols=["BTCUSDT"],
        is_active=True,
    )

    record = prediction_market_to_market_data(market)

    assert isinstance(record, MarketData)
    assert record.provider == "polymarket"
    assert record.kind == "prediction_market"
    assert record.symbol == "BTCUSDT"
    assert record.market_id == "btc-100k"
    assert record.values["yes_bid"] == 0.4
    assert record.values["liquidity"] == 5000.0
    assert record.related_symbols == ("BTCUSDT",)
    assert record.metadata["active"] is True


def test_ticker_converts_to_market_data() -> None:
    ticker = Ticker(
        symbol="BTCUSDT",
        last_price=67000.0,
        price_change_percent_24h=2.5,
        volume_24h=100.0,
        quote_volume_24h=6700000.0,
        bid=66999.0,
        ask=67001.0,
        provider="binance",
        updated_at=datetime(2026, 4, 24, tzinfo=UTC),
    )

    record = ticker_to_market_data(ticker)

    assert record.provider == "binance"
    assert record.kind == "ticker"
    assert record.market_id == "binance:BTCUSDT:ticker"
    assert record.values["last_price"] == 67000.0
    assert record.values["ask"] == 67001.0
    assert record.related_symbols == ("BTCUSDT",)


def test_candle_converts_to_market_data() -> None:
    candle = Candle(
        symbol="BTCUSDT",
        interval="1h",
        open_time=1777000000000,
        close_time=1777003600000,
        open=66000.0,
        high=67100.0,
        low=65900.0,
        close=67000.0,
        volume=42.0,
        provider="binance",
    )

    record = candle_to_market_data(candle)

    assert record.provider == "binance"
    assert record.kind == "candle"
    assert record.symbol == "BTCUSDT"
    assert record.values["open"] == 66000.0
    assert record.values["close"] == 67000.0
    assert record.metadata["interval"] == "1h"
