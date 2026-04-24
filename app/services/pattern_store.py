from __future__ import annotations

from datetime import UTC, datetime

from app.models.patterns import Pattern, PatternCreate, PatternUpdate


class PatternStore:
    def __init__(self) -> None:
        self._patterns: dict[str, Pattern] = {}

    def list(self) -> list[Pattern]:
        return sorted(self._patterns.values(), key=lambda item: item.created_at)

    def get(self, pattern_id: str) -> Pattern | None:
        return self._patterns.get(pattern_id)

    def create(self, payload: PatternCreate) -> Pattern:
        pattern = Pattern(**payload.model_dump())
        self._patterns[pattern.id] = pattern
        return pattern

    def update(self, pattern_id: str, payload: PatternUpdate) -> Pattern | None:
        current = self.get(pattern_id)
        if current is None:
            return None
        data = current.model_dump()
        updates = payload.model_dump(exclude_unset=True)
        data.update(updates)
        data["updated_at"] = datetime.now(UTC)
        pattern = Pattern(**data)
        self._patterns[pattern_id] = pattern
        return pattern

    def delete(self, pattern_id: str) -> bool:
        return self._patterns.pop(pattern_id, None) is not None


pattern_store = PatternStore()
