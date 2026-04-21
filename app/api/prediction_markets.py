from __future__ import annotations

import asyncio

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field

from app.core.config import get_config
from app.core.http import ProviderServiceError
from app.models import PredictionMarket, ProviderErrorResponse
from app.providers.kalshi import KalshiProvider
from app.providers.polymarket import PolymarketProvider

router = APIRouter(prefix="/prediction-markets", tags=["prediction-markets"])

_ALLOWED_PROVIDERS = {"polymarket", "kalshi"}


class _StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class PredictionMarketSearchResponse(_StrictModel):
    query: str
    providers: list[str]
    markets: list[PredictionMarket] = Field(default_factory=list)
    errors: list[ProviderErrorResponse] = Field(default_factory=list)


def _parse_providers(raw_value: str | None) -> list[str]:
    if not raw_value:
        return ["polymarket", "kalshi"]
    providers = [item.strip().lower() for item in raw_value.split(",") if item.strip()]
    invalid = [provider for provider in providers if provider not in _ALLOWED_PROVIDERS]
    if invalid:
        raise HTTPException(
            status_code=422,
            detail=f"Unsupported provider(s): {', '.join(sorted(set(invalid)))}",
        )
    seen: set[str] = set()
    normalized: list[str] = []
    for provider in providers:
        if provider in seen:
            continue
        seen.add(provider)
        normalized.append(provider)
    return normalized


@router.get("", response_model=PredictionMarketSearchResponse)
async def get_prediction_markets(
    query: str = Query(default="", description="Search query for crypto-related prediction markets."),
    providers: str = Query(default="polymarket,kalshi", description="Comma-separated provider list."),
) -> PredictionMarketSearchResponse:
    provider_names = _parse_providers(providers)
    config = get_config()

    tasks: list[tuple[str, asyncio.Task[list[PredictionMarket]]]] = []
    for provider in provider_names:
        if provider == "polymarket":
            tasks.append((provider, asyncio.create_task(PolymarketProvider(config).search_markets(query=query, limit=20))))
        elif provider == "kalshi":
            tasks.append((provider, asyncio.create_task(KalshiProvider(config).search_markets(query=query, limit=20))))

    markets: list[PredictionMarket] = []
    errors: list[ProviderErrorResponse] = []
    for provider, task in tasks:
        try:
            markets.extend(await task)
        except ProviderServiceError as exc:
            errors.append(exc.response)
        except Exception as exc:  # pragma: no cover - route-level protection
            detail = str(exc)
            status_code = getattr(exc, "status_code", 502)
            errors.append(
                ProviderErrorResponse(
                    provider=provider,
                    error="provider_error",
                    detail=detail,
                    status_code=status_code,
                )
            )

    return PredictionMarketSearchResponse(
        query=query,
        providers=provider_names,
        markets=markets,
        errors=errors,
    )
