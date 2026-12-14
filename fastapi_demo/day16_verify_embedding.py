"""D16 端到端验证：上传 -> 切片 -> 向量化 -> 查库比对 -> 清理。"""

import uuid

import numpy as np

from db import get_connection
from verify_common import verified_client

BASE = "http://127.0.0.1:8022"
DIM = 512
BLOB_LEN = DIM * 4

PARA = "企业知识库把散落在文档和邮件里的信息集中起来，供检索和问答使用。它的价值在于把隐性知识显性化，让新人也能快速找到答案。"
TEXT = "\n\n".join(f"第{i}段：" + PARA * 4 for i in range(1, 5))
TEXT += "\n\n标记:" + uuid.uuid4().hex

failures = []


def check(label, cond, detail=""):
    print(("PASS" if cond else "FAIL"), label, detail)
    if not cond:
        failures.append(label)


def read_blobs(doc_id):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT idx, LENGTH(embedding) AS len, embedding FROM chunks "
                "WHERE doc_id=%s ORDER BY idx",
                (doc_id,),
            )
            return cur.fetchall()
    finally:
        conn.close()


def run(client):
    r = client.post(f"{BASE}/documents", json={"title": "D16 向量验证", "content": TEXT})
    r.raise_for_status()
    doc_id = r.json()["id"]
    print("doc_id", doc_id)

    count = client.post(f"{BASE}/documents/{doc_id}/chunks").json()["count"]
    print("chunks", count)

    data = client.post(f"{BASE}/documents/{doc_id}/embeddings").json()
    print("embed", data)
    check("dim 是 512", data["dim"] == DIM)
    check("片数与切片一致", data["count"] == count)

    rows = read_blobs(doc_id)
    check("每片都有 embedding", all(x["embedding"] is not None for x in rows))
    check("blob 长度都是 2048 字节", all(x["len"] == BLOB_LEN for x in rows), str([x["len"] for x in rows]))

    norms = [round(float(np.linalg.norm(np.frombuffer(x["embedding"], dtype=np.float32))), 4) for x in rows]
    print("norms", norms)
    check("向量已归一化(范数≈1)", all(abs(n - 1.0) < 1e-3 for n in norms))

    first = [x["embedding"] for x in rows]
    client.post(f"{BASE}/documents/{doc_id}/embeddings")
    second = [x["embedding"] for x in read_blobs(doc_id)]
    check("重算一次结果完全一致（可复现）", first == second)

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM documents WHERE id=%s", (doc_id,))
        conn.commit()
    finally:
        conn.close()

    print("RESULT", "ALL PASS" if not failures else f"FAILED {failures}")


def main():
    with verified_client(BASE, timeout=300) as client:
        run(client)


main()
