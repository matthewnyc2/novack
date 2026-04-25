from __future__ import annotations

import json
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any, Protocol


class SerializableSnapshot(Protocol):
    def to_dict(self) -> dict[str, object]: ...


def append_odds_snapshots(path: str | Path, snapshots: Iterable[SerializableSnapshot]) -> int:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with target.open("a", encoding="utf-8") as handle:
        for snapshot in snapshots:
            handle.write(json.dumps(snapshot.to_dict(), sort_keys=True))
            handle.write("\n")
            count += 1
    return count


def iter_odds_snapshot_dicts(path: str | Path) -> Iterator[dict[str, Any]]:
    source = Path(path)
    if not source.exists():
        return
    with source.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                payload = json.loads(stripped)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid odds snapshot JSONL at line {line_number}: {exc.msg}") from exc
            if not isinstance(payload, dict):
                raise ValueError(f"Invalid odds snapshot JSONL at line {line_number}: expected object")
            yield payload


def read_odds_snapshot_dicts(path: str | Path) -> list[dict[str, Any]]:
    return list(iter_odds_snapshot_dicts(path))
