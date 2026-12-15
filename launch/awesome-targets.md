# Awesome / directory targets

All URLs below were checked on **2026-12-15**. Submission methods are recorded
as described by the target; re-check before posting because listing rules
change. Do not submit until the repository is public and the DSH adapter status
is described honestly in the README.

## 1. GitHub topic `dsh-plugin`

- URL: https://github.com/topics/dsh-plugin
- What it is: the official discovery topic referenced in the
  `deepseek-ai/deepseek-harness` README; community plugins tag their repo with
  it (`deepseek-harness`, `cordis-plugin`, `dsh` are related topics observed on
  existing plugins).
- Submission method: push the public repo, then add the repository topics
  `dsh-plugin`, `deepseek-harness`, `cordis-plugin`, `agent-memory` in the
  GitHub repo *About → Topics* settings. No PR needed.
- Note: also add `mcp`, `local-first`, `coding-agent` where relevant.

## 2. dshfind plugin directory — Memory & Context category

- URL: https://dshfind.com/en/plugins/c/memory
- What it is: third-party DSH plugin directory. Its plugins page states repos
  under the `dsh-plugin` GitHub topic are listed automatically ("Tag your own
  repo with it and it shows up here").
- Submission method: carry the `dsh-plugin` topic (see target 1); check the
  category page after publishing. If the directory accepts manual entries,
  follow whatever submission form/issue it lists at that time.
- Caveat: this is a third-party catalog, not an official DSH property.

## 3. e2b-dev/awesome-ai-agents

- URL: https://github.com/e2b-dev/awesome-ai-agents
- What it is: curated list of AI autonomous agents (page showed 31.3k stars
  on 2026-12-15; unaudited snapshot).
- Submission method: fork the repo, edit `README.md` in the appropriate
  section, open a pull request. Read the repository's `CONTRIBUTING`/PR
  template first; lists like this usually require the project to be standalone
  and useful on its own.
- Fit: propose dsh-memory under tools/memory rather than as an autonomous
  agent.

## 4. hesreallyhim/awesome-claude-code

- URL: https://github.com/hesreallyhim/awesome-claude-code
- What it is: curated Claude Code resources, skills, agents and tooling
  (page showed 60.0k stars on 2026-12-15; unaudited snapshot).
- Submission method: follow `CONTRIBUTING.md`; resources are maintained in
  the repo's data/table files (`data/`, `THE_RESOURCES_TABLE_NEW.csv` observed
  in the tree). Open a PR adding an entry under a tooling/memory section.
- Fit: only propose this after confirming the portable CLI is documented as
  agent-agnostic; do not frame it as a Claude Code exclusive.

## 5. deepseek-ai/deepseek-harness Discussions

- URL: https://github.com/deepseek-ai/deepseek-harness/discussions
- What it is: official repo discussion channel (feedback/bug reports per the
  README).
- Submission method: start a Discussion once the adapter has been verified on
  a real DSH install; share what was tested, the DSH version, and any limits.
  Do **not** post a "plugin available here" message before that verification.

## 6. npm registry keywords (when a package is published)

- URL: https://www.npmjs.com/package/dsh-memory (the unscoped name is already
  taken in the registry per the 2026-12-15 search; use a scoped package such
  as `@lewisliu620/dsh-memory-cli` and re-check availability at publish time).
- Submission method: `npm publish` with `keywords` including `dsh-plugin`,
  `deepseek-harness`, `agent-memory`, `memory`, `coding-agent`.
- Caveat: do not publish a DSH plugin wrapper until target 5's real-machine
  validation is done.

## Pre-submission checklist

- [ ] Repo public with README, LICENSE, tests passing.
- [ ] README DSH status notice still present and accurate.
- [ ] No fabricated star counts, benchmark numbers, or media links.
- [ ] Entry description matches what the tool actually does in v0.1.
