from __future__ import annotations

import csv
import io
import json
from collections.abc import Iterable
from typing import Any

from core.types import MarketData, ProviderResult


def records_to_dict(records: Iterable[MarketData]) -> list[dict[str, Any]]:
    return [record.to_dict() for record in records]


def result_to_dict(result: ProviderResult) -> dict[str, Any]:
    return result.to_dict()


def records_to_jsonl(records: Iterable[MarketData]) -> str:
    return "\n".join(json.dumps(record.to_dict(), sort_keys=True) for record in records)


def records_to_csv(records: Iterable[MarketData]) -> str:
    rows = [record.to_dict() for record in records]
    fieldnames = ["provider", "kind", "symbol", "market_id", "title", "timestamp", "url", "related_symbols", "values", "metadata"]
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        serialized = dict(row)
        serialized["related_symbols"] = json.dumps(serialized.get("related_symbols", []), sort_keys=True)
        serialized["values"] = json.dumps(serialized.get("values", {}), sort_keys=True)
        serialized["metadata"] = json.dumps(serialized.get("metadata", {}), sort_keys=True)
        writer.writerow(serialized)
    return buffer.getvalue()
