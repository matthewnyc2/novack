from __future__ import annotations

from app.models import Candle
from app.models.patterns import (
    Pattern,
    PatternCondition,
    PatternConditionOperator,
    PatternMatch,
    PatternStrictness,
)


def _candle_value(candle: Candle, indicator: str) -> float | None:
    key = indicator.strip().lower()
    if key in {"open", "high", "low", "close", "volume"}:
        return float(getattr(candle, key))
    if key == "body_pct" and candle.open:
        return ((candle.close - candle.open) / candle.open) * 100
    if key == "range_pct" and candle.open:
        return ((candle.high - candle.low) / candle.open) * 100
    return None


def _compare(value: float, previous: float | None, condition: PatternCondition) -> bool:
    op = condition.operator
    tolerance = condition.tolerance
    target = condition.value
    if op == PatternConditionOperator.gt:
        return target is not None and value > target - tolerance
    if op == PatternConditionOperator.gte:
        return target is not None and value >= target - tolerance
    if op == PatternConditionOperator.lt:
        return target is not None and value < target + tolerance

    if op == PatternConditionOperator.lte:
        return target is not None and value <= target + tolerance
    if op == PatternConditionOperator.eq:
        return target is not None and abs(value - target) <= tolerance
    if op == PatternConditionOperator.between:
        return condition.min_value is not None and condition.max_value is not None and condition.min_value <= value <= condition.max_value
    if op == PatternConditionOperator.crosses_above:
        return previous is not None and target is not None and previous <= target < value
    if op == PatternConditionOperator.crosses_below:
        return previous is not None and target is not None and previous >= target > value
    return False


def _label(pattern: Pattern, score: float) -> str:
    if score >= 0.999:
        return "exact"
    if pattern.strictness == PatternStrictness.loose and score >= pattern.min_match_score:
        return "loose"
    return "close"


def match_pattern(pattern: Pattern, symbol: str, interval: str, candles: list[Candle]) -> list[PatternMatch]:
    if pattern.symbol_scope and symbol.upper() not in {item.upper() for item in pattern.symbol_scope}:
        return []
    if pattern.interval_scope and interval not in pattern.interval_scope:
        return []
    if not pattern.conditions or not candles:
        return []

    matches: list[PatternMatch] = []
    total_weight = sum(condition.weight for condition in pattern.conditions) or 1.0
    for index, candle in enumerate(candles):
        matched_weight = 0.0
        matched_count = 0
        max_lookback = max(condition.lookback for condition in pattern.conditions)
        for condition in pattern.conditions:
            condition_index = index - condition.lookback + 1
            if condition_index < 0:
                continue
            condition_candle = candles[condition_index]
            value = _candle_value(condition_candle, condition.indicator)
            previous = _candle_value(candles[condition_index - 1], condition.indicator) if condition_index > 0 else None
            if value is not None and _compare(value, previous, condition):
                matched_weight += condition.weight
                matched_count += 1

        score = matched_weight / total_weight
        required = 1.0 if pattern.strictness == PatternStrictness.exact else pattern.min_match_score
        if score < required:
            continue
        start_index = max(0, index - max_lookback + 1)
        matches.append(PatternMatch(
            pattern_id=pattern.id,
            pattern_name=pattern.name,
            symbol=symbol.upper(),
            interval=interval,
            start_time=candles[start_index].open_time,
            trigger_time=candle.open_time,
            confirmation_time=candle.close_time,
            invalidation_time=None,
            end_time=candle.close_time,
            match_accuracy=round(score, 4),
            match_label=_label(pattern, score),
            matched_conditions=matched_count,
            total_conditions=len(pattern.conditions),
            forecast=pattern.forecast,
        ))
    return matches
