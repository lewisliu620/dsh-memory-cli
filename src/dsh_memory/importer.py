"""Generic JSON / JSONL session importer.

The importer is deliberately host-agnostic. It understands two broad shapes:

1. **Generic message objects**::

       {"role": "user", "content": "...", "timestamp": "2026-12-01T10:00:00Z",
        "session_id": "sess-1", "project": "demo"}

2. **DSH-style event envelopes** (best-effort, observed from public docs;
   *not yet verified against a real DSH install*)::

       {"type": "user/message", "seq": 12, "time": "2026-12-01T10:00:00Z",
        "data": {"content": "..."}, "session": "sess-1", "cwd": "demo"}

A top-level JSON document may wrap records as ``{"messages": [...]}``,
``{"events": [...]}`` or be a bare array.
"""

from __future__ import annotations

import json
import os
from typing import Any, Iterator, Optional

ROLE_PREFIX_MAP = {
    "user": "user",
    "assistant": "assistant",
    "system": "system",
    "tool": "tool",
    "command": "command",
    "subagent": "subagent",
}

TEXT_KEYS = ("content", "text", "message", "body", "prompt", "summary")
TIME_KEYS = ("time", "timestamp", "ts", "created_at", "date")
SESSION_KEYS = ("session_id", "sessionId", "session", "conversation_id")
PROJECT_KEYS = ("project", "cwd", "workspace", "workdir")
SEQ_KEYS = ("seq", "step", "index", "turn")


def _blocks_to_text(content: Any) -> str:
    """Flatten Anthropic/OpenAI-style block lists into plain text."""
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict):
                parts.append(
                    _blocks_to_text(
                        block.get("text")
                        or block.get("content")
                        or block.get("message")
                        or ""
                    )
                )
        return "\n".join(p for p in parts if p)
    if isinstance(content, dict):
        return _blocks_to_text(
            content.get("text") or content.get("content") or content.get("message") or ""
        )
    return str(content)


def _first_mapping(d: dict[str, Any], keys: tuple[str, ...]) -> Optional[str]:
    for key in keys:
        value = d.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


def _extract_role(record: dict[str, Any]) -> str:
    role = record.get("role")
    if isinstance(role, str) and role.strip():
        return role.strip()
    event_type = record.get("type")
    if isinstance(event_type, str) and event_type:
        prefix = event_type.split("/", 1)[0].strip().lower()
        return ROLE_PREFIX_MAP.get(prefix, "note")
    return "note"


def _extract_content(record: dict[str, Any]) -> str:
    for key in TEXT_KEYS:
        value = record.get(key)
        if value not in (None, "", []):
            return _blocks_to_text(value)
    data = record.get("data")
    if isinstance(data, dict):
        for key in TEXT_KEYS:
            value = data.get(key)
            if value not in (None, "", []):
                return _blocks_to_text(value)
        # Tool-call style: arguments + name
        name = data.get("name") or data.get("tool")
        args = data.get("arguments") or data.get("args") or data.get("input")
        if name or args:
            return _blocks_to_text(f"{name or ''} {args or ''}".strip())
    return ""


def extract_record(record: dict[str, Any]) -> Optional[dict[str, Any]]:
    """Normalize one raw record into a memory dict; ``None`` if unusable."""
    if not isinstance(record, dict):
        return None
    content = _extract_content(record)
    if not content or not content.strip():
        return None

    data = record.get("data") if isinstance(record.get("data"), dict) else {}
    project = _first_mapping(record, PROJECT_KEYS) or (
        _first_mapping(data, PROJECT_KEYS) if isinstance(data, dict) else None
    )
    session_id = _first_mapping(record, SESSION_KEYS) or (
        _first_mapping(data, SESSION_KEYS) if isinstance(data, dict) else None
    )
    ts = _first_mapping(record, TIME_KEYS) or (
        _first_mapping(data, TIME_KEYS) if isinstance(data, dict) else None
    )
    seq: Optional[int] = None
    for key in SEQ_KEYS:
        if key in record and isinstance(record[key], int):
            seq = record[key]
            break

    return {
        "role": _extract_role(record),
        "content": content,
        "project": project,
        "session_id": session_id,
        "ts": ts,
        "seq": seq,
    }


def _doc_meta(doc: dict[str, Any]) -> dict[str, Optional[str]]:
    """Pull session-level metadata a wrapper document may declare once."""
    meta: dict[str, Optional[str]] = {}
    session = doc.get("session")
    if isinstance(session, dict):
        meta["project"] = _first_mapping(session, PROJECT_KEYS)
        meta["session_id"] = _first_mapping(session, SESSION_KEYS)
        if not meta["session_id"] and isinstance(session.get("id"), str):
            meta["session_id"] = session["id"].strip() or None
    meta["project"] = meta.get("project") or _first_mapping(doc, PROJECT_KEYS)
    meta["session_id"] = meta.get("session_id") or _first_mapping(doc, SESSION_KEYS)
    return meta


def _iter_json_document(doc: Any) -> Iterator[dict[str, Any]]:
    if isinstance(doc, list):
        for item in doc:
            if isinstance(item, dict):
                yield item
        return
    if isinstance(doc, dict):
        for wrapper in ("messages", "events", "records", "items"):
            value = doc.get(wrapper)
            if isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        yield item
                return
        # A bare single record
        yield doc


def iter_file(path: str) -> Iterator[dict[str, Any]]:
    """Yield normalized memory records from one ``.json`` / ``.jsonl`` file."""
    with open(path, "r", encoding="utf-8") as fh:
        text = fh.read()
    if not text.strip():
        return

    if path.lower().endswith(".jsonl"):
        for line in text.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            normalized = extract_record(record)
            if normalized:
                yield normalized
        return

    try:
        doc = json.loads(text)
    except json.JSONDecodeError:
        return

    meta = _doc_meta(doc) if isinstance(doc, dict) else {}
    for record in _iter_json_document(doc):
        normalized = extract_record(record)
        if not normalized:
            continue
        # Fill missing fields from document-level session metadata.
        if not normalized["project"] and meta.get("project"):
            normalized["project"] = meta["project"]
        if not normalized["session_id"] and meta.get("session_id"):
            normalized["session_id"] = meta["session_id"]
        yield normalized


def iter_path(path: str) -> Iterator[tuple[str, dict[str, Any]]]:
    """Walk a file or directory; yield ``(source_file, record)`` pairs."""
    if os.path.isfile(path):
        if path.lower().endswith((".json", ".jsonl")):
            for record in iter_file(path):
                yield path, record
        return

    for root, _dirs, files in os.walk(path):
        for name in sorted(files):
            if name.lower().endswith((".json", ".jsonl")):
                full = os.path.join(root, name)
                for record in iter_file(full):
                    yield full, record
