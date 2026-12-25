import pymysql
from db import get_connection


class DocumentExistsError(Exception):
    """同一份正文已经存在(content_hash 重复)。"""


def insert_document(owner_id, title, content, content_hash, source=None, file_type=None, status="uploaded"):
    conn=get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO documents (owner_id, title, content, content_hash, source, file_type, status)" 
                "VALUES (%s, %s, %s, %s, %s, %s, %s)", (owner_id, title, content, content_hash, source, file_type, status),
            )
            new_id=cur.lastrowid
        conn.commit()
        return new_id
    except pymysql.err.IntegrityError as e:
        conn.rollback()
        if e.args and e.args[0] == 1062:
            raise DocumentExistsError(content_hash) from e
        raise
    finally:
        conn.close()
    

def find_by_id(doc_id):
    conn=get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM documents WHERE id = %s",(doc_id,),
            )
            result=cur.fetchone()
            return result
    finally:
        conn.close()


def find_by_id_for_owner(doc_id, owner_id):
    """只返回属于当前用户的文档；别人的文档与不存在等价。"""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM documents WHERE id = %s AND owner_id = %s",
                (doc_id, owner_id),
            )
            return cur.fetchone()
    finally:
        conn.close()


def find_by_hash(owner_id, content_hash):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM documents WHERE owner_id = %s AND content_hash = %s",
                (owner_id, content_hash),
            )
            return cur.fetchone()
    finally:
        conn.close()


def update_status(doc_id, status):
    """更新文档处理状态（uploaded / processing / ready / failed）。"""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE documents SET status = %s WHERE id = %s",
                (status, doc_id),
            )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
