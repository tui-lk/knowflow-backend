"""RAG 问答：检索 -> 拼 Prompt -> 调模型 -> 返回答案与引用。"""

import hashlib
import json

from fastapi.concurrency import run_in_threadpool

from core.cache import cache_get, cache_set
from services.ask_service import ask_chat
from services.search_service import search

SYSTEM_PROMPT = """你是企业知识库助手，只能依据用户提供的资料回答问题。

规则：
1. 资料里没有的信息，直接回答“资料中没有提到”，不要猜测，不要用你自己的知识补充。
2. 回答尽量简短，不超过三句话。
3. 每句引用资料的内容，在句末用 [编号] 标注来源，例如 [1]、[2]。"""

EMPTY_ANSWER = "知识库中还没有相关资料，请先上传文档。"
CACHE_TTL = 300


def build_messages(question, hits):
    blocks = [f"[{i}] {h['content']}" for i, h in enumerate(hits, start=1)]
    user = "资料：\n" + "\n\n".join(blocks) + f"\n\n问题：{question}"
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user},
    ]


def cache_key(question, top_k, owner_id):
    digest = hashlib.sha256(f"{owner_id}:{top_k}:{question}".encode()).hexdigest()
    return f"rag:answer:{digest}"


async def rag_answer(question, top_k=3, *, owner_id):
    key = cache_key(question, top_k, owner_id)

    cached = await run_in_threadpool(cache_get, key)
    if cached:
        data = json.loads(cached)
        data["cached"] = True
        return data

    hits = await run_in_threadpool(search, question, top_k, owner_id=owner_id)

    if not hits:
        return {"answer": EMPTY_ANSWER, "sources": [], "cached": False}

    answer = await ask_chat(build_messages(question, hits))
    result = {
        "answer": answer,
        "sources": [
            {
                "doc_id": h["doc_id"],
                "idx": h["idx"],
                "score": h["score"],
                "content": h["content"],
            }
            for h in hits
        ],
        "cached": False,
    }
    await run_in_threadpool(cache_set, key, json.dumps(result, ensure_ascii=False), CACHE_TTL)
    return result
