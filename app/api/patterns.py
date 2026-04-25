from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from app.models.patterns import (
    BacktestRequest,
    BacktestResult,
    Pattern,
    PatternCreate,
    PatternMatchResponse,
    PatternUpdate,
)
from app.providers.binance import BinanceProvider
from app.core.config import get_config
from app.services.pattern_backtesting import run_backtest
from app.services.pattern_matching import match_pattern
from app.services.pattern_store import pattern_store, save_backtest_run, save_pattern_match

router = APIRouter(prefix="/patterns", tags=["patterns"])


@router.get("", response_model=list[Pattern])
async def list_patterns() -> list[Pattern]:
    return pattern_store.list()


@router.post("", response_model=Pattern, status_code=201)
async def create_pattern(payload: PatternCreate) -> Pattern:
    return pattern_store.create(payload)


@router.get("/{pattern_id}", response_model=Pattern)
async def get_pattern(pattern_id: str) -> Pattern:
    pattern = pattern_store.get(pattern_id)
    if pattern is None:
        raise HTTPException(status_code=404, detail="Pattern not found")
    return pattern


@router.put("/{pattern_id}", response_model=Pattern)
async def update_pattern(pattern_id: str, payload: PatternUpdate) -> Pattern:
    pattern = pattern_store.update(pattern_id, payload)
    if pattern is None:
        raise HTTPException(status_code=404, detail="Pattern not found")
    return pattern


@router.delete("/{pattern_id}", status_code=204)
async def delete_pattern(pattern_id: str) -> None:
    if not pattern_store.delete(pattern_id):
        raise HTTPException(status_code=404, detail="Pattern not found")


@router.get("/{pattern_id}/matches", response_model=PatternMatchResponse)
async def get_pattern_matches(
    pattern_id: str,
    symbol: str = Query(...),
    interval: str = Query(default="1h"),
    limit: int = Query(default=320, ge=10, le=1000),
) -> PatternMatchResponse:
    pattern = pattern_store.get(pattern_id)
    if pattern is None:
        raise HTTPException(status_code=404, detail="Pattern not found")

    candles = await BinanceProvider(get_config()).get_candles(symbol.upper(), interval, limit=limit)
    matches = match_pattern(pattern, symbol.upper(), interval, candles)
    response = PatternMatchResponse(symbol=symbol.upper(), interval=interval, matches=matches)
    save_pattern_match(pattern.id, symbol.upper(), interval, response.model_dump_json())
    return response


@router.post("/{pattern_id}/backtest", response_model=BacktestResult)
async def backtest_pattern(pattern_id: str, payload: BacktestRequest) -> BacktestResult:
    pattern = pattern_store.get(pattern_id)
    if pattern is None:
        raise HTTPException(status_code=404, detail="Pattern not found")
    candles = await BinanceProvider(get_config()).get_candles(payload.symbol.upper(), payload.interval, limit=500)
    result = run_backtest(pattern, payload, candles)
    save_backtest_run(pattern.id, payload.symbol.upper(), payload.interval, result.model_dump_json())
    return result
