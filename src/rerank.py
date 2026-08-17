"""Metadata filtering and weighted reranking.

Two stages after the raw kNN search:
1. `filter_candidates` — hard filters (category, price range) applied
   before reranking, so a mismatched category never wins purely on
   embedding similarity.
2. `rerank` — blends embedding similarity with a metadata-agreement
   score. The weights are a documented design choice (see
   docs/architecture.md, ADR-002), not tuned against real user feedback
   — that's called out explicitly as a limitation.
"""
from __future__ import annotations

from dataclasses import dataclass

# Default blend: similarity dominates, category match is a secondary signal.
SIMILARITY_WEIGHT = 0.85
CATEGORY_MATCH_WEIGHT = 0.15


@dataclass
class ScoredResult:
    product_id: str
    similarity: float
    final_score: float
    metadata: dict


def filter_candidates(
    metadata_by_id: dict[str, dict],
    candidates: list[tuple[str, float]],
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
) -> list[tuple[str, float]]:
    filtered = []
    for product_id, similarity in candidates:
        meta = metadata_by_id.get(product_id)
        if meta is None:
            continue
        if category is not None and meta["category"] != category:
            continue
        if min_price is not None and meta["price"] < min_price:
            continue
        if max_price is not None and meta["price"] > max_price:
            continue
        filtered.append((product_id, similarity))
    return filtered


def rerank(
    metadata_by_id: dict[str, dict],
    candidates: list[tuple[str, float]],
    query_category_hint: str | None,
    top_k: int = 10,
) -> list[ScoredResult]:
    scored = []
    for product_id, similarity in candidates:
        meta = metadata_by_id[product_id]
        category_bonus = 1.0 if (query_category_hint and meta["category"] == query_category_hint) else 0.0
        final_score = SIMILARITY_WEIGHT * similarity + CATEGORY_MATCH_WEIGHT * category_bonus
        scored.append(
            ScoredResult(product_id=product_id, similarity=similarity, final_score=final_score, metadata=meta)
        )

    scored.sort(key=lambda r: r.final_score, reverse=True)
    return scored[:top_k]
