"""D15 端到端验证：上传 -> 切片 -> 再切一次 -> 查库 -> 清理。只打印数字和 PASS/FAIL。"""

import uuid

from db import get_connection
from verify_common import verified_client

BASE = "http://127.0.0.1:8022"

PARA = (
    "企业知识库是把散落在文档、邮件、聊天记录里的信息集中起来，供检索和问答使用。"
    "它的价值在于把隐性知识显性化，让新人也能快速找到答案。"
    "建设知识库的第一步是文档入库，第二步是切片，第三步才是向量化和检索。"
)

TEXT = "\n\n".join(f"第{i}段：" + PARA * 3 for i in range(1, 6))
TEXT += "\n\n运行标记:" + uuid.uuid4().hex

failures = []


def check(label, cond, detail=""):
    tag = "PASS" if cond else "FAIL"
    print(f"{tag}  {label}  {detail}")
    if not cond:
        failures.append(label)


def run(client):
    r = client.post(f"{BASE}/documents", json={"title": "D15 切片验证", "content": TEXT})
    r.raise_for_status()
    doc_id = r.json()["id"]
    print("doc_id", doc_id)

    count = client.post(f"{BASE}/documents/{doc_id}/chunks").json()["count"]
    print("count", count)

    count_again = client.post(f"{BASE}/documents/{doc_id}/chunks").json()["count"]
    print("count_again", count_again)

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT idx, CHAR_LENGTH(content) AS len, content "
                "FROM chunks WHERE doc_id=%s ORDER BY idx",
                (doc_id,),
            )
            rows = cur.fetchall()

        print("rows", len(rows))
        print("lens", [x["len"] for x in rows])

        check("idx 从 0 连续", [x["idx"] for x in rows] == list(range(len(rows))))
        check("每片不超过 400 字", all(x["len"] <= 400 for x in rows))
        check("两次 count 相同", count == count_again == len(rows), f"{count}/{count_again}/{len(rows)}")
        check(
            "相邻片段重叠 50 字",
            all(b["content"][:50] == a["content"][-50:] for a, b in zip(rows, rows[1:])),
        )

        with conn.cursor() as cur:
            cur.execute("DELETE FROM documents WHERE id=%s", (doc_id,))
        conn.commit()

        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS n FROM chunks WHERE doc_id=%s", (doc_id,))
            left = cur.fetchone()["n"]
        check("删文档后片段级联清空", left == 0, f"剩 {left}")
    finally:
        conn.close()

    print("RESULT", "ALL PASS" if not failures else f"FAILED {failures}")


def main():
    with verified_client(BASE, timeout=60) as client:
        run(client)


main()
