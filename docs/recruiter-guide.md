# Recruiter Summary

**What it is:** A visual product search API — upload an image, get back the 10 most similar
catalog items. Covers the full pipeline: image validation, embedding, vector search, metadata
filtering, and reranking, with a documented path to a multi-region AWS production deployment.

**Status:** Locally tested prototype. The API, embedding pipeline, and vector search all run
and are covered by 19 passing automated tests. The AWS multi-region deployment is a
documented architecture, not a running system — see `docs/architecture.md`.

**Why it's relevant to Solutions Architect / AI-ML / Cloud Engineer roles:**
- Demonstrates translating a business requirement ("find items that look like this photo")
  into a concrete technical pipeline with named trade-offs at each stage.
- Shows a swap-point architecture pattern (the `Embedder` protocol, the `VectorIndex` class) —
  the kind of design that lets a team start simple and scale a specific component later
  without a rewrite.
- Includes an honest cost model and explicit "target vs. measured" labeling throughout —
  exactly the distinction a hiring manager needs from someone presenting technical work.

**30-second pitch:** "I built a visual search API — upload a product photo, get the 10 most
similar catalog items back. It's a working local prototype with a classical computer-vision
embedding today, architected so the embedding model and vector store are both swappable — the
production design uses OpenCLIP and OpenSearch across two regions, which I costed out at
roughly $600-800/month for a 100k-item catalog. Everything's tested — 19 passing tests — and
I was careful to separate what's actually measured from what's a target."
