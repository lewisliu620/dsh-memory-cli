# Contributing to dsh-memory

Thanks for considering a contribution. The public repository is
`lewisliu620/dsh-memory-cli`; the Python package is `dsh_memory`, and the
installed CLI is `dsh-memory`.

## Development setup

No editable install is required from a checkout:

```bash
make test        # runs PYTHONPATH=src python3 -m pytest tests/ -q
make demo        # end-to-end flow against a throwaway database
make assets      # regenerate docs/assets/demo.svg and demo.png
```

Requirements: Python ≥ 3.10, SQLite with FTS5. The only dev dependency is
`pytest`; runtime code must stay on the standard library.

## Code conventions

- Keep the core host-agnostic. Host-specific code (e.g. the DSH adapter)
  lives behind its own module and must not leak into `store`, `importer`,
  `search`, `context`, or `cli`.
- Do not add a runtime dependency without discussing it in an issue first.
- Preserve the "adapter not verified" notice wherever DSH behavior is
  described. A real-machine validation must precede any compatibility claim.
- New behavior needs tests. Cover the happy path, the edge case, and the
  failure mode.
- Token numbers shown to users must be labeled heuristic estimates.
- Do not fabricate star counts, download numbers, benchmark results,
  screenshots, or external compatibility.

## Reporting issues

- Use the bug report template for reproducible problems.
- Use the feature request template for proposals.
- Include the command, expected output, actual output, Python version, OS,
  and the `dsh-memory` version (`python3 -m dsh_memory --version`).

## Pull request checklist

- [ ] `make test` is green locally.
- [ ] Tests added or updated for the change.
- [ ] No new runtime dependency without prior discussion.
- [ ] DSH-related claims still carry the unverified status where applicable.
- [ ] README / CHANGELOG / docs updated when behavior or usage changes.
- [ ] No repository `.db`, cache, or generated scratch file is committed.

## Commit messages

Use short, imperative subjects (e.g. `feat: budget packing omits overflow
matches`). Reference issue numbers when applicable.

## Verification rule for host adapters

Before an adapter is described as working with a host runtime:

1. run it against a real install of that runtime;
2. record the runtime version, observed paths, and envelope/API fields in
   `docs/PLAN.md`;
3. list what was tested and what still fails.

Until then, the adapter is documented as best-effort and unverified.
