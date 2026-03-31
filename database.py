import psycopg2
from config import DB_CONFIG

def get_db():
    return psycopg2.connect(**DB_CONFIG)

def setup_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS py_chat_history (
            id SERIAL PRIMARY KEY,
            role TEXT,
            content TEXT,
            created_at TIMESTAMP DEFAULT NOW()
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS user_memory (
            user_id TEXT PRIMARY KEY,
            summary TEXT,
            updated_at TIMESTAMP DEFAULT NOW()
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS todos (
            id SERIAL PRIMARY KEY,
            task TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT NOW()
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id SERIAL PRIMARY KEY,
            title TEXT,
            content TEXT,
            created_at TIMESTAMP DEFAULT NOW()
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS reminders (
            id SERIAL PRIMARY KEY,
            message TEXT,
            remind_at TIMESTAMP,
            done BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT NOW()
        )
    """)
    conn.commit()
    cur.close()
    conn.close()

def check_connection():
    try:
        conn = get_db()
        conn.close()
        return True
    except Exception as e:
        return False

def save_message(role, content):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO py_chat_history (role, content) VALUES (%s, %s)", (role, content))
    conn.commit()
    cur.close()
    conn.close()

def get_recent_messages(limit=10):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT role, content FROM py_chat_history ORDER BY id DESC LIMIT %s", (limit,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return list(reversed(rows))

def get_message_count():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM py_chat_history WHERE role = 'user'")
    count = cur.fetchone()[0]
    cur.close()
    conn.close()
    return count

def delete_all_memory():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM py_chat_history")
    cur.execute("DELETE FROM user_memory")
    conn.commit()
    cur.close()
    conn.close()
