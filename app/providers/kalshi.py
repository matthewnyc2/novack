from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

from app.core.config import AppConfig
from app.models import PredictionMarket
from app.providers.base import ProviderBase
from app.services.market_aliases import query_terms, symbols_from_text


def _parse_float(value: Any, default: float = 0.0) -> float:
    if value is None or value == "":
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _parse_datetime(value: Any, default: datetime | None = None) -> datetime:
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=UTC)
    if not value:
        return default or datetime.now(UTC)
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(float(value), tz=UTC)
    text = str(value).strip()
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return default or datetime.now(UTC)


class KalshiProvider(ProviderBase):
    provider_name = "kalshi"

    def __init__(self, config: AppConfig) -> None:
        super().__init__(config)
        self._base_url = config.kalshi_base_url.rstrip("/")

    async def search_markets(self, query: str | None = None, *, limit: int = 10) -> list[PredictionMarket]:
        raw_markets = await self._fetch_active_markets()
        terms = query_terms(query)
        if terms:
            raw_markets = [market for market in raw_markets if self._matches_query(market, terms)]
        normalized: list[PredictionMarket] = []
        for raw_market in raw_markets[: max(limit, 0)]:
            market = self._normalize_market(raw_market)
            if market is not None:
                normalized.append(market)
        return normalized

    async def _fetch_active_markets(self) -> list[dict[str, Any]]:
        markets: list[dict[str, Any]] = []
        cursor: str | None = None

        while len(markets) < 300:
            params: dict[str, Any] = {"limit": 100, "status": "open"}
            if cursor:
                params["cursor"] = cursor
            payload = await self.get_json(
                "GET",
                f"{self._base_url}/trade-api/v2/markets",
                params=params,
            )
            page_items = payload.get("markets", []) if isinstance(payload, dict) else []
            if not page_items:
                break
            for item in page_items:
                if isinstance(item, dict):
                    markets.append(item)
            cursor = payload.get("cursor") if isinstance(payload, dict) else None
            if not cursor or len(page_items) < 100:
                break
        return markets

    def _matches_query(self, raw_market: dict[str, Any], terms: list[str]) -> bool:
        haystack = " ".join(
            str(raw_market.get(field, ""))
            for field in ("ticker", "event_ticker", "title", "subtitle", "yes_sub_title", "no_sub_title")
        ).lower()
        return any(term in haystack for term in terms)

    def _normalize_market(self, raw_market: dict[str, Any]) -> PredictionMarket | None:
        title = str(raw_market.get("title") or raw_market.get("subtitle") or raw_market.get("yes_sub_title") or "").strip()
        if not title:
            return None

        yes_bid = _parse_float(raw_market.get("yes_bid_dollars"), 0.0)
        yes_ask = _parse_float(raw_market.get("yes_ask_dollars"), yes_bid)
        midpoint = (yes_bid + yes_ask) / 2
        volume = _parse_float(raw_market.get("volume_24h_fp") or raw_market.get("volume_fp") or raw_market.get("volume"), 0.0)
        liquidity = _parse_float(raw_market.get("liquidity_dollars") or raw_market.get("open_interest_fp"), 0.0)
        close_time = _parse_datetime(
            raw_market.get("close_time") or raw_market.get("expiration_time") or raw_market.get("latest_expiration_time"),
            default=datetime.now(UTC) + timedelta(days=7),
        )
        related_symbols = symbols_from_text(" ".join([title, str(raw_market.get("subtitle", "")), str(raw_market.get("yes_sub_title", ""))]))
        ticker = str(raw_market.get("ticker") or raw_market.get("market_ticker") or title)

        return PredictionMarket(
            provider=self.provider_name,
            market_id=ticker,
            title=title,
            url=f"https://kalshi.com/markets/{ticker.lower()}",
            yes_bid=max(0.0, min(1.0, yes_bid)),
            yes_ask=max(0.0, min(1.0, yes_ask)),
            midpoint=max(0.0, min(1.0, midpoint)),
            volume=volume,
            liquidity=liquidity,
            close_time=close_time,
            related_symbols=related_symbols,
            is_active=str(raw_market.get("status", "")).lower() == "open",
        )
