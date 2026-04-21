# Coordinator Plan

## Goal
Coordinate the NOVACK dashboard upgrade across smaller implementation models. Own sequencing, shared contracts, integration, and final verification.

## Owned Scope
- `docs/`
- Cross-model API contract decisions.
- Final integration review.
- README/run-command updates if the implementing model adds them.

Do not directly implement feature code unless resolving an integration conflict.

## Build Order
1. Backend core foundation.
2. Binance market-data provider.
3. Frontend API/data layer and watchlist.
4. Custom chart and selectable indicators.
5. Prediction-market providers.
6. Opportunity scoring.
7. Opportunity UI and final layout.
8. End-to-end verification.

## Shared API Contracts
All backend endpoints use the `/api/v1` prefix and return JSON.

### `SymbolInfo`
```json
{
  "symbol": "BTCUSDT",
  "base_asset": "BTC",
  "quote_asset": "USDT",
  "display_name": "Bitcoin / USDT",
  "provider": "binance",
  "is_active": true
}
```

### `Ticker`
```json
{
  "symbol": "BTCUSDT",
  "last_price": 66420.5,
  "price_change_percent_24h": 2.84,
  "volume_24h": 123456.78,
  "quote_volume_24h": 987654321.0,
  "bid": 66419.9,
  "ask": 66421.0,
  "provider": "binance",
  "updated_at": "2026-04-21T00:00:00Z"
}
```

### `Candle`
```json
{
  "symbol": "BTCUSDT",
  "interval": "1h",
  "open_time": 1776729600000,
  "close_time": 1776733199999,
  "open": 66100.0,
  "high": 66700.0,
  "low": 66000.0,
  "close": 66420.5,
  "volume": 1234.56,
  "provider": "binance"
}
```

### `PredictionMarket`
```json
{
  "provider": "polymarket",
  "market_id": "abc123",
  "title": "Will Bitcoin be above $70,000 on Friday?",
  "url": "https://example.com/market",
  "yes_bid": 0.42,
  "yes_ask": 0.45,
  "midpoint": 0.435,
  "volume": 10000.0,
  "liquidity": 5000.0,
  "close_time": "2026-04-24T23:59:00Z",
  "related_symbols": ["BTCUSDT"],
  "is_active": true
}
```

### `Opportunity`
```json
{
  "id": "BTCUSDT-polymarket-abc123",
  "symbol": "BTCUSDT",
  "type": "Crypto-context mismatch",
  "confidence": "Medium",
  "score": 72,
  "markets": [],
  "summary": "Bitcoin is moving strongly while the market midpoint remains below recent context.",
  "spread": 0.03,
  "liquidity": 5000.0,
  "updated_at": "2026-04-21T00:00:00Z"
}
```

## Global Rules
- v1 is read-only. Do not place trades or prediction-market orders.
- Use Binance public spot data for crypto market data.
- Use Polymarket and Kalshi for prediction-market comparison.
- Label exact risk-free cases as `True arbitrage` only when the math is exact and positive after spread assumptions.
- Frontend must show loading, empty, and error states instead of blank panels.
- Backend must return structured provider errors instead of crashing.
- Smaller models must only edit their assigned files/folders unless the coordinator allows an exception.

## Local Commands
Backend:
```powershell
uvicorn app.main:app --reload --port 8000
```

Frontend:
```powershell
npm run dev
```

Frontend build:
```powershell
npm run build
```

## Current Coordinator Scaffold
- `GET /api/v1/health` returns a basic backend health response.
- `POST /api/v1/scan` and `POST /api/v1/analyze` accept the shared `ScanRequest` shape and enqueue a queued-only orchestration job.
- `GET /api/v1/jobs/{job_id}` returns the stored orchestrator job state for polling.
- Jobs are currently in-memory placeholders so downstream provider work can attach to a stable contract without changing the API shape.

## Final Verification
- Backend health endpoint responds.
- Binance symbols, tickers, and candles endpoints respond with normalized data.
- React app can add/remove followed symbols and persists watchlist.
- Chart renders historical candles for selected symbol and interval.
- Bollinger Bands and other indicators can be toggled.
- Polymarket and Kalshi comparison data appears or shows useful provider errors.
- Opportunity table can filter providers and sort rows.
- `npm run build` passes.
