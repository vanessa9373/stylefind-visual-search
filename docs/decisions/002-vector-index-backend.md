# ADR-002: sklearn NearestNeighbors locally, FAISS/OpenSearch in production

## Status
Accepted

## Context
Vector similarity search needs a backend. Options span from "no extra dependency, exact,
doesn't scale" (brute-force k-NN) to "extra service, approximate, scales to millions of
vectors" (a managed vector database).

## Decision
Use scikit-learn's `NearestNeighbors` (cosine metric, brute-force) for the local demo,
wrapped in `VectorIndex` (`src/index.py`). Document FAISS (self-hosted) and OpenSearch k-NN
(managed) as the production options, chosen behind the same `build()`/`search()` interface.

## Alternatives considered
- **FAISS locally.** Rejected for the default path: adds a native-extension dependency with
  platform-specific wheels, which is more friction for a "clone and run" demo than the
  benefit justifies at demo scale (hundreds to low thousands of items).
- **pgvector.** Considered for a version where metadata and vectors live in the same
  PostgreSQL database (one fewer moving part than OpenSearch). Documented as a viable
  alternative in `docs/architecture.md`; not chosen as the primary target because OpenSearch's
  k-NN plugin scales further without a schema migration once the catalog grows.

## Consequences
- Brute-force search is O(n) per query. Measured locally: p50 latency stays under 1ms up to
  5,000 items (see `docs/cost-analysis.md` / `scripts/benchmark_latency.py`) — well past demo
  scale. It would need to be replaced before a catalog reaches the hundreds of thousands of
  items a real retailer might have; that's exactly the point at which the production design
  (OpenSearch/FAISS) is intended to take over, not a surprise limitation.
- Because `VectorIndex.search()` returns `(id, similarity)` pairs regardless of backend,
  swapping to FAISS or OpenSearch means writing a new class with the same two methods, not
  touching `src/rerank.py` or `src/main.py`.
