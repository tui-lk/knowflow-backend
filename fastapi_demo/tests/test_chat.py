from fastapi.testclient import TestClient

import app as app_module


def test_chat_unknown_session_returns_404(client):
    r = client.post("/chat", json={"session_id": 999999, "question": "你好"})
    assert r.status_code == 404
    data = r.json()
    assert data["ok"] is False
    assert data["code"] == "NOT_FOUND"
    assert data["msg"] == "会话不存在"


def test_chat_empty_question_returns_422(client):
    r = client.post("/chat", json={"question": ""})
    assert r.status_code == 422
    data = r.json()
    assert data["code"] == "VALIDATION_ERROR"
    assert data["errors"][0]["field"] == "question"


def test_chat_too_long_returns_413(client):
    r = client.post("/chat", json={"question": "a" * 3000})
    assert r.status_code == 413
    data = r.json()
    assert data["code"] == "PAYLOAD_TOO_LARGE"


def test_chat_requires_auth(raw_client):
    r = raw_client.post("/chat", json={"question": "hi"})
    assert r.status_code == 401
    assert r.json()["code"] == "UNAUTHORIZED"


def test_unhandled_error_returns_500(monkeypatch, auth_headers):
    def boom(*args, **kwargs):
        raise RuntimeError("测试用，故意炸")

    monkeypatch.setattr("routers.chat.chat", boom)
    client = TestClient(app_module.app, raise_server_exceptions=False, headers=auth_headers)
    r = client.post("/chat", json={"session_id": 999999, "question": "hi"})
    assert r.status_code == 500
    data = r.json()
    assert data["ok"] is False
    assert data["code"] == "INTERNAL_ERROR"
    assert data["msg"] == "服务器内部错误"
