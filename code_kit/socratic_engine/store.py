"""Saved conversations and an append-only record of what happened.

SQLite keeps the example self-contained. The same two tables and the same version check work in PostgreSQL.
"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timedelta, timezone

from .engine import Assessment

SCHEMA = """
CREATE TABLE IF NOT EXISTS assessments (
    site TEXT NOT NULL, activity TEXT NOT NULL, student TEXT NOT NULL,
    version INTEGER NOT NULL, state TEXT NOT NULL, updated TEXT NOT NULL,
    PRIMARY KEY (site, activity, student)
);
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY, at TEXT NOT NULL,
    site TEXT NOT NULL, activity TEXT NOT NULL, student TEXT NOT NULL,
    kind TEXT NOT NULL, detail TEXT NOT NULL
);
"""
Key = tuple[str, str, str]  # site, activity, student


class Conflict(Exception):
    """Someone else saved this conversation first. Load it again and retry."""


class Store:
    def __init__(self, path: str = ":memory:"):
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.executescript(SCHEMA)

    def load(self, key: Key) -> tuple[Assessment | None, int]:
        row = self.db.execute("SELECT state, version FROM assessments WHERE site=? AND activity=? AND student=?", key).fetchone()
        return (Assessment.model_validate_json(row[0]), row[1]) if row else (None, 0)

    def save(self, key: Key, state: Assessment, version: int, kind: str, detail: dict) -> None:
        """Save the state and its event together, or neither. `version` is the version that was loaded."""
        now = datetime.now(timezone.utc).isoformat()
        with self.db:
            if version == 0:
                done = self.db.execute("INSERT OR IGNORE INTO assessments VALUES (?,?,?,1,?,?)", (*key, state.model_dump_json(), now))
            else:
                done = self.db.execute(
                    "UPDATE assessments SET version=version+1, state=?, updated=? WHERE site=? AND activity=? AND student=? AND version=?",
                    (state.model_dump_json(), now, *key, version))
            if done.rowcount != 1:
                raise Conflict
            self.db.execute("INSERT INTO events (at, site, activity, student, kind, detail) VALUES (?,?,?,?,?,?)",
                            (now, *key, kind, json.dumps(detail)))

    def events(self, key: Key) -> list[tuple[str, dict]]:
        rows = self.db.execute("SELECT kind, detail FROM events WHERE site=? AND activity=? AND student=? ORDER BY id", key)
        return [(kind, json.loads(detail)) for kind, detail in rows]

    def delete_older_than(self, days: int) -> int:
        """Retention: remove conversations and their events once they have not changed for this many days."""
        limit = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
        with self.db:
            self.db.execute("DELETE FROM events WHERE (site, activity, student) IN "
                            "(SELECT site, activity, student FROM assessments WHERE updated < ?)", (limit,))
            return self.db.execute("DELETE FROM assessments WHERE updated < ?", (limit,)).rowcount
