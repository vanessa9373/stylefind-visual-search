# ADR-003: Hard-filter before reranking, not after

## Status
Accepted

## Context
Once a candidate pool comes back from the vector index, there are two ways to apply a
category/price filter: filter the raw candidates first and rerank only the survivors, or
rerank everything and filter the final ranked list.

## Decision
Filter first (`filter_candidates`), then rerank only the surviving candidates
(`rerank`) — see `src/rerank.py` and the pipeline order in `src/main.py:search`.

## Alternatives considered
- **Rerank then filter.** Rejected: a wrong-category item with very high embedding
  similarity could rank in the top 10 pre-filter, then get dropped, silently shrinking the
  result count below `top_k` in a way that's hard to reason about (and the caller has no way
  to tell whether fewer than `top_k` results means "not enough matches" or "filter removed
  some").
- **Soft category penalty instead of a hard filter.** Considered for a future version — let a
  category mismatch reduce score instead of eliminating the candidate outright, so a
  near-identical item in a bordering category (e.g. "jacket" vs "coat") isn't lost. Not
  implemented now because the synthetic catalog only has 5 disjoint categories, so there's no
  real "bordering category" case to validate the softer behavior against.

## Consequences
- Requesting `top_k=10` with a category filter can return fewer than 10 results if the
  catalog doesn't have 10 matches in that category — this is correct behavior, and
  `test_search_with_category_filter_returns_only_that_category` asserts on category
  correctness rather than an exact count for this reason.
- The candidate pool searched (`k=min(50, index.size)` in `src/main.py`) is wider than
  `top_k` specifically so filtering has room to remove non-matches before reranking; if a
  category is rare in the catalog, a caller may still see fewer than 10 results even with a
  50-wide candidate pool.
