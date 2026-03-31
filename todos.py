from database import get_db

def get_todos_text():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, task, status FROM todos ORDER BY id")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    if not rows:
        return "No todos yet."
    result = ""
    for row in rows:
        icon = "✅" if row[2] == "done" else "⏳"
        result += f"{icon} [{row[0]}] {row[1]}\n"
    return result

def add_todo(task):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO todos (task) VALUES (%s)", (task,))
    conn.commit()
    cur.close()
    conn.close()

def show_todos():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, task, status FROM todos ORDER BY id")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

def complete_todo(todo_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE todos SET status = 'done' WHERE id = %s", (todo_id,))
    conn.commit()
    cur.close()
    conn.close()

def delete_todo(todo_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM todos WHERE id = %s", (todo_id,))
    conn.commit()
    cur.close()
    conn.close()

def get_pending_count():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM todos WHERE status = 'pending'")
    count = cur.fetchone()[0]
    cur.close()
    conn.close()
    return count
