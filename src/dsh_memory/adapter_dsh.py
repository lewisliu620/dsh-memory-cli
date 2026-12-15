"""Best-effort DSH (DeepSeek Harness) adapter.

STATUS: **NOT YET VERIFIED AGAINST A REAL DSH RUNTIME.**

What is publicly observable (see ``docs/PLAN.md`` for sources fetched on
2026-12-15):

- DSH ships a `SessionPersistence` abstract seam exposed as
  ``ctx.sessionPersistence`` with ``create/open/stat/list`` and per-session
  handles exposing ``read/append/flush/close`` (official docs:
  ``docs/subsystems/persistence.md`` in ``deepseek-ai/deepseek-harness``).
- The shipped JSONL backend ``@deepseek-ai/dsh-session-persistence-jsonl``
  writes an append-only per-session log; a SQLite backend also exists.
- Event envelopes carry ``type``, ``seq``, ``time``, ``data`` and optional
  ``ignorable`` / ``surfaceOp`` / ``sourceEventSeqs`` fields.

What we could **not** confirm from public docs alone:

- The exact default on-disk session directory for a plain ``dsh web`` install.
- The exact Cordis plugin entry/export shape a memory plugin must implement
  to hook the session stream live.

This adapter therefore only *reads* generic JSON/JSONL files from candidate
directories; it does not call any DSH internal service. A real in-process
Cordis plugin wrapper is tracked in the Roadmap and must be validated on a
DSH install before being claimed as compatible.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from .importer import iter_path
from .store import MemoryStore


def candidate_session_dirs() -> list[str]:
    """Return plausible DSH session directories that exist on disk.

    The list is conservative; none of these paths are asserted to be the
    official default for ``dsh web``.
    """
    home = Path.home()
    candidates = [
        os.environ.get("DSH_SESSION_ROOT", ""),
        str(home / ".dsh" / "sessions"),
        str(home / ".dsh"),
        str(home / ".dsh-tui" / "sessions"),
        str(home / ".local" / "share" / "dsh"),
    ]
    seen: list[str] = []
    for candidate in candidates:
        if candidate and os.path.isdir(candidate) and candidate not in seen:
            seen.append(candidate)
    return seen


def import_dsh_profile(
    store: MemoryStore,
    root: Optional[str] = None,
    *,
    discover: bool = True,
) -> dict[str, int]:
    """Import JSON/JSONL session exports from DSH candidate directories.

    Returns counts: ``imported``, ``duplicates``, ``empty``, ``files``.
    """
    roots: list[str] = []
    if root:
        roots.append(root)
    elif discover:
        roots.extend(candidate_session_dirs())

    imported = duplicates = empty = 0
    files_seen: set[str] = set()
    for base in roots:
        if not os.path.exists(base):
            continue
        for source_file, record in iter_path(base):
            files_seen.add(source_file)
            added, reason = store.add_memory(
                role=record["role"],
                content=record["content"],
                project=record["project"],
                session_id=record["session_id"],
                source_file=source_file,
                seq=record["seq"],
                ts=record["ts"],
            )
            if added:
                imported += 1
            elif reason == "duplicate":
                duplicates += 1
            else:
                empty += 1
    return {
        "imported": imported,
        "duplicates": duplicates,
        "empty": empty,
        "files": len(files_seen),
    }
