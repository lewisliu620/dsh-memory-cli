"""Assemble a compact, prompt-ready context block from recalled memories."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .search import search
from .store import MemoryRecord, MemoryStore
from .tokenize import estimate_tokens


@dataclass
class ContextResult:
    query: str
    records: list[MemoryRecord] = field(default_factory=list)
    omitted: int = 0
    estimated_tokens: int = 0
    text: str = ""


def _date(ts: str) -> str:
    return ts[:10] if ts else "unknown"


def format_bullet(record: MemoryRecord) -> str:
    scope = record.project or "general"
    return f"- [{scope}] ({_date(record.ts)} · {record.role}) {record.content}"


def build_context(
    store: MemoryStore,
    query: str,
    *,
    max_tokens: int = 400,
    project: Optional[str] = None,
    since: Optional[str] = None,
    until: Optional[str] = None,
    limit: int = 20,
) -> ContextResult:
    """Pack recalled memories into a token-bounded context block.

    Memories are taken in ranked order and added while they fit the budget.
    The token number is a heuristic estimate (see ``tokenize``), not a real
    model token count.
    """
    results = search(
        store,
        query,
        project=project,
        since=since,
        until=until,
        limit=limit,
    )

    selected: list[MemoryRecord] = []
    omitted = 0
    used = 0
    header = f"# Recalled memory for: {query.strip() or '(no query)'}"

    for record in results:
        line = format_bullet(record)
        line_tokens = estimate_tokens(line)
        if selected and used + line_tokens > max_tokens:
            omitted += 1
            continue
        selected.append(record)
        used += line_tokens

    body = "\n".join(format_bullet(r) for r in selected)
    footer_parts = [f"_Estimated ~{used} tokens (heuristic estimate)._"]
    if omitted:
        footer_parts.append(f" {omitted} older match(es) omitted by the token budget.")
    footer = "".join(footer_parts)

    text = header + "\n" + (body or "- (no matching memory)") + "\n" + footer
    return ContextResult(
        query=query,
        records=selected,
        omitted=omitted,
        estimated_tokens=used,
        text=text,
    )
