from __future__ import annotations

import asyncio
import json
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from app.core.config import AppConfig
from app.models import Candle, ProviderErrorResponse, SymbolInfo, Ticker
from app.providers.base import ProviderBase

BINANCE_PROVIDER_NAME = "binance"
SUPPORTED_INTERVALS = {"1m", "5m", "15m", "1h", "4h", "1d", "1w"}
DEFAULT_CANDLE_LIMIT = 500
MAX_CANDLE_LIMIT = 1000


@dataclass(slots=True)
class _CacheEntry:
    expires_at: float
    value: Any


class _TTLCache:
    def __init__(self) -> None:
        self._entries: dict[str, _CacheEntry] = {}
        self._lock = asyncio.Lock()

    async def get(self, key: str) -> Any | None:
        async with self._lock:
            entry = self._entries.get(key)
            if entry is None:
                return None
            if entry.expires_at <= time.monotonic():
                self._entries.pop(key, None)
                return None
            return entry.value

    async def set(self, key: str, value: Any, ttl_seconds: float) -> None:
        async with self._lock:
            self._entries[key] = _CacheEntry(time.monotonic() + ttl_seconds, value)


class BinanceProviderError(Exception):
    def __init__(self, response: ProviderErrorResponse) -> None:
        self.response = response
        super().__init__(response.detail)


