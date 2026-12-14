"""users 表读写。"""

import pymysql

from db import get_connection


class UsernameExistsError(Exception):
    """用户名已存在（唯一索引冲突）。"""


def create_user(username, password_hash):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
                (username, password_hash),
            )
            new_id = cur.lastrowid
        conn.commit()
        return new_id
    except pymysql.err.IntegrityError as e:
        conn.rollback()
        if e.args and e.args[0] == 1062:
            raise UsernameExistsError(username) from e
        raise
    finally:
        conn.close()


def find_by_username(username):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM users WHERE username = %s", (username,))
            return cur.fetchone()
    finally:
        conn.close()


def find_by_id(user_id):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM users WHERE id = %s", (user_id,))
            return cur.fetchone()
    finally:
        conn.close()
