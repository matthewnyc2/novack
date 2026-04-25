# NOVACK PRD

## Summary
NOVACK is a crypto and prediction-market dashboard.

It compares crypto market data with prediction-market pricing.

It surfaces cross-market opportunities.

It provides the foundation for pattern detection, forecasting, and backtesting.

## Current product state
The project already includes a working React/Vite dashboard and a FastAPI backend.

The current implementation supports Binance market data, chart indicators, prediction-market provider integration, and opportunity scoring.

## Core user
The core user is a trader or researcher.

The user wants to compare crypto market behavior against prediction-market sentiment.

The user wants to identify useful divergences and possible arbitrage.

## Version 1 goal
Version 1 should provide a working read-only dashboard.

It should display crypto price action, indicators, prediction-market context, and opportunity signals.

## Key technology
- Frontend: React, Vite, TanStack Query, lightweight-charts
- Backend: FastAPI, Pydantic
- Providers: Binance, Polymarket, Kalshi
- Tests: pytest and unittest

## Completed scope
- Binance symbol, ticker, and candle endpoints exist.
- Prediction-market search exists for Polymarket and Kalshi.
- Opportunity scoring exists for crypto and prediction-market comparison.
- The frontend includes a dashboard shell, watchlist, chart, indicators, and opportunity board.
- Automated backend tests pass.
- The frontend production build passes.

## Deferred scope
- User-defined pattern creation is not implemented yet.
- Pattern matching and match-strength scoring are not implemented yet.
- Pattern-specific prediction fields are not implemented yet.
- Backtesting user-defined patterns is not implemented yet.
- Arbitrage logging is not persisted yet.
- AI-assisted pattern creation is not implemented yet.

## Version 1 acceptance criteria
- `python -m pytest -q` passes.
- `npm run build` passes.
- The dashboard can select symbols and intervals.
- The chart renders candles and indicators.
- Prediction-market opportunities render in the opportunity board.
- Provider errors are returned without crashing the app.

## Build order from here
1. Preserve the working dashboard and provider integrations.
2. Add a formal pattern model.
3. Add pattern creation UI.
4. Add pattern matching logic.
5. Add backtesting for saved patterns.
6. Add persisted arbitrage logs.
7. Add AI-assisted pattern creation.

## Modular architecture direction
The repo is being refactored incrementally toward a modular provider architecture.

The compatibility rule is that existing FastAPI routes and frontend startup must keep working while new provider modules are added beside the current app.

The core provider contract is `MarketData`.

All new provider modules must normalize raw provider payloads into `MarketData` before processors consume them.

Raw Polymarket payloads may only be handled inside the Polymarket provider normalizer.

Preferred module boundaries:
- `core/`
- `providers/`
- `processors/`
- `storage/`
- `interfaces/`
- `ALTERNATE_MODULES/`

Modules should integrate through `register(bus)` instead of direct coupling.
