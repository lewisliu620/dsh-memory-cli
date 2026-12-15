# Show HN draft

## Title

Show HN: dsh-memory — local SQLite FTS5 cross-session memory for coding agents (zero deps)

## Post body

Hi HN,

dsh-memory is a small, local-first memory store for coding agents. It imports
generic JSON/JSONL session history, keeps it in a single SQLite file with an
FTS5 full-text index, and exposes three CLI verbs:

- `remember` — store a note with an optional project, session and timestamp;
- `search <query>` — ranked full-text search with project and time filters;
- `context <query>` — a compact, token-budget-bounded context block you can
  paste into a prompt, plus a `--json` payload for scripts or an MCP wrapper.

Why I built it: most agent memory setups tie you to one host's internal
services, a cloud account, or a heavy dependency tree. This one is the
opposite: Python standard library only, one database file, no network calls,
and the importer speaks a generic JSON/JSONL shape rather than one vendor's
internals.

Honest limitations:

- Token counts are a heuristic estimate, not a real model tokenizer.
- There is no vector/semantic recall in v0.1 — FTS5 plus a LIKE fallback.
- I wrote it with DeepSeek Harness (DSH) in mind, but the DSH adapter is a
  read-only directory scan and has **not** been verified against a real DSH
  install. It is not packaged as a DSH plugin yet; the core works standalone
  today regardless.

Tests cover import, dedup, search, filters, budget truncation and context
output. Feedback on the schema, the recall ranking, or what a portable agent
memory format should look like is welcome.

Repo: https://github.com/lewisliu620/dsh-memory-cli
License: MIT
Python: ≥ 3.10, no runtime dependencies

## Author's first comment (self-reply)

Quick clarification on scope: this release is the decoupled core. The DSH
Cordis plugin wrapper, an MCP stdio server, and any embedding backend are
Roadmap items, not included here. I did not want to ship an unverified host
integration under a "DSH plugin" label. If you run a different agent and
have a session export in JSON/JSONL, the importer should be able to take it —
examples and the record shape are in `examples/sessions/` and `docs/PLAN.md`.
