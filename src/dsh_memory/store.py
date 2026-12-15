"""SQLite + FTS5 persistence layer for dsh-memory.

Schema
------
``memories`` holds one row per imported/remembered memory note. A standalone
FTS5 table ``memories_fts`` mirrors the searchable columns with ``rowid`` equal
to ``memories.id``. Dedup is based on a content hash over the normalized
record identity.
"""

from __future__ import annotations

import hashlib
import os
import re
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional

SCHEMA = """
CREATE TABLE IF NOT EXISTS memories (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    role         TEXT NOT NULL DEFAULT 'note',
    content      TEXT NOT NULL,
    project      TEXT,
    session_id   TEXT,
    source_file  TEXT,
    seq          INTEGER,
    ts           TEXT NOT NULL,            -- ISO-8601 UTC
    created_at   TEXT NOT NULL,
    dedup_hash   TEXT NOT NULL UNIQUE
);
CREATE VIRTUAL TABLE IF NOT EXISTS memories_fts USING fts5(
    content,
    role,
    project,
    session_id
);
"""

_WS_RE = re.compile(r"\s+")


def _normalize(text: str) -> str:
    return _WS_RE.sub(" ", text).strip()


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _coerce_ts(value: Optional[str]) -> str:
    """Return a normalized ISO-8601 UTC timestamp; fall back to now."""
    if not value:
        return _now_iso()
    raw = str(value).strip()
    if not raw:
        return _now_iso()
    # Accept trailing Z; otherwise keep the string but try to parse.
    try:
        candidate = raw.replace("Z", "+00:00")
        dt = datetime.fromisoformat(candidate)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).isoformat(timespec="seconds")
    except ValueError:
        return raw


def _dedup_hash(role: str, project: str, session_id: str, seq: Optional[int], content: str) -> str:
    normalized = _normalize(content)
    payload = "\x1f".join(
        [role or "note", project or "", session_id or "", str(seq if seq is not None else ""), normalized]
    )
    return hashlib.sha1(payload.encode("utf-8")).hexdigest()


@dataclass
class MemoryRecord:
    id: int
    role: str
    content: str
    project: Optional[str]
    session_id: Optional[str]
    source_file: Optional[str]
    seq: Optional[int]
    ts: str
    score: Optional[float] = None


class MemoryStore:
    def __init__(self, db_path: str):
        self.db_path = db_path
        parent = os.path.dirname(os.path.abspath(db_path))
        os.makedirs(parent, exist_ok=True)
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.executescript(SCHEMA)
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def __enter__(self) -> "MemoryStore":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    def add_memory(
        self,
        *,
        content: str,
        role: str = "note",
        project: Optional[str] = None,
        session_id: Optional[str] = None,
        source_file: Optional[str] = None,
        seq: Optional[int] = None,
        ts: Optional[str] = None,
    ) -> tuple[bool, str]:
        """Insert one memory. Returns ``(added, reason)``.

        ``reason`` is ``"inserted"``, ``"duplicate"`` or ``"empty"``.
        """
        normalized = _normalize(content)
        if not normalized:
            return False, "empty"

        ts_iso = _coerce_ts(ts)
        project = (project or "").strip() or None
        session_id = (session_id or "").strip() or None
        role = (role or "note").strip() or "note"
        dedup = _dedup_hash(role, project or "", session_id or "", seq, normalized)

        try:
            cur = self.conn.execute(
                """
                INSERT INTO memories
                    (role, content, project, session_id, source_file, seq, ts, created_at, dedup_hash)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (role, normalized, project, session_id, source_file, seq, ts_iso, _now_iso(), dedup),
            )
        except sqlite3.IntegrityError:
            return False, "duplicate"

        rowid = cur.lastrowid
        self.conn.execute(
            "INSERT INTO memories_fts (rowid, content, role, project, session_id) VALUES (?, ?, ?, ?, ?)",
            (rowid, normalized, role, project, session_id),
        )
        self.conn.commit()
        return True, "inserted"

    def count(self) -> int:
        return self.conn.execute("SELECT COUNT(*) AS n FROM memories").fetchone()["n"]

    def all_records(self) -> list[MemoryRecord]:
        rows = self.conn.execute(
            "SELECT * FROM memories ORDER BY ts ASC, id ASC"
        ).fetchall()
        return [self._record(r) for r in rows]

    @staticmethod
    def _record(row: sqlite3.Row) -> MemoryRecord:
        return MemoryRecord(
            id=row["id"],
            role=row["role"],
            content=row["content"],
            project=row["project"],
            session_id=row["session_id"],
            source_file=row["source_file"],
            seq=row["seq"],
            ts=row["ts"],
        )
