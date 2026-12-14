import uuid

import pytest
from fastapi.testclient import TestClient

import app as app_module
from db import get_connection


@pytest.fixture(scope="session")
def raw_client():
    """未登录的客户端：用于认证流程与 401 用例。"""
    return TestClient(app_module.app)


@pytest.fixture(scope="session")
def auth_headers(raw_client):
    """注册一个测试用户并登录，返回带 Bearer token 的请求头。"""
    username = f"pytest-user-{uuid.uuid4().hex[:8]}"
    password = "secret123"

    r = raw_client.post("/auth/register", json={"username": username, "password": password})
    assert r.status_code == 201, r.text
    r = raw_client.post("/auth/login", json={"username": username, "password": password})
    assert r.status_code == 200, r.text
    token = r.json()["access_token"]

    yield {"Authorization": f"Bearer {token}"}

    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("DELETE FROM users WHERE username = %s", (username,))
    conn.commit()
    conn.close()


@pytest.fixture
def client(auth_headers):
    """默认带上登录凭证的客户端，业务接口测试用这个。"""
    return TestClient(app_module.app, headers=auth_headers)
