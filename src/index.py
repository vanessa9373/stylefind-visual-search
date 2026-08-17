"""Vector index for nearest-neighbor search over product embeddings.

Uses scikit-learn's `NearestNeighbors` for the local/demo deployment —
zero extra services, works in any Python environment. The production
target (see docs/architecture.md) is FAISS for a self-hosted index or
OpenSearch k-NN / pgvector when the catalog needs to live alongside
relational metadata. All three sit behind the same `search(vector, k)`
call, so swapping the backend does not change callers.
"""
from __future__ import annotations

import numpy as np
from sklearn.neighbors import NearestNeighbors


class VectorIndex:
    def __init__(self) -> None:
        self._model: NearestNeighbors | None = None
        self._ids: list[str] = []
        self._vectors: np.ndarray | None = None

    @property
    def size(self) -> int:
        return len(self._ids)

    def build(self, ids: list[str], vectors: np.ndarray) -> None:
        if len(ids) != vectors.shape[0]:
            raise ValueError("ids and vectors must have the same length")
        self._ids = list(ids)
        self._vectors = vectors
        n_neighbors = min(50, len(ids)) or 1
        self._model = NearestNeighbors(n_neighbors=n_neighbors, metric="cosine")
        self._model.fit(vectors)

    def search(self, query_vector: np.ndarray, k: int = 10) -> list[tuple[str, float]]:
        if self._model is None or self._vectors is None:
            raise RuntimeError("Index has not been built yet — call build() first")
        k = min(k, len(self._ids))
        distances, indices = self._model.kneighbors(query_vector.reshape(1, -1), n_neighbors=k)
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            similarity = 1.0 - float(dist)  # cosine distance -> similarity
            results.append((self._ids[idx], similarity))
        return results
