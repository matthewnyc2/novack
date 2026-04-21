# Binance Provider Plan

## Assigned Model
Binance market-data model.

## Goal
Implement fast, free crypto symbol, ticker, and historical candle data using Binance public spot endpoints.

## Owned Files/Folders
- `app/providers/binance.py`
- `app/api/market_data.py`
- Binance-specific tests and fixtures.

Do not edit frontend code or prediction-market provider code.

## Dependencies
- `docs/01-backend-core-plan.md`

## Implementation Tasks
1. Implement Binance public API provider against `BINANCE_BASE_URL`.
2. Add symbol discovery using Binance exchange info.
3. Return active spot `USDT` symbols by default.
4. Add ticker fetch for selected symbols.
5. Add candle fetch from Binance klines.
6. Normalize Binance data into shared models from `docs/00-coordinator-plan.md`.
7. Add endpoints:
   - `GET /api/v1/symbols`
   - `GET /api/v1/tickers?symbols=BTCUSDT,ETHUSDT`
   - `GET /api/v1/candles?symbol=BTCUSDT&interval=1h&limit=500&startTime=&endTime=`
8. Validate interval values:
   - `1m`
   - `5m`
   - `15m`
   - `1h`
   - `4h`
   - `1d`
   - `1w`
9. Add lightweight in-memory cache for high-frequency endpoints.

## Acceptance Criteria
- Symbols endpoint returns normalized `SymbolInfo[]`.
- Tickers endpoint returns normalized `Ticker[]`.
- Candles endpoint returns normalized `Candle[]` sorted ascending by open time.
- Bad symbols and bad intervals return structured errors.

## Verification
- Unit test kline normalization from a saved Binance sample.
- Smoke test:
```text
GET /api/v1/symbols
GET /api/v1/tickers?symbols=BTCUSDT,ETHUSDT
GET /api/v1/candles?symbol=BTCUSDT&interval=1h&limit=100
```

