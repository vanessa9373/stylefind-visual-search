from __future__ import annotations

from pydantic import BaseModel


class SearchResultItem(BaseModel):
    product_id: str
    category: str
    color_name: str
    price: float
    similarity: float
    final_score: float


class SearchResponse(BaseModel):
    query_latency_ms: float
    results: list[SearchResultItem]


class HealthResponse(BaseModel):
    status: str
    catalog_size: int


class IndexRebuildResponse(BaseModel):
    status: str
    catalog_size: int
    build_latency_ms: float
