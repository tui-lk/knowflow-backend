import uuid

import pytest
from fastapi.testclient import TestClient

import app as app_module
from db import get_connection
from services import chat_service, search_service
from tasks import make_task_token, parse_task_token


@pytest.fixture
def two_users(raw_client):
    """两个独立的真实用户 + 各自的已登录客户端；结束时级联清理。"""
    suffix = uuid.uuid4().hex[:8]
    usernames = [f"pytest-owner-{suffix}-a", f"pytest-owner-{suffix}-b"]
    headers = []
    user_ids = []
    for username in usernames:
        r = raw_client.post("/auth/register", json={"username": username, "password": "secret123"})
        assert r.status_code == 201, r.text
        r = raw_client.post("/auth/login", json={"username": username, "password": "secret123"})
        assert r.status_code == 200, r.text
        token = r.json()["access_token"]
        auth = {"Authorization": f"Bearer {token}"}
        me = raw_client.get("/auth/me", headers=auth)
        assert me.status_code == 200
        headers.append(auth)
        user_ids.append(me.json()["id"])

    yield (
        TestClient(app_module.app, headers=headers[0]),
        TestClient(app_module.app, headers=headers[1]),
        user_ids[0],
        user_ids[1],
    )

    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute(
            "DELETE FROM users WHERE username IN (%s, %s)",
            (usernames[0], usernames[1]),
        )
    conn.commit()
    conn.close()


def test_other_user_gets_404_on_all_document_operations(two_users):
    alice, bob, _, _ = two_users
    tag = uuid.uuid4().hex[:8]
    r = alice.post("/documents", json={"title": f"pytest-owner-doc-{tag}", "content": f"私密文档 {tag}"})
    assert r.status_code == 201, r.text
    doc_id = r.json()["id"]

    for suffix in ("chunks", "embeddings", "process"):
        r = bob.post(f"/documents/{doc_id}/{suffix}")
        assert r.status_code == 404, (suffix, r.text)
        assert r.json()["code"] == "NOT_FOUND"

    assert alice.post(f"/documents/{doc_id}/chunks").status_code == 200


def test_duplicate_content_is_scoped_per_owner(two_users):
    alice, bob, _, _ = two_users
    tag = uuid.uuid4().hex[:8]
    body = {"title": f"pytest-owner-dup-a-{tag}", "content": f"同一份正文 {tag}"}
    assert alice.post("/documents", json=body).status_code == 201

    r = bob.post("/documents", json={"title": f"pytest-owner-dup-b-{tag}", "content": body["content"]})
    assert r.status_code == 201, r.text

    r = alice.post("/documents", json={**body, "title": f"pytest-owner-dup-a2-{tag}"})
    assert r.status_code == 409
    assert r.json()["code"] == "CONFLICT"


def test_other_user_cannot_continue_someone_elses_session(two_users, monkeypatch):
    alice, bob, _, _ = two_users

    async def fake_chat(messages):
        return "固定回答"

    monkeypatch.setattr(chat_service, "ask_chat", fake_chat)

    r = alice.post("/chat", json={"question": "只属于 A 的会话"})
    assert r.status_code == 200, r.text
    session_id = r.json()["session_id"]

    r = bob.post("/chat", json={"session_id": session_id, "question": "继续 A 的会话"})
    assert r.status_code == 404
    assert r.json()["code"] == "NOT_FOUND"
    assert r.json()["msg"] == "会话不存在"

    r = alice.post("/chat", json={"session_id": session_id, "question": "A 继续自己的会话"})
    assert r.status_code == 200
    assert r.json()["session_id"] == session_id


def test_other_user_cannot_poll_task_status(two_users):
    _, bob, alice_id, _ = two_users
    token = make_task_token("abc", alice_id)
    r = bob.get(f"/tasks/{token}")
    assert r.status_code == 404
    assert r.json()["code"] == "NOT_FOUND"


def test_task_token_is_bound_to_owner_and_tamper_resistant():
    token = make_task_token("abc", 1)
    assert parse_task_token(token, 1) == "abc"
    assert parse_task_token(token, 2) is None
    assert parse_task_token(token[:-1] + ("0" if token[-1] != "0" else "1"), 1) is None
    assert parse_task_token("raw-celery-id", 1) is None


def test_search_does_not_return_another_users_chunks(two_users, monkeypatch):
    alice, bob, _, _ = two_users
    monkeypatch.setattr(
        search_service,
        "rerank",
        lambda question, hits, top_k=None: hits[:top_k] if top_k is not None else list(hits),
    )
    tag = uuid.uuid4().hex[:8]
    content = f"内部代号 青苔计划-{tag}，仅用于审批流程。"
    r = alice.post("/documents", json={"title": f"pytest-owner-search-{tag}", "content": content})
    assert r.status_code == 201, r.text
    doc_id = r.json()["id"]
    assert alice.post(f"/documents/{doc_id}/chunks").status_code == 200

    question = f"青苔计划-{tag} 是什么？"
    alice_hits = alice.post("/search", json={"question": question, "top_k": 5}).json()["hits"]
    assert any(hit["doc_id"] == doc_id for hit in alice_hits)

    bob_hits = bob.post("/search", json={"question": question, "top_k": 5}).json()["hits"]
    assert all(hit["doc_id"] != doc_id for hit in bob_hits)
