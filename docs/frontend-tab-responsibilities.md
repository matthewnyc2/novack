# Frontend Tab Responsibilities

## Purpose

This document maps the current top-level frontend tabs in NOVACK to:

- the user question each tab answers
- the components currently used
- the current API or data dependency
- the missing implementation pieces
- the likely future modular interface dependency
- the ownership or coordination risks

This started as a documentation snapshot of the earlier UI. On 2026-04-24, the
frontend was refocused toward a platform-first prediction-market workflow. The
new product plan is documented in:

```text
docs/novack-product-plan.md
```

Current top-level tabs after the product-focus pass:

```text
Dashboard
Polymarket
Kalshi
Market Search
Same Bet
Crypto Bets
Crypto Markets
Patterns
Backtests
Pattern vs Odds
Arbitrage
Paper Trading
Data Sources
Settings
```

The older tab notes below remain useful as historical context, but the
prediction-market responsibilities have moved from one generic tab into the
platform-first tabs above.

---

## Current frontend architecture summary

The current frontend is centered in:

```text
src/main.jsx
```

Today it uses three main live data lanes:

1. market data from:

```text
src/api/marketData.js
```

2. pattern CRUD, matching, and backtesting from:

```text
src/api/patterns.js
```

3. chart visualization from:

```text
src/components/IndicatorChart.jsx
src/components/TradingViewReference.jsx
```

Shared state currently includes:

- selected symbol
- selected interval
- chart/reference mode
- followed symbols
- active indicators
- active top-level tab

The current UI is a workstation shell with several tabs that are already visually separated, but only some tabs have dedicated backend or interface boundaries yet.

---

## Dashboard

### User question

What is happening right now for the selected symbol, and what are the quickest signals worth seeing first?

### Current components used

- `SectionTitle`
- `MetricCard`
- `ChartCard`
- `MarketStats`
- `IndicatorControls`
- `OpportunityPanel`

### Current API or data source used

- `getCandles()`
- `getTickers()`
- `getOpportunities()`
- local symbol/indicator preferences

### Current missing pieces

- the `Run scan` action is only UI right now
- no orchestrator job state is shown
- no live pattern engine output is wired into the dashboard
- signal summary pills are mostly derived placeholders

### Likely future interface or module dependency

- `interfaces/api` for orchestrator and scan actions
- `processors/signals` for real signal summaries
- `storage` or job-history interface for recent scans/results

### Risks or unclear ownership

- this tab currently mixes charting, market stats, and prediction-market summary in one view
- it can become a coupling point if dashboard-only summary logic starts reaching into provider-specific payloads
- should depend on normalized summaries, not raw provider responses

---

## Markets

### User question

Which market am I looking at, and what does its current chart behavior look like?

### Current components used

- `SectionTitle`
- `SymbolSelector`
- `ChartCard`
- `IndicatorChart`
- `TradingViewReference`

### Current API or data source used

- `getSymbols()`
- `getTickers()`
- `getCandles()`
- TradingView external embed script

### Current missing pieces

- no explicit source-health or freshness notice inside the tab
- no symbol detail drawer or metadata panel
- no normalized provider abstraction in the frontend yet
- TradingView mode is an embed, not a controlled internal interface

### Likely future interface or module dependency

- `interfaces/api` for symbol, ticker, and candle contracts
- later compatibility adapters for normalized `MarketData`
- possible source health interface once provider stabilization is complete

### Risks or unclear ownership

- the TradingView embed is a separate external dependency with its own script lifecycle
- this tab is the most likely place for future leakage between legacy chart behavior and modular provider contracts
- should stay isolated from prediction-market browsing logic

---

## Patterns

### User question

How do I define a pattern, save it, find historical matches, and run a first-pass backtest?

### Current components used

- `SectionTitle`
- `PatternStudio`
- supporting status cards in `src/main.jsx`

### Current API or data source used

- `createPattern()`
- `getPatternMatches()`
- `runPatternBacktest()`

### Current missing pieces

- no list of saved patterns in the tab itself
- no pattern detail panel or history
- no multi-condition sequence UI
- no explanation of how match scores are computed
- no explicit processor boundary in the frontend contract yet

### Likely future interface or module dependency

- `interfaces/api` for pattern CRUD and backtest routes
- `processors/patterns` once Rowan extracts processor shells
- compatibility layer between app pattern services and modular processor outputs

### Risks or unclear ownership

- this tab is closest to the current `app/` backend slice and could drift away from the modular plan if expanded too fast
- it should consume stable interface contracts rather than importing assumptions from current backend model shapes

---

## Backtests

### User question

What happened when a pattern or strategy was tested over prior data?

### Current components used

- `SectionTitle`
- placeholder card
- `CardHeader`
- `DataPill`

### Current API or data source used

- no dedicated API query in this tab today
- indirect dependency on pattern backtest workflow from the Patterns tab

### Current missing pieces

- no saved-runs query
- no equity curve
- no trade-by-trade table
- no comparison of multiple strategies
- no dedicated backtest history interface

### Likely future interface or module dependency

- `interfaces/api` for saved backtest run retrieval
- `processors/patterns/backtest` compatibility output
- possibly `storage/local` or DB-backed run history access

### Risks or unclear ownership

- the tab is currently a placeholder and could be filled with ad hoc state copied from `PatternStudio`
- it should wait for processor/storage boundaries instead of growing from temporary UI-only state

---

## Prediction Markets

### User question

What are the current prediction-market rows from Polymarket and Kalshi, and how do they compare at a glance?

### Current components used

- `SectionTitle`
- `OpportunityPanel`

### Current API or data source used

- `getOpportunities()`
- provider filter values for `polymarket` and `kalshi`

