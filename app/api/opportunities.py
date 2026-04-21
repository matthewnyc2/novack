from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field

from app.models import Opportunity, ProviderErrorResponse
from app.services.opportunities import OpportunityService

router = APIRouter(prefix="/opportunities", tags=["opportunities"])

_ALLOWED_PROVIDERS = {"polymarket", "kalshi"}


class _StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class OpportunitySearchResponse(_StrictModel):
    symbols: list[str]
    providers: list[str]
    opportunities: list[Opportunity] = Field(default_factory=list)
    errors: list[ProviderErrorResponse] = Field(default_factory=list)


def _parse_csv(raw_value: str | None) -> list[str]:
    if not raw_value:
        return []
    return [item.strip() for item in raw_value.split(",") if item.strip()]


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


@router.get("", response_model=OpportunitySearchResponse)
async def get_opportunities(
    symbols: str = Query(..., description="Comma-separated Binance symbols to score."),
    providers: str = Query(default="polymarket,kalshi", description="Comma-separated provider list."),
) -> OpportunitySearchResponse:
    symbol_list = _parse_csv(symbols)
    if not symbol_list:
        raise HTTPException(status_code=422, detail="At least one symbol is required.")
    provider_names = _parse_providers(providers)

    service = OpportunityService()
    opportunities, errors = await service.build(symbol_list, provider_names)

    return OpportunitySearchResponse(
        symbols=[symbol.strip().upper() for symbol in symbol_list],
        providers=provider_names,
        opportunities=opportunities,
        errors=errors,
    )
