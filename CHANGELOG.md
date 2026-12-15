# Changelog

All notable changes to `dsh-memory` are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); this project does
not yet adhere to a strict SemVer policy because it is pre-1.0.

## [0.1.0] — 2026-12-15

### Added

- Decoupled, local-first memory core built on Python standard library only
  (no runtime dependencies).
- SQLite storage with an FTS5 full-text index; bm25 ranking plus a LIKE
  substring fallback for weak tokenization.
- CLI `dsh-memory` (Python module `dsh_memory`) with commands:
  - `remember` — store a note with optional role, project, session, timestamp;
  - `import <path>` — recursive `.json` / `.jsonl` file or directory import;
  - `search <query>` — ranked search with project and `since`/`until` filters;
  - `context <query>` — token-budget-bounded context block, with `--json`;
  - `stats` — counts, per-project breakdown, time range;
  - `dsh-import` — read-only, **unverified** DSH-like directory scan.
- Content-hash dedup; duplicate and empty-record handling.
- Generic JSON/JSONL importer: plain message objects, DSH-style event
  envelopes (best-effort), `messages`/`events`/`records`/`items` wrappers,
  bare arrays, block-list content flattening, tool-call name + arguments.
- Heuristic token estimate used only as a packing guard; every estimate is
  labeled as such in output.
- Example fixtures (`examples/sessions/alpha.jsonl`, `beta.json`) and a
  generator script (`examples/make_examples.py`).
- pytest suite covering import, dedup, search, filters, budget truncation,
  context output, importer edge cases, store edge cases, and CLI behavior.
- `Makefile` (`make test`, `make demo`, `make assets`, `make clean`) and
  GitHub Actions CI running `make test` on Python 3.12.
- Reproducible demo assets generated from real CLI output:
  `docs/assets/demo.svg`, `docs/assets/demo.png` (`scripts/render_demo.py`);
  throwaway-database flow in `scripts/demo.sh`.
- Documentation: English README, ecosystem verification record
  (`docs/PLAN.md`), Chinese delivery notes, and `launch/` messaging drafts.
- MIT license, issue templates, pull request template, contribution guide.

### Known limitations

- The DSH (DeepSeek Harness) adapter has **not** been verified against a
  real DSH runtime. The exact default session directory and Cordis plugin
  entry shape remain unconfirmed; no DSH compatibility is claimed.
- No vector/semantic recall in v0.1 — FTS5 plus LIKE only.
- Token counts are heuristic estimates, not a real model tokenizer.
- No cloud sync, accounts, permissions, or LLM-assisted consolidation yet.
- The unscoped npm name `dsh-memory` is already taken on the public registry
  (checked 2026-12-15); a future npm release must use a scoped package name.

[0.1.0]: https://github.com/lewisliu620/dsh-memory-cli/releases/tag/v0.1.0
