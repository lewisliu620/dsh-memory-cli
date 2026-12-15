# dsh-memory

**Local-first cross-session memory for coding agents** — a zero-dependency
CLI + SQLite FTS5 store that imports your JSON/JSONL session history, searches
it across projects and time, and hands back a compact, budget-bounded context
block you can paste into any agent prompt.

> **DSH status notice:** dsh-memory's core is host-agnostic and works today
> with any JSON/JSONL export. The DeepSeek Harness (DSH) adapter is a
> read-only, best-effort directory scan and is **not yet verified against a
> real DSH runtime**. It is not published as a DSH plugin, and no DSH
> compatibility is claimed until that verification happens. See
> [`docs/PLAN.md`](docs/PLAN.md) §3 for what is and is not confirmed.

![License](https://img.shields.io/badge/License-MIT-blue.svg)
![PRs Welcome](https://img.shields.io/badge/PRs-Welcome-brightgreen.svg)
![Python](https://img.shields.io/badge/Python-%3E%3D3.10-4A90E2.svg)
![Runtime deps](https://img.shields.io/badge/runtime%20dependencies-none-7ED321.svg)

<!-- Repository: lewisliu620/dsh-memory-cli · Python module: dsh_memory · CLI: dsh-memory.
     Star/download counts are intentionally left out until the repo is public;
     do not invent numbers. -->

[![Terminal demo](docs/assets/demo.png)](docs/assets/demo.svg)

<sub>Demo rendered from real CLI output against a temporary database; regenerate
with `make assets` (see [Screenshots / demos](#screenshots--demos)).</sub>

## 30-second Quickstart

Requires Python ≥ 3.10. No `pip install` is needed to run from a checkout:

```bash
# From the repository root
export PYTHONPATH=src

# 1. Import the bundled example sessions (JSON + JSONL)
python3 -m dsh_memory import examples/sessions

# 2. Full-text search
python3 -m dsh_memory search kitchenware

# 3. Get a prompt-ready context block (token-budget bounded)
python3 -m dsh_memory context "pricing rule" --max-tokens 120

# 4. Store a note by hand
python3 -m dsh_memory remember "Prefer zero-dependency stdlib tools" --project demo

# 5. Inspect the store
python3 -m dsh_memory stats
```

A convenience wrapper is also available:

```bash
./bin/dsh-memory search kitchenware
```

Database location: `~/.local/share/dsh-memory/memory.db` (override with
`--db` or the `DSH_MEMORY_DB` environment variable).

## Why this exists

Coding agents forget everything between sessions. Existing memory setups often
tie you to one host's internal services, one cloud account, or a heavy
dependency tree. dsh-memory keeps the memory store **local and portable**:

- one SQLite file, FTS5 full-text index, no external service;
- generic JSON/JSONL import, so exports from any agent can be ingested;
- structured `--json` output that scripts, MCP servers, or other tools can
  wrap later;
- the host adapter lives in its own module so an unverified integration can
  never masquerade as the core.

## Commands

| Command | Purpose | Key options |
|---|---|---|
| `remember` | Store a single note | `--role`, `--project`, `--session`, `--time`, `--source` |
| `import <path>` | Import a `.json`/`.jsonl` file or a directory (recursive) | `--json` |
| `search <query>` | Ranked full-text search (bm25, LIKE fallback) | `--project`, `--since`, `--until`, `--limit`, `--json` |
| `context <query>` | Assemble a compact, budget-bounded context block | `--max-tokens`, `--project`, `--since`, `--until`, `--limit`, `--json` |
| `stats` | Counts, per-project breakdown, time range | `--json` |
| `dsh-import` | **[unverified]** scan DSH-like candidate directories | `--root`, `--json` |

Filtering examples:

```bash
python3 -m dsh_memory search pricing --project shopee-thai-store --since 2026-12-01
python3 -m dsh_memory context "voiceover tone" --until 2026-12-10 --max-tokens 200
```

`context --json` returns a structured payload (`records`, `estimated_tokens`,
`omitted`, `text`) that an MCP server or script can consume without parsing
human output.

## DSH (DeepSeek Harness) integration

### Verified host facts (2026-12-15)

- Official repo: [`deepseek-ai/deepseek-harness`](https://github.com/deepseek-ai/deepseek-harness);
  CLI npm package [`@deepseek-ai/dsh`](https://www.npmjs.com/package/@deepseek-ai/dsh).
- Plugin install pattern observed in community plugins:
  `dsh plugin --profile web add <npm-package | github:owner/repo | tarball-url>`
  (profile may be `web` or `desktop`; some packages take a `-w` flag).
- Plugins declare an `engines.dsh` range in `package.json`, list mount rows in
  `cordis.yml` / `cordis.patch.yml`, and tag their repo with the `dsh-plugin`
  GitHub topic.
- Sessions are appended-only event logs; official backends are JSONL and
  SQLite persistence behind the `ctx.sessionPersistence` seam.

### What dsh-memory does today with DSH

`dsh-import` scans candidate local directories for JSON/JSONL files and imports
any records it can parse. It **does not call any DSH internal service**.
The exact default session directory for a plain `dsh web` install and the
exact Cordis plugin entry shape are still unconfirmed (see `docs/PLAN.md` §3),
so an in-process DSH plugin wrapper is tracked in the Roadmap and must be
validated on a real DSH install before being listed as installable via
`dsh plugin ...`.

## Comparison

Numbers below are architectural facts about this repository; benchmark-style
performance claims are not made. Token counts produced by dsh-memory are
heuristic estimates, not model tokenizer output.

| | Raw session logs | Host-bound memory plugin | **dsh-memory** |
|---|---|---|---|
| Storage | Plain files, ad-hoc grep | Host database/service | Local SQLite + FTS5 |
| Runtime dependencies | — | Host SDK / framework | None (Python stdlib) |
| Offline / local-first | Yes, but unstructured | Often tied to host | Yes, single file |
| Portable across agents | No | No | Yes (generic JSON/JSONL import) |
| Project + time filters | Manual | Host-dependent | Built in |
| Token-bounded context | Manual | Host-dependent | Built in, labeled estimate |
| Host coupling | Low data, high friction | High | Core decoupled; adapter isolated |

## Project layout

```
src/dsh_memory/    # core package (store, importer, search, context, cli, adapter)
examples/sessions/ # bundled JSON + JSONL fixtures
scripts/           # demo.sh (live flow) and render_demo.py (asset generator)
tests/             # pytest suite
launch/            # release messaging drafts (Show HN, X, CN posts, targets, calendar)
docs/PLAN.md       # ecosystem verification record, boundary, risks
docs/assets/       # generated demo.svg / demo.png
```

## Roadmap

- [ ] Real-machine validation against a local `dsh web` install; pin session
      directory and envelope fields; publish a compatibility matrix.
- [ ] TypeScript/Cordis plugin wrapper following the observed manifest shape.
- [ ] MCP stdio server wrapping the existing CLI/core.
- [ ] Optional embedding backend behind a stable recall interface.
- [ ] Memory consolidation / summarization (LLM-assisted, opt-in).
- [ ] Cloud sync, accounts, team permissions (postponed until local core is stable).

## Screenshots / demos

The committed assets are generated, not hand-drawn:

- `docs/assets/demo.png` — terminal-style rendering of a real CLI run.
- `docs/assets/demo.svg` — vector version of the same transcript.

Reproduce either the live flow or the assets:

```bash
make demo    # run the end-to-end flow against a throwaway database
make assets  # regenerate demo.svg and demo.png from real CLI output
```

The demo script (`scripts/demo.sh`) uses a `mktemp` database and removes it on
exit; no `.db` is written into the repository. Every transcript line in the
images comes from a real CLI execution — there are no placeholder screenshots.

> Packaging note: the unscoped npm name `dsh-memory` is already taken on the
> public registry (checked 2026-12-15). If an npm package is published later,
> use a scoped name such as `@lewisliu620/dsh-memory-cli`; do not assume the
> unscoped name is available.

## Contributing

Issues and PRs are welcome. Keep the core dependency-free; new adapter code
must stay behind its own module and carry the same verification notice where
it touches a host runtime.

```bash
make test    # equivalent to PYTHONPATH=src python3 -m pytest tests/ -q
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for conventions and the PR checklist.

## License

MIT, Copyright (c) 2026 Lewis. See [LICENSE](LICENSE).
