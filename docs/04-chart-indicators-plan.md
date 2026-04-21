# Chart And Indicators Plan

## Assigned Model
Chart and indicator model.

## Goal
Replace the primary TradingView embed with a custom chart powered by backend candle data and selectable indicators.

## Owned Files/Folders
- Chart components.
- Indicator controls/components.
- Indicator calculation helpers.
- Chart-specific styles.

Do not edit backend provider code.

## Dependencies
- `docs/02-binance-provider-plan.md`
- `docs/03-frontend-data-watchlist-plan.md`

## Implementation Tasks
1. Add `lightweight-charts`.
2. Add an indicator calculation package or local pure helpers.
3. Render candlesticks from normalized backend `Candle[]`.
4. Add interval selector:
   - `1m`
   - `5m`
   - `15m`
   - `1h`
   - `4h`
   - `1d`
   - `1w`
5. Fetch candles when selected symbol or interval changes.
6. Add selectable indicator controls:
   - Bollinger Bands
   - EMA 20
   - EMA 50
   - EMA 200
   - SMA 20
   - SMA 50
   - SMA 200
   - Volume
   - RSI
   - MACD
7. Render price overlays for Bollinger, EMA, and SMA.
8. Render volume under the candle chart.
9. Render RSI and MACD in lower panes or compact analysis panels.
10. Persist selected indicators in `localStorage`.
11. Keep TradingView only as an optional reference tab if retained.

## Acceptance Criteria
- Candlestick chart renders for selected symbol.
- Interval changes refetch and redraw chart data.
- Bollinger Bands can be toggled on/off.
- EMA/SMA overlays can be toggled on/off.
- Volume can be toggled on/off.
- RSI and MACD are visible when selected.
- Indicator choices persist after refresh.

## Verification
- Run `npm run build`.
- Manually toggle every indicator.
- Change symbol and interval and confirm chart updates.
- Confirm empty candle data shows an empty state.

