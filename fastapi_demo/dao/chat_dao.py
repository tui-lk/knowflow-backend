from db import get_connection



def create_session(owner_id, title=None):
    conn=get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO sessions (owner_id, title)" 
                "VALUES (%s, %s)",(owner_id, title)
            )
            new_id=cur.lastrowid
        conn.commit()
        return new_id
    finally:
        conn.close()


def get_session(session_id, owner_id):
    conn=get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM sessions WHERE id = %s AND owner_id = %s",(session_id, owner_id)
            )
            result=cur.fetchone()
            return result
    finally:
        conn.close()

def add_message(session_id, role, content):
    conn=get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO messages (session_id, role, content)" 
                "VALUES (%s, %s, %s)",(session_id, role, content)
            )
            new_msg_id=cur.lastrowid
        conn.commit()
        return new_msg_id
    finally:
        conn.close()

def list_messages(session_id):
    conn=get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, role, content FROM messages WHERE session_id = %s ORDER BY id",(session_id,)
            )
            result = cur.fetchall()
        return result
    finally:
        conn.close()
