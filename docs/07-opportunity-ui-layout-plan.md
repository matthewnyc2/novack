# Opportunity UI And Layout Plan

## Assigned Model
Opportunity UI and layout model.

## Goal
Redesign the dashboard around useful decision-making and expose prediction-market comparisons in the UI.

## Owned Files/Folders
- Main dashboard layout components.
- Opportunity table/panel components.
- Provider filter controls.
- Dashboard-level styles.

Coordinate with chart and watchlist owners before changing their component props.

## Dependencies
- `docs/03-frontend-data-watchlist-plan.md`
- `docs/04-chart-indicators-plan.md`
- `docs/06-opportunity-scoring-plan.md`

## Implementation Tasks
1. Restructure dashboard layout:
   - Left: followed cryptos and symbol search.
   - Center: chart, interval controls, indicator controls, historical controls.
   - Right: selected market stats, signals, and top opportunities.
   - Bottom: historical stats and prediction-market comparison table.
2. Add provider filter:
   - All
   - Polymarket
   - Kalshi
3. Add sortable opportunity table columns:
   - Provider
   - Market title
   - Yes bid
   - Yes ask
   - Midpoint
   - Liquidity
   - Close time
   - Score
4. Add external links to prediction-market pages.
5. Add selected-symbol market stat panel using real ticker data.
6. Add informational-only disclaimer near opportunity UI.
7. Remove unmarked fake data from active UI.
8. Preserve responsive behavior on narrow screens.

## Acceptance Criteria
- User can compare opportunities across Polymarket and Kalshi.
- Provider filter updates the visible table.
- Opportunity table can sort by score, close time, liquidity, and provider.
- External links open the provider market pages.
- Dashboard remains usable on desktop and mobile.
- No panel is blank during loading, empty, or error states.

## Verification
- Run `npm run build`.
- Manually test provider filter and sorting.
- Test selected symbol changes update opportunity panels.
- Test responsive layout at desktop and mobile widths.

