# Known Limitations

Read this before the README's feature list — it's the honest counterweight to it.

## Embedding quality

The shipped embedding (`ClassicalCVEmbedder`) is color histograms + an edge-density proxy,
not a trained deep model. It can distinguish categories with different dominant colors (proven
by `test_same_category_items_are_more_similar_than_different_categories` and by the synthetic
catalog's color-coded categories), but it has no concept of shape, texture pattern, or
semantic content the way OpenCLIP would. **It would not perform well on real product photos**
where two different products can share a color palette, or the same product can appear in
different lighting/backgrounds. This is a deliberate, documented placeholder (ADR-001), not an
oversight.

## Catalog is synthetic

Every "product" is a procedurally drawn shape (`src/catalog.py`) — there is no real product
image data in this repository, by design (see project honesty requirements). Results on a
real catalog would look different in ways this repo cannot demonstrate.

## Latency numbers measure a narrow path

The benchmarked latency (`docs/cost-analysis.md`) covers embed → search → filter → rerank,
in-process, single request at a time, on a developer laptop with the classical-CV embedder.
It does **not** include:
- Network/HTTP round-trip
- Image upload and decode time under real file sizes
- A real deep-learning embedding model's inference latency (likely the dominant cost in
  production — tens to low-hundreds of ms on CPU)
- Concurrent-request behavior under load (no Locust/k6 load test exists in this repo yet)

The **350ms target** in the README is a target for the production design, informed by typical
API-latency budgets for a "feels instant" search experience — it is not something this
prototype has measured or proven.

## No load testing

`scripts/benchmark_latency.py` measures sequential single-request latency, not throughput
under concurrency. A Locust/k6 script is planned (see README "Future improvements") but not
built yet.

## Vector index doesn't scale past demo size

`VectorIndex` is brute-force k-NN (`sklearn.neighbors.NearestNeighbors`). It is exact and fast
at the tested sizes (sub-millisecond p99 at 5,000 items) but is O(n) per query — at real
retail catalog scale (hundreds of thousands to millions of items) this would need to become
FAISS or OpenSearch, per ADR-002. That swap is not implemented.

## Local environment produces a benign RuntimeWarning

Running the test suite or benchmark scripts on this developer's machine (Apple Silicon macOS,
numpy built against Apple's Accelerate BLAS) prints `RuntimeWarning: divide by zero /
overflow / invalid value encountered in matmul` during vector search. This was investigated:
reproduced with unrelated random data via plain `numpy_array @ numpy_array.T`, confirmed the
actual embeddings and similarity results are finite and correct (`np.isnan`/`np.isinf` checks
pass, and `test_exact_match_returns_similarity_one` asserts an exact self-match returns
similarity 1.0). This is a known class of issue with numpy-on-Accelerate on macOS, not a bug
in this codebase, and does not reproduce on the Linux GitHub Actions runners this repo's CI
uses.

## No reranking learned from real feedback

The rerank weights (`SIMILARITY_WEIGHT = 0.85`, `CATEGORY_MATCH_WEIGHT = 0.15` in
`src/rerank.py`) are a starting design choice, not tuned against click-through or purchase
data — there is none, since this is a synthetic-catalog demo.
