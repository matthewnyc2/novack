# Backend Core Plan

## Assigned Model
FastAPI foundation model.

## Goal
Create the backend foundation that all provider and scoring work depends on.

## Owned Files/Folders
- `app/main.py`
- `app/api/`
- `app/core/`
- `app/models/`
- `app/providers/base.py`
- Backend dependency/config files if added.

Do not implement Binance, Polymarket, Kalshi, scoring, or frontend code.

## Dependencies
None.

## Implementation Tasks
1. Create a FastAPI app entrypoint.
2. Add `GET /api/v1/health`.
3. Add CORS support for the Vite dev server.
4. Add environment/config loading with defaults:
   - `BINANCE_BASE_URL=https://api.binance.com`
   - `POLYMARKET_GAMMA_BASE_URL=https://gamma-api.polymarket.com`
   - `KALSHI_BASE_URL=https://api.elections.kalshi.com`
   - `PROVIDER_TIMEOUT_SECONDS=10`
5. Add shared Pydantic models:
   - `SymbolInfo`
   - `Ticker`
   - `Candle`
   - `PredictionMarket`
   - `Opportunity`
   - `ProviderErrorResponse`
6. Add a shared async HTTP helper using `httpx.AsyncClient`.
7. Convert provider failures into structured errors with:
   - `provider`
   - `error`
   - `detail`
   - `status_code`

## Acceptance Criteria
- `GET /api/v1/health` returns `{ "status": "ok" }`.
- Shared models match `docs/00-coordinator-plan.md`.
- Provider helper has timeout behavior.
- Backend starts with `uvicorn app.main:app --reload --port 8000`.

## Verification
Run:
```powershell
uvicorn app.main:app --reload --port 8000
```

Then open:
```text
http://localhost:8000/api/v1/health
```

