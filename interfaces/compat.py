from __future__ import annotations

from datetime import UTC, datetime

from app.models.contracts import Candle, PredictionMarket, Ticker
from core.types import MarketData


def _millis_to_datetime(value: int) -> datetime:
    return datetime.fromtimestamp(value / 1000, tz=UTC)


def prediction_market_to_market_data(market: PredictionMarket) -> MarketData:
    return MarketData(
        provider=market.provider,
        kind="prediction_market",
        symbol=market.related_symbols[0] if market.related_symbols else "",
        market_id=market.market_id,
        title=market.title,
        timestamp=market.close_time,
        values={
            "yes_bid": market.yes_bid,
            "yes_ask": market.yes_ask,
            "midpoint": market.midpoint,
            "volume": market.volume,
            "liquidity": market.liquidity,
        },
        url=market.url,
        related_symbols=tuple(symbol.upper() for symbol in market.related_symbols),
        metadata={"close_time": market.close_time.isoformat(), "active": market.is_active},
    )


def ticker_to_market_data(ticker: Ticker) -> MarketData:
    return MarketData(
        provider=ticker.provider,
        kind="ticker",
        symbol=ticker.symbol.upper(),
        market_id=f"{ticker.provider}:{ticker.symbol.upper()}:ticker",
        title=f"{ticker.symbol.upper()} ticker",
        timestamp=ticker.updated_at,
        values={
            "last_price": ticker.last_price,
            "price_change_percent_24h": ticker.price_change_percent_24h,
            "volume_24h": ticker.volume_24h,
            "quote_volume_24h": ticker.quote_volume_24h,
            "bid": ticker.bid,
            "ask": ticker.ask,
        },
        related_symbols=(ticker.symbol.upper(),),
    )


def candle_to_market_data(candle: Candle) -> MarketData:
    return MarketData(
        provider=candle.provider,
        kind="candle",
        symbol=candle.symbol.upper(),
        market_id=f"{candle.provider}:{candle.symbol.upper()}:{candle.interval}:{candle.open_time}",
        title=f"{candle.symbol.upper()} {candle.interval} candle",
        timestamp=_millis_to_datetime(candle.close_time),
        values={
            "open": candle.open,
            "high": candle.high,
            "low": candle.low,
            "close": candle.close,
            "volume": candle.volume,
        },
        related_symbols=(candle.symbol.upper(),),
        metadata={"interval": candle.interval, "open_time": candle.open_time, "close_time": candle.close_time},
    )
