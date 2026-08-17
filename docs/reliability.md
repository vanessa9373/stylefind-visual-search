# Reliability

## Current implementation

The local prototype is a single process with no persistence — a restart loses the in-memory
index and rebuilds it fresh on startup (`lifespan` handler in `src/main.py`). That's
appropriate for a demo, not for production, and is called out here rather than left implicit.

Failure handling that does exist:
- Invalid images return `400`, not a crash or hang.
- `VectorIndex.search()` raises a clear `RuntimeError` if called before the index is built,
  rather than a confusing `AttributeError` deep in sklearn.

## Target design for production (not implemented)

- **Multi-AZ:** embedding service behind an ALB across 3 AZs; no single instance failure
  takes down search.
- **Vector store durability:** OpenSearch domain with 3 dedicated master nodes and replica
  shards, so a single node failure doesn't lose the index.
- **Reindex failure isolation:** the Step Functions reindex pipeline (see
  `docs/architecture.md`) retries per-item failures without failing the whole batch, and
  writes failed items to a dead-letter queue for manual review instead of silently dropping
  them.
- **Cross-region:** async replication to a secondary region for the vector store and
  metadata DB, documented in the architecture diagram — this is a design decision to reduce
  cross-region latency/cost risk for a search feature (as opposed to full active-active,
  which the AWS Multi-Region DR flagship project treats as its own dedicated topic).

## What would need to be true before calling any of this "production-ready"

- Load testing beyond the in-process latency benchmark here (this repo does not include a
  concurrency/load test — see `docs/limitations.md`).
- A real reindex failure drill, not just a documented retry policy.
- Alerting wired to actual on-call tooling, not just a design doc.
