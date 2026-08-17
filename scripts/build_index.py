"""Standalone reindexing script — rebuilds the catalog and reports how long
it took. This is the same logic main.py runs on startup, exposed here so it
can be run/scheduled independently of the API process (e.g. a cron job or
a scheduled Lambda in the AWS design)."""
from __future__ import annotations

import argparse
import time

import numpy as np

from src.catalog import generate_catalog
from src.embeddings import ClassicalCVEmbedder
from src.index import VectorIndex


def main() -> None:
    parser = argparse.ArgumentParser(description="Rebuild the StyleFind vector index")
    parser.add_argument("--catalog-size", type=int, default=500)
    args = parser.parse_args()

    embedder = ClassicalCVEmbedder()
    index = VectorIndex()

    start = time.perf_counter()
    products = generate_catalog(args.catalog_size)
    ids = [p.id for p in products]
    vectors = np.stack([embedder.embed(p.image) for p in products])
    index.build(ids, vectors)
    elapsed_ms = (time.perf_counter() - start) * 1000

    per_item_ms = elapsed_ms / max(index.size, 1)
    print(f"Indexed {index.size} items in {elapsed_ms:.1f} ms ({per_item_ms:.3f} ms/item)")


if __name__ == "__main__":
    main()
