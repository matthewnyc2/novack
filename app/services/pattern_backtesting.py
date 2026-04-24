from __future__ import annotations

from app.models import Candle
from app.models.patterns import BacktestRequest, BacktestResult, BacktestTrade, Pattern
from app.services.pattern_matching import match_pattern


def _exit_index(candles: list[Candle], entry_index: int, duration: int | None) -> int:
    hold = duration if duration and duration > 0 else 6
    return min(len(candles) - 1, entry_index + hold)


def run_backtest(pattern: Pattern, request: BacktestRequest, candles: list[Candle]) -> BacktestResult:
    matches = match_pattern(pattern, request.symbol, request.interval, candles)
    time_to_index = {candle.open_time: index for index, candle in enumerate(candles)}
    capital = request.starting_capital
    trades: list[BacktestTrade] = []

    for match in matches:
        entry_index = time_to_index.get(match.trigger_time)
        if entry_index is None or entry_index >= len(candles) - 1:
            continue

        exit_index = _exit_index(candles, entry_index, pattern.forecast.expected_duration if pattern.forecast else None)
        entry = candles[entry_index]
        exit = candles[exit_index]
        direction = (pattern.forecast.expected_direction if pattern.forecast else "up").lower()
        entry_price = entry.close * (1 + request.slippage_rate)
        exit_price = exit.close * (1 - request.slippage_rate)
        quantity = request.trade_size / entry_price
        gross = (exit_price - entry_price) * quantity
        if direction in {"down", "short"}:
            gross = (entry_price - exit_price) * quantity
        fees = request.trade_size * request.fee_rate * 2
        pnl = gross - fees
        capital += pnl

        trades.append(BacktestTrade(
            entry_time=entry.open_time,
            exit_time=exit.close_time,
            entry_price=round(entry_price, 8),
            exit_price=round(exit_price, 8),
            quantity=round(quantity, 8),
            pnl=round(pnl, 4),
            pnl_percent=round((pnl / request.trade_size) * 100, 4),
        ))

    wins = len([trade for trade in trades if trade.pnl > 0])
    total_pnl = capital - request.starting_capital
    return BacktestResult(
        pattern_id=pattern.id,
        symbol=request.symbol.upper(),

        interval=request.interval,
        starting_capital=request.starting_capital,
        ending_capital=round(capital, 4),
        total_pnl=round(total_pnl, 4),
        total_pnl_percent=round((total_pnl / request.starting_capital) * 100, 4),
        win_rate=round(wins / len(trades), 4) if trades else 0.0,
        trade_count=len(trades),
        trades=trades,
    )
