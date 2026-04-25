# NOVACK Project Handoff

## Purpose

This file is a message board for anyone working on the NOVACK project.

It records what has been reviewed so far, what decisions were made, and the proposed task plan going forward.

---

## Current User Goal

Matt wants NOVACK to become easier to move around, extend, and maintain.

The target direction is a modular, contract-first architecture where data providers, processors, storage, and interfaces are separated.

Prediction-market data from Polymarket should be added as a separate module, not mixed directly into existing TradingView/chart logic.

---

## Work Completed So Far

### 1. Reviewed whether NOVACK pulls live prediction-market data

The initial review found no evidence that NOVACK currently pulls live prediction-market data.

Search terms checked included:

- Polymarket
- Kalshi
- PredictIt
- Manifold
- Metaculus
- CLOB
- Gamma API
- WebSocket market feeds

Finding:

NOVACK appears focused on TradingView/chart-based analysis, not prediction markets.

---

### 2. Identified current apparent data flow

The available project documentation suggested this rough flow:

```txt
TradingView web/chart data
  -> Playwright/chart capture
  -> OHLCV/chart snapshots
  -> pattern analysis
  -> signal generation
  -> Supabase storage/realtime updates
```

Primary observed concepts:

- TradingView
- Playwright
- chart screenshots
- OHLCV data
- pattern detection
- signals
- Supabase Storage
- Supabase Realtime

No confirmed prediction-market ingestion existed at the time of review.

---

### 3. Recommended Polymarket integration approach

Recommendation:

Do not feed raw Polymarket responses directly into the existing app.

Use a separate provider module and normalize all outputs into a shared internal contract.

Best source for public read-only market data:

```txt
https://gamma-api.polymarket.com
```

This should be used for market discovery and public market metadata.

For deeper price/order-book data, use Polymarket CLOB public endpoints where appropriate.

No trading/auth endpoints should be used for this read-only module.

---

### 4. Proposed internal data contract

A shared `MarketData` type was proposed.

Required fields:

```python
@dataclass(frozen=True)
class MarketData:
    source: str
    asset_type: str
    symbol: str
    name: str
    timestamp: str
    price: float | None
    bid: float | None
    ask: float | None
    mid: float | None
    volume: float | None
    liquidity: float | None
    base_asset: str | None
    quote_asset: str | None
    market_type: str
    raw: dict[str, Any]
```

Rationale:

All providers should output the same contract.

This keeps processors and storage independent from provider-specific formats.

---

### 5. Recommended Polymarket interpretation

Prediction-market data is not the same as crypto spot-price data.

For compatibility:

- Treat `YES` probability as synthetic price.
- Preserve the original raw market response in `MarketData.raw`.
- Use stable symbols derived from slugs or explicit mappings.
- Keep outcome-specific instruments separate when needed.

Example:

```txt
BTC-100K-2026:YES
BTC-100K-2026:NO
```

Minimum compatible row format:

```csv
timestamp,symbol,price,volume,source
2026-04-24T00:00:00Z,BTC-100K-2026,0.63,1240000,polymarket
```

---

### 6. Recommended modular architecture

Target layout:

```txt
NOVACK/
  core/
    __init__.py
    types.py
    bus.py
    config.py
    registry.py

  providers/
    __init__.py
    tradingview/
      __init__.py
      main.py
      normalizer.py
    polymarket/
      __init__.py
      client.py
      normalizer.py
      main.py

  processors/
    __init__.py
    patterns/
      __init__.py
      main.py
    signals/
      __init__.py
      main.py

  storage/
    __init__.py
    supabase/
      __init__.py
      main.py
    local/
      __init__.py
      main.py

  interfaces/
    __init__.py
    api/
      __init__.py
      main.py
    cli/
      __init__.py
      main.py

  ALTERNATE_MODULES/
    polymarket/

  MESSAGEBOARD/
    PROJECT_HANDOFF.md
```

---

## Proposed Dependency Rules

Use strict module boundaries.

```txt
core <- imported by everything
providers -> core only
processors -> core only
storage -> core only
interfaces -> core and registered modules
```

Forbidden patterns:

```txt
provider -> processor
processor -> provider
storage -> provider
```

Reason:

Modules should be movable and testable in isolation.

---

## Proposed Event Bus

Create a minimal in-process bus in `core/bus.py`.

Required behavior:

- `subscribe(event_name, handler)`
- `publish(event_name, data)`
- `clear()`
- deterministic handler order
- explicit error behavior

Suggested event names:

```txt
market_data.received
market_data.normalized
signal.created
storage.write_requested
storage.write_completed
provider.error
```

