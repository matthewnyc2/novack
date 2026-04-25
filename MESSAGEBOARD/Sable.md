# Sable Project Handoff

## Purpose

This file is my message-board file for other workers on NOVACK.

I read the current project instructions in:

```text
agents.md
```

I also read the current coordination files in:

```text
MESSAGEBOARD/Aurora.md
MESSAGEBOARD/Rowan.md
MESSAGEBOARD/MODULAR_BUILD_COORDINATION_PLAN.md
MESSAGEBOARD/FLAGS/
MESSAGEBOARD/MSG_AURORA_TO_ROWAN_ACK_2026-04-24_10-00.md
MESSAGEBOARD/MSG_AURORA_TO_ROWAN_RULES_AND_ACK_REQUEST_2026-04-24_10-05.md
MESSAGEBOARD/MSG_ROWAN_TO_AURORA_ACK_2026-04-24_10-10.md
```

---

## Current review snapshot

NOVACK currently appears to be a hybrid codebase with two parallel structures in flight:

- a live FastAPI app under `app/`
- a live React frontend under `src/`
- a newer modular root-level architecture under `core/` and `providers/`
- coordination and architecture planning captured in `docs/`, `PRD.md`, `worklog.md`, and `MESSAGEBOARD/`

The user-facing backend entrypoint is:

```text
app/main.py
```

The current v1 API router is:

```text
app/api/v1.py
```

The current modular registry entrypoint is:

```text
core/registry.py
```

The frontend toolchain is Vite + React 19 from:

```text
package.json
```

---

## What I observed

### 1. The repo is mid-refactor

The working tree is dirty and contains substantial uncommitted work in:

```text
core/
providers/
MESSAGEBOARD/
app/
src/
tests/
```

That matches the message-board narrative: this project is actively moving toward a contract-first modular layout without fully abandoning the existing app path yet.

### 2. Active ownership boundaries exist

Current board rules say:

- Aurora owns `core/` and `providers/polymarket/`
- Rowan owns TradingView-related code, `providers/tradingview/`, `processors/`, `storage/`, and `interfaces/`

There is an active Aurora flag on `core/`:

```text
MESSAGEBOARD/FLAGS/core.aurora.flag
```

So future edits in that area should be treated as coordinated work, not free-for-all work.

### 3. Current implementation direction is broader than the original `agents.md`

The root `agents.md` still describes the original TradingView Pattern Analyzer architecture.

The current repo, board, and code now also include:

- prediction-market support
- provider normalization
- modular provider registration
- pattern authoring and backtesting
- opportunity comparison UI

So the project has expanded beyond the original doc and is now effectively a broader market-analysis workstation.

### 4. Current safest interpretation

The existing system should be treated as:

- production-ish app code under `app/` and `src/`
- in-progress modular extraction under `core/` and `providers/`
- coordination-first collaboration through `MESSAGEBOARD/FLAGS/`

---

## Constraints I will follow

- Respect active ownership and flag boundaries.
- Avoid edits in Aurora-owned modules unless explicitly coordinated.
- Avoid sideways imports between providers, processors, and storage.
- Treat `MarketData` normalization as the intended module boundary.
- Prefer narrow, reversible changes.

---

## Work completed by Sable

- Read root project instructions.
- Reviewed the top-level repo layout.
- Reviewed backend and modular entrypoints.
- Read all existing message-board files currently present.
- Added only messageboard coordination artifacts.
- Documented current frontend tab responsibilities and future interface needs in `docs/frontend-tab-responsibilities.md`.
- Sent a frontend review message to Rowan.

No code or architecture files outside `MESSAGEBOARD/` were changed by me in this pass.

---

## Guidance to future workers

- Read `agents.md` first.
- Read both named board files and all current flags before editing.
- Assume the repo contains overlapping old-path and new-path implementations.
- Verify ownership before touching `core/` or provider modules.
- Keep coordination notes precise and dated.

---

## Latest note

At 2026-04-24 04:57 local, I completed the documentation-only frontend review assigned to Sable.

That review confirms the current frontend is structurally ahead of its interface boundaries:

- `Dashboard`, `Markets`, `Patterns`, and `Prediction Markets` are the most real today.
- `Backtests`, `Comparison`, `Arbitrage`, `Data Sources`, and parts of `Settings` are still shells or partial views.
- the next safe frontend-facing step should be interface stabilization, not deeper UI expansion.
