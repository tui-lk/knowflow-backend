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
        cur.execute("DELETE FROM users WHERE username LIKE %s", ("pytest-auth-%",))
    conn.commit()
    conn.close()


def make_username():
    return f"pytest-auth-{uuid.uuid4().hex[:8]}"


def test_register_returns_201():
    u = make_username()
    r = client.post("/auth/register", json={"username": u, "password": "secret123"})
    assert r.status_code == 201
    data = r.json()
    assert data["username"] == u
    assert "password" not in data


def test_register_duplicate_returns_409():
    u = make_username()
    body = {"username": u, "password": "secret123"}
    assert client.post("/auth/register", json=body).status_code == 201
    r = client.post("/auth/register", json=body)
    assert r.status_code == 409
    assert r.json()["code"] == "CONFLICT"


def test_login_returns_token_and_me():
    u = make_username()
    client.post("/auth/register", json={"username": u, "password": "secret123"})
    r = client.post("/auth/login", json={"username": u, "password": "secret123"})
    assert r.status_code == 200
    token = r.json()["access_token"]
    assert token

    me = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["username"] == u


def test_login_wrong_password_returns_401():
    u = make_username()
    client.post("/auth/register", json={"username": u, "password": "secret123"})
    r = client.post("/auth/login", json={"username": u, "password": "wrongpass"})
    assert r.status_code == 401
    assert r.json()["code"] == "UNAUTHORIZED"


def test_me_without_token_returns_401():
    r = client.get("/auth/me")
    assert r.status_code == 401
    assert r.json()["code"] == "UNAUTHORIZED"
