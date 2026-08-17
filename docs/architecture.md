# Architecture

See [`diagrams/architecture.md`](../diagrams/architecture.md) for the rendered Mermaid diagrams
(high-level, component, sequence, trust boundary) referenced throughout this doc.

## Two architectures, clearly separated

This repo intentionally documents **two different things**, and the README/status labels are
explicit about which is which everywhere they're mentioned:

1. **What runs today** — a FastAPI service with a classical computer-vision embedding, an
   in-memory sklearn vector index, metadata filtering, and reranking. Runs on a laptop with
   `uvicorn`, or in the provided Docker container. Covered by 19 automated tests.
2. **The target AWS design** — a multi-region deployment using a real deep-learning embedding
   model (OpenCLIP), a managed vector store (OpenSearch k-NN), and async cross-region
   replication. **Not deployed.** No AWS resources exist for this project.

## Component breakdown (what runs today)

| Component | File | Responsibility |
|---|---|---|
| API layer | `src/main.py` | FastAPI routes: `/search`, `/index/rebuild`, `/health` |
| Catalog generator | `src/catalog.py` | Synthetic product images + metadata, deterministic by seed |
| Embedder | `src/embeddings.py` | Image → fixed-length vector (`Embedder` protocol, swappable) |
| Vector index | `src/index.py` | k-NN search over embeddings (`VectorIndex`, swappable backend) |
| Filter + rerank | `src/rerank.py` | Metadata hard filters, then weighted similarity+metadata scoring |

The `Embedder` protocol and `VectorIndex` class are the two swap points. Production would
replace `ClassicalCVEmbedder` with an OpenCLIP adapter and `VectorIndex`'s sklearn backend with
FAISS or OpenSearch — no other file needs to change, because both are consumed only through
`embed(image) -> np.ndarray` and `search(vector, k) -> list[(id, score)]`.

## Managed vs. custom components (target AWS design)

| Concern | Managed service | Why not build it |
|---|---|---|
| Vector similarity search at scale | Amazon OpenSearch (k-NN plugin) | Sharding, replication, and index compaction at catalog scale is undifferentiated heavy lifting |
| Image storage | S3 | No reason to run object storage |
| Embedding inference | Fargate (CPU) or a GPU-backed ECS service, autoscaled | Custom, because the embedding model choice/version is a product decision that changes often |
| Metadata store | RDS PostgreSQL | Relational filters (price range, category) are simplest in SQL |
| Reindex trigger | S3 event → Step Functions | Managed orchestration for a workflow with retries, not a cron script |
| CDN / edge | CloudFront | No reason to build this |

## Major design decisions

See [`docs/decisions/`](./decisions/) for the full ADRs. Summary:

- **ADR-001:** Classical CV embedding for the local demo, OpenCLIP for the documented
  production path. Rationale: this repo needs to run with zero downloads/GPU/API keys for
  anyone cloning it; that constraint is incompatible with shipping a multi-hundred-MB model
  file as the default path.
- **ADR-002:** sklearn `NearestNeighbors` locally, FAISS/OpenSearch in production. Rationale:
  brute-force k-NN over sklearn needs no extra service and is exact; it stops being the right
  choice once the catalog is large enough that brute-force search is the bottleneck (see
  `docs/limitations.md` for where that line is).
- **ADR-003:** Metadata filtering happens *before* reranking, not after. Rationale: a
  category mismatch should never be recoverable by a high similarity score — hard filters are
  applied to the candidate pool first, then the surviving candidates are reranked.

## End-to-end request flow

See the sequence diagram in `diagrams/architecture.md`. In short: image bytes in →
validated → embedded → k-NN search (k=50 candidate pool, wider than the requested top-10 so
filtering has room to work) → metadata filter → weighted rerank → top-10 out.

## Data flow for reindexing

`scripts/build_index.py` (and the `/index/rebuild` endpoint) regenerate the catalog, re-embed
every item, and rebuild the index from scratch. That's a full rebuild, not an incremental
update — acceptable at demo scale (measured: ~87ms for 500 items, see
`docs/cost-analysis.md` and the benchmark script for how to reproduce). At production catalog
scale, the target design triggers incremental upserts into OpenSearch per changed item via the
S3-event pipeline above, not a full rebuild.
