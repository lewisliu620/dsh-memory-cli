"""Full-text search + filters over the memory store."""

from __future__ import annotations

import re
from typing import Optional

from .store import MemoryRecord, MemoryStore

_TOKEN_RE = re.compile(r'[^\s"]+')


def _build_match(query: str) -> str:
    """Quote each token for FTS5 so punctuation cannot break the MATCH expr."""
    tokens = _TOKEN_RE.findall(query or "")
    quoted = []
    for token in tokens:
        escaped = token.replace('"', '""')
        quoted.append(f'"{escaped}"')
    return " ".join(quoted)


def search(
    store: MemoryStore,
    query: str,
    *,
    project: Optional[str] = None,
    since: Optional[str] = None,
    until: Optional[str] = None,
    limit: int = 20,
) -> list[MemoryRecord]:
    """Return ranked memories.

    Ranking: FTS5 ``bm25`` when there are matchable tokens; newer records
    break ties. An empty query falls back to a recency-ordered LIKE scan.
    """
    filters: list[str] = []
    params: list[object] = []

    if project:
        filters.append("m.project = ?")
        params.append(project)
    if since:
        filters.append("m.ts >= ?")
        params.append(since)
    if until:
        filters.append("m.ts <= ?")
        params.append(until)

    match_expr = _build_match(query)
    rows = []

    if match_expr:
        where = ["memories_fts MATCH ?", *filters]
        params.insert(0, match_expr)
        sql = (
            "SELECT m.*, bm25(memories_fts) AS rank "
            "FROM memories_fts f JOIN memories m ON m.id = f.rowid "
            "WHERE " + " AND ".join(where) + " "
            "ORDER BY rank ASC, m.ts DESC LIMIT ?"
        )
        params.append(limit)
        try:
            rows = store.conn.execute(sql, params).fetchall()
        except Exception:
            rows = []

    if not rows:
        # Fallback: substring scan (also covers CJK where FTS5 tokenization
        # is weak), newest first.
        like_filters: list[str] = []
        like_params: list[object] = []
        if project:
            like_filters.append("m.project = ?")
            like_params.append(project)
        if since:
            like_filters.append("m.ts >= ?")
            like_params.append(since)
        if until:
            like_filters.append("m.ts <= ?")
            like_params.append(until)
        if query and query.strip():
            like_filters.append("m.content LIKE ?")
            like_params.append(f"%{query.strip()}%")
        where = ("WHERE " + " AND ".join(like_filters)) if like_filters else ""
        sql = (
            "SELECT m.*, CAST(NULL AS REAL) AS rank FROM memories m "
            f"{where} ORDER BY m.ts DESC, m.id DESC LIMIT ?"
        )
        like_params.append(limit)
        rows = store.conn.execute(sql, like_params).fetchall()

    records: list[MemoryRecord] = []
    for row in rows:
        record = MemoryStore._record(row)
        record.score = row["rank"] if "rank" in row.keys() else None
        records.append(record)
    return records
