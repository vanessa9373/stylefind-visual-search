"""StyleFind Visual Search API.

Status: locally tested prototype. See README.md for what "prototype" means
here — every endpoint below runs and is covered by tests/integration, but
nothing is deployed to AWS. The multi-region AWS design in docs/architecture.md
is a design, not a running system.
"""
from __future__ import annotations

import io
import os
import time
from contextlib import asynccontextmanager
from typing import Optional

import numpy as np
from fastapi import FastAPI, File, HTTPException, UploadFile
from PIL import Image

from src.catalog import generate_catalog
from src.embeddings import ClassicalCVEmbedder
from src.index import VectorIndex
from src.rerank import filter_candidates, rerank
from src.schemas import HealthResponse, IndexRebuildResponse, SearchResponse, SearchResultItem

_embedder = ClassicalCVEmbedder()
_index = VectorIndex()
_metadata_by_id: dict[str, dict] = {}

DEFAULT_CATALOG_SIZE = int(os.environ.get("CATALOG_SIZE", "500"))


def _build_index(catalog_size: int = DEFAULT_CATALOG_SIZE) -> float:
    start = time.perf_counter()
    products = generate_catalog(catalog_size)
    ids = [p.id for p in products]
    vectors = [_embedder.embed(p.image) for p in products]

    _index.build(ids, np.stack(vectors))
    _metadata_by_id.clear()
    _metadata_by_id.update({p.id: p.to_metadata() for p in products})
    return (time.perf_counter() - start) * 1000


@asynccontextmanager
async def lifespan(app: FastAPI):
    _build_index()
    yield


app = FastAPI(title="StyleFind Visual Search", version="0.1.0", lifespan=lifespan)


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", catalog_size=_index.size)


@app.post("/index/rebuild", response_model=IndexRebuildResponse)
def rebuild_index(catalog_size: int = DEFAULT_CATALOG_SIZE) -> IndexRebuildResponse:
    latency_ms = _build_index(catalog_size)
    return IndexRebuildResponse(
        status="rebuilt",
        catalog_size=_index.size,
        build_latency_ms=round(latency_ms, 2),
    )


@app.post("/search", response_model=SearchResponse)
async def search(
    file: UploadFile = File(...),
    category: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    top_k: int = 10,
) -> SearchResponse:
    if _index.size == 0:
        raise HTTPException(status_code=503, detail="Index not built yet")

    contents = await file.read()
    try:
        image = Image.open(io.BytesIO(contents))
        image.load()
    except Exception as exc:  # noqa: BLE001 - surface as a client error, not a 500
        raise HTTPException(status_code=400, detail=f"Invalid image: {exc}") from exc

    start = time.perf_counter()
    query_vector = _embedder.embed(image)

    # Search a wider candidate pool than top_k so filtering has room to work.
    candidate_pool = _index.search(query_vector, k=min(50, _index.size))
    filtered = filter_candidates(_metadata_by_id, candidate_pool, category, min_price, max_price)
    ranked = rerank(_metadata_by_id, filtered, query_category_hint=category, top_k=top_k)
    latency_ms = (time.perf_counter() - start) * 1000

    results = [
        SearchResultItem(
            product_id=r.product_id,
            category=r.metadata["category"],
            color_name=r.metadata["color_name"],
            price=r.metadata["price"],
            similarity=round(r.similarity, 4),
            final_score=round(r.final_score, 4),
        )
        for r in ranked
    ]
    return SearchResponse(query_latency_ms=round(latency_ms, 2), results=results)
