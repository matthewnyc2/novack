from __future__ import annotations

from datetime import UTC, datetime
from enum import Enum
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, model_validator


class _StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class PatternStrictness(str, Enum):
    exact = "exact"
    close = "close"
    loose = "loose"


class PatternConditionOperator(str, Enum):
    gt = "gt"
    gte = "gte"
    lt = "lt"
    lte = "lte"
    eq = "eq"
    between = "between"
    crosses_above = "crosses_above"
    crosses_below = "crosses_below"


class PatternCondition(_StrictModel):
    indicator: str
    operator: PatternConditionOperator
    value: float | None = None
    min_value: float | None = None
    max_value: float | None = None
    tolerance: float = 0.0
    weight: float = Field(default=1.0, ge=0.0)
    lookback: int = Field(default=1, ge=1)

    @model_validator(mode="after")
    def validate_values(self) -> "PatternCondition":
        if self.operator == PatternConditionOperator.between:
            if self.min_value is None or self.max_value is None:
                raise ValueError("between conditions require min_value and max_value")
        elif self.value is None:
            raise ValueError(f"{self.operator.value} conditions require value")
        return self


class PatternForecast(_StrictModel):
    plain_text: str = ""
    expected_direction: str = "neutral"
    expected_magnitude: float | None = None
    expected_duration: int | None = None

    expected_slowdown_point: float | None = None
    invalidation_point: float | None = None
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)
    reason: str = ""


class PatternCreate(_StrictModel):
    name: str
    description: str = ""
    symbol_scope: list[str] = Field(default_factory=list)
    interval_scope: list[str] = Field(default_factory=list)
    strictness: PatternStrictness = PatternStrictness.close
    min_match_score: float = Field(default=0.7, ge=0.0, le=1.0)
    conditions: list[PatternCondition] = Field(default_factory=list)
    forecast: PatternForecast | None = None


class Pattern(PatternCreate):
    id: str = Field(default_factory=lambda: uuid4().hex)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class PatternUpdate(_StrictModel):
    name: str | None = None
    description: str | None = None
    symbol_scope: list[str] | None = None
    interval_scope: list[str] | None = None
    strictness: PatternStrictness | None = None
    min_match_score: float | None = Field(default=None, ge=0.0, le=1.0)
    conditions: list[PatternCondition] | None = None
    forecast: PatternForecast | None = None


class PatternMatch(_StrictModel):
    pattern_id: str
    pattern_name: str
    symbol: str
    interval: str
    start_time: int
    trigger_time: int
    confirmation_time: int
    invalidation_time: int | None = None

    end_time: int
    match_accuracy: float = Field(ge=0.0, le=1.0)
    match_label: str
    matched_conditions: int
    total_conditions: int
    forecast: PatternForecast | None = None


class PatternMatchResponse(_StrictModel):
    symbol: str
    interval: str
    matches: list[PatternMatch] = Field(default_factory=list)


class BacktestRequest(_StrictModel):
    pattern_id: str
    symbol: str
    interval: str = "1h"
    starting_capital: float = Field(default=10000.0, gt=0)
    trade_size: float = Field(default=1000.0, gt=0)

    fee_rate: float = Field(default=0.001, ge=0.0)
    slippage_rate: float = Field(default=0.0005, ge=0.0)


class BacktestTrade(_StrictModel):
    entry_time: int
    exit_time: int
    entry_price: float
    exit_price: float
    quantity: float
    pnl: float
    pnl_percent: float


class BacktestResult(_StrictModel):
    pattern_id: str
    symbol: str
    interval: str

    starting_capital: float
    ending_capital: float
    total_pnl: float
    total_pnl_percent: float
    win_rate: float
    trade_count: int
    trades: list[BacktestTrade] = Field(default_factory=list)
