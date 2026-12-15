# dsh-memory — Plan & Ecosystem Verification

**Access date for every source below: 2026-12-15.** All GitHub star/fork numbers
were read from the repository page as displayed on that date; they were not
independently audited and must not be quoted as current figures later without
re-checking.

## 1. Positioning

dsh-memory is a **decoupled, local-first cross-session memory store** for coding
agents. The core does not depend on any host runtime: it ingests generic
JSON/JSONL session exports, stores them in a local SQLite database with an FTS5
full-text index, and exposes a CLI (`remember` / `search` / `context`) plus a
structured JSON output path that any agent, MCP client, or script can call.

The DeepSeek Harness (DSH) surface is a **best-effort adapter only**. It reads
JSON/JSONL files from candidate session directories and is explicitly marked
*not yet verified against a real DSH runtime* (see §5).

### Honest market note

The original brief assumed the DSH memory category was unserved. Verification
showed otherwise: the npm registry already lists many DSH memory packages
(e.g. `dsh-memory`, `@jipika/dsh-memory`, `@tr1v3r/dsh-ltm`,
`dsh-memory-palace`, `dsh-prime-memory`, `@lmzhen/dsh-memory`,
`dsh-memory-chain-plugin`; search performed 2026-12-15 against
`https://registry.npmjs.org/-/v1/search?text=deepseek+harness+memory`). The
dshfind directory also has a dedicated "Memory & Context" category. Our MVP
differentiator is therefore **not** "the first DSH memory plugin" but:

- zero runtime dependencies (Python stdlib only, no npm install to try the CLI);
- host-agnostic: works with any JSON/JSONL export, not only DSH internals;
- explicit separation between the portable core and the unverified host
  adapter, so no compatibility claim is made ahead of real-machine testing.

## 2. Verified ecosystem facts

### 2.1 Official repository & CLI

| Item | Verified fact | Source URL (fetched 2026-12-15) |
|---|---|---|
| Repo | `deepseek-ai/deepseek-harness`, public, MIT, TypeScript/pnpm, Cordis-based "everything is a plugin" architecture. Page displayed **295.1k stars / 37.1k forks** (unaudited snapshot). | https://github.com/deepseek-ai/deepseek-harness |
| npm CLI | `@deepseek-ai/dsh` published on npm; dist-tags: `latest 0.3.0-rc.2`, `alpha 0.3.0-alpha.1`; bin `dsh`; description "dsh CLI: profile boot, plugin management, and the browser UI alias". | https://registry.npmjs.org/@deepseek-ai/dsh |
| Quick start (official README) | `npx @deepseek-ai/dsh web` starts the Web UI at `http://127.0.0.1:3080`; source checkout: `pnpm install && pnpm run build && pnpm dsh web`. Developer preview; compatibility-breaking changes expected. | https://github.com/deepseek-ai/deepseek-harness |
| Session format | Current finalized/released format is **V4**; released at tag `dsh-v0.2.0-rc.2`. Envelope fields: `type`, `seq`, `time`, `data`, optional `ignorable`, `surfaceOp`, `sourceEventSeqs`. Surface events produce model history; log-only events do not. | https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/master/docs/session-format-status.md ; https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/master/docs/persistence-catalog.md |
| Persistence seam | Abstract service `ctx.sessionPersistence` (`create`/`open`/`stat`/`list`); per-session `SessionHandle` with `read`/`append`/`flush`/`close`. Shipped backends: `@deepseek-ai/dsh-session-persistence-jsonl` (append-only JSONL; checksummed Zstandard frames by default or raw lines) and `@deepseek-ai/dsh-session-persistence-sqlite`. | https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/master/docs/subsystems/persistence.md |

### 2.2 Community starting repositories

