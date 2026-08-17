# Contributing

This is a personal portfolio project, not seeking external contributions, but the workflow
below is what a real PR would go through.

## Local setup

```bash
pip install -r requirements.txt
pytest tests/ -v
ruff check src tests scripts
```

## Before opening a PR

- All tests pass (`pytest tests/`).
- `ruff check src tests scripts` is clean.
- New behavior has a corresponding test — see `docs/testing.md` for what's covered today.
- Docs updated if the change affects `docs/architecture.md`, `docs/limitations.md`, or the
  README's status/feature claims. Status labels (see README) must stay accurate — don't
  describe something as "working" if it isn't tested.

## Commit style

Focused commits, present-tense imperative subject line (`Add X`, `Fix Y`), no bundling
unrelated changes.
