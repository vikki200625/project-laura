from database import get_db
from datetime import datetime

def setup_journal():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS journal (
            id SERIAL PRIMARY KEY,
            session_date DATE DEFAULT CURRENT_DATE,
            entry TEXT,
            created_at TIMESTAMP DEFAULT NOW()
        )
    """)
    conn.commit()
    cur.close()
    conn.close()

def save_journal_entry(text):
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO journal (entry) VALUES (%s)",
        (text,)
    )
    conn.commit()
    cur.close()
    conn.close()

def get_journal_history(limit=5):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, session_date, entry, created_at
        FROM journal
        ORDER BY created_at DESC
        LIMIT %s
    """, (limit,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

def get_todays_entries():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT entry, created_at FROM journal
        WHERE session_date = CURRENT_DATE
        ORDER BY created_at
    """)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows