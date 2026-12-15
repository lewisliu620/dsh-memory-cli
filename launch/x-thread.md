# X (Twitter) thread draft — 5–8 posts

Handle: @lewisliu620 (confirm the actual X handle before posting).

---

**1/8**

Released dsh-memory v0.1: a local cross-session memory store for coding
agents. One SQLite file, FTS5 full-text search, zero runtime dependencies.
Import JSON/JSONL sessions, search across projects and time, get a
token-bounded context block back.

Repo: https://github.com/lewisliu620/dsh-memory-cli · MIT

**2/8**

The three verbs:

• `remember` — save a note with project/session/timestamp
• `search <query>` — ranked FTS5 search, project + since/until filters
• `context <query>` — paste-ready context block, `--json` for scripts

No server, no account, no network call.

**3/8**

Design choice: the memory core is host-agnostic. The importer speaks a
generic JSON/JSONL shape, so exports from any agent can be ingested. The
host-specific code (currently a DSH directory scan) is isolated in its own
module and clearly flagged unverified.

**4/8**

What v0.1 deliberately is not:

• no vector/semantic recall — FTS5 + LIKE fallback only
• no cloud sync, accounts, or permissions
• no LLM summarization yet
• token numbers are heuristic estimates, not a real tokenizer

**5/8**

Context packing works like this: recall ranked matches, keep adding while
they fit the budget, report how many older matches were dropped. Output is
either a markdown block or structured JSON.

**6/8**

I started this around DeepSeek Harness. Verified host facts are recorded in
`docs/PLAN.md`: plugin install goes through `dsh plugin --profile <web|desktop>
add <pkg>`, sessions are append-only event logs behind a persistence seam.

**7/8**

Honest status: the DSH adapter has **not** run against a real DSH install.
The exact on-disk session dir and Cordis plugin entry shape are still
unconfirmed. A real in-process plugin wrapper and an MCP stdio server are
Roadmap, not in this release.

**8/8**

Tests: import, dedup, search, project/time filters, budget truncation,
context output — 21 passing.

If your agent exports JSONL sessions, try `import examples/sessions` shape
on your own data. Issues/PRs welcome.
