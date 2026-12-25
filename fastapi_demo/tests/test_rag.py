import asyncio

from services import rag_service


def test_build_messages_labels_sources():
    hits = [
        {"doc_id": 1, "idx": 0, "score": 0.9, "content": "甲内容"},
        {"doc_id": 2, "idx": 1, "score": 0.8, "content": "乙内容"},
    ]
    messages = rag_service.build_messages("问题？", hits)
    assert messages[0]["role"] == "system"
    assert "[1] 甲内容" in messages[1]["content"]
    assert "[2] 乙内容" in messages[1]["content"]
    assert messages[1]["content"].endswith("问题：问题？")


def test_no_context_skips_model(monkeypatch):
    monkeypatch.setattr(rag_service, "search", lambda *a, **k: [])
    result = asyncio.run(rag_service.rag_answer("随便问问", owner_id=1))
    assert result["answer"] == rag_service.EMPTY_ANSWER
    assert result["sources"] == []


def test_answer_carries_sources(monkeypatch):
    hits = [{"doc_id": 7, "idx": 0, "score": 0.5, "content": "资料正文"}]

    async def fake_chat(messages):
        return "固定答案 [1]"

    monkeypatch.setattr(rag_service, "search", lambda *a, **k: hits)
    monkeypatch.setattr(rag_service, "ask_chat", fake_chat)

    result = asyncio.run(rag_service.rag_answer("问题", owner_id=1))
    assert result["answer"] == "固定答案 [1]"
    assert len(result["sources"]) == 1
    assert result["sources"][0]["doc_id"] == 7
    assert result["sources"][0]["content"] == "资料正文"
