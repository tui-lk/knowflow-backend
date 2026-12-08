"""chunks 表的读写。"""

from db import get_connection


def replace_chunks(doc_id, chunks):
    """先删后插，同一事务：要么整篇片段都换成新的，要么保持原样。"""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM chunks WHERE doc_id = %s", (doc_id,))
            for idx, content in enumerate(chunks):
                cur.execute(
                    "INSERT INTO chunks (doc_id, idx, content) VALUES (%s, %s, %s)",
                    (doc_id, idx, content),
                )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def list_by_doc(doc_id):
    """按 idx 顺序取出一篇文档的所有片段。"""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, idx, content FROM chunks WHERE doc_id = %s ORDER BY idx",
                (doc_id,),
            )
            return cur.fetchall()
    finally:
        conn.close()