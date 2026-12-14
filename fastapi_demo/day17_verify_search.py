"""D17 验收:3 篇文档、5 个问题，看正确文档是否进 Top3。"""

import uuid

from db import get_connection
from verify_common import verified_client

BASE = "http://127.0.0.1:8022"
TAG = uuid.uuid4().hex[:6]

DOCS = [
    (
        "差旅报销制度",
        "出差交通：高铁二等座实报实销，飞机经济舱。\n\n"
        "住宿标准：一线城市每晚不超过 600 元，其他城市不超过 400 元。\n\n"
        "出差补贴：每人每天 100 元，按实际出差天数计算。\n\n"
        "发票要求：所有发票需在出差结束后 30 天内提交财务，逾期不予报销。",
    ),
    (
        "年假与调休规定",
        "年假天数：入职满一年享受 5 天带薪年假，满三年 10 天，满五年 15 天。\n\n"
        "调休规则：加班可申请调休，调休有效期 3 个月，过期作废。\n\n"
        "年假使用：年假不可跨年累计，当年未休完的部分最多顺延到次年三月。\n\n"
        "申请流程：提前三个工作日在系统提交，由直属主管审批。",
    ),
    (
        "代码评审规范",
        "评审人数：每个合并请求至少需要 1 名同事 approve 才能合并。\n\n"
        "提交规模：单次提交建议不超过 400 行，超过需要拆分。\n\n"
        "分支保护：禁止直接向 main 分支推送代码，必须走合并请求。\n\n"
        "持续集成:CI 必须全部通过，红色状态下不允许合并。",
    ),
]

CASES = [
    ("住宿费一晚最多能报多少钱？", "差旅报销制度"),
    ("入职三年可以休多少天年假？", "年假与调休规定"),
    ("调休没用完过期了怎么办？", "年假与调休规定"),
    ("PR 要几个人同意才能合？", "代码评审规范"),
    ("发票最晚什么时候提交？", "差旅报销制度"),
]


def run(client):
    ids = {}

    for i, (name, content) in enumerate(DOCS):
        r = client.post(
            f"{BASE}/documents",
            json={"title": f"pytest-search-{TAG}-{i}", "content": content},
        )
        r.raise_for_status()
        doc_id = r.json()["id"]
        ids[name] = doc_id
        client.post(f"{BASE}/documents/{doc_id}/chunks").raise_for_status()
        client.post(f"{BASE}/documents/{doc_id}/embeddings").raise_for_status()

    print("docs", {name: ids[name] for name, _ in DOCS})

    hits_count = 0
    for question, expected in CASES:
        r = client.post(f"{BASE}/search", json={"question": question, "top_k": 3})
        hits = r.json()["hits"]
        top = hits[0]
        ok = any(h["doc_id"] == ids[expected] for h in hits)
        hits_count += ok
        print(
            "PASS" if ok else "FAIL",
            f"top1_doc={top['doc_id']} score={top['score']}",
            "expected=" + expected,
        )

    print("RESULT", f"{hits_count}/5 命中")

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM documents WHERE title LIKE %s", ("pytest-search-%",))
        conn.commit()
    finally:
        conn.close()


def main():
    with verified_client(BASE, timeout=300) as client:
        run(client)


main()
