# Atomic Task Review

## Purpose
This file maps the current NOVACK repo to the atomic web-dashboard task list.

## Already implemented
- React dashboard shell
- Watchlist state
- Symbol search
- Binance market data provider
- Candle endpoint
- Ticker endpoint
- Indicator math
- Indicator chart rendering
- TradingView reference view
- Prediction-market providers
- Prediction-market search endpoint
- Opportunity scoring service
- Opportunity board UI

## Verified commands
- `python -m pytest -q` passed with 8 tests.
- `npm run build` passed with Vite production output.

## Missing atomic work
- Define persisted pattern schema.
- Define pattern rule grammar.
- Define match-strength model.
- Define forecast fields for a pattern.
- Implement saved pattern storage.
- Implement pattern matching engine.
- Implement pattern highlight payloads.
- Implement backtest input and output contracts.
- Implement backtest engine for saved patterns.
- Persist arbitrage opportunities.

## Next dependency order
1. Create pattern model contracts.
2. Add pattern storage.
3. Add pattern API routes.
4. Add pattern studio UI.
5. Add pattern matching service.
6. Add isolated pattern result UI.
7. Add backtest contracts.
8. Add backtest service.
9. Add persisted arbitrage log.
10. Add AI-assisted pattern creation.
