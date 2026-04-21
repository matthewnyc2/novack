from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from math import inf, isinf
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


def _parse_token_ids(raw_value: Any) -> list[str]:
    if raw_value is None:
        return []
    if isinstance(raw_value, list):
        return [str(item).strip() for item in raw_value if str(item).strip()]
    text = str(raw_value).strip()
    if not text:
        return []
    if text.startswith("["):
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError:
            parsed = []
        if isinstance(parsed, list):
            return [str(item).strip() for item in parsed if str(item).strip()]
    return [part.strip() for part in text.split(",") if part.strip()]


def _parse_prices(raw_value: Any) -> list[float]:
    if raw_value is None:
        return []
    if isinstance(raw_value, list):
        values = raw_value
    else:
        text = str(raw_value).strip()
        if not text:
            return []
        try:
            values = json.loads(text)
        except json.JSONDecodeError:
            values = [part.strip() for part in text.split(",") if part.strip()]
    parsed: list[float] = []
    for item in values:
        try:
            parsed.append(float(item))
        except (TypeError, ValueError):
            continue
    return parsed


def _best_price(raw_market: dict[str, Any], price_map: dict[str, dict[str, float]]) -> tuple[float, float, float]:
    token_ids = _parse_token_ids(raw_market.get("clobTokenIds"))
    token_id = token_ids[0] if token_ids else ""
    token_prices = price_map.get(token_id, {})
    yes_bid = token_prices.get("BUY", inf)
    yes_ask = token_prices.get("SELL", inf)

    if isinf(yes_bid) or isinf(yes_ask):
        outcome_prices = _parse_prices(raw_market.get("outcomePrices"))
        if outcome_prices:
            midpoint = outcome_prices[0]
        else:
            midpoint = _parse_float(raw_market.get("midpoint"), 0.5)
        spread = max(_parse_float(raw_market.get("spread"), 0.04), 0.02)
        if isinf(yes_bid):
            yes_bid = max(0.0, midpoint - spread / 2)
        if isinf(yes_ask):
            yes_ask = min(1.0, midpoint + spread / 2)

    midpoint = (yes_bid + yes_ask) / 2
    return yes_bid, yes_ask, midpoint


class PolymarketProvider(ProviderBase):
    provider_name = "polymarket"

    def __init__(self, config: AppConfig) -> None:
        super().__init__(config)
        self._gamma_base_url = config.polymarket_gamma_base_url.rstrip("/")
        self._clob_base_url = "https://clob.polymarket.com"

    async def search_markets(self, query: str | None = None, *, limit: int = 10) -> list[PredictionMarket]:
        raw_markets = await self._fetch_active_markets()
        terms = query_terms(query)
        if terms:
            raw_markets = [market for market in raw_markets if self._matches_query(market, terms)]
        if not raw_markets:
            return []

        selected_markets = raw_markets[: max(limit, 0)]
        price_map = await self._fetch_prices(selected_markets)

        markets: list[PredictionMarket] = []
        for raw_market in selected_markets:
            normalized = self._normalize_market(raw_market, price_map)
            if normalized is not None:
                markets.append(normalized)
        return markets

    async def _fetch_active_markets(self) -> list[dict[str, Any]]:
        markets: list[dict[str, Any]] = []
        offset = 0
        page_size = 100

        while len(markets) < 300:
            payload = await self.get_json(
                "GET",
                f"{self._gamma_base_url}/markets",
                params={
                    "active": "true",
                    "closed": "false",
                    "limit": page_size,
                    "offset": offset,
                    "order": "volume_24hr",
                    "ascending": "false",
                },
            )
            page_items = payload if isinstance(payload, list) else payload.get("markets", [])
            if not page_items:
                break
            for item in page_items:
                if isinstance(item, dict):
                    markets.append(item)
            if len(page_items) < page_size:
                break
            offset += page_size
        return markets

    async def _fetch_prices(self, markets: list[dict[str, Any]]) -> dict[str, dict[str, float]]:
        requests: list[dict[str, str]] = []
        token_ids: list[str] = []
        for market in markets:
            token_id_list = _parse_token_ids(market.get("clobTokenIds"))
            if not token_id_list:
                continue
            token_id = token_id_list[0]
            if token_id in token_ids:
                continue
            token_ids.append(token_id)
            requests.append({"token_id": token_id, "side": "BUY"})
            requests.append({"token_id": token_id, "side": "SELL"})

        if not requests:
            return {}

        try:
            payload = await self.get_json("POST", f"{self._clob_base_url}/prices", json=requests)
        except Exception:
            return {}
        price_map: dict[str, dict[str, float]] = {}
        if isinstance(payload, dict):
            for token_id, sides in payload.items():
                if not isinstance(sides, dict):
                    continue
                price_map[token_id] = {}
                for side, value in sides.items():
                    try:
                        price_map[token_id][side] = float(value)
                    except (TypeError, ValueError):
                        continue
        return price_map

    def _matches_query(self, raw_market: dict[str, Any], terms: list[str]) -> bool:
        haystack = " ".join(
            str(raw_market.get(field, ""))
            for field in (
                "question",
                "title",
                "slug",
                "description",
                "category",
                "marketType",
                "formatType",
            )
        ).lower()
        return any(term in haystack for term in terms)

    def _normalize_market(
        self,
        raw_market: dict[str, Any],
        price_map: dict[str, dict[str, float]],
    ) -> PredictionMarket | None:
        title = str(raw_market.get("question") or raw_market.get("title") or raw_market.get("slug") or "").strip()
        if not title:
            return None

        yes_bid, yes_ask, midpoint = _best_price(raw_market, price_map)
        close_time = _parse_datetime(
            raw_market.get("endDate")
            or raw_market.get("endDateIso")
            or raw_market.get("closedTime"),
            default=datetime.now(UTC) + timedelta(days=7),
        )
        related_symbols = symbols_from_text(" ".join([title, str(raw_market.get("description", ""))]))
        liquidity = _parse_float(
            raw_market.get("liquidityClob")
            or raw_market.get("liquidityNum")
            or raw_market.get("liquidity")
            or raw_market.get("volumeClob")
            or raw_market.get("volumeNum")
            or raw_market.get("volume"),
            0.0,
        )
        volume = _parse_float(
            raw_market.get("volume24hrClob")
            or raw_market.get("volume24hr")
            or raw_market.get("volumeClob")
            or raw_market.get("volumeNum")
            or raw_market.get("volume"),
            0.0,
        )

        slug = str(raw_market.get("slug") or raw_market.get("id") or "").strip()
        url = f"https://polymarket.com/event/{slug}" if slug else ""
        market_id = str(raw_market.get("id") or slug or title)

        return PredictionMarket(
            provider=self.provider_name,
            market_id=market_id,
            title=title,
            url=url,
            yes_bid=max(0.0, min(1.0, yes_bid)),
            yes_ask=max(0.0, min(1.0, yes_ask)),
            midpoint=max(0.0, min(1.0, midpoint)),
            volume=volume,
            liquidity=liquidity,
            close_time=close_time,
            related_symbols=related_symbols,
            is_active=bool(raw_market.get("active", True)) and not bool(raw_market.get("closed", False)),
        )
