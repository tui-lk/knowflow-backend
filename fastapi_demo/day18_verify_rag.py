"""D18 验收：有答案能答对带引用；没答案不许瞎编。"""

import uuid

from db import get_connection
from verify_common import verified_client

BASE = "http://127.0.0.1:8022"
TAG = uuid.uuid4().hex[:6]

DOCS = {
    "报销": (
        "差旅报销制度",
        "住宿标准：一线城市每晚不超过 600 元，其他城市不超过 400 元。\n\n"
        "发票要求：所有发票需在出差结束后 30 天内提交财务。",
    ),
    "年假": (
        "年假与调休规定",
        "年假天数：入职满一年享受 5 天带薪年假，满三年 10 天，满五年 15 天。\n\n"
        "调休规则：调休有效期 3 个月，过期作废。",
    ),
}

failures = []


def check(label, cond, detail=""):
    print(("PASS" if cond else "FAIL"), label, detail)
    if not cond:
        failures.append(label)


def run(client):
    ids = {}

    for key, (name, content) in DOCS.items():
        r = client.post(
            f"{BASE}/documents",
            json={"title": f"pytest-rag-{TAG}-{key}", "content": content},
        )
        r.raise_for_status()
        doc_id = r.json()["id"]
        ids[key] = doc_id
        client.post(f"{BASE}/documents/{doc_id}/chunks").raise_for_status()
        client.post(f"{BASE}/documents/{doc_id}/embeddings").raise_for_status()

    data = client.post(
        f"{BASE}/rag/ask", json={"question": "一线城市住宿费一晚最多能报多少钱？"}
    ).json()
    print("answer1:", data["answer"])
    check("有引用来源", len(data["sources"]) > 0, f"{len(data['sources'])} 条")
    check("答案包含 600", "600" in data["answer"])
    check("第一名来源是报销文档", data["sources"][0]["doc_id"] == ids["报销"])

    data2 = client.post(
        f"{BASE}/rag/ask", json={"question": "公司创始人的名字是什么？"}
    ).json()
    print("answer2:", data2["answer"])
    keywords = ["没有", "未提", "不清楚", "无法", "不知道"]
    check("资料里没有时没有瞎编", any(k in data2["answer"] for k in keywords))

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM documents WHERE title LIKE %s", ("pytest-rag-%",))
        conn.commit()
    finally:
        conn.close()

    print("RESULT", "ALL PASS" if not failures else f"FAILED {failures}")


def main():
    with verified_client(BASE, timeout=300) as client:
        run(client)


main()
