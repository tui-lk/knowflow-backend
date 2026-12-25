from services import search_service


def make_hit(doc_id, idx=0, content="片段"):
    return {"doc_id": doc_id, "idx": idx, "content": content, "score": 0.0}


def test_rrf_fuses_ranks_from_two_routes():
    vector = [make_hit(1), make_hit(2)]
    keyword = [make_hit(2), make_hit(3)]
    fused = search_service.rrf_fuse([vector, keyword], k=60, top_k=3)
    assert [h["doc_id"] for h in fused] == [2, 1, 3]
    assert fused[0]["score"] == round(1 / 62 + 1 / 61, 6)


def test_rrf_deduplicates_same_chunk():
    vector = [make_hit(1, idx=0)]
    keyword = [make_hit(1, idx=0)]
    fused = search_service.rrf_fuse([vector, keyword], k=60, top_k=3)
    assert len(fused) == 1
    assert fused[0]["score"] == round(2 / 61, 6)
    assert fused[0]["content"] == "片段"


def test_rrf_respects_top_k():
    fused = search_service.rrf_fuse([[make_hit(i) for i in range(5)]], k=60, top_k=2)
    assert [h["doc_id"] for h in fused] == [0, 1]


def test_search_fetches_twenty_candidates_and_reranks(monkeypatch):
    calls = {}
    rerank_calls = {}

    def fake_vector(question, top_k, owner_id):
        calls["vector"] = top_k
        calls["owner"] = owner_id
        return [make_hit(1)]

    def fake_keyword(question, top_k, owner_id):
        calls["keyword"] = top_k
        calls["owner"] = owner_id
        return [make_hit(2)]

    def fake_rerank(question, hits, top_k=None):
        rerank_calls["question"] = question
        rerank_calls["doc_ids"] = [h["doc_id"] for h in hits]
        rerank_calls["top_k"] = top_k
        return hits[:top_k]

    monkeypatch.setattr(search_service, "vector_search", fake_vector)
    monkeypatch.setattr(search_service, "keyword_hits", fake_keyword)
    monkeypatch.setattr(search_service, "rerank", fake_rerank)

    result = search_service.search("问题", top_k=1, owner_id=7)
    assert calls == {"vector": 20, "keyword": 20, "owner": 7}
    assert rerank_calls == {
        "question": "问题",
        "doc_ids": [1, 2],
        "top_k": 1,
    }
    assert [h["doc_id"] for h in result] == [1]
