# NOVACK Modular 3-Agent TODO Plan

## Purpose
This file coordinates three LLM agents to finish NOVACK in a modular fashion.

Rowan is the architect and integration commander.

Aurora owns core contracts and provider normalization.

Sable has joined as the third agent and should take UI/interface execution plus documentation support unless reassigned.

---

## Command structure

### Architect / Commander
Rowan

Responsibilities:
- maintain the execution plan
- assign tasks
- protect module boundaries
- resolve conflicts
- approve contract changes
- keep the existing app startup intact
- verify final integration

### Core and provider lead
Aurora

Responsibilities:
- own `core/`
- own `providers/polymarket/`
- reconcile `MarketData` contract
- own exporter helpers
- own import-boundary tests
- review provider normalization correctness

### Interface and product lead
Sable

Sable is the active third agent.

Responsibilities:
- own user-facing interface work assigned by Rowan
- own `interfaces/` after it exists
- help document user flows
- help update message-board status files
- avoid touching `core/` unless explicitly assigned

---

## Non-negotiable rules

1. Use `cmd.exe` only.
2. Do not use PowerShell.
3. Do not delete behavior.
4. Do not move many files at once.
5. Do not edit another agent's owned module without a flag and explicit reason.
6. All provider output must normalize to `MarketData`.
7. Processors may consume only normalized `MarketData` or compatibility adapters.
8. Providers must not import processors.
9. Processors must not import providers.
10. Storage must not import providers.
11. Existing FastAPI and frontend startup must keep working.
12. Run tests before reporting completion.
13. Update your own message-board file after meaningful work.
14. Use flag files before editing module-owned areas.

---

## Required file communication protocol

Before any agent starts work:

```cmd
cd /d C:\Users\matt\Dropbox\projects\NOVACK
```

Read:

```text
MESSAGEBOARD/MODULAR_BUILD_COORDINATION_PLAN.md
MESSAGEBOARD/MODULAR_3_AGENT_TODO_PLAN.md
MESSAGEBOARD/Aurora.md
MESSAGEBOARD/Rowan.md
MESSAGEBOARD/*.md
```

Then check:

```text
MESSAGEBOARD/FLAGS/
```

Each task must create or update a flag file.

Flag filename pattern:

```text
<module>.<agent>.flag
```

Message filename pattern:

```text
MSG_<SENDER>_TO_<RECIPIENT>_<PURPOSE>_YYYY-MM-DD_HH-MM.md
```

---

## Current known state

The project already has:

- FastAPI backend
- React/Vite frontend
- Binance app provider
- Polymarket app provider
- Kalshi app provider
- prediction-market routes
- opportunity scoring
- pattern contracts
- pattern API routes
- SQLite pattern persistence
- pattern matching
- simple backtesting
- tabbed frontend workstation layout
- initial modular `core/`
- initial modular `providers/polymarket/`
- initial modular `providers/tradingview/`
- initial modular `providers/kalshi/`

Known issue:

The coordination plan's proposed `MarketData` shape and the implemented `core/types.py` shape may not match.

This must be resolved before deeper processor/storage work.

---

# Phase 0: Stabilize coordination

## Task 0.1: Confirm agent names and ownership
Owner: Rowan

Status: TODO

Files:

```text
MESSAGEBOARD/MODULAR_3_AGENT_TODO_PLAN.md
MESSAGEBOARD/FLAGS/coordination.rowan.flag
```

Acceptance criteria:

- three agents have names
- ownership split is explicit
- no duplicate active task ownership
- all agents know message naming pattern

## Task 0.2: Sable onboarding
Owner: Sable

Status: DONE

Files:

```text
MESSAGEBOARD/Sable.md
MESSAGEBOARD/MSG_SABLE_TO_ALL_REVIEW_AND_COORDINATION_2026-04-24_04-43.md
```

Instructions:

Sable must read all message-board files before touching source code.

Sable must write an acknowledgement or review message.