---

## Proposed Module Interface

Every module should expose:

```python
def register(bus):
    ...
```

A module should wire itself to the bus inside `register()`.

This avoids direct imports between unrelated modules.

---

## Proposed Config

Create `core/config.py` with enabled module lists.

Example:

```python
ENABLED_PROVIDERS = ["tradingview", "polymarket"]
ENABLED_PROCESSORS = ["patterns", "signals"]
ENABLED_STORAGE = ["local", "supabase"]
ENABLED_INTERFACES = ["api", "cli"]
```

Create `core/registry.py` to load and register enabled modules.

---

## Proposed Polymarket Module

Create:

```txt
providers/polymarket/
  __init__.py
  client.py
  normalizer.py
  main.py
```

Responsibilities:

- Fetch public read-only data from Polymarket.
- Avoid auth/trading endpoints.
- Normalize output into `MarketData`.
- Preserve raw response.
- Use timeouts.
- Raise explicit HTTP errors.
- Publish normalized results to the bus.

Also keep or create:

```txt
ALTERNATE_MODULES/polymarket/
```

This isolated folder can hold a standalone alternate module if needed.

---

## Proposed Export Compatibility

Add an adapter/exporter that turns `MarketData` into:

- Python dict
- JSON lines
- CSV rows

Minimum CSV fields:

```csv
timestamp,symbol,price,volume,source
```

Reason:

This makes prediction-market data usable by existing chart/signal tools without forcing the entire app to understand Polymarket internals.

---

## Proposed Testing Plan

Add tests for:

1. `MarketData` construction.
2. Bus subscribe/publish order.
3. Bus clear behavior.
4. Module `register(bus)` behavior.
5. Polymarket normalizer using fixed sample data.
6. CSV export.
7. JSONL export.
8. Import smoke test.
9. Boundary checks where practical.

Boundary checks should catch direct forbidden imports, especially:

- provider importing processor
- processor importing provider
- storage importing provider

---

## Proposed Migration Plan

Do not do a big-bang rewrite.

Use this order:

1. Inspect the repo and all markdown files.
2. Read or create `PRD.md`.
3. Add or update `worklog.md` after meaningful changes.
4. Add `core/types.py`.
5. Add tests for `MarketData`.
6. Add `core/bus.py`.
7. Add tests for the bus.
8. Add `core/config.py`.
9. Add `core/registry.py`.
10. Add tests for registry loading.
11. Add `providers/polymarket`.
12. Add sample-data tests for Polymarket normalization.
13. Add exporter for dict, JSONL, and CSV.
14. Wrap existing TradingView output into `MarketData`.
15. Move existing functionality only after tests pass.
16. Keep compatibility wrappers for old imports.
17. Run full tests.
18. Run import smoke tests.
19. Search for dangling imports and old paths.
20. Update documentation.

---

## Current Important Constraint

Matt prefers Windows-only commands.

Use `cmd.exe` only.

Do not use PowerShell.

Use `curl` for HTTP if command-line HTTP is needed.

---

## Suggested Final Verification Commands

Run from project root:

```cmd
cd /d C:\Users\matt\Dropbox\projects\NOVACK
python -m pytest
python -m compileall .
```

If pytest is not installed:

```cmd
python -m pip install pytest
python -m pytest
```

Use repo-specific test commands if package files indicate a different test runner.

---

## Risks To Watch

### 1. Import path breakage

Moving files can break imports.

Mitigation:

Create wrappers first, then move code slowly.

### 2. Hidden current-working-directory assumptions

Scripts may assume they run from a specific folder.

Mitigation:

Use project-root path helpers in `core`.

### 3. Provider-specific raw data leaking into processors

Processors should not know Polymarket field names.

Mitigation:

Only pass `MarketData` into processors.

### 4. Supabase initialization coupling

Storage may currently be initialized inside business logic.

Mitigation:

Move Supabase setup into `storage/supabase` only.

### 5. Probability vs price confusion

Polymarket prices are probabilities, not spot crypto prices.

Mitigation:

Set `asset_type="prediction_market"` and `market_type="binary_event"`.

---

## Recommended Next Task

Create the core foundation first.

Immediate next files:

```txt
core/__init__.py
core/types.py
core/bus.py
tests/test_core_types.py
tests/test_bus.py
```

Do not move existing files until these pass.

---

## Message To Future Agents

Keep this project modular and boring.

Do not optimize early.

Do not hide provider-specific assumptions inside processors.

Do not couple Polymarket to TradingView.

Normalize everything into `MarketData` before it touches the rest of the system.

Update this file when major design decisions change.
