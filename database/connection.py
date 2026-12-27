import mysql.connector
from config import DB_CONFIG
def get_connection(): return mysql.connector.connect(**DB_CONFIG)
def fetch_all(query,params=None):
    conn=get_connection()
    try:
        cur=conn.cursor(dictionary=True); cur.execute(query,params or ()); return cur.fetchall()
    finally:
        cur.close(); conn.close()
def fetch_one(query,params=None):
    rows=fetch_all(query,params); return rows[0] if rows else None
def execute(query,params=None):
    conn=get_connection()
    try:
        cur=conn.cursor(); cur.execute(query,params or ()); conn.commit(); return cur.lastrowid,cur.rowcount
    except Exception:
        conn.rollback(); raise
    finally:
        cur.close(); conn.close()
def test_connection():
    conn=get_connection()
    try:
        cur=conn.cursor(); cur.execute("SELECT DATABASE()"); return cur.fetchone()[0]
    finally:
        cur.close(); conn.close()