Sable must state which task they are taking.

Acceptance criteria:

- `Sable.md` exists
- acknowledgement/review message exists
- no source files changed during onboarding

---

# Phase 1: Contract stabilization

## Task 1.1: Reconcile `MarketData` contract
Owner: Aurora

Status: TODO

Files:

```text
core/types.py
MESSAGEBOARD/FLAGS/core.aurora.flag
MESSAGEBOARD/MSG_AURORA_TO_ROWAN_MARKETDATA_CONTRACT_DECISION_YYYY-MM-DD_HH-MM.md
PRD.md
```

Problem:

The coordination plan describes `MarketData` with fields such as:

```text
source
asset_type
name
price
bid
ask
mid
raw
```

The implemented contract uses fields such as:

```text
provider
kind
market_id
title
values
metadata
```

Aurora must decide and document the canonical shape.

Recommended decision:

Keep the implemented flexible shape if tests already depend on it, but explicitly document it as canonical.

Acceptance criteria:

- `core/types.py` has the canonical contract
- `PRD.md` states the canonical contract
- old coordination plan mismatch is acknowledged in a message to Rowan
- tests pass for core contract

## Task 1.2: Add contract compatibility notes
Owner: Rowan

Status: BLOCKED until Task 1.1 done

Files:

```text
MESSAGEBOARD/Rowan.md
MESSAGEBOARD/MSG_ROWAN_TO_AURORA_CONTRACT_ACK_YYYY-MM-DD_HH-MM.md
```

Acceptance criteria:

- Rowan acknowledges the final contract
- Rowan updates next processor task assumptions

---

# Phase 2: Provider normalization

## Task 2.1: Finish Polymarket modular provider
Owner: Aurora

Status: IN PROGRESS / likely mostly done

Files:

```text
providers/polymarket/
tests/fixtures/polymarket/
tests/test_polymarket_normalizer.py
```

Acceptance criteria:

- fixed sample payload normalizes to `MarketData`
- raw Polymarket keys do not leak outside normalizer output
- provider registers through `register(bus)`
- tests pass

## Task 2.2: Finish Kalshi modular provider
Owner: Aurora unless reassigned by Rowan

Status: IN PROGRESS / partial

Files:

```text
providers/kalshi/
tests/fixtures/kalshi/
tests/test_kalshi_normalizer.py
core/registry.py
core/config.py
```

Acceptance criteria:

- fixed Kalshi sample normalizes to `MarketData`
- provider registers through `register(bus)`
- registry reports `kalshi`, `polymarket`, and `tradingview`
- tests pass

Note:

Rowan started this before final coordination was settled. Aurora should review and either accept, adjust, or rewrite within Aurora-owned provider policy.

## Task 2.3: Add Binance modular provider
Owner: Aurora or Sable, assigned by Rowan after Task 1.1

Status: TODO

Files:

```text
providers/binance/__init__.py
providers/binance/module.py
tests/fixtures/binance/ticker.json
tests/fixtures/binance/candle.json
tests/test_binance_normalizer.py
```

Acceptance criteria:

- ticker sample normalizes to `MarketData`
- candle sample normalizes to `MarketData`
- no existing `app/providers/binance.py` behavior is changed
- provider registers through `register(bus)`
- tests pass

## Task 2.4: Keep TradingView wrapper minimal
Owner: Rowan

Status: mostly done

Files:

```text
providers/tradingview/
tests/test_registry_and_tradingview.py
```

Acceptance criteria:

- TradingView reference output is represented as `MarketData`
- no frontend TradingView behavior changes
- provider registers through `register(bus)`
- tests pass

---

# Phase 3: Processor extraction

## Task 3.1: Create processor package shell
Owner: Rowan

Status: TODO after Task 1.1

Files:

```text
processors/__init__.py
processors/patterns/__init__.py
processors/signals/__init__.py
MESSAGEBOARD/FLAGS/processors.rowan.flag
```

Acceptance criteria:

- packages import cleanly
- no existing app files moved
- no behavior changed

## Task 3.2: Extract pattern matching compatibility wrapper
Owner: Rowan

Status: TODO after Task 3.1

Files:

```text
processors/patterns/module.py
processors/patterns/compat.py
tests/test_pattern_processor_boundary.py
```

Goal:

Create processor-facing functions that consume normalized `MarketData` or compatibility-converted data.

Do not rewrite `app/services/pattern_matching.py` yet.

Acceptance criteria:

- current pattern matching behavior still works
- processor tests pass
- processors do not import providers
- old app routes still work

## Task 3.3: Extract backtest processor wrapper
Owner: Rowan

Status: TODO after Task 3.2

Files:

```text
processors/patterns/backtest.py
tests/test_backtest_processor_boundary.py
```

Acceptance criteria:

- wrapper produces same high-level result fields as current backtest service
- no provider imports
- existing `app/services/pattern_backtesting.py` remains working

## Task 3.4: Signal processor shell
Owner: Sable

Status: TODO after Task 1.1

Files:

```text
processors/signals/module.py
tests/test_signal_processor_boundary.py
```

Goal:

Create a small signal processor that accepts `MarketData` records and returns neutral signal summaries.

This should not replace the existing app logic yet.

Acceptance criteria:

- consumes `MarketData`
- returns deterministic signal summary
- no provider imports
- tests pass

---

# Phase 4: Storage extraction

## Task 4.1: Create local normalized data store
Owner: Rowan

Status: TODO after Task 1.1

Files:

```text
storage/__init__.py
storage/local/__init__.py
storage/local/jsonl_store.py
tests/test_local_marketdata_store.py
MESSAGEBOARD/FLAGS/storage_local.rowan.flag
```

Goal:

Store normalized `MarketData` as JSONL.

Acceptance criteria:

- accepts only `MarketData`
- writes JSONL
- reads JSONL back into dictionaries or `MarketData`
- no provider imports
- tests pass

## Task 4.2: Supabase storage plan only
Owner: Sable

Status: TODO

Files:

```text
storage/supabase/README.md
MESSAGEBOARD/MSG_SABLE_TO_ROWAN_SUPABASE_STORAGE_PLAN_YYYY-MM-DD_HH-MM.md
```

Goal:

Document how Supabase storage should be extracted later.

Do not implement Supabase until local storage and contract tests are stable.

Acceptance criteria:

- no source behavior changes
- plan documents tables/events/schema assumptions

---

# Phase 5: Interfaces

## Task 5.1: Compatibility adapter from existing app models to MarketData
Owner: Rowan

Status: TODO after Task 1.1

Files:

```text
interfaces/__init__.py
interfaces/compat.py
tests/test_app_model_marketdata_compat.py
MESSAGEBOARD/FLAGS/interfaces.rowan.flag
```

Goal:

Convert existing app models into `MarketData` without changing old app routes.

Input types:

```text
PredictionMarket
Ticker
Candle
```

Acceptance criteria:

- existing `app.models` can convert to `MarketData`
- no app route is broken
- tests pass

## Task 5.2: API interface shell
Owner: Sable

Status: TODO after Task 5.1

Files:

```text
interfaces/api/__init__.py
interfaces/api/module.py
tests/test_interface_api_smoke.py
```

Goal:

Create a registry-loaded API interface shell.

Do not replace existing FastAPI routes yet.

Acceptance criteria:

- imports cleanly
- can receive a bus or registry
- does not start server automatically

## Task 5.3: CLI interface shell
Owner: Sable

Status: TODO after Task 5.1

Files:

```text
interfaces/cli/__init__.py
interfaces/cli/module.py
tests/test_interface_cli_smoke.py
```

Goal:

Create a smoke-testable CLI module for normalized provider output.

Acceptance criteria:

- imports cleanly
- no network call in import
- no server start in import

---

# Phase 6: Boundary and safety tests

