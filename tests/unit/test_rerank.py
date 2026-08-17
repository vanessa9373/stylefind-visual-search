from src.rerank import filter_candidates, rerank

METADATA = {
    "a": {"id": "a", "category": "dress", "price": 50.0, "color_name": "red"},
    "b": {"id": "b", "category": "shoes", "price": 80.0, "color_name": "black"},
    "c": {"id": "c", "category": "dress", "price": 300.0, "color_name": "blue"},
}


def test_filter_by_category():
    candidates = [("a", 0.9), ("b", 0.95), ("c", 0.8)]
    filtered = filter_candidates(METADATA, candidates, category="dress")
    assert {pid for pid, _ in filtered} == {"a", "c"}


def test_filter_by_price_range():
    candidates = [("a", 0.9), ("b", 0.95), ("c", 0.8)]
    filtered = filter_candidates(METADATA, candidates, min_price=60, max_price=100)
    assert [pid for pid, _ in filtered] == ["b"]


def test_filter_drops_unknown_ids():
    candidates = [("a", 0.9), ("unknown", 0.99)]
    filtered = filter_candidates(METADATA, candidates)
    assert [pid for pid, _ in filtered] == ["a"]


def test_rerank_prefers_category_match_when_similarity_is_close():
    # "b" has higher raw similarity but wrong category; "a" matches the
    # category hint. The category bonus should be enough to close a small
    # similarity gap but not an arbitrarily large one.
    candidates = [("a", 0.80), ("b", 0.85)]
    ranked = rerank(METADATA, candidates, query_category_hint="dress", top_k=2)
    assert ranked[0].product_id == "a"


def test_rerank_respects_top_k():
    candidates = [("a", 0.9), ("b", 0.8), ("c", 0.7)]
    ranked = rerank(METADATA, candidates, query_category_hint=None, top_k=2)
    assert len(ranked) == 2
