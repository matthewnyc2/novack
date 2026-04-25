# NOVACK Product Plan

## Product Thesis

NOVACK should be a read-only manual research terminal for crypto and prediction markets.

The core job is to help the user:

- browse prediction markets clearly by platform
- search for specific bets across platforms
- find the same event on Polymarket and Kalshi
- identify markets tied to crypto day-trading symbols
- define named multi-step crypto indicator patterns
- backtest those patterns against historical crypto data
- compare pattern expectations against prediction-market odds
- paper trade ideas without connecting real order execution

NOVACK should not become a generic trading dashboard. Its differentiator is the bridge between user-defined crypto patterns and prediction-market pricing.

## Direction Decisions

### Platform-first UX

The main prediction-market navigation should be platform-first:

- Polymarket
- Kalshi
- Market Search
- Same Bet
- Crypto Bets

This matches the user's preference for more focused tabs instead of dense mixed dashboards.

### Event matching rule

The same event should mean one of:

- exact same title and event terms
- same title with minor provider formatting differences
- semantic match verified by AI against event text, resolution rules, close time, threshold, and outcome direction

NOVACK should not silently guess that two markets are the same event.

### Read-only plus paper trading

Real market execution stays disabled.

Paper trading is allowed, but it should be represented as a simulated ledger with:

- entry thesis
- linked crypto pattern
- linked prediction market
- timestamp
- simulated fill
- exit
- result

### AI use

AI should be available from each major tab, but it should run through a backend job harness.

The browser should not directly execute shell commands and should not hold API keys.

Preferred implementation direction:

- backend endpoint queues an AI task
- task runner executes approved Codex CLI prompts or an official Codex OAuth-backed flow
- results are stored and returned as job output
- every run is auditable by tab, prompt, input data, model, timestamp, and output

Direct frontend execution of `codex -p headless` should be rejected.

## Current Implemented Slice

The first product-refocus slice adds:

- dedicated Polymarket tab
- dedicated Kalshi tab
- all-platform Market Search tab
- Same Bet tab for cross-platform candidate review
- Crypto Bets tab
- Pattern vs Odds tab shell
- Paper Trading tab shell
- prediction-market card/table toggle
- clearer Yes/No odds display
- selected market detail panel
- client-side browse/sort controls
- tutorial guide panels across the main research tabs
- Data Sources route-level provider counts for Polymarket, Kalshi, Binance, and planned FreeCryptoAPI, unified prediction API, and historical odds storage
- ordered pattern condition UI
- saved pattern selector
- lookback-based sequence matching in the backend

## Target Tabs

### Dashboard

Purpose:

Show operating state only.

Should include:

- selected crypto symbol
- latest crypto movement
- prediction-market row count
- crypto match count
- top divergence
- provider warning

Should not include:

- full prediction-market tables
- pattern editor
- dense arbitrage workflow

### Polymarket

Purpose:

Browse Polymarket markets in a Polymarket-like way.

Should include:

- card view
- table view
- search
- browse modes like crypto, active, liquid, ending soon
- Yes/No odds
- volume and liquidity
- market detail panel
- external market link

### Kalshi

Purpose:

Browse Kalshi independently.

Should include the same controls as Polymarket, but with Kalshi-only rows.

### Market Search

Purpose:

Search all prediction-market providers for a specific bet.

Should include:

- provider selector
- full-text search
- card/table toggle
- detail panel
- clear empty states

### Same Bet

Purpose:

Find events listed on both Polymarket and Kalshi.

Near-term:

- exact title matching
- high-confidence heuristic candidates marked as AI-required

Later:

- AI verifier over event text and rules
- match confidence
- resolution-rule difference warnings
- odds gap
- close-time mismatch

### Crypto Bets

Purpose:

Show only prediction markets tied to crypto markets.

Should prioritize:

- BTC
- ETH
- SOL
- XRP
- DOGE
- BNB
- AVAX
- other high-liquidity day-trading names

### Crypto Markets

Purpose:

Chart-first crypto market inspection.

Should remain separate from prediction-market browsing.

### Patterns

Purpose:

Create, name, save, load, match, and backtest user-defined crypto patterns.

Pattern model should support:

- multiple indicators
- multiple conditions
- ordered event sequences
- weights
- strictness
- expected direction
- expected duration

### Backtests

