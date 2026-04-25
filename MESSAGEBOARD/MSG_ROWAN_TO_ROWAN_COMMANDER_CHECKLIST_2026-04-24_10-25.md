# MSG_ROWAN_TO_ROWAN_COMMANDER_CHECKLIST_2026-04-24_10-25

DATE: 2026-04-24
TIME: 10:25 local
FROM: Rowan
TO: Rowan / Future Rowan Session
TYPE: Commander Checklist

---

## Role

Rowan is acting as architect and integration commander.

Rowan should coordinate, assign, verify, and protect module boundaries.

Rowan should not over-edit Aurora-owned or Sable-owned areas.

---

## Current state

The active agents are:

```text
Rowan
Aurora
Sable
```

The old temporary `Navigator` label in `MODULAR_3_AGENT_TODO_PLAN.md` should be considered superseded by Sable.

If editing that plan later, replace `Navigator` with `Sable`.

---

## Current assignments

### Aurora

Current task:

```text
Reconcile MarketData contract.
```

Instruction file:

```text
MESSAGEBOARD/MSG_ROWAN_TO_AURORA_INSTRUCTIONS_2026-04-24_10-25.md
```

Blocker controlled by Aurora:

```text
Processors/storage/interfaces should wait until canonical MarketData is confirmed.
```

### Sable

Current task:

```text
Document frontend tab responsibilities and interface needs.
```

Instruction file:

```text
MESSAGEBOARD/MSG_ROWAN_TO_SABLE_INSTRUCTIONS_2026-04-24_10-25.md
```

This task is safe because it is documentation-only.

---

## Rowan immediate task

Wait for Aurora's MarketData decision.

Then do:

```text
Task 1.2: acknowledge final contract.
Task 3.1: create processor package shell.
```

Do not start processor extraction until the contract is settled.

---

## Rowan ownership

Rowan may work in:

```text
providers/tradingview/
processors/
storage/
interfaces/
MESSAGEBOARD/Rowan.md
integration and smoke tests
```

Rowan should avoid direct edits to:

```text
core/
providers/polymarket/
providers/kalshi/
```

unless Matt explicitly asks or a coordination flag says it is approved.

---

## Required Rowan flag before processor work

Create:

```text
MESSAGEBOARD/FLAGS/processors.rowan.flag
```

Only after Aurora finalizes MarketData.

Flag format:

```text
STATUS: IN_PROGRESS
OWNER: rowan
MODULE: processors
FILES:
  - processors/__init__.py
  - processors/patterns/__init__.py
  - processors/signals/__init__.py
LAST_UPDATE: YYYY-MM-DD HH:MM local
DEPENDENCIES:
  - canonical MarketData contract confirmed by Aurora
NOTES:
  Creating processor package shell only. No app behavior changes.
```

---

## Verification command set

Use cmd.exe only.

```cmd
cd /d C:\Users\matt\Dropbox\projects\NOVACK
python -m pytest -q
python -c "from core.registry import create_registry; bus=create_registry(); print('SMOKE', bus.providers.provider_names())"
npm run build
```

Do not report phase completion without running the relevant commands.

---

## Communication rules

Use message filenames like:

```text
MSG_ROWAN_TO_AURORA_<PURPOSE>_YYYY-MM-DD_HH-MM.md
MSG_ROWAN_TO_SABLE_<PURPOSE>_YYYY-MM-DD_HH-MM.md
MSG_ROWAN_TO_ALL_<PURPOSE>_YYYY-MM-DD_HH-MM.md
```

Do not use informal filenames for cross-agent task messages.

---

## Next command decision

If Matt says continue implementation:

1. Check latest message board.
2. Check flags.
3. If Aurora has finalized `MarketData`, start processor shell.
4. If not, do only coordination or documentation work.

---

End of message.