| Repo | Observed on 2026-12-15 | Install entry observed in README | Source URL |
|---|---|---|---|
| `bowenliang123/dsh-context` | Context insight/management plugin; Apache-2.0; page displayed **5.8k stars / 280 forks**; npm package `dsh-context`; TypeScript, tsdown, vitest. | `dsh plugin --profile web add dsh-context`; update `dsh plugin --profile web update dsh-context@latest`; also installable via the in-app *Add plugin* wizard. | https://github.com/bowenliang123/dsh-context |
| `xmanrui/dsh-im` | IM channel connector (Feishu/WeChat/DingTalk/WeCom/QQ/Slack/Telegram/Discord/WhatsApp…); MIT; page displayed **4.1k stars / 445 forks**; full package name `@xmanrui/dsh-im`. | Desktop: `dsh plugin --profile desktop add -w @xmanrui/dsh-im`; Web: `dsh plugin --profile web add -w @xmanrui/dsh-im`; restart required. | https://github.com/xmanrui/dsh-im |
| `ccch1mneyyy/dsh-TUI` | Terminal UI plugin; MIT; page displayed **9.0k stars / 428 forks**; React/Ink; also ships a standalone TUI install. | npm global install `@deepseek-ai/dsh @deepseek-harness-tui/dsh-tui`, then `dsh-tui`; in-TUI plugin install `/plugin install <repo|pkg>`. | https://github.com/ccch1mneyyy/dsh-TUI |
| `dsh-market/dsh-market` | In-harness plugin marketplace; MIT; page displayed **14.7k stars / 581 forks**. | App: *Plugins → Add plugin* → type `dshmarket`; CLI: `dsh plugin --profile web add dshmarket`; GitHub source: `add github:dsh-market/dsh-market` or a release tarball URL. | https://github.com/dsh-market/dsh-market |

### 2.3 Plugin manifest & packaging (observed from public files)

Evidence: `https://raw.githubusercontent.com/bowenliang123/dsh-context/main/package.json`
and `https://raw.githubusercontent.com/ccch1mneyyy/dsh-TUI/main/cordis.yml`
(fetched 2026-12-15).

- `package.json` fields observed:
  - `engines.node` and a custom **`engines.dsh`** compatibility range
    (e.g. `>=0.2.0-rc.2 || >=0.2.1-rc.2 || >=0.2.2-rc.1 || >=0.3.0-rc.1`);
  - `main` / `types` / `exports` pointing at built `lib/index.js`;
  - peer dependencies on `@deepseek-ai/cordis`, `@deepseek-ai/dsh-session`
    and UI primitives (optional where appropriate);
  - a custom **`dsh`** block: `bundle.patch` path, `client.inject` list,
    `compatibility.dshReleases` matrix.
- Plugin mount configuration: `cordis.yml` / `cordis.patch.yml` lists rows
  with `id`, `name` (package subpath), optional `inject` service list and
  `config`; session persistence backend row carries a configurable `root`.
- Discovery topics on GitHub: `dsh-plugin`, `deepseek-harness`, `cordis-plugin`,
  `dsh` (per official README and community repo topic lists).
- Plugin install commands observed: `dsh plugin --profile <web|desktop> add
  <npm-pkg | github:owner/repo | tarball-url>`, with `-w` flag in some
  packages; most web plugins go live after a refresh, some require restart.

### 2.4 Session storage conclusion

- The harness keeps an append-only event log per session; the durable backend
  is pluggable (JSONL or SQLite official backends). Header metadata
  (format version, cwd, lineage) travels separately from the event log.
- Event types relevant to a memory store include `user/message`,
  `assistant/message`, `system/message`, `tool/call`, `command/run`,
  `assistant/attempt`, `subagent/descriptor`, `team/task` (full catalog in
  the persistence-catalog doc).
- **On-disk default directory for a plain `dsh web` install was not stated in
  the public docs we read.** The JSONL backend root is configurable; the TUI
  example sets `~/.dsh-tui/sessions`. Our adapter therefore scans candidate
  directories but never asserts one of them is the official default.

## 3. What could NOT be confirmed (do not claim otherwise)

1. The exact Cordis plugin entry/export shape a memory plugin must implement to
   hook the live session stream (constructor signature, service names, event
   namespaces for incoming messages).
