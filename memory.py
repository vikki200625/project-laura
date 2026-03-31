import requests
from database import get_db
from config import OLLAMA_URL, SUMMARY_MODEL

def get_summary():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT summary FROM user_memory WHERE user_id = 'default_user'")
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row[0] if row else "Nothing known about the user yet. Learn as you chat."

def save_summary(summary):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO user_memory (user_id, summary, updated_at)
        VALUES ('default_user', %s, NOW())
        ON CONFLICT (user_id)
        DO UPDATE SET summary = %s, updated_at = NOW()
    """, (summary, summary))
    conn.commit()
    cur.close()
    conn.close()

def delete_summary():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM user_memory")
    conn.commit()
    cur.close()
    conn.close()

def summarize_history():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT content FROM py_chat_history WHERE role = 'user' ORDER BY id DESC LIMIT 50")
    rows = cur.fetchall()
    cur.close()
    conn.close()

    combined = "\n".join([row[0] for row in rows])
    if not combined.strip():
        return False

    response = requests.post(OLLAMA_URL, json={
        "model": SUMMARY_MODEL,
        "stream": False,
        "messages": [{"role": "user", "content": f"Summarize all personal facts, preferences, habits, interests and important information about the user from these messages:\n{combined}"}]
    })

    summary = response.json().get("message", {}).get("content", "")
    if summary:
        save_summary(summary)
        return True
    return False
