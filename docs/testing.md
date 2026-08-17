# Testing

## Running the suite

```bash
pip install -r requirements.txt
pytest tests/ -v
ruff check src tests scripts
```

## Actual recorded output (2026-08-16)

```
19 passed, 6 warnings in 1.33s
```

19/19 tests pass. The 6 warnings are the benign macOS/Accelerate BLAS `RuntimeWarning`
documented in `docs/limitations.md` — not test failures, not assertion issues.

`ruff check src tests scripts` → `All checks passed!`

## What's covered

| File | Tests | What's verified |
|---|---|---|
| `tests/unit/test_embeddings.py` | 4 | Output shape, unit-norm, determinism, category-signal sanity check |
| `tests/unit/test_index.py` | 5 | Build validation, exact-match similarity=1.0, `k` handling, pre-build error |
| `tests/unit/test_rerank.py` | 5 | Category/price filtering, unknown-ID handling, rerank weighting, top-k truncation |
| `tests/integration/test_api.py` | 5 | `/health`, `/search` (happy path, category filter, invalid image), `/index/rebuild` |

## What's not covered

- Load/concurrency testing (see `docs/limitations.md`).
- No test asserts anything about the AWS design, since nothing is deployed — architecture
  correctness there is reviewed by reading the Terraform/diagrams, not by an automated test.
- No visual-quality evaluation beyond the one category-signal sanity test — there is no
  labeled similarity dataset to evaluate against.
