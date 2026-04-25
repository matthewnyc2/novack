from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from threading import Lock

from app.core.config import get_config
from app.models.patterns import Pattern, PatternCreate, PatternUpdate


class PatternStore:
    def __init__(self, db_path: str | None = None) -> None:
        self.db_path = Path(db_path or get_config().pattern_db_path)
        if not self.db_path.is_absolute():
            self.db_path = Path.cwd() / self.db_path
        self._lock = Lock()
        self._ensure_database()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _ensure_database(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS saved_patterns (
                    id TEXT PRIMARY KEY,
                    payload TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            connection.execute("""
                CREATE TABLE IF NOT EXISTS pattern_matches (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pattern_id TEXT NOT NULL,
                    symbol TEXT NOT NULL,
                    interval TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            connection.execute("""
                CREATE TABLE IF NOT EXISTS backtest_runs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pattern_id TEXT NOT NULL,
                    symbol TEXT NOT NULL,
                    interval TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

    @staticmethod
    def _to_pattern(row: sqlite3.Row) -> Pattern:
        return Pattern(**json.loads(row["payload"]))

    def list(self) -> list[Pattern]:
        with self._lock, self._connect() as connection:
            rows = connection.execute(
                "SELECT payload FROM saved_patterns ORDER BY created_at ASC"
            ).fetchall()
        return [self._to_pattern(row) for row in rows]

    def get(self, pattern_id: str) -> Pattern | None:
        with self._lock, self._connect() as connection:
            row = connection.execute(
                "SELECT payload FROM saved_patterns WHERE id = ?",
                (pattern_id,),
            ).fetchone()
        return self._to_pattern(row) if row else None

    def create(self, payload: PatternCreate) -> Pattern:
        pattern = Pattern(**payload.model_dump())
        now = pattern.created_at.isoformat()
        data = pattern.model_dump_json()
        with self._lock, self._connect() as connection:
            connection.execute(
                "INSERT INTO saved_patterns (id, payload, created_at, updated_at) VALUES (?, ?, ?, ?)",
                (pattern.id, data, now, pattern.updated_at.isoformat()),
            )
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
        with self._lock, self._connect() as connection:
            connection.execute(
                "UPDATE saved_patterns SET payload = ?, updated_at = ? WHERE id = ?",
                (pattern.model_dump_json(), pattern.updated_at.isoformat(), pattern_id),
            )
        return pattern

    def delete(self, pattern_id: str) -> bool:
        with self._lock, self._connect() as connection:
            cursor = connection.execute(
                "DELETE FROM saved_patterns WHERE id = ?",
                (pattern_id,),
            )
        return cursor.rowcount > 0

    def clear(self) -> None:
        with self._lock, self._connect() as connection:
            connection.execute("DELETE FROM saved_patterns")
            connection.execute("DELETE FROM pattern_matches")
            connection.execute("DELETE FROM backtest_runs")


pattern_store = PatternStore()

# Persistence helpers for generated artifacts.
def save_pattern_match(pattern_id: str, symbol: str, interval: str, payload: str) -> None:
    now = datetime.now(UTC).isoformat()
    with pattern_store._lock, pattern_store._connect() as connection:  # noqa: SLF001
        connection.execute(
            "INSERT INTO pattern_matches (pattern_id, symbol, interval, payload, created_at) VALUES (?, ?, ?, ?, ?)",
            (pattern_id, symbol.upper(), interval, payload, now),
        )


def save_backtest_run(pattern_id: str, symbol: str, interval: str, payload: str) -> None:
    now = datetime.now(UTC).isoformat()
    with pattern_store._lock, pattern_store._connect() as connection:  # noqa: SLF001
        connection.execute(
            "INSERT INTO backtest_runs (pattern_id, symbol, interval, payload, created_at) VALUES (?, ?, ?, ?, ?)",
            (pattern_id, symbol.upper(), interval, payload, now),
        )