class BinanceProvider(ProviderBase):
    provider_name = BINANCE_PROVIDER_NAME

    def __init__(self, config: AppConfig) -> None:
        super().__init__(config)
        self._cache = _TTLCache()

    def _base_url(self) -> str:
        return self.config.binance_base_url.rstrip("/")

    def _error(
        self, error: str, detail: str, status_code: int = 400
    ) -> BinanceProviderError:
        return BinanceProviderError(
            ProviderErrorResponse(
                provider=self.provider_name,
                error=error,
                detail=detail,
                status_code=status_code,
            )
        )

    def _normalize_symbol(self, symbol: str) -> str:
        normalized = symbol.strip().upper()
        if not normalized:
            raise self._error("invalid_symbol", "Symbol cannot be empty.")
        return normalized

    def _normalize_interval(self, interval: str) -> str:
        normalized = interval.strip()
        if normalized not in SUPPORTED_INTERVALS:
            allowed = ", ".join(sorted(SUPPORTED_INTERVALS))
            raise self._error(
                "invalid_interval",
                f"Unsupported interval '{interval}'. Supported intervals: {allowed}.",
            )
        return normalized

    async def _exchange_info(self) -> dict[str, Any]:
        cache_key = "exchange_info"
        cached = await self._cache.get(cache_key)
        if cached is not None:
            return cached

        payload = await self.get_json("GET", f"{self._base_url()}/api/v3/exchangeInfo")
        await self._cache.set(cache_key, payload, ttl_seconds=300)
        return payload

    async def _spot_usdt_symbols(self) -> list[dict[str, Any]]:
        payload = await self._exchange_info()
        symbols = payload.get("symbols", [])
        return [
            symbol
            for symbol in symbols
            if symbol.get("quoteAsset") == "USDT"
            and symbol.get("status") == "TRADING"
            and symbol.get("isSpotTradingAllowed", True)
        ]

    async def _symbol_lookup(self) -> dict[str, dict[str, Any]]:
        lookup: dict[str, dict[str, Any]] = {}
        for symbol in await self._spot_usdt_symbols():
            symbol_name = str(symbol.get("symbol", "")).upper()
            if symbol_name:
                lookup[symbol_name] = symbol
        return lookup

    @staticmethod
    def _to_symbol_info(symbol: dict[str, Any]) -> SymbolInfo:
        base_asset = str(symbol["baseAsset"])
        quote_asset = str(symbol["quoteAsset"])
        return SymbolInfo(
            symbol=str(symbol["symbol"]).upper(),
            base_asset=base_asset,
            quote_asset=quote_asset,
            display_name=f"{base_asset} / {quote_asset}",
            provider=BINANCE_PROVIDER_NAME,
            is_active=str(symbol.get("status", "")).upper() == "TRADING",
        )

    @staticmethod
    def _to_ticker(ticker: dict[str, Any]) -> Ticker:
        updated_at_ms = (
            ticker.get("closeTime") or ticker.get("openTime") or ticker.get("eventTime")
        )
        if isinstance(updated_at_ms, (int, float)):
            updated_at = datetime.fromtimestamp(updated_at_ms / 1000, tz=timezone.utc)
        else:
            updated_at = datetime.now(timezone.utc)

        return Ticker(
            symbol=str(ticker["symbol"]).upper(),
            last_price=float(ticker["lastPrice"]),
            price_change_percent_24h=float(ticker["priceChangePercent"]),
            volume_24h=float(ticker["volume"]),
            quote_volume_24h=float(ticker["quoteVolume"]),
            bid=float(ticker.get("bidPrice") or 0.0),
            ask=float(ticker.get("askPrice") or 0.0),
            provider=BINANCE_PROVIDER_NAME,
            updated_at=updated_at,
        )

    @staticmethod
    def _to_candle(symbol: str, interval: str, row: list[Any]) -> Candle:
        return Candle(
            symbol=symbol,
            interval=interval,
            open_time=int(row[0]),
            close_time=int(row[6]),
            open=float(row[1]),
            high=float(row[2]),
            low=float(row[3]),
            close=float(row[4]),
            volume=float(row[5]),
            provider=BINANCE_PROVIDER_NAME,
        )

    async def get_symbols(self, symbols: list[str] | None = None) -> list[SymbolInfo]:
        lookup = await self._symbol_lookup()
        if symbols is None:
            return [self._to_symbol_info(symbol) for symbol in lookup.values()]

        requested = [self._normalize_symbol(symbol) for symbol in symbols]
        missing = [symbol for symbol in requested if symbol not in lookup]
        if missing:
            raise self._error(
                "unknown_symbol",
                f"Unknown or inactive Binance symbols: {', '.join(missing)}.",
            )
        return [self._to_symbol_info(lookup[symbol]) for symbol in requested]

    async def get_tickers(self, symbols: list[str] | None = None) -> list[Ticker]:
        lookup = await self._symbol_lookup()
        requested = (
            list(lookup)
            if symbols is None
            else [self._normalize_symbol(symbol) for symbol in symbols]
        )
        missing = [symbol for symbol in requested if symbol not in lookup]
        if missing:
            raise self._error(
                "unknown_symbol",
                f"Unknown or inactive Binance symbols: {', '.join(missing)}.",
            )

        if not requested:
            return []

        if len(requested) == 1:
            cache_key = f"ticker:{requested[0]}"
            cached = await self._cache.get(cache_key)
            if cached is not None:
                return cached
            payload = await self.get_json(
                "GET",
                f"{self._base_url()}/api/v3/ticker/24hr",
                params={"symbol": requested[0]},
            )
            result = [self._to_ticker(payload)]
            await self._cache.set(cache_key, result, ttl_seconds=10)
            return result

        cache_key = f"tickers:{','.join(requested)}"
        cached = await self._cache.get(cache_key)
        if cached is not None:
            return cached

        payload = await self.get_json(
            "GET",
            f"{self._base_url()}/api/v3/ticker/24hr",
            params={"symbols": ",".join(requested)},
        )
        if not isinstance(payload, list):
            raise self._error(
                "provider_response_error",
                "Binance ticker response was not a list.",
                502,
            )
        result = [self._to_ticker(item) for item in payload]
        await self._cache.set(cache_key, result, ttl_seconds=10)
        return result

    async def get_candles(
        self,
        symbol: str,
        interval: str,
        *,
        limit: int = DEFAULT_CANDLE_LIMIT,
        start_time: int | None = None,
        end_time: int | None = None,
    ) -> list[Candle]:
        normalized_symbol = self._normalize_symbol(symbol)
        normalized_interval = self._normalize_interval(interval)

        lookup = await self._symbol_lookup()
        if normalized_symbol not in lookup:
            raise self._error(
                "unknown_symbol",
                f"Unknown or inactive Binance symbol: {normalized_symbol}.",
            )

        if limit < 1 or limit > MAX_CANDLE_LIMIT:
            raise self._error(
                "invalid_limit",
                f"Limit must be between 1 and {MAX_CANDLE_LIMIT}.",
            )

        cache_key = ":".join(
            [
                "candles",
                normalized_symbol,
                normalized_interval,
                str(limit),
                str(start_time) if start_time is not None else "",
                str(end_time) if end_time is not None else "",
            ]
        )
        cached = await self._cache.get(cache_key)
        if cached is not None:
            return cached

        params: dict[str, Any] = {
            "symbol": normalized_symbol,
            "interval": normalized_interval,
            "limit": limit,
        }
        if start_time is not None:
            params["startTime"] = start_time
        if end_time is not None:
            params["endTime"] = end_time

        payload = await self.get_json(
            "GET", f"{self._base_url()}/api/v3/klines", params=params
        )
        if not isinstance(payload, list):
            raise self._error(
                "provider_response_error",
                "Binance candle response was not a list.",
                502,
            )

        candles = [
            self._to_candle(normalized_symbol, normalized_interval, row)
            for row in payload
        ]
        candles.sort(key=lambda candle: candle.open_time)
        await self._cache.set(cache_key, candles, ttl_seconds=5)
        return candles
