# Model Card — ClassicalCVEmbedder

## Overview
- **Type:** Hand-engineered feature extractor, not a trained/learned model.
- **Inputs:** A single RGB image, any size (resized implicitly by histogram binning, not
  literally resized).
- **Outputs:** A 50-dimensional, L2-normalized float32 vector.
- **Location:** `src/embeddings.py`.

## What it computes
1. A 16-bin histogram per RGB channel (48 dims total), normalized to sum to 1.
2. Mean absolute horizontal + vertical pixel-gradient magnitude, as a texture/edge-density
   proxy (1 dim).
3. Mean grayscale brightness (1 dim).
4. The concatenated 50-dim vector is L2-normalized so cosine similarity behaves consistently.

## Intended use
Demonstrating an end-to-end visual-search pipeline (index, filter, rerank, API) without
requiring a GPU, a model download, or a paid API — see ADR-001 for why. **Not intended** to
represent state-of-the-art visual similarity quality.

## Training data
None — this is not a trained model. No dataset, no labels, no training run.

## Evaluation

`test_same_category_items_are_more_similar_than_different_categories`
(`tests/unit/test_embeddings.py`) is the only quantitative evidence of embedding quality in
this repo: on the synthetic catalog, two items in the same category are more cosine-similar
than two items in different categories. This is a weak, narrow check — it confirms the
embedding carries *some* signal, not that it's good at visual similarity in any general
sense.

## Known failure modes
- Two visually different products with a similar dominant color will score as similar.
- Products photographed against different backgrounds/lighting would likely embed very
  differently even if the product itself is identical — this embedding has no invariance to
  that, unlike a trained deep model.
- No understanding of shape, pattern, or semantic category beyond what the crude edge-density
  proxy captures.

## Recommended production replacement
OpenCLIP (or a comparable pretrained vision-language embedding model), swapped in behind the
`Embedder` protocol (`src/embeddings.py`) — see `docs/architecture.md`. Not implemented in
this repository.
