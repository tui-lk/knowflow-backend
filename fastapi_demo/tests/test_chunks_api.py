import uuid

import pytest

from db import get_connection


@pytest.fixture(autouse=True)
def cleanup():
    yield
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("DELETE FROM documents WHERE title LIKE %s", ("pytest-chunk-%",))
    conn.commit()
    conn.close()


def make_document(client):
    tag = uuid.uuid4().hex[:8]
    content = "\n\n".join(
        f"第{i}段。" + "这是一段用来测试切片的中文内容。" * 20 for i in range(1, 6)
    )
    r = client.post("/documents", json={"title": f"pytest-chunk-{tag}", "content": content})
    assert r.status_code == 201
    return r.json()["id"]


def test_chunk_creates_ordered_rows(client):
    doc_id = make_document(client)
    r = client.post(f"/documents/{doc_id}/chunks")
    assert r.status_code == 200
    data = r.json()
    assert data["doc_id"] == doc_id
    assert data["count"] >= 2

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT idx FROM chunks WHERE doc_id=%s ORDER BY idx", (doc_id,))
            idxs = [row["idx"] for row in cur.fetchall()]
    finally:
        conn.close()
    assert idxs == list(range(data["count"]))


def test_chunk_unknown_document_returns_404(client):
    r = client.post("/documents/999999999/chunks")
    assert r.status_code == 404
    assert r.json()["code"] == "NOT_FOUND"


def test_chunk_is_idempotent(client):
    doc_id = make_document(client)
    first = client.post(f"/documents/{doc_id}/chunks").json()["count"]
    second = client.post(f"/documents/{doc_id}/chunks").json()["count"]
    assert first == second

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS n FROM chunks WHERE doc_id=%s", (doc_id,))
            n = cur.fetchone()["n"]
    finally:
        conn.close()
    assert n == first
