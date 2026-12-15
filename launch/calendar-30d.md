# 30-day launch calendar

Day 0 = repository publish day. All public posts must reflect the verified
state: decoupled core shipped, DSH adapter unverified, no invented traction
numbers.

## Week 1 — land the release

| Day | Action |
|---|---|
| 0 | Push repo; verify `README.md`, `LICENSE`, tests pass locally; add GitHub topics (`dsh-plugin`, `deepseek-harness`, `agent-memory`, `local-first`). |
| 0 | Post Show HN (`launch/show-hn.md`); pin the self-reply clarifying scope. |
| 1 | Post the X thread (`launch/x-thread.md`); reply to every first-wave reply within 24h. |
| 2 | Post the Chinese version (`launch/cn-post.md`) to V2EX / 掘金 / 即刻 as appropriate. |
| 3 | Triage incoming issues; label `bug` / `question` / `enhancement`; fix small reproducible bugs. |
| 4 | Record the terminal demo GIF into `docs/assets/`; reference it in the README. |
| 5 | Close out Week 1: list open issues, note any exporter shape users asked for. |
| 6 | Buffer day: catch up on replies, no new promotion. |

## Week 2 — prove the adapter on a real machine

| Day | Action |
|---|---|
| 7 | Install `@deepseek-ai/dsh` locally; confirm version and where session files land on disk. |
| 8 | Validate `dsh-import` against a real DSH session export; record observed path and envelope fields in `docs/PLAN.md`. |
| 9 | Fix parser gaps found with real data; add regression fixtures; extend tests. |
| 10 | Publish a compatibility note: tested DSH version, session format, what works, what does not. |
| 11 | Submit to target awesome lists only after the note is accurate (`launch/awesome-targets.md` 3–4). |
| 12 | Write a short comparison/usage post: generic JSONL exporter → dsh-memory → context block. |
| 13 | Buffer / issue triage. |

## Week 3 — wrapper layer

| Day | Action |
|---|---|
| 14 | Draft MCP stdio server wrapping the existing core (`remember`/`search`/`context` as tools). |
| 15 | Test MCP server with a local client; document config snippet in README. |
| 16 | Prototype the Cordis/TS plugin shell against the observed manifest shape; keep it behind a clear "experimental" label. |
| 17 | Submit to the DSH Discussions channel only if the adapter is verified (target 5). |
| 18 | Address top community requests from issues. |
| 19 | Update Roadmap status; cut a v0.2-rc tag if the wrapper is stable enough. |
| 20 | Buffer / release prep. |

## Week 4 — stabilize and measure

| Day | Action |
|---|---|
| 21 | Add optional embedding backend behind a recall interface; keep FTS5 as default. |
| 22 | Benchmark recall on the bundled fixtures + a real export; publish numbers with methodology and sample size. |
| 23 | Review onboarding: fresh clone → Quickstart works without reading PLAN.md. |
| 24 | Second community post: what changed since v0.1, honest numbers only. |
| 25 | Sweep documentation: flags, env vars, exit codes, error cases. |
| 26 | Close stale issues; mark answered questions as resolved. |
| 27 | Prepare v0.2 changelog; check npm name scope if publishing a package. |
| 28 | Security pass: local file paths, imported payloads, no network by default. |
| 29 | Retrospective: what users actually imported, top exporter shapes, next milestone. |
| 30 | Buffer; schedule the next release. |

## Standing rules

- Never quote a star/download count that was not checked on the day you post.
- Keep "DSH adapter unverified" visible until real-machine validation is done.
- Every benchmark must state data size, hardware/version, and whether numbers are estimates.
- No cloud sync, account, or permission feature ships before the local core is stable.
