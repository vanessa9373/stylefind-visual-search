import io

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from src.main import app


@pytest.fixture(scope="module")
def client():
    # TestClient must be used as a context manager for FastAPI's lifespan
    # (startup/shutdown) handlers to run — that's what builds the index.
    with TestClient(app) as c:
        yield c


def _sample_image_bytes() -> bytes:
    img = Image.new("RGB", (64, 64), (200, 30, 90))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_health_reports_built_catalog(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["catalog_size"] > 0


def test_search_returns_top_k_results(client):
    resp = client.post(
        "/search",
        files={"file": ("query.png", _sample_image_bytes(), "image/png")},
        params={"top_k": 10},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["results"]) == 10
    assert body["query_latency_ms"] > 0
    # Results should be sorted by final_score descending.
    scores = [r["final_score"] for r in body["results"]]
    assert scores == sorted(scores, reverse=True)


def test_search_with_category_filter_returns_only_that_category(client):
    resp = client.post(
        "/search",
        files={"file": ("query.png", _sample_image_bytes(), "image/png")},
        params={"top_k": 5, "category": "dress"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["results"]) > 0
    assert all(r["category"] == "dress" for r in body["results"])


def test_search_rejects_invalid_image(client):
    resp = client.post(
        "/search",
        files={"file": ("not-an-image.txt", b"this is not an image", "text/plain")},
    )
    assert resp.status_code == 400


def test_index_rebuild_updates_catalog_size(client):
    resp = client.post("/index/rebuild", params={"catalog_size": 123})
    assert resp.status_code == 200
    body = resp.json()
    assert body["catalog_size"] == 123
    assert body["build_latency_ms"] > 0

    # restore default size so later tests aren't affected by ordering
    client.post("/index/rebuild")