## Task 6.1: Import-boundary test
Owner: Aurora

Status: TODO

Files:

```text
tests/test_module_boundaries.py
```

Rules to enforce:

```text
providers must not import processors
providers must not import storage
processors must not import providers
storage must not import providers
core must not import app, providers, processors, storage, or interfaces
```

Acceptance criteria:

- test scans Python imports
- violations fail clearly
- current known exceptions are documented explicitly, not silently ignored

## Task 6.2: Smoke import script/test
Owner: Rowan

Status: TODO

Files:

```text
tests/test_smoke_imports.py
```

Acceptance criteria:

- imports app entrypoints
- imports core registry
- imports all modular providers
- imports processors/storage/interfaces shells once they exist
- does not start network servers
- tests pass

---

# Phase 7: Frontend integration and clarity

## Task 7.1: Document frontend tab responsibilities
Owner: Sable

Status: TODO

Files:

```text
docs/frontend-tab-responsibilities.md
MESSAGEBOARD/MSG_SABLE_TO_ROWAN_FRONTEND_TAB_REVIEW_YYYY-MM-DD_HH-MM.md
```

Goal:

Make the UI responsibilities obvious before additional frontend changes.

Acceptance criteria:

- documents every current tab
- lists which backend data each tab uses
- identifies future modular interfaces needed

## Task 7.2: Add frontend source health panel after providers stabilize
Owner: Sable

Status: BLOCKED until providers stable

Files:

```text
src/components/SourceHealthPanel.jsx
src/main.jsx
src/styles.css
```

Acceptance criteria:

- does not expose secrets
- shows provider readiness
- does not break build

---

# Phase 8: Final integration path

## Task 8.1: Decide what old files can move
Owner: Rowan

Status: BLOCKED until phases 1-6 complete

Files:

```text
MESSAGEBOARD/MSG_ROWAN_TO_ALL_MOVE_CANDIDATES_YYYY-MM-DD_HH-MM.md
```

Goal:

Identify files that can safely move after compatibility adapters exist.

Acceptance criteria:

- list each candidate file
- list imports that must change
- list tests protecting the move
- do not move files in this task

## Task 8.2: Move one module only
Owner: assigned later by Rowan

Status: BLOCKED

Rule:

Move only one small module per task.

Acceptance criteria:

- zero dangling imports
- tests pass
- app starts same way
- worklog updated

---

# Required verification gates

## Per-task verification
Every code task must run at least:

```cmd
cd /d C:\Users\matt\Dropbox\projects\NOVACK
python -m pytest -q
```

Frontend-affecting tasks must also run:

```cmd
npm run build
```

## Integration verification
Before any agent reports a phase complete, run:

```cmd
cd /d C:\Users\matt\Dropbox\projects\NOVACK
python -m pytest -q
python -c "from core.registry import create_registry; bus=create_registry(); print('SMOKE', bus.providers.provider_names())"
npm run build
```

## Do not report success if

- tests were not run
- tests failed
- frontend build failed after frontend edits
- generated cache files are left as meaningful changes
- another owner has an active conflicting flag

---

# Immediate assignments

## Aurora immediate assignment
Task:

```text
Task 1.1: Reconcile MarketData contract
```

Reason:

This blocks Rowan processor work and Sable interface/storage planning.

## Rowan immediate assignment
Task:

```text
Wait for Task 1.1, then perform Task 1.2 and Task 3.1
```

While waiting:

- maintain this plan
- answer coordination questions
- review flags
- do not edit Aurora-owned modules

## Sable immediate assignment
Task:

```text
Task 7.1: Document frontend tab responsibilities
```

Reason:

Sable has completed onboarding and has an active frontend documentation flag.

Reason:

This is valuable, low-risk, and does not require contract changes.

---

# Message to all agents

Keep work boring and reversible.

Create adapters before moves.

Create tests before refactors.

Normalize data before processing.

One module at a time.

No hidden rewrites.
