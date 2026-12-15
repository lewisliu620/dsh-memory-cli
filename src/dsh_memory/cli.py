"""Command-line interface for dsh-memory."""

from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Optional

from . import __version__
from .context import build_context, format_bullet
from .importer import iter_path
from .search import search
from .store import MemoryRecord, MemoryStore

DEFAULT_DB = os.environ.get(
    "DSH_MEMORY_DB",
    os.path.join(os.path.expanduser("~"), ".local", "share", "dsh-memory", "memory.db"),
)


def _build_store(args: argparse.Namespace) -> MemoryStore:
    return MemoryStore(args.db)


def _record_to_dict(r: MemoryRecord) -> dict:
    return {
        "id": r.id,
        "role": r.role,
        "content": r.content,
        "project": r.project,
        "session_id": r.session_id,
        "source_file": r.source_file,
        "seq": r.seq,
        "ts": r.ts,
        "score": r.score,
    }


def cmd_remember(args: argparse.Namespace) -> int:
    store = _build_store(args)
    text = args.text if args.text is not None else " ".join(args.words)
    added, reason = store.add_memory(
        content=text,
        role=args.role,
        project=args.project,
        session_id=args.session,
        source_file=args.source,
        ts=args.time,
    )
    if args.json:
        print(json.dumps({"added": added, "reason": reason}, ensure_ascii=False))
    elif added:
        print("remembered.")
    else:
        print(f"skipped ({reason}).")
    store.close()
    return 0 if added or reason in ("duplicate", "empty") else 1


def cmd_import(args: argparse.Namespace) -> int:
    store = _build_store(args)
    imported = duplicates = empty = 0
    files: set[str] = set()
    for source_file, record in iter_path(args.path):
        files.add(source_file)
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
    result = {
        "imported": imported,
        "duplicates": duplicates,
        "empty": empty,
        "files": len(files),
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(
            f"imported {imported} | duplicates {duplicates} | skipped empty {empty} "
            f"| files {len(files)}"
        )
    store.close()
    return 0


def cmd_search(args: argparse.Namespace) -> int:
    store = _build_store(args)
    records = search(
        store,
        args.query,
        project=args.project,
        since=args.since,
        until=args.until,
        limit=args.limit,
    )
    if args.json:
        print(json.dumps([_record_to_dict(r) for r in records], ensure_ascii=False, indent=2))
    else:
        if not records:
            print("(no matches)")
        for r in records:
            print(format_bullet(r))
    store.close()
    return 0


def cmd_context(args: argparse.Namespace) -> int:
    store = _build_store(args)
    result = build_context(
        store,
        args.query,
        max_tokens=args.max_tokens,
        project=args.project,
        since=args.since,
        until=args.until,
        limit=args.limit,
    )
    if args.json:
        print(
            json.dumps(
                {
                    "query": result.query,
                    "estimated_tokens": result.estimated_tokens,
                    "omitted": result.omitted,
                    "records": [_record_to_dict(r) for r in result.records],
                    "text": result.text,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print(result.text)
    store.close()
    return 0


def cmd_stats(args: argparse.Namespace) -> int:
    store = _build_store(args)
    total = store.count()
    projects = store.conn.execute(
        "SELECT COALESCE(project, 'general') AS p, COUNT(*) AS n "
        "FROM memories GROUP BY p ORDER BY n DESC"
    ).fetchall()
    earliest = store.conn.execute("SELECT MIN(ts) AS t FROM memories").fetchone()["t"]
    latest = store.conn.execute("SELECT MAX(ts) AS t FROM memories").fetchone()["t"]
    result = {
        "total": total,
        "projects": [{"project": r["p"], "count": r["n"]} for r in projects],
        "earliest": earliest,
        "latest": latest,
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"memories: {total}")
        print(f"range: {earliest or '-'} -> {latest or '-'}")
        for r in projects:
            print(f"  {r['p']}: {r['n']}")
    store.close()
    return 0


def cmd_dsh_import(args: argparse.Namespace) -> int:
    from .adapter_dsh import import_dsh_profile

    store = _build_store(args)
    result = import_dsh_profile(store, root=args.root, discover=not args.root)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(
            f"dsh adapter: imported {result['imported']} | duplicates {result['duplicates']} "
            f"| empty {result['empty']} | files {result['files']}"
        )
        print("NOTE: DSH adapter is not yet verified against a real DSH runtime.")
    store.close()
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dsh-memory",
        description="Decoupled local cross-session memory for coding agents (SQLite FTS5).",
    )
    parser.add_argument("--db", default=DEFAULT_DB, help="SQLite DB path (env DSH_MEMORY_DB)")
    parser.add_argument("--version", action="version", version=f"dsh-memory {__version__}")

    sub = parser.add_subparsers(dest="command", required=True)

    p_remember = sub.add_parser("remember", help="store a single note")
    p_remember.add_argument("words", nargs="*", help="note text (positional)")
    p_remember.add_argument("--text", help="note text (alternative to positional)")
    p_remember.add_argument("--role", default="note")
    p_remember.add_argument("--project")
    p_remember.add_argument("--session", dest="session")
    p_remember.add_argument("--time", help="ISO-8601 timestamp (default: now)")
    p_remember.add_argument("--source")
    p_remember.add_argument("--json", action="store_true")
    p_remember.set_defaults(func=cmd_remember)

    p_import = sub.add_parser("import", help="import a JSON/JSONL file or directory")
    p_import.add_argument("path")
    p_import.add_argument("--json", action="store_true")
    p_import.set_defaults(func=cmd_import)

    p_search = sub.add_parser("search", help="full-text search memories")
    p_search.add_argument("query")
    p_search.add_argument("--project")
    p_search.add_argument("--since", help="YYYY-MM-DD or ISO-8601 lower bound")
    p_search.add_argument("--until", help="YYYY-MM-DD or ISO-8601 upper bound")
    p_search.add_argument("--limit", type=int, default=20)
    p_search.add_argument("--json", action="store_true")
    p_search.set_defaults(func=cmd_search)

    p_context = sub.add_parser("context", help="assemble a prompt-ready context block")
    p_context.add_argument("query")
    p_context.add_argument("--max-tokens", type=int, default=400)
    p_context.add_argument("--project")
    p_context.add_argument("--since")
    p_context.add_argument("--until")
    p_context.add_argument("--limit", type=int, default=20)
    p_context.add_argument("--json", action="store_true")
    p_context.set_defaults(func=cmd_context)

    p_stats = sub.add_parser("stats", help="show store statistics")
    p_stats.add_argument("--json", action="store_true")
    p_stats.set_defaults(func=cmd_stats)

    p_dsh = sub.add_parser("dsh-import", help="[unverified] read DSH-like JSON/JSONL exports")
    p_dsh.add_argument("--root", help="session directory to scan (default: discover candidates)")
    p_dsh.add_argument("--json", action="store_true")
    p_dsh.set_defaults(func=cmd_dsh_import)

    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
