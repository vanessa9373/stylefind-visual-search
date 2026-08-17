import numpy as np
import pytest

from src.index import VectorIndex


def _orthogonal_vectors(n: int, dim: int) -> np.ndarray:
    vecs = np.zeros((n, dim), dtype=np.float32)
    for i in range(n):
        vecs[i, i % dim] = 1.0
    return vecs


def test_search_before_build_raises():
    index = VectorIndex()
    with pytest.raises(RuntimeError):
        index.search(np.zeros(4, dtype=np.float32))


def test_build_rejects_mismatched_lengths():
    index = VectorIndex()
    with pytest.raises(ValueError):
        index.build(["a", "b"], np.zeros((3, 4), dtype=np.float32))


def test_exact_match_returns_similarity_one():
    index = VectorIndex()
    vecs = _orthogonal_vectors(5, 8)
    ids = [f"item-{i}" for i in range(5)]
    index.build(ids, vecs)

    results = index.search(vecs[2], k=1)
    assert results[0][0] == "item-2"
    assert results[0][1] == pytest.approx(1.0, abs=1e-5)


def test_search_respects_k():
    index = VectorIndex()
    vecs = _orthogonal_vectors(10, 8)
    ids = [f"item-{i}" for i in range(10)]
    index.build(ids, vecs)

    results = index.search(vecs[0], k=3)
    assert len(results) == 3


def test_search_k_larger_than_catalog_is_clamped():
    index = VectorIndex()
    vecs = _orthogonal_vectors(3, 8)
    ids = [f"item-{i}" for i in range(3)]
    index.build(ids, vecs)

    results = index.search(vecs[0], k=50)
    assert len(results) == 3
