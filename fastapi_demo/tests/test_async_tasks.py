import uuid

import pytest

import routers.documents as documents_router
from db import get_connection
from tasks import make_task_token


@pytest.fixture(autouse=True)
def cleanup():
    yield
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("DELETE FROM documents WHERE title LIKE %s", ("pytest-async-%",))
    conn.commit()
    conn.close()


@pytest.fixture
def fake_enqueue(monkeypatch):
    monkeypatch.setattr(
        documents_router, "enqueue_process", lambda doc_id, user_id: f"task-{doc_id}"
    )


def make_document(client):
    tag = uuid.uuid4().hex[:8]
    r = client.post(
        "/documents",
        json={"title": f"pytest-async-{tag}", "content": f"异步处理测试 {tag}"},
    )
    assert r.status_code == 201
    return r.json()["id"]


def test_process_enqueues_task(client, fake_enqueue):
    doc_id = make_document(client)
    r = client.post(f"/documents/{doc_id}/process")
    assert r.status_code == 202
    assert r.json() == {
        "doc_id": doc_id,
        "task_id": f"task-{doc_id}",
        "status": "queued",
    }


def test_process_unknown_document_returns_404(client, fake_enqueue):
    r = client.post("/documents/999999999/process")
    assert r.status_code == 404
    assert r.json()["code"] == "NOT_FOUND"


class FakeResult:
    def __init__(self, state, result=None):
        self.state = state
        self.result = result


def token_for_current_user(client, raw_task_id="abc"):
    me = client.get("/auth/me")
    assert me.status_code == 200
    return make_task_token(raw_task_id, me.json()["id"])


def test_task_status_success(client, monkeypatch):
    token = token_for_current_user(client)
    monkeypatch.setattr(
        documents_router,
        "AsyncResult",
        lambda task_id, app=None: FakeResult(
            "SUCCESS", {"doc_id": 7, "chunks": 2, "dim": 512}
        ),
    )
    r = client.get(f"/tasks/{token}")
    assert r.status_code == 200
    data = r.json()
    assert data["task_id"] == token
    assert data["state"] == "SUCCESS"
    assert data["result"] == {"doc_id": 7, "chunks": 2, "dim": 512}


def test_task_status_failure_hides_exception(client, monkeypatch):
    token = token_for_current_user(client)
    monkeypatch.setattr(
        documents_router,
        "AsyncResult",
        lambda task_id, app=None: FakeResult("FAILURE", RuntimeError("SECRET")),
    )
    r = client.get(f"/tasks/{token}")
    assert r.status_code == 200
    assert r.json()["state"] == "FAILURE"
    assert r.json()["result"] is None


def test_task_status_pending(client, monkeypatch):
    token = token_for_current_user(client)
    monkeypatch.setattr(
        documents_router,
        "AsyncResult",
        lambda task_id, app=None: FakeResult("PENDING"),
    )
    r = client.get(f"/tasks/{token}")
    assert r.status_code == 200
    assert r.json()["task_id"] == token
    assert r.json()["state"] == "PENDING"
    assert r.json()["result"] is None
