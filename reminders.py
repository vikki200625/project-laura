from database import get_db
from datetime import datetime

def add_reminder(message, remind_at):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO reminders (message, remind_at) VALUES (%s, %s)", (message, remind_at))
    conn.commit()
    cur.close()
    conn.close()

def get_due_reminders():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, message, remind_at FROM reminders
        WHERE done = FALSE AND remind_at <= NOW()
        ORDER BY remind_at
    """)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

def get_all_reminders():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, message, remind_at, done FROM reminders ORDER BY remind_at")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

def mark_reminder_done(reminder_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE reminders SET done = TRUE WHERE id = %s", (reminder_id,))
    conn.commit()
    cur.close()
    conn.close()

def delete_reminder(reminder_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM reminders WHERE id = %s", (reminder_id,))
    conn.commit()
    cur.close()
    conn.close()

def parse_reminder_time(time_str):
    """Parse time strings like '5pm', '17:00', '2026-02-20 15:00'"""
    formats = [
        "%Y-%m-%d %H:%M",
        "%Y-%m-%d %I:%M%p",
        "%I:%M%p",
        "%H:%M",
    ]
    time_str = time_str.strip()

    # Handle simple formats like 5pm, 9am
    import re
    match = re.match(r'^(\d{1,2})(am|pm)$', time_str.lower())
    if match:
        hour = int(match.group(1))
        period = match.group(2)
        if period == "pm" and hour != 12:
            hour += 12
        elif period == "am" and hour == 12:
            hour = 0
        now = datetime.now()
        remind_at = now.replace(hour=hour, minute=0, second=0, microsecond=0)
        return remind_at

    for fmt in formats:
        try:
            return datetime.strptime(time_str, fmt)
        except:
            continue
    return None
