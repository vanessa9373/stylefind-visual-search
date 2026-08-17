"""Measures actual end-to-end query latency (embed + search + filter +
rerank) against a locally built index, in-process — no network hop, no
Docker, no k6/Locust load concurrency. This measures the compute path
only, on whatever machine it's run on.

This is deliberately NOT a load test. It exists to produce an honest,
reproducible number for docs/README instead of an invented one. Run it
yourself — the number will differ machine to machine, which is exactly
why it's labeled "measured on developer laptop, single-threaded, N=<size>"
everywhere it's cited, not presented as a production SLA.
"""
from __future__ import annotations

import argparse
import statistics
import time

import numpy as np

from src.catalog import generate_catalog
from src.embeddings import ClassicalCVEmbedder
from src.index import VectorIndex
from src.rerank import filter_candidates, rerank


def main() -> None:
    parser = argparse.ArgumentParser(description="Measure local query latency")
    parser.add_argument("--catalog-size", type=int, default=500)
    parser.add_argument("--queries", type=int, default=200)
    args = parser.parse_args()

    embedder = ClassicalCVEmbedder()
    index = VectorIndex()

    products = generate_catalog(args.catalog_size)
    ids = [p.id for p in products]
    vectors = np.stack([embedder.embed(p.image) for p in products])
    index.build(ids, vectors)
    metadata_by_id = {p.id: p.to_metadata() for p in products}

    # Use a held-out set of freshly generated query images (different seed)
    # so we're not just re-embedding catalog items.
    query_products = generate_catalog(args.queries, seed=9999)

    latencies_ms = []
    for q in query_products:
        start = time.perf_counter()
        vec = embedder.embed(q.image)
        candidates = index.search(vec, k=min(50, index.size))
        filtered = filter_candidates(metadata_by_id, candidates)
        rerank(metadata_by_id, filtered, query_category_hint=None, top_k=10)
        latencies_ms.append((time.perf_counter() - start) * 1000)

    latencies_ms.sort()
    p50 = statistics.median(latencies_ms)
    p95 = latencies_ms[int(len(latencies_ms) * 0.95)]
    p99 = latencies_ms[int(len(latencies_ms) * 0.99)]

    print(f"catalog_size={args.catalog_size} queries={args.queries}")
    print(
        f"p50={p50:.2f}ms  p95={p95:.2f}ms  p99={p99:.2f}ms  "
        f"min={latencies_ms[0]:.2f}ms  max={latencies_ms[-1]:.2f}ms"
    )


if __name__ == "__main__":
    main()
