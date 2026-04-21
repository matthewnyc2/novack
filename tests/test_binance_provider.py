from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import AsyncMock

import unittest

from app.core.config import AppConfig
from app.providers.binance import BinanceProvider


class BinanceProviderTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        self.provider = BinanceProvider(AppConfig())
        self.sample_path = Path(__file__).parent / "fixtures" / "binance_klines_sample.json"

    def test_to_candle_normalizes_saved_binance_sample(self) -> None:
        row = json.loads(self.sample_path.read_text(encoding="utf-8"))[0]

        candle = BinanceProvider._to_candle("BTCUSDT", "1h", row)

        self.assertEqual(candle.symbol, "BTCUSDT")
        self.assertEqual(candle.interval, "1h")
        self.assertEqual(candle.open_time, 1716508800000)
        self.assertEqual(candle.close_time, 1716512399999)
        self.assertEqual(candle.open, 68000.0)
        self.assertEqual(candle.high, 68500.0)
        self.assertEqual(candle.low, 67900.0)
        self.assertEqual(candle.close, 68350.0)
        self.assertEqual(candle.volume, 123.45)
        self.assertEqual(candle.provider, "binance")

    async def test_get_candles_sorts_ascending_by_open_time(self) -> None:
        rows = json.loads(self.sample_path.read_text(encoding="utf-8"))
        self.provider.get_json = AsyncMock(return_value=rows)  # type: ignore[method-assign]
        self.provider._symbol_lookup = AsyncMock(  # type: ignore[method-assign]
            return_value={
                "BTCUSDT": {
                    "symbol": "BTCUSDT",
                    "baseAsset": "BTC",
                    "quoteAsset": "USDT",
                    "status": "TRADING",
                    "isSpotTradingAllowed": True,
                }
            }
        )

        candles = await self.provider.get_candles("BTCUSDT", "1h", limit=2)

        self.assertEqual([candle.open_time for candle in candles], [1716505200000, 1716508800000])


if __name__ == "__main__":
    unittest.main()
