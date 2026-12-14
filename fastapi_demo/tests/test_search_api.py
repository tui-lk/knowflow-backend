import uuid

import pytest

from db import get_connection
from services import search_service


@pytest.fixture(autouse=True)
def fake_rerank(monkeypatch):
    """测试里不加载 1GB reranker，只验证检索与融合链路。"""

    def identity(question, hits, top_k=None):
        return hits[:top_k] if top_k is not None else list(hits)

    monkeypatch.setattr(search_service, "rerank", identity)


@pytest.fixture(autouse=True)
def cleanup():
    yield
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("DELETE FROM documents WHERE title LIKE %s", ("pytest-search-%",))
    conn.commit()
    conn.close()


def make_corpus(client):
    tag = uuid.uuid4().hex[:8]
    docs = {
        "报销": (
            "差旅报销制度",
            "住宿标准：一线城市每晚不超过 600 元，其他城市不超过 400 元。\n\n"
            "出差补贴：每人每天 100 元，按实际出差天数计算。\n\n"
            "发票要求：所有发票需在出差结束后 30 天内提交财务。",
        ),
        "年假": (
            "年假与调休规定",
            "年假天数：入职满一年享受 5 天带薪年假，满三年 10 天，满五年 15 天。\n\n"
            "调休规则：加班可申请调休，调休有效期 3 个月，过期作废。",
        ),
    }
    ids = {}
    for key, (name, content) in docs.items():
        r = client.post(
            "/documents",
            json={"title": f"pytest-search-{tag}-{key}", "content": content},
        )
        assert r.status_code == 201
        doc_id = r.json()["id"]
        ids[key] = doc_id
        assert client.post(f"/documents/{doc_id}/chunks").status_code == 200
        assert client.post(f"/documents/{doc_id}/embeddings").status_code == 200
    return ids


def test_search_finds_expected_document(client):
    ids = make_corpus(client)
    r = client.post("/search", json={"question": "住宿费一晚最多能报多少钱？", "top_k": 3})
    assert r.status_code == 200
    hits = r.json()["hits"]
    assert hits
    assert hits[0]["doc_id"] == ids["报销"]
    assert hits[0]["score"] > 0
    assert {"doc_id", "idx", "content", "score"} <= set(hits[0])


def test_keyword_route_finds_chunk_without_embedding(client):
    tag = uuid.uuid4().hex[:8]
    content = "内部系统代号为青苔计划，仅用于审批流程。"
    r = client.post(
        "/documents",
        json={"title": f"pytest-search-{tag}-keyword", "content": content},
    )
    assert r.status_code == 201
    doc_id = r.json()["id"]
    assert client.post(f"/documents/{doc_id}/chunks").status_code == 200

    # 故意不调用 /embeddings：向量路找不到它，只能靠关键词路命中
    r = client.post("/search", json={"question": "青苔计划是什么？", "top_k": 20})
    assert r.status_code == 200
    hits = r.json()["hits"]
    hit = next((h for h in hits if h["doc_id"] == doc_id), None)
    assert hit is not None
    assert hit["score"] > 0


def test_top_k_limits_result_size(client):
    make_corpus(client)
    r = client.post("/search", json={"question": "年假有几天？", "top_k": 1})
    assert r.status_code == 200
    assert len(r.json()["hits"]) == 1


def test_invalid_inputs_return_422(client):
    assert client.post("/search", json={"question": ""}).status_code == 422
    assert client.post("/search", json={"question": "x", "top_k": 0}).status_code == 422


def test_search_requires_auth(raw_client):
    r = raw_client.post("/search", json={"question": "随便问问"})
    assert r.status_code == 401
    assert r.json()["code"] == "UNAUTHORIZED"


def test_search_without_documents_returns_empty_hits(client):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS n FROM chunks")
            has_data = cur.fetchone()["n"] > 0
    finally:
        conn.close()
    if has_data:
        pytest.skip("库里有旧片段数据，跳过空库用例")
    r = client.post("/search", json={"question": "随便问问"})
    assert r.status_code == 200
    assert r.json()["hits"] == []
