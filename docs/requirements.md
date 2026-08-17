# Requirements

## Business problem

A shopper sees a product they like (in-store, on social media, on a competitor's site) and
wants to find visually similar items in a retailer's own catalog without knowing the product
name, brand, or SKU. Text search fails here because the shopper has no words for what they
want — they have a picture.

## Intended users

- End shoppers, via a "search by image" feature on a retail site or app.
- Internally: catalog/merchandising teams, who need reindexing to keep pace with catalog
  changes without manual tagging.

## Business goals

- Surface visually and contextually relevant results fast enough to feel instant.
- Let merchandising filter/steer results (category, price band) without retraining anything.
- Keep the index current as the catalog changes, without a full nightly rebuild being the
  only option.

## Functional requirements

1. Accept an uploaded image and validate it before processing.
2. Extract a feature vector ("embedding") from the image.
3. Search a vector index for the most visually similar catalog items.
4. Apply metadata filters (category, price range) to the candidate set.
5. Rerank filtered candidates using a blended similarity + metadata-match score.
6. Return the top 10 results with per-item similarity/score.
7. Support rebuilding the index (full reindex) on demand.

## Nonfunctional requirements

- **Latency target:** sub-350ms end-to-end for a production deployment with a real embedding
  model. This is a **target**, not a measured result — see
  [`docs/limitations.md`](./limitations.md) for exactly what has and hasn't been measured.
- **Reproducibility:** the demo catalog and every embedding must be deterministic given a
  seed, so tests aren't flaky and results are explainable.
- **No external data dependency:** the demo must run with zero external datasets, API keys,
  or network calls, so anyone can clone and run it.

## Assumptions and constraints

- No GPU, no paid model API, and no cloud spend are available for this build — see
  [`docs/limitations.md`](./limitations.md) for what that trades away versus a production
  OpenCLIP-based system.
- The catalog is synthetic (procedurally generated shapes/colors), not real product photos —
  there is no licensed or scraped image data in this repository.
- Multi-region AWS deployment is a **design**, documented in
  [`docs/architecture.md`](./architecture.md); it has not been deployed.
