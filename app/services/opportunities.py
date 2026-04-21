from __future__ import annotations

import asyncio
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from app.core.config import AppConfig, get_config
from app.core.http import ProviderServiceError, request_json
from app.models import Candle, Opportunity, PredictionMarket, ProviderErrorResponse, Ticker
from app.providers.kalshi import KalshiProvider
from app.providers.polymarket import PolymarketProvider
from app.services.market_aliases import SYMBOL_ALIAS_MAP, normalize_text, symbol_aliases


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


def _market_text(market: PredictionMarket) -> str:
    return normalize_text(" ".join([market.title, market.market_id, market.url, " ".join(market.related_symbols)]))


def _direction_from_text(text: str) -> str:
    positive_markers = (" above ", " over ", " higher ", " rise ", " increase ", " bull ", " yes ")
    negative_markers = (" below ", " under ", " lower ", " fall ", " drop ", " bear ", " no ")
    normalized = f" {normalize_text(text)} "
    positive = any(marker in normalized for marker in positive_markers)
    negative = any(marker in normalized for marker in negative_markers)
    if positive and not negative:
        return "up"
    if negative and not positive:
        return "down"
    return "neutral"


def _extract_threshold(text: str) -> str:
    match = re.search(r"(\d+(?:,\d{3})*(?:\.\d+)?)", text.replace(",", ""))
    return match.group(1) if match else ""


def _alias_match_score(symbol: str, market: PredictionMarket) -> int:
    text = _market_text(market)
    score = 0
    if symbol.lower() in text:
        score += 30
    aliases = symbol_aliases(symbol)
    if any(alias in text for alias in aliases):
        score += 35
    if symbol in market.related_symbols:
        score += 20
    return min(score, 100)


def _spread_score(market: PredictionMarket) -> int:
    spread = max(0.0, market.yes_ask - market.yes_bid)
    return max(0, min(100, int(round(100 - spread * 500))))


def _liquidity_score(market: PredictionMarket) -> int:
    liquidity = max(0.0, market.liquidity)
    if liquidity <= 0:
        return 0
    if liquidity < 1000:
        return 15
    if liquidity < 5000:
        return 35
    if liquidity < 25000:
        return 60
    if liquidity < 100000:
        return 80
    return 95


def _time_score(market: PredictionMarket) -> int:
    hours = max(0.0, (market.close_time - datetime.now(UTC)).total_seconds() / 3600)
    if hours <= 0:
        return 0
    if hours <= 24:
        return 100
    if hours <= 72:
        return 85
    if hours <= 168:
        return 60
    if hours <= 336:
        return 35
    return 15


def _confidence(score: int) -> str:
    if score >= 80:
        return "High"
    if score >= 60:
        return "Medium"
    return "Low"


def _opportunity_type(
    *,
    symbol: str,
    market: PredictionMarket,
    ticker: Ticker | None,
    candles: list[Candle],
) -> str:
    if market.liquidity < 1000:
        return "Low-liquidity watch"
    if ticker is not None and candles:
        change = ticker.price_change_percent_24h
        direction = _direction_from_text(market.title)
        if abs(change) >= 4:
            if (change > 0 and direction == "down") or (change < 0 and direction == "up"):
                return "Crypto-context mismatch"
    return "Cross-market spread"


def _average_candle_move(candles: list[Candle]) -> float:
    if len(candles) < 2:
        return 0.0
    start = candles[0].close
    end = candles[-1].close
    if start == 0:
        return 0.0
    return ((end - start) / start) * 100


def _is_complementary(a: PredictionMarket, b: PredictionMarket, symbol: str) -> bool:
    alias_hit_a = _alias_match_score(symbol, a) > 0
    alias_hit_b = _alias_match_score(symbol, b) > 0
    if not alias_hit_a or not alias_hit_b:
        return False
    if a.provider == b.provider and a.market_id == b.market_id:
        return False

    text_a = _market_text(a)
    text_b = _market_text(b)
    direction_a = _direction_from_text(text_a)
    direction_b = _direction_from_text(text_b)
    if direction_a == direction_b or "neutral" in (direction_a, direction_b):
        return False

    threshold_a = _extract_threshold(text_a)
    threshold_b = _extract_threshold(text_b)
    return threshold_a and threshold_a == threshold_b


def _arbitrage_edge(a: PredictionMarket, b: PredictionMarket) -> float:
    return 1.0 - (a.yes_ask + b.yes_ask) - ((a.yes_ask - a.yes_bid + b.yes_ask - b.yes_bid) / 2)


