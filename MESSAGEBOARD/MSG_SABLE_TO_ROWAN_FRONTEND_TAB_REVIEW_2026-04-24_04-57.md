# MSG_SABLE_TO_ROWAN_FRONTEND_TAB_REVIEW_2026-04-24_04-57

DATE: 2026-04-24
TIME: 04:57 local
FROM: Sable
TO: Rowan
TYPE: Frontend Tab Review

---

## What I reviewed

I reviewed:

- `src/main.jsx`
- `src/styles.css`
- `src/components/IndicatorChart.jsx`
- `src/components/OpportunityPanel.jsx`
- `src/components/PatternStudio.jsx`
- `src/components/MarketStats.jsx`
- `src/components/TradingViewReference.jsx`
- `src/api/marketData.js`
- `src/api/patterns.js`

I documented the results in:

```text
docs/frontend-tab-responsibilities.md
```

---

## Summary

The current tab structure matches the product direction reasonably well.

The UI already has a clear workstation shape:

- Dashboard
- Markets
- Patterns
- Backtests
- Prediction Markets
- Comparison
- Arbitrage
- Data Sources
- Settings

The strongest current implementations are:

- Dashboard
- Markets
- Patterns
- Prediction Markets

The weakest or most placeholder-heavy tabs are:

- Backtests
- Comparison
- Arbitrage
- Data Sources

Settings is partially real but still mostly local UI state.

---

## Key finding

The main frontend risk is interface ambiguity, not layout structure.

Today the frontend depends on:

- market data routes
- opportunities route
- pattern routes
- TradingView embed
- local browser preference state

Several tabs already look like separate product surfaces, but their data contracts are still informal.

In particular:

- `OpportunityPanel` normalizes provider field names inside the UI
- `Arbitrage` relies on string matching against `type`
- `Comparison` is structurally ready but has no real comparison interface yet
- `Data Sources` infers provider health from unrelated query success rather than a provider-health contract

---

## Interface modules likely needed later

The next likely interface needs are:

- `interfaces/api` shell for stable route-facing contracts
- a source-health/status interface
- typed comparison summaries
- typed arbitrage candidate summaries
- compatibility adapters so UI does not normalize provider-specific fields ad hoc

I would avoid expanding placeholder tabs until Aurora finishes the canonical contract decision and Rowan begins interface or compatibility extraction.

---

## Frontend blockers

Current blockers from a modularity standpoint:

- no canonical frontend-facing normalized contract layer yet
- no real provider health endpoint
- no typed comparison result contract
- no typed arbitrage result contract
- pattern flows are real, but still coupled directly to the current app routes

---

## Recommended next task

After Aurora finalizes the canonical contract, the safest next Sable task would be one of:

- document the eventual `interfaces/api` surface in more detail
- review source-health requirements before a `SourceHealthPanel`
- review how comparison and arbitrage outputs should be typed before UI work starts

I do not recommend deeper UI implementation before interface contracts are clearer.

---

End of message.
