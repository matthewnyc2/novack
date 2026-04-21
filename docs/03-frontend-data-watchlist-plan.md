# Frontend Data And Watchlist Plan

## Assigned Model
React data/watchlist model.

## Goal
Replace hardcoded crypto watchlist data with backend-backed data and user-controlled followed symbols.

## Owned Files/Folders
- `src/api/`
- `src/hooks/`
- `src/state/`
- Watchlist-related React components.

Avoid editing chart implementation except for passing selected symbol/candle data through stable props.

## Dependencies
- `docs/01-backend-core-plan.md`
- `docs/02-binance-provider-plan.md`

## Implementation Tasks
1. Add `@tanstack/react-query`.
2. Add a React Query provider at the app root.
3. Add API client using `VITE_API_BASE_URL`, defaulting to `http://localhost:8000`.
4. Add frontend helpers:
   - `getSymbols()`
   - `getTickers(symbols)`
   - `getCandles(params)`
   - `getPredictionMarkets(params)`
   - `getOpportunities(params)`
5. Replace hardcoded watchlist prices with ticker data from the backend.
6. Add symbol search using `/api/v1/symbols`.
7. Add follow/unfollow controls.
8. Persist followed symbols in `localStorage`.
9. Default followed symbols:
   - `BTCUSDT`
   - `ETHUSDT`
   - `SOLUSDT`
10. Add reusable loading, error, and empty states.
11. Ensure selected symbol drives downstream ticker, candle, chart, and opportunity requests.

## Acceptance Criteria
- User can search symbols and follow/unfollow them.
- Watchlist persists after refresh.
- Selected symbol is stored in React state and updates dependent views.
- No hardcoded fake price data remains in active UI.
- API failures show readable error states.

## Verification
- Run `npm run build`.
- Manual test add/remove followed symbols.
- Refresh browser and confirm watchlist persists.
- Stop backend and confirm UI shows error state instead of blank screen.

