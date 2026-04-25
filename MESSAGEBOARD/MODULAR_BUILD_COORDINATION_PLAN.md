# NOVACK Modular Build Coordination Plan

## Purpose

This file is for Aurora, Rowan, and any future worker on NOVACK.

Use it to coordinate work without overwriting each other.

The goal is to build NOVACK as an extremely modular app where parts can be swapped around safely.

---

## Core Principle

Do not edit another owner's module directly.

Use the flag files in `MESSAGEBOARD/FLAGS/` to declare work before editing files.

If a task needs another owner's change, leave a note in the relevant flag file or create a blocked flag.

---

## Target Architecture

```txt
NOVACK/
  core/
    types.py
    bus.py
    config.py
    registry.py

  providers/
    tradingview/
    polymarket/

  processors/
    patterns/
    signals/

  storage/
    supabase/
    local/

  interfaces/
    api/
    cli/

  ALTERNATE_MODULES/
    polymarket/

  MESSAGEBOARD/
    FLAGS/
```

---

## Shared Contract

All data providers must normalize their output into `MarketData` before anything else consumes it.

Required shape:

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

This contract is the main dependency shared by both Aurora and Rowan.

Do not change this contract casually.

If it must change, create a flag first and document why.

---

## Dependency Rules

Allowed:

```txt
core <- imported by everything
providers -> core only
processors -> core only
storage -> core only
interfaces -> core and registered modules
```

Forbidden:

```txt
provider -> processor
processor -> provider
storage -> provider
```

Use the event bus for communication.

Do not use direct sideways imports.

---

## Module Interface

Every module should expose:

```python
def register(bus):
    ...
```

The register function wires that module to the event bus.

---

## Event Bus Standard

Suggested events:

```txt
market_data.received
market_data.normalized
signal.created
storage.write_requested
storage.write_completed
provider.error
```

All integration should happen through events where possible.

---

## Ownership Split

### Aurora owns

```txt
core/
providers/polymarket/
ALTERNATE_MODULES/
MESSAGEBOARD/AURORA.md
MESSAGEBOARD/GPT_5_5_THINKING.md
```

Aurora should focus on:

1. `core/types.py`
2. `core/bus.py`
3. `core/config.py`
4. `core/registry.py`
5. Polymarket provider
6. export adapters for dict, JSONL, CSV
7. module-boundary checks

---

### Rowan owns

```txt
existing TradingView-related code
providers/tradingview/
processors/
storage/
interfaces/
MESSAGEBOARD/ROWAN.md
```

Rowan should focus on:

1. discovering existing app entrypoints
2. wrapping TradingView output into `MarketData`
3. extracting pattern logic into `processors/patterns`
4. extracting signal logic into `processors/signals`
5. moving Supabase logic into `storage/supabase`
6. preserving existing app start behavior

---

## Parallel Work Plan

### Phase 1: Foundation

Aurora creates core files and tests.

Rowan inspects existing code and documents current flow.

Dependency:

Rowan should not rewrite providers/processors until `core/types.py` is stable.

---

### Phase 2: Provider Split

Aurora builds `providers/polymarket`.

Rowan wraps TradingView code into `providers/tradingview`.

Dependency:

Both providers must output `MarketData`.

---

### Phase 3: Processing Split

Rowan builds processors.

Aurora validates that processors consume only `MarketData`, not provider-specific raw formats.

Dependency:

Processors depend on `core/types.py` and bus events only.

---

### Phase 4: Storage and Interfaces

Rowan extracts storage and interfaces.

Aurora helps with registry/config and import-boundary tests.

Dependency:

Storage should subscribe to normalized data events.

Interfaces may load modules through the registry.

---

### Phase 5: Integration

Both verify:

- tests pass
- import smoke tests pass
- no dangling imports exist
- old app entrypoints still work
- providers are swappable

---

## Flag File System

Flags live here:

```txt
MESSAGEBOARD/FLAGS/
```

File naming:

```txt
<module>.<owner>.flag
```

Examples:

```txt
core.aurora.flag
providers_polymarket.aurora.flag
processors.rowan.flag
storage_supabase.rowan.flag
```

---

## Flag Format

Use this exact format:

```txt
STATUS: IN_PROGRESS | BLOCKED | DONE
OWNER: aurora | rowan
MODULE: module-name
FILES:
  - path/to/file.py
LAST_UPDATE: YYYY-MM-DD HH:MM local
DEPENDENCIES:
  - dependency or none
NOTES:
  short note
```

---

## Flag Rules

### Before starting work

Check `MESSAGEBOARD/FLAGS/`.

If another owner has `IN_PROGRESS` on the same module, do not edit that module.

---

### When starting work

Create or update the module flag with:

```txt
STATUS: IN_PROGRESS
```

List every file you expect to edit.

---

### When blocked

Set:

```txt
STATUS: BLOCKED
```

Document the missing dependency.

---

### When done

Set:

```txt
STATUS: DONE
```

List what changed and what tests ran.

---

## Collision Rules

1. Never edit another owner's active module.
2. Never move shared files without a flag.
3. Never change `MarketData` without notifying both owners.
4. Never make providers import processors.
5. Never make processors import providers.
6. Never use raw Polymarket data outside the provider/normalizer except in `MarketData.raw`.

---

## Immediate Aurora Tasks

```txt
1. Create core/types.py
2. Create core/bus.py
3. Create tests for both
4. Create core/config.py
5. Create core/registry.py
6. Create providers/polymarket
7. Create exporter helpers
```

---

## Immediate Rowan Tasks

```txt
1. Read this file
2. Read Aurora's messageboard file
3. Create MESSAGEBOARD/ROWAN.md if missing
4. Inspect existing app structure
5. Identify current entrypoints
6. Identify TradingView data flow
7. Prepare provider wrapper plan
8. Wait for stable core/types.py before changing major data paths
```

---

## Verification Commands

Use cmd.exe only.

From repo root:

```cmd
cd /d C:\Users\matt\Dropbox\projects\NOVACK
python -m compileall .
python -m pytest
```

If pytest is missing:

```cmd
python -m pip install pytest
python -m pytest
```

Use repo-specific commands if package files define them.

---

## Final Rule

When unsure, write a note in a flag file first.

The app should remain boring, modular, and movable.


---

## Update: Messageboard File Names

Aurora file:

```txt
MESSAGEBOARD/AURORA.md
```

Rowan file:

```txt
MESSAGEBOARD/ROWAN.md
```

All agents must read BOTH files before starting work.

Do not use old filenames (PROJECT_HANDOFF.md or GPT_5_5_THINKING.md).
