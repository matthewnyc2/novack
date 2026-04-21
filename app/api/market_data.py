from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse

from app.core.config import get_config
from app.models import Candle, ProviderErrorResponse, SymbolInfo, Ticker
from app.providers.binance import BinanceProvider, BinanceProviderError, DEFAULT_CANDLE_LIMIT

router = APIRouter(tags=["market-data"])

_provider = BinanceProvider(get_config())


def _parse_csv_symbols(symbols: str | None) -> list[str] | None:
    if symbols is None:
        return None
    parsed = [item.strip().upper() for item in symbols.split(",")]
    result = [item for item in parsed if item]
    return result or None


def _error_response(response: ProviderErrorResponse) -> JSONResponse:
    return JSONResponse(status_code=response.status_code, content=response.model_dump())


@router.get("/symbols", response_model=list[SymbolInfo])
async def get_symbols(
    symbols: Annotated[str | None, Query(description="Comma-separated Binance symbols")] = None,
) -> list[SymbolInfo]:
    requested_symbols = _parse_csv_symbols(symbols)
    try:
        result = await _provider.get_symbols(requested_symbols)
    except BinanceProviderError as exc:
        return _error_response(exc.response)
    return [symbol.model_dump() for symbol in result]


@router.get("/tickers", response_model=list[Ticker])
async def get_tickers(
    symbols: Annotated[str | None, Query(description="Comma-separated Binance symbols")] = None,
) -> list[Ticker]:
    requested_symbols = _parse_csv_symbols(symbols)
    try:
        result = await _provider.get_tickers(requested_symbols)
    except BinanceProviderError as exc:
        return _error_response(exc.response)
    return [ticker.model_dump() for ticker in result]


@router.get("/candles", response_model=list[Candle])
async def get_candles(
    symbol: Annotated[str, Query(description="Binance symbol, for example BTCUSDT")],
    interval: Annotated[str, Query(description="Binance interval")],
    limit: Annotated[int, Query(description="Maximum number of candles")] = DEFAULT_CANDLE_LIMIT,
    startTime: Annotated[int | None, Query(description="Unix time in milliseconds")] = None,
    endTime: Annotated[int | None, Query(description="Unix time in milliseconds")] = None,
) -> list[Candle]:
    try:
        result = await _provider.get_candles(
            symbol,
            interval,
            limit=limit,
            start_time=startTime,
            end_time=endTime,
        )
    except BinanceProviderError as exc:
        return _error_response(exc.response)
    return [candle.model_dump() for candle in result]
