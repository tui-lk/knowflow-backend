import pymysql

from core.config import DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME

conn = pymysql.connect(
    host=DB_HOST,
    port=DB_PORT,
    user=DB_USER,
    password=DB_PASSWORD,
    database=DB_NAME,
    charset="utf8mb4",
)
with conn.cursor() as cur:
    cur.execute("SELECT VERSION(), DATABASE(), USER()")
    print(cur.fetchone())
conn.close()