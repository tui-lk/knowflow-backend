"""chunks 表的读写。"""

from db import get_connection
import numpy as np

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

def save_embeddings(doc_id, blobs):
    """按 idx 顺序写回向量:blobs[i] 对应 idx=i。"""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            for idx, blob in enumerate(blobs):
                cur.execute(
                    "UPDATE chunks SET embedding = %s WHERE doc_id = %s AND idx = %s",
                    (blob, doc_id, idx),
                )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def list_with_embeddings():
    """取出所有已向量化的片段（当前数据规模下全表扫描）。"""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, doc_id, idx, content, embedding FROM chunks "
                "WHERE embedding IS NOT NULL ORDER BY doc_id, idx"
            )
            return cur.fetchall()
    finally:
        conn.close()


def keyword_search(question, limit=20):
    """关键词路：MySQL 全文索引（ngram）按相关度取前 limit 条片段。"""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, doc_id, idx, content, "
                "MATCH(content) AGAINST(%s IN NATURAL LANGUAGE MODE) AS score "
                "FROM chunks "
                "WHERE MATCH(content) AGAINST(%s IN NATURAL LANGUAGE MODE) "
                "ORDER BY score DESC LIMIT %s",
                (question, question, limit),
            )
            return cur.fetchall()
    finally:
        conn.close()
