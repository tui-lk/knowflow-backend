import asyncio

import core.cache as cache_module
import core.limiter as limiter
from core.limiter import hit_limit
from services import rag_service


class FakeRedis:
    def __init__(self):
        self.store = {}

    def incr(self, key):
        self.store[key] = self.store.get(key, 0) + 1
        return self.store[key]

    def expire(self, key, seconds):
        pass

    def get(self, key):
        return self.store.get(key)

    def set(self, key, value, ex=None):
        self.store[key] = value


def test_hit_limit_allows_then_blocks(monkeypatch):
    fake = FakeRedis()
    monkeypatch.setattr(limiter, "get_redis", lambda: fake)

    for _ in range(3):
        assert hit_limit("u1", "rag", 3, 60) is False
    assert hit_limit("u1", "rag", 3, 60) is True
    # 不同用户互不影响
    assert hit_limit("u2", "rag", 3, 60) is False


def test_rate_limited_rag_returns_429(client, monkeypatch):
    monkeypatch.setattr(limiter, "hit_limit", lambda *a, **k: True)
    r = client.post("/rag/ask", json={"question": "hi"})
    assert r.status_code == 429
    assert r.json()["code"] == "TOO_MANY_REQUESTS"


def test_cache_roundtrip(monkeypatch):
    fake = FakeRedis()
    monkeypatch.setattr(cache_module, "get_redis", lambda: fake)
    cache_module.cache_set("k", "v", 60)
    assert cache_module.cache_get("k") == "v"


def test_rag_answer_uses_cache(monkeypatch):
    hits = [{"doc_id": 1, "idx": 0, "score": 0.9, "content": "资料"}]
    calls = {"n": 0}

    async def fake_chat(messages):
        calls["n"] += 1
        return "答案 [1]"

    monkeypatch.setattr(rag_service, "search", lambda *a, **k: hits)
    monkeypatch.setattr(rag_service, "ask_chat", fake_chat)

    store = {}
    monkeypatch.setattr(rag_service, "cache_get", lambda key: store.get(key))
    monkeypatch.setattr(rag_service, "cache_set", lambda key, value, ttl: store.__setitem__(key, value))

    first = asyncio.run(rag_service.rag_answer("问题", owner_id=1))
    second = asyncio.run(rag_service.rag_answer("问题", owner_id=1))

    assert calls["n"] == 1
    assert first["cached"] is False
    assert second["cached"] is True
    assert second["answer"] == first["answer"]


def test_rag_answer_cache_is_isolated_between_users(monkeypatch):
    hits = [{"doc_id": 1, "idx": 0, "score": 0.9, "content": "资料"}]
    calls = {"n": 0}

    async def fake_chat(messages):
        calls["n"] += 1
        return "答案 [1]"

    monkeypatch.setattr(rag_service, "search", lambda *a, **k: hits)
    monkeypatch.setattr(rag_service, "ask_chat", fake_chat)

    store = {}
    monkeypatch.setattr(rag_service, "cache_get", lambda key: store.get(key))
    monkeypatch.setattr(rag_service, "cache_set", lambda key, value, ttl: store.__setitem__(key, value))

    first = asyncio.run(rag_service.rag_answer("问题", owner_id=1))
    other = asyncio.run(rag_service.rag_answer("问题", owner_id=2))

    assert first["cached"] is False
    assert other["cached"] is False
    assert calls["n"] == 2
