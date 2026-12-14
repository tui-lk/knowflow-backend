"""验收脚本共用：注册临时用户、登录、给 httpx.Client 加 token、结束时删用户。"""

import uuid
from contextlib import contextmanager

import httpx

from db import get_connection

PASSWORD = "secret123"


def _delete_user(username):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM users WHERE username = %s", (username,))
        conn.commit()
    finally:
        conn.close()


@contextmanager
def verified_client(base, timeout=300):
    """yield 一个已登录的 httpx.Client；退出时删除临时用户。"""
    username = f"pytest-verify-{uuid.uuid4().hex[:8]}"
    try:
        with httpx.Client(base_url=base, trust_env=False, timeout=timeout) as client:
            r = client.post(
                "/auth/register",
                json={"username": username, "password": PASSWORD},
            )
            r.raise_for_status()
            r = client.post(
                "/auth/login", json={"username": username, "password": PASSWORD}
            )
            r.raise_for_status()
            token = r.json()["access_token"]
            client.headers["Authorization"] = f"Bearer {token}"
            yield client
    finally:
        _delete_user(username)