2. The official default on-disk session directory for `dsh web` / Desktop.
3. Whether a third-party plugin can read the persisted session log directly,
   or must go through the host projection/session service.
4. Any DSH version our adapter is compatible with. The adapter parses generic
   JSON/JSONL only; it has not run against a real DSH install.
5. Performance benchmarks, user counts, or star trends beyond the page
   snapshots in §2.

## 4. MVP boundary

### In scope (this repository, v0.1.0)

- Import generic JSON and JSONL session files/directories; best-effort parse
  of DSH-style envelopes (`type`/`time`/`data`) and generic message objects.
- SQLite + FTS5 full-text search with bm25 ranking and a LIKE fallback.
- CLI: `remember`, `import`, `search`, `context <query>`, `stats`,
  `dsh-import` (adapter).
- Dedup by content hash; project filter; `since`/`until` time filters;
  token-budget truncation with a clearly labeled heuristic estimate.
- `context` output: a compact, paste-able/ injectable context block, plus
  `--json` structured payload.
- Example fixtures and a generator script; pytest suite covering import,
  dedup, search, filters, budget truncation and context output.
- Optional structured JSON output for future MCP/HTTP wrapping.

### Explicitly out of scope (Roadmap only)

- Cloud sync, accounts, team permissions, encryption.
- Live in-process Cordis plugin that hooks the DSH session stream.
- Vector embeddings / semantic recall (v0.1 uses FTS5 + LIKE only).
- Automatic summarization or memory consolidation by an LLM.

## 5. Architecture

```
examples/sessions/*.json(l) ──┐
manual `remember` notes ─────┼─> importer ─> MemoryStore (SQLite + FTS5)
DSH candidate dirs (adapter) ─┘                    │
                                                   ├─> search (FTS5 bm25 / LIKE fallback)
                                                   └─> context (filters -> budget pack -> text/JSON)
```

- `src/dsh_memory/store.py` — schema, dedup hash, insert/read.
- `src/dsh_memory/importer.py` — generic JSON/JSONL record extraction.
- `src/dsh_memory/search.py` — match building, ranking, filters.
- `src/dsh_memory/context.py` — budget assembly and formatting.
- `src/dsh_memory/tokenize.py` — heuristic token estimate (labeled estimate).
- `src/dsh_memory/adapter_dsh.py` — unverified DSH directory reader.
- `src/dsh_memory/cli.py` — argparse entry point.

Runtime: Python ≥ 3.10, standard library only. SQLite FTS5 required (verified
available: SQLite 3.49.1, FTS5 smoke test passed 2026-12-15).

## 6. Milestones (planning only)

- **Week 1 (done in this MVP):** local CLI + FTS5 + examples + tests; adapter
  read-only and clearly flagged unverified.
- **Week 2:** real-machine DSH validation on a local `dsh web` install; pin
  the actual session directory and envelope fields; record compatibility
  matrix.
- **Week 3:** TypeScript/Cordis plugin wrapper (observable manifest shape
  from §2.3), MCP stdio server wrapping the same core; publish npm after the
  wrapper is verified.
- **Week 4:** optional embedding backends behind a stable interface; memory
  consolidation; sync/account features only after the local core stabilizes.

## 7. Risks

| Risk | Mitigation |
|---|---|
| DSH changes plugin/session internals between rc releases (official README warns of breaking changes). | Core stays host-agnostic; adapter isolated behind one module; compatibility matrix filled only after real-machine tests. |
| FTS5 tokenization weak for CJK. | LIKE fallback retained; CJK-aware tokenization tracked as a follow-up. |
| Token estimate drifts from real model tokenizers. | Every estimate is labeled heuristic; budget uses the estimate only as a packing guard. |
| Memory category already crowded on npm/DSH directories. | Lead with the portable, zero-dep, cross-agent angle; do not claim "first memory plugin". |
| Adapter mistaken for a verified DSH plugin. | README, CLI output and this plan all carry the "待真机验证 / not yet verified" notice. |