### Current missing pieces

- no separate raw market browser distinct from scored opportunities
- no market detail page
- no explicit distinction between prediction-market records and arbitrage candidates
- no visible freshness, snapshot time, or normalization source metadata

### Likely future interface or module dependency

- `interfaces/api` for normalized prediction-market collections
- later `providers/polymarket` and `providers/kalshi` outputs surfaced through a stable adapter
- source health interface for provider readiness/failure state

### Risks or unclear ownership

- current table shape normalizes many field names inside the UI component itself
- that normalization logic should eventually move behind an interface boundary so provider schema drift does not become a frontend problem

---

## Comparison

### User question

How does crypto market behavior compare with prediction-market pricing for the same idea or symbol?

### Current components used

- `SectionTitle`
- `ChartCard`
- `CardHeader`
- `DataPill`

### Current API or data source used

- `getCandles()`
- `getOpportunities()`
- static status placeholders in the comparison card

### Current missing pieces

- no comparison engine yet
- no agreement or divergence scoring implementation
- no shared symbol-resolution layer between crypto symbols and prediction-market market titles
- no historical join logic

### Likely future interface or module dependency

- `processors/signals` or comparison-specific processor layer
- `interfaces/api` endpoint for normalized comparison results
- alias or entity-resolution layer between symbols and prediction-market topics

### Risks or unclear ownership

- this tab depends on cross-domain normalization that does not exist yet
- it is a high-risk place for shortcut logic that directly couples Binance tickers to provider-specific market titles
- should wait for canonical contracts and comparison adapters

---

## Arbitrage

### User question

Which current rows look like cross-market mismatch candidates worth reviewing?

### Current components used

- `SectionTitle`
- `MetricCard`
- `OpportunityPanel`

### Current API or data source used

- `getOpportunities()`
- client-side filtering for rows whose `type` contains `arbitrage`

### Current missing pieces

- no explicit arbitrage scoring engine in the frontend contract
- no fee model details
- no execution assumptions or confidence explanation
- no breakdown of why a row was labeled arbitrage

### Likely future interface or module dependency

- `processors/signals` or an opportunity-scoring processor
- `interfaces/api` endpoint returning explicit arbitrage candidate summaries

### Risks or unclear ownership

- current filtering is only string-based on `type`
- this is fragile and should be replaced by a typed result contract from the backend
- the UI should not infer business semantics from loosely structured strings long term

---

## Data Sources

### User question

Which providers are connected, and how healthy or ready are they right now?

### Current components used

- `SectionTitle`
- source status cards in `src/main.jsx`
- `DataPill`

### Current API or data source used

- indirect use of `candlesQuery`
- indirect use of `tickersQuery`
- indirect use of `opportunitiesQuery`
- static placeholder for `FreeCryptoAPI`

### Current missing pieces

- no true provider health endpoint
- no latency or last-refresh timestamps per provider
- no failure reason detail
- no per-provider contract version or readiness metadata

### Likely future interface or module dependency

- `interfaces/api` health/status endpoint
- registry-driven provider readiness information
- possible source-health adapter over modular provider registration

### Risks or unclear ownership

- current status is inferred from unrelated query success rather than provider-specific health
- this makes the UI optimistic in cases where only one route is working
- this tab is a good candidate for Sable later, but only after provider stabilization

---

## Settings

### User question

What chart defaults and indicator settings should apply across the workstation?

### Current components used

- `SectionTitle`
- `CardHeader`
- `DataPill`
- `IndicatorControls`

### Current API or data source used

- localStorage preferences
- current symbol/interval/UI state from `src/main.jsx`

### Current missing pieces

- no saved backend profile
- no per-user sync
- no provider preference settings
- no alert or scan defaults
- no persistence beyond local browser storage

### Likely future interface or module dependency

- `interfaces/api` settings/profile endpoint
- possibly `storage`-backed user preference persistence later

### Risks or unclear ownership

- currently harmless because state is local only
- could become tangled quickly if app-level settings and backend user profiles are mixed without a stable interface contract

---

## Cross-tab observations

### Tabs with the strongest current implementation

- `Dashboard`
- `Markets`
- `Patterns`
- `Prediction Markets`

These already have concrete components and live queries.

### Tabs that are mostly placeholders or partial shells

- `Backtests`
- `Comparison`
- `Arbitrage`
- `Data Sources`
- `Settings`

These are valuable structurally, but several still depend on future processor or interface work.

### Current backend/interface reality

Today the frontend effectively depends on:

- symbol/ticker/candle routes
- opportunity route
- pattern routes
- TradingView embed
- local UI state

The modular interface layer described on the message board does not yet exist as a real frontend-consumable boundary.

---

## Recommended next interface priorities

1. Define a stable API interface contract for:
   - symbols
   - tickers
   - candles
   - opportunities
   - pattern CRUD and backtests

2. Replace UI-local opportunity normalization with backend or interface-level normalization.

3. Add a source health/status interface before building richer provider-health UI.

4. Build comparison and arbitrage tabs on explicit typed summaries, not client-side string heuristics.

5. Keep TradingView embed isolated as a reference view, not as the center of the modular contract.

---

## Recommended ownership assumptions

- Aurora: canonical data contract and modular provider readiness
- Rowan: processor extraction, compatibility adapters, and integration boundaries
- Sable: documentation, UI responsibility mapping, and later interface-shell clarity once the contract is settled

---

## Conclusion

The tab structure is directionally good.

The biggest frontend risk is not visual design or component organization. It is interface ambiguity.

Several tabs are already arranged like clean product surfaces, but their data boundaries are still informal. The next safe step is to stabilize interface contracts before deepening the placeholder tabs.
