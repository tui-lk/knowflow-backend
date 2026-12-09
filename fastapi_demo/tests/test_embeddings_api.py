import uuid

import pytest
from fastapi.testclient import TestClient

import app as app_module
from db import get_connection

client = TestClient(app_module.app)


@pytest.fixture(autouse=True)
def cleanup():
    yield
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("DELETE FROM documents WHERE title LIKE %s", ("pytest-embed-%",))
    conn.commit()
    conn.close()


def make_document(content=None):
    tag = uuid.uuid4().hex[:8]
    if content is None:
        content = "\n\n".join(
            f"第{i}段。" + "这是用来测试向量化的中文内容。" * 30 for i in range(1, 4)
        )
    r = client.post("/documents", json={"title": f"pytest-embed-{tag}", "content": content})
    assert r.status_code == 201
    return r.json()["id"]


def test_embed_document_returns_512_dim():
    doc_id = make_document()
    assert client.post(f"/documents/{doc_id}/chunks").status_code == 200

    r = client.post(f"/documents/{doc_id}/embeddings")
    assert r.status_code == 200
    data = r.json()
    assert data["doc_id"] == doc_id
    assert data["dim"] == 512
    assert data["count"] >= 1

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT LENGTH(embedding) AS len FROM chunks WHERE doc_id=%s",
                (doc_id,),
            )
            lens = [x["len"] for x in cur.fetchall()]
    finally:
        conn.close()
    assert lens and all(n == 2048 for n in lens)


def test_embed_unknown_document_returns_404():
    r = client.post("/documents/999999999/embeddings")
    assert r.status_code == 404
    assert r.json()["code"] == "NOT_FOUND"


def test_embed_without_chunks_returns_zero():
    doc_id = make_document()          # 只上传，不切片
    r = client.post(f"/documents/{doc_id}/embeddings")
    assert r.status_code == 200
    assert r.json()["count"] == 0