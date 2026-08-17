import numpy as np

from src.catalog import generate_catalog
from src.embeddings import EMBEDDING_DIM, ClassicalCVEmbedder


def test_embed_returns_expected_dimension():
    embedder = ClassicalCVEmbedder()
    product = generate_catalog(1)[0]
    vec = embedder.embed(product.image)
    assert vec.shape == (EMBEDDING_DIM,)


def test_embed_is_unit_normalized():
    embedder = ClassicalCVEmbedder()
    product = generate_catalog(1)[0]
    vec = embedder.embed(product.image)
    assert np.isclose(np.linalg.norm(vec), 1.0, atol=1e-5)


def test_embed_is_deterministic_for_same_image():
    embedder = ClassicalCVEmbedder()
    product = generate_catalog(1)[0]
    vec_a = embedder.embed(product.image)
    vec_b = embedder.embed(product.image)
    assert np.allclose(vec_a, vec_b)


def test_same_category_items_are_more_similar_than_different_categories():
    """Sanity check that the embedding carries signal: two dresses should be
    closer to each other than a dress is to a pair of shoes, given the
    category color palettes in catalog.py."""
    embedder = ClassicalCVEmbedder()
    products = generate_catalog(20)
    dresses = [p for p in products if p.category == "dress"]
    shoes = [p for p in products if p.category == "shoes"]
    assert len(dresses) >= 2 and len(shoes) >= 1

    v1 = embedder.embed(dresses[0].image)
    v2 = embedder.embed(dresses[1].image)
    v3 = embedder.embed(shoes[0].image)

    same_category_similarity = np.dot(v1, v2)
    cross_category_similarity = np.dot(v1, v3)
    assert same_category_similarity > cross_category_similarity
