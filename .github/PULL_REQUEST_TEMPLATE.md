# Pull request checklist

Thanks for contributing to `dsh-memory` (package `dsh_memory`, CLI
`dsh-memory`).

## Description

<!-- What does this PR change, and why? -->

## Type of change

- [ ] Bug fix
- [ ] New feature
- [ ] Refactor / internal cleanup
- [ ] Documentation
- [ ] Test coverage

## Checklist

- [ ] `make test` is green locally (`PYTHONPATH=src python3 -m pytest tests/ -q`).
- [ ] Tests added or updated for the change.
- [ ] No new mandatory runtime dependency; standard library only for the core.
- [ ] Host-specific code stays behind its own module; the DSH adapter still
      carries its "not yet verified against a real DSH runtime" notice.
- [ ] No fabricated stars, downloads, benchmarks, screenshots, or
      compatibility claims.
- [ ] README / CHANGELOG / docs updated when behavior or usage changes.
- [ ] No committed `.db`, cache, or scratch file.

## Notes for reviewers

<!-- Anything reviewers should pay special attention to? -->