@dataclass(slots=True)
class SymbolContext:
    ticker: Ticker | None
    candles: list[Candle]
    recent_move_pct: float
    error: ProviderErrorResponse | None = None


class OpportunityService:
    def __init__(self, config: AppConfig | None = None) -> None:
        self.config = config or get_config()
        self._polymarket = PolymarketProvider(self.config)
        self._kalshi = KalshiProvider(self.config)

    async def build(self, symbols: list[str], providers: list[str]) -> tuple[list[Opportunity], list[ProviderErrorResponse]]:
        normalized_symbols = self._normalize_symbols(symbols)
        provider_markets, provider_errors = await self._fetch_prediction_markets(normalized_symbols, providers)
        contexts = await self._fetch_symbol_contexts(normalized_symbols)

        opportunities: list[Opportunity] = []
        consumed_pairs: set[tuple[str, str, str]] = set()

        for symbol in normalized_symbols:
            candidates = [market for market in provider_markets if symbol in market.related_symbols or _alias_match_score(symbol, market) > 0]
            matched = [market for market in candidates if _alias_match_score(symbol, market) > 0]
            if not matched:
                continue

            contexts_for_symbol = contexts.get(symbol)
            if not contexts_for_symbol:
                contexts_for_symbol = SymbolContext(ticker=None, candles=[], recent_move_pct=0.0)

            arbitrage = self._find_arbitrage(symbol, matched, consumed_pairs)
            if arbitrage is not None:
                opportunities.append(arbitrage)
                continue

            for market in matched:
                score = self._score_market(symbol, market, contexts_for_symbol)
                opportunity = Opportunity(
                    id=f"{symbol}-{market.provider}-{market.market_id}",
                    symbol=symbol,
                    type=_opportunity_type(symbol=symbol, market=market, ticker=contexts_for_symbol.ticker, candles=contexts_for_symbol.candles),
                    confidence=_confidence(score),
                    score=score,
                    markets=[market],
                    summary=self._summarize(symbol, market, contexts_for_symbol),
                    spread=round(max(0.0, market.yes_ask - market.yes_bid), 4),
                    liquidity=market.liquidity,
                    updated_at=datetime.now(UTC),
                )
                opportunities.append(opportunity)

        opportunities.sort(key=lambda item: item.score, reverse=True)
        return opportunities, provider_errors + [context.error for context in contexts.values() if context.error is not None]

    def _normalize_symbols(self, symbols: list[str]) -> list[str]:
        seen: set[str] = set()
        normalized: list[str] = []
        for symbol in symbols:
            upper = symbol.strip().upper()
            if not upper or upper in seen:
                continue
            if upper in SYMBOL_ALIAS_MAP:
                seen.add(upper)
                normalized.append(upper)
        return normalized

    async def _fetch_prediction_markets(
        self,
        symbols: list[str],
        providers: list[str],
    ) -> tuple[list[PredictionMarket], list[ProviderErrorResponse]]:
        tasks: list[tuple[str, asyncio.Task[list[PredictionMarket]]]] = []
        errors: list[ProviderErrorResponse] = []
        market_query = " ".join(sorted({alias for symbol in symbols for alias in symbol_aliases(symbol)}))
        query = market_query or "crypto"

        for provider in providers:
            if provider == "polymarket":
                tasks.append((provider, asyncio.create_task(self._polymarket.search_markets(query=query, limit=20))))
            elif provider == "kalshi":
                tasks.append((provider, asyncio.create_task(self._kalshi.search_markets(query=query, limit=20))))

        markets: list[PredictionMarket] = []
        for provider, task in tasks:
            try:
                markets.extend(await task)
            except ProviderServiceError as exc:
                errors.append(exc.response)
            except Exception as exc:  # pragma: no cover - defensive fallback
                errors.append(
                    ProviderErrorResponse(
                        provider=provider,
                        error="unexpected_error",
                        detail=str(exc),
                        status_code=502,
                    )
                )
        return markets, errors

    async def _fetch_symbol_contexts(self, symbols: list[str]) -> dict[str, SymbolContext]:
        tasks = {symbol: asyncio.create_task(self._fetch_symbol_context(symbol)) for symbol in symbols}
        contexts: dict[str, SymbolContext] = {}
        for symbol, task in tasks.items():
            contexts[symbol] = await task
        return contexts

    async def _fetch_symbol_context(self, symbol: str) -> SymbolContext:
        ticker_error: ProviderErrorResponse | None = None
        candles_error: ProviderErrorResponse | None = None
        ticker: Ticker | None = None
        candles: list[Candle] = []

        try:
            ticker_payload = await request_json(
                "binance",
                "GET",
                f"{self.config.binance_base_url.rstrip('/')}/api/v3/ticker/24hr",
                timeout_seconds=self.config.provider_timeout_seconds,
                params={"symbol": symbol},
            )
            ticker = Ticker(
                symbol=symbol,
                last_price=_parse_float(ticker_payload.get("lastPrice")),
                price_change_percent_24h=_parse_float(ticker_payload.get("priceChangePercent")),
                volume_24h=_parse_float(ticker_payload.get("volume")),
                quote_volume_24h=_parse_float(ticker_payload.get("quoteVolume")),
                bid=_parse_float(ticker_payload.get("bidPrice")),
                ask=_parse_float(ticker_payload.get("askPrice")),
                provider="binance",
                updated_at=_parse_datetime(ticker_payload.get("closeTime"), default=datetime.now(UTC)),
            )
        except ProviderServiceError as exc:
            ticker_error = exc.response

        try:
            candle_payload = await request_json(
                "binance",
                "GET",
                f"{self.config.binance_base_url.rstrip('/')}/api/v3/klines",
                timeout_seconds=self.config.provider_timeout_seconds,
                params={"symbol": symbol, "interval": "1h", "limit": 24},
            )
            candles = [
                Candle(
                    symbol=symbol,
                    interval="1h",
                    open_time=int(item[0]),
                    close_time=int(item[6]),
                    open=_parse_float(item[1]),
                    high=_parse_float(item[2]),
                    low=_parse_float(item[3]),
                    close=_parse_float(item[4]),
                    volume=_parse_float(item[5]),
                    provider="binance",
                )
                for item in candle_payload
                if isinstance(item, list) and len(item) >= 7
            ]
        except ProviderServiceError as exc:
            candles_error = exc.response

        recent_move_pct = _average_candle_move(candles)
        error = ticker_error or candles_error
        return SymbolContext(ticker=ticker, candles=candles, recent_move_pct=recent_move_pct, error=error)

    def _score_market(self, symbol: str, market: PredictionMarket, context: SymbolContext) -> int:
        alias_score = _alias_match_score(symbol, market)
        spread_score = _spread_score(market)
        liquidity_score = _liquidity_score(market)
        time_score = _time_score(market)
        move_score = min(100, int(round(abs(context.recent_move_pct) * 8)))
        base_score = (
            alias_score * 0.35
            + spread_score * 0.2
            + liquidity_score * 0.2
            + move_score * 0.15
            + time_score * 0.1
        )
        if market.liquidity < 1000:
            base_score *= 0.7
        return max(0, min(100, int(round(base_score))))

    def _summarize(self, symbol: str, market: PredictionMarket, context: SymbolContext) -> str:
        recent_move = context.recent_move_pct
        move_phrase = "flat"
        if recent_move > 0.5:
            move_phrase = f"up {abs(recent_move):.1f}%"
        elif recent_move < -0.5:
            move_phrase = f"down {abs(recent_move):.1f}%"
        return (
            f"{symbol} matches {market.provider} market '{market.title}' with "
            f"{move_phrase} recent crypto context and a {market.yes_ask - market.yes_bid:.3f} spread."
        )

    def _find_arbitrage(
        self,
        symbol: str,
        markets: list[PredictionMarket],
        consumed_pairs: set[tuple[str, str, str]],
    ) -> Opportunity | None:
        for index, market_a in enumerate(markets):
            for market_b in markets[index + 1 :]:
                if not _is_complementary(market_a, market_b, symbol):
                    continue
                pair_key = (
                    symbol,
                    *sorted([market_a.provider + ":" + market_a.market_id, market_b.provider + ":" + market_b.market_id]),
                )
                if pair_key in consumed_pairs:
                    continue
                edge = _arbitrage_edge(market_a, market_b)
                if edge <= 0:
                    continue
                consumed_pairs.add(pair_key)
                return Opportunity(
                    id=f"{symbol}-arbitrage-{market_a.market_id}-{market_b.market_id}",
                    symbol=symbol,
                    type="True arbitrage",
                    confidence="High",
                    score=100,
                    markets=[market_a, market_b],
                    summary=(
                        f"Complementary {symbol} markets leave a positive edge of {edge:.3f} "
                        f"after spread assumptions."
                    ),
                    spread=round(max(0.0, market_a.yes_ask - market_a.yes_bid + market_b.yes_ask - market_b.yes_bid), 4),
                    liquidity=min(market_a.liquidity, market_b.liquidity),
                    updated_at=datetime.now(UTC),
                )
        return None
