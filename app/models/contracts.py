from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class _StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class SymbolInfo(_StrictModel):
    symbol: str
    base_asset: str
    quote_asset: str
    display_name: str
    provider: str
    is_active: bool


class Ticker(_StrictModel):
    symbol: str
    last_price: float
    price_change_percent_24h: float
    volume_24h: float
    quote_volume_24h: float
    bid: float
    ask: float
    provider: str
    updated_at: datetime


class Candle(_StrictModel):
    symbol: str
    interval: str
    open_time: int
    close_time: int
    open: float
    high: float
    low: float
    close: float
    volume: float
    provider: str


class PredictionMarket(_StrictModel):
    provider: str
    market_id: str
    title: str
    url: str
    yes_bid: float
    yes_ask: float
    midpoint: float
    volume: float
    liquidity: float
    close_time: datetime
    related_symbols: list[str] = Field(default_factory=list)
    is_active: bool


class Opportunity(_StrictModel):
    id: str
    symbol: str
    type: str
    confidence: str
    score: int
    markets: list[PredictionMarket] = Field(default_factory=list)
    summary: str
    spread: float
    liquidity: float
    updated_at: datetime


class ProviderErrorResponse(_StrictModel):
    provider: str
    error: str
    detail: str
    status_code: int


class JobState(str, Enum):
    queued = "queued"
    running = "running"
    completed = "completed"
    failed = "failed"


class ScanRequest(_StrictModel):
    symbol: str
    interval: str
    chart_layout_url: str | None = None


class AnalysisRequest(_StrictModel):
    symbol: str
    interval: str
    chart_layout_url: str | None = None


class OrchestratorStep(_StrictModel):
    name: str
    status: JobState
    detail: str | None = None


class AnalysisJob(_StrictModel):
    job_id: str
    endpoint: str
    status: JobState
    request: AnalysisRequest
    created_at: datetime
    updated_at: datetime
    pipeline: list[OrchestratorStep] = Field(default_factory=list)
    result: dict[str, object] | None = None


class ScanAcceptedResponse(_StrictModel):
    job_id: str
    status: JobState
    endpoint: str
    symbol: str
    interval: str
    queued_steps: list[str] = Field(default_factory=list)


class JobNotFoundResponse(_StrictModel):
    detail: str
