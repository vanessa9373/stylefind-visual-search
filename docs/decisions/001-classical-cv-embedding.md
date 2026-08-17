# ADR-001: Classical CV embedding for the local demo, OpenCLIP for production

## Status
Accepted

## Context
The embedding step is the core of visual search. The obvious production choice is a
pretrained deep model (OpenCLIP or similar) that maps an image to a semantically meaningful
vector. But this repository needs to be clonable and runnable by anyone with Python and no
GPU, no model download, and no API key — that's a hard constraint on what can be the
*default* path.

## Decision
Ship a classical computer-vision embedding (RGB color histogram + an edge-density texture
proxy, 50 dimensions total — see `src/embeddings.py`) as the implementation behind the
`Embedder` protocol. Document OpenCLIP as the production embedding model, with the swap
happening entirely behind that protocol.

## Alternatives considered
- **Ship OpenCLIP by default.** Rejected: adds a multi-hundred-MB model download and
  multi-second cold-start to `pip install && run`, which fights the goal of a fast, honest,
  reproducible demo.
- **Mock the embedding entirely (random vectors).** Rejected: random vectors can't
  demonstrate that the index/filter/rerank logic actually responds to visual similarity —
  the test `test_same_category_items_are_more_similar_than_different_categories` would be
  meaningless.
- **Use a tiny pretrained CNN (e.g., MobileNet) via torchvision.** Considered, rejected for
  now: still adds a real dependency (torch) and a model download; classical CV gets a
  "good enough to prove the pipeline" result with zero dependencies beyond numpy/Pillow,
  which are already required elsewhere.

## Consequences
- Search quality is bounded by what color histograms + edge density can distinguish — good
  enough to prove category-level similarity (tested), not good enough for fine-grained style
  similarity a real shopper would expect. This is documented plainly in
  `docs/model-card.md` and `docs/limitations.md`, not left implicit.
- Swapping in OpenCLIP later is a single new class implementing `Embedder`, not a rewrite.
