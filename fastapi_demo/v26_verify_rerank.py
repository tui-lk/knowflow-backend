"""v2.6 验收：混合检索 + bge-reranker-base 精排。

验证：
1. 3 篇文档 + 5 个问题，最终 Top1 仍 5/5；
2. 打印 RRF 与 reranker 的 Top1 是否变化；
3. 最终 score 来自 reranker，落在 0~1 且降序；
4. 记录模型加载耗时和单次检索耗时。

真实加载 reranker（首次约 1GB 下载）；测试里用 monkeypatch 替身，不重复下载。
"""

import time
import uuid

from fastapi.testclient import TestClient

import app as app_module
from db import get_connection
from services import rerank_service, search_service

TAG = uuid.uuid4().hex[:6]
PREFIX = f"pytest-v26-{TAG}"
USER = f"pytest-v26-user-{TAG}"
PASSWORD = "secret123"

DOCS = {
    "报销": (
        "差旅报销制度",
        "出差交通：高铁二等座实报实销，飞机经济舱。\n\n"
        "住宿标准：一线城市每晚不超过 600 元，其他城市不超过 400 元。\n\n"
        "出差补贴：每人每天 100 元，按实际出差天数计算。\n\n"
        "发票要求：所有发票需在出差结束后 30 天内提交财务，逾期不予报销。",
    ),
    "年假": (
        "年假与调休规定",
        "年假天数：入职满一年享受 5 天带薪年假，满三年 10 天，满五年 15 天。\n\n"
        "调休规则：加班可申请调休，调休有效期 3 个月，过期作废。\n\n"
        "年假使用：年假不可跨年累计，当年未休完的部分最多顺延到次年三月。\n\n"
        "申请流程：提前三个工作日在系统提交，由直属主管审批。",
    ),
    "代码评审": (
        "代码评审规范",
        "评审人数：每个合并请求至少需要 1 名同事 approve 才能合并。\n\n"
        "提交规模：单次提交建议不超过 400 行，超过需要拆分。\n\n"
        "分支保护：禁止直接向 main 分支推送代码，必须走合并请求。\n\n"
        "持续集成:CI 必须全部通过，红色状态下不允许合并。",
    ),
}

CASES = [
    ("住宿费一晚最多能报多少钱？", "报销"),
    ("入职三年可以休多少天年假？", "年假"),
    ("调休没用完过期了怎么办？", "年假"),
    ("PR 要几个人同意才能合？", "代码评审"),
    ("发票最晚什么时候提交？", "报销"),
]

failures = []


def check(label, condition, detail=""):
    print(("PASS" if condition else "FAIL"), label, detail)
    if not condition:
        failures.append(label)


def upload(client):
    ids = {}
    for key, (title, content) in DOCS.items():
        r = client.post(
            "/documents",
            json={"title": f"{PREFIX}-{key}", "content": content},
        )
        r.raise_for_status()
        doc_id = r.json()["id"]
        ids[key] = doc_id
        client.post(f"/documents/{doc_id}/chunks").raise_for_status()
        client.post(f"/documents/{doc_id}/embeddings").raise_for_status()
    return ids


def cleanup():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM documents WHERE title LIKE %s", (PREFIX + "%",))
            cur.execute("DELETE FROM users WHERE username = %s", (USER,))
        conn.commit()
    finally:
        conn.close()


def main():
    raw = TestClient(app_module.app)
    assert raw.post(
        "/auth/register", json={"username": USER, "password": PASSWORD}
    ).status_code == 201
    token = raw.post(
        "/auth/login", json={"username": USER, "password": PASSWORD}
    ).json()["access_token"]
    client = TestClient(app_module.app, headers={"Authorization": f"Bearer {token}"})

    try:
        ids = upload(client)

        started = time.perf_counter()
        rerank_service.get_model()
        load_seconds = time.perf_counter() - started
        print("reranker load:", round(load_seconds, 2), "s")

        changed = 0
        query_seconds = []
        for question, expected in CASES:
            vector = search_service.vector_search(question, 20)
            keyword = search_service.keyword_hits(question, 20)
            rrf = search_service.rrf_fuse(
                [vector, keyword], search_service.RRF_K, 3
            )

            started = time.perf_counter()
            r = client.post("/search", json={"question": question, "top_k": 3})
            r.raise_for_status()
            query_seconds.append(time.perf_counter() - started)
            hits = r.json()["hits"]

            rrf_top1 = rrf[0]["doc_id"] if rrf else None
            final_top1 = hits[0]["doc_id"] if hits else None
            changed += rrf_top1 != final_top1

            check(
                f"最终 Top1 命中 {expected}",
                final_top1 == ids[expected],
                f"rrf_top1={rrf_top1} final_top1={final_top1}",
            )
            scores = [h["score"] for h in hits]
            check(
                "最终 score 在 0~1 且降序",
                all(0 <= s <= 1 for s in scores)
                and scores == sorted(scores, reverse=True),
                str(scores),
            )

        print("rerank 改变 Top1 的问题数:", changed)
        print("单次检索平均:", round(sum(query_seconds) / len(query_seconds), 3), "s")
    finally:
        cleanup()

    print("RESULT", "ALL PASS" if not failures else f"FAILED {failures}")
    if failures:
        raise SystemExit(1)


main()