Purpose:

View saved pattern backtest runs.

Should include:

- equity curve
- trade table
- win rate
- drawdown
- symbol/interval filters
- comparison between patterns

### Pattern vs Odds

Purpose:

Compare a saved pattern's expected market view against prediction-market odds.

Should answer:

- does my pattern think BTC is likely up/down?
- what do related prediction markets imply?
- where do they agree?
- where do they diverge?

### Arbitrage

Purpose:

Review true cross-market price mismatch candidates.

Must stay separate from generic opportunity scoring.

### Paper Trading

Purpose:

Simulate decisions without market execution.

### Data Sources

Purpose:

Show provider health and freshness.

Should include:

- Binance
- Polymarket
- Kalshi
- FreeCryptoAPI placeholder
- future unified prediction API
- historical odds store
- row counts, active counts, priced odds counts, and clear "freshness not tracked yet" labels until a backend health contract exists

### Settings

Purpose:

Global preferences and future AI/task-runner settings.

## Library Plan

Add first:

- `@tanstack/react-table` for robust market, bet, match, backtest, and paper-trade tables
- `zod` for frontend API response validation
- `sonner` for provider, save, and job-result notifications
- `date-fns` for close-time and backtest range handling
- `tenacity` for backend provider retry logic

Add after storage and larger datasets:

- `duckdb` for local analytical storage
- `pyarrow` for Parquet historical odds/candle snapshots
- `pandas` for indicator/backtest processing
- `ta` for common technical indicators
- `aiolimiter` for provider rate limits

Defer:

- `ccxt` until multiple exchange adapters are needed
- `polars` until datasets exceed pandas/duckdb needs
- `vectorbt` until strategy sweeps become a major workflow
- `websockets` until polling is proven inadequate
- `react-grid-layout` until custom workstation layouts are needed

## Architecture Plan

### Providers

Providers fetch and normalize raw data.

Examples:

- Binance provider
- Polymarket provider
- Kalshi provider
- future unified prediction API provider

Providers output normalized data only.

### Processors

Processors consume normalized data.

Needed processors:

- pattern matcher
- pattern backtester
- same-event matcher
- crypto-bet classifier
- pattern-vs-odds divergence scorer
- arbitrage candidate scorer

### Storage

Needed stores:

- saved patterns
- backtest runs
- historical candles
- historical prediction-market odds
- same-event match decisions
- paper trades
- AI job history

### Interfaces

Interfaces expose stable app contracts:

- API routes
- AI job runner
- CLI harness
- frontend response schemas

## AI Harness Plan

Recommended approach:

1. Create backend AI task models.
2. Add a safe prompt builder per tab.
3. Add a queue/table for AI jobs.
4. Execute Codex CLI only from backend worker code.
5. Restrict command templates.
6. Store every input and output.
7. Return job status to the frontend.

AI tasks by tab:

- Polymarket: summarize selected market and risks
- Kalshi: summarize selected market and risks
- Market Search: refine search and identify likely duplicates
- Same Bet: verify semantic equivalence
- Crypto Bets: classify crypto symbol, direction, and time window
- Patterns: help draft a multi-step pattern
- Backtests: explain backtest results
- Pattern vs Odds: explain divergence
- Paper Trading: critique simulated trade thesis
- Data Sources: explain provider health failures

## Next Implementation Phases

### Phase 1: Complete product refocus

- verify new tabs in browser
- tighten responsive layout
- add tutorial entry points per tab
- keep build passing

### Phase 2: Historical prediction-market data

- add odds snapshot model
- store Polymarket and Kalshi snapshots
- expose historical odds query
- show odds history chart

### Phase 3: Same-event AI verifier

- exact matcher first
- AI semantic verifier second
- persist human/AI match decisions

### Phase 4: Pattern-vs-odds processor

- select saved pattern
- select crypto bet
- calculate pattern direction
- compare against odds direction
- show divergence state

### Phase 5: Backtest against prediction markets

- join pattern matches with historical odds snapshots
- measure odds move after pattern trigger
- show pattern edge against prediction markets

### Phase 6: Paper trading

- create paper ledger
- link simulated entries to pattern and market
- show PnL and thesis review

### Phase 7: AI tab assistants

- backend job harness
- Codex CLI or Codex OAuth integration
- tab-specific prompts
- audit log
