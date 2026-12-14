import uuid

import pytest

from db import get_connection


@pytest.fixture(autouse=True)
def cleanup():
    yield
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("DELETE FROM documents WHERE title LIKE %s", ("pytest-%",))
    conn.commit()
    conn.close()


def make_body():
    tag = uuid.uuid4().hex[:8]
    return {
        "title": f"pytest-{tag}",
        "content": f"pytest 内容 {tag}",
        "source": "pytest.md",
        "file_type": "md",
    }


def test_create_returns_201(client):
    r = client.post("/documents", json=make_body())
    assert r.status_code == 201
    data = r.json()
    assert data["id"] > 0
    assert data["title"].startswith("pytest-")
    assert data["status"] == "uploaded"
    assert "content" not in data          # response_model 过滤
    assert "content_hash" not in data


def test_duplicate_returns_409(client):
    body = make_body()
    assert client.post("/documents", json=body).status_code == 201
    r = client.post("/documents", json=body)
    assert r.status_code == 409
    data = r.json()
    assert data["code"] == "CONFLICT"
    assert "已存在" in data["msg"]


def test_invalid_title_returns_422(client):
    r = client.post("/documents", json={"title": "", "content": "x"})
    assert r.status_code == 422
    data = r.json()
    assert data["ok"] is False
    assert data["errors"][0]["field"] == "title"


def test_upload_requires_auth(raw_client):
    r = raw_client.post("/documents", json=make_body())
    assert r.status_code == 401
    assert r.json()["code"] == "UNAUTHORIZED"
