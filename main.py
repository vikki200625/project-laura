import os
from datetime import datetime

import colors
import database
import memory
import todos
import notes
import reminders
import ollama
import journal
import computer
import vision
from mood import detect_mood
from config import SYSTEM_PROMPT, JOURNAL_PROMPT, SUMMARIZE_EVERY, HISTORY_LIMIT

# ─── MODE ─────────────────────────────────────────────────
JOURNAL_MODE = False

def get_greeting():
    hour = datetime.now().hour
    if hour < 12:
        return "Good morning"
    elif hour < 17:
        return "Good afternoon"
    else:
        return "Good evening"

def show_startup():
    os.system('cls' if os.name == 'nt' else 'clear')
    print(colors.system("=" * 50))
    print(colors.system("  Vivek's AI Assistant"))
    print(colors.system("  Type 'help' to see all commands"))
    print(colors.system("=" * 50))

    db_ok = database.check_connection()
    ol_ok = ollama.check_connection()

    print(colors.success("  ✅ Postgres") if db_ok else colors.error("  ❌ Postgres — is Docker running?"))
    print(colors.success("  ✅ Ollama") if ol_ok else colors.error("  ❌ Ollama — run 'ollama serve'"))
    print(colors.system("=" * 50))

    greeting = get_greeting()
    pending = todos.get_pending_count()
    print(colors.assistant(f"\n  {greeting} Sir! 👋"))
    if pending > 0:
        print(colors.warning(f"  You have {pending} pending todo(s)! Type 'todos' to see them."))

    due = reminders.get_due_reminders()
    if due:
        print(colors.warning(f"\n  🔔 {len(due)} reminder(s) due:"))
        for r in due:
            print(colors.warning(f"     • {r[1]}"))
            reminders.mark_reminder_done(r[0])

    print()

def show_help():
    print(f"""{colors.Color.SYSTEM}
{'─' * 50}
  CHAT COMMANDS
{'─' * 50}
  quit                    → exit
  clear                   → clear screen
  history                 → show last 10 messages
  summary                 → update your profile
  delete memory           → wipe all history + profile
  delete summary          → wipe profile only

  TODO COMMANDS
{'─' * 50}
  todos                   → show your to-do list
  add todo <task>         → add a task
  done <number>           → mark task as done
  delete todo <number>    → delete a task

  NOTES COMMANDS
{'─' * 50}
  notes                   → show all notes
  add note <title>|<text> → save a note
  delete note <number>    → delete a note

  REMINDER COMMANDS
{'─' * 50}
  reminders               → show all reminders
  remind <msg> at <time>  → set reminder (e.g. remind call mom at 5pm)
  delete reminder <num>   → delete a reminder

  JOURNAL COMMANDS
{'─' * 50}
  start journal           → enter private journal mode
  journal history         → see past entries (inside journal mode)
  end journal             → return to assistant mode

  COMPUTER COMMANDS
{'─' * 50}
  open <app/folder>       → open app or folder naturally
  system stats            → CPU, RAM, disk usage
  battery                 → battery status
  processes               → running processes
  find file <name>        → search for a file
  list <path>             → list folder contents
  shutdown                → shutdown PC
  restart                 → restart PC

  VISION COMMANDS
{'─' * 50}
  what's on my screen     → full screen description
  read my screen          → reads all text on screen
  explain this error      → explains visible error
  summarize my screen     → quick screen summary
  what am i looking at    → general description

  help                    → show this menu
{'─' * 50}{colors.Color.RESET}""")

def show_history():
    msgs = database.get_recent_messages(limit=10)
    if not msgs:
        print(colors.system("[No history yet!]"))
        return
    print(f"\n{colors.Color.SYSTEM}{'─' * 50}{colors.Color.RESET}")
    for role, content in msgs:
        if role == "user":
            print(f"{colors.Color.USER}You: {content[:100]}{'...' if len(content) > 100 else ''}{colors.Color.RESET}")
        else:
            print(f"{colors.Color.ASSISTANT}Assistant: {content[:100]}{'...' if len(content) > 100 else ''}{colors.Color.RESET}")
    print(f"{colors.Color.SYSTEM}{'─' * 50}{colors.Color.RESET}\n")

def enter_journal_mode():
    print(f"\n{colors.Color.SYSTEM}{'─' * 50}")
    print("  📔 JOURNAL MODE")
    print("  You are now in your private journal.")
    print("  Type freely. Type 'end journal' to exit.")
    print(f"{'─' * 50}{colors.Color.RESET}\n")

def exit_journal_mode():
    print(f"\n{colors.Color.SYSTEM}{'─' * 50}")
    print("  Returning to assistant mode. Welcome back Sir! 👋")
    print(f"{'─' * 50}{colors.Color.RESET}\n")

def chat_journal(user_input, journal_history):
    messages = [{"role": "system", "content": JOURNAL_PROMPT.format(
        datetime=datetime.now().strftime("%A, %B %d %Y %I:%M %p")
    )}]
    for role, content in journal_history:
        messages.append({"role": role, "content": content})
    messages.append({"role": "user", "content": user_input})

    print(f"\n{colors.Color.ASSISTANT}Journal AI: ", end="", flush=True)
    reply = ollama.chat_with_ollama(messages)
    print(colors.Color.RESET)
    return reply

def main():
    global JOURNAL_MODE

    database.setup_db()
    journal.setup_journal()
    show_startup()

    journal_history = []

    while True:
        try:
            if JOURNAL_MODE:
                user_input = input(f"{colors.Color.USER}📔 You: {colors.Color.RESET}").strip()
            else:
                user_input = input(f"{colors.Color.USER}You: {colors.Color.RESET}").strip()
        except KeyboardInterrupt:
            print(f"\n{colors.system('Goodbye Sir! 👋')}")
            break

        if not user_input:
            continue

        cmd = user_input.lower()

        # ── JOURNAL MODE ──
        if JOURNAL_MODE:
            if cmd == "end journal":
                JOURNAL_MODE = False
                journal_history = []
                exit_journal_mode()
                continue

            if cmd == "journal history":
                rows = journal.get_journal_history(limit=5)
                if not rows:
                    print(colors.system("[No journal entries yet!]"))
                else:
                    print(f"\n{colors.Color.SYSTEM}{'─' * 50}{colors.Color.RESET}")
                    for row in rows:
                        print(f"{colors.Color.SYSTEM}[{row[1]}] {row[2][:100]}{'...' if len(row[2]) > 100 else ''}{colors.Color.RESET}")
                    print(f"{colors.Color.SYSTEM}{'─' * 50}{colors.Color.RESET}\n")
                continue

            journal.save_journal_entry(user_input)
            reply = chat_journal(user_input, journal_history)
            journal_history.append(("user", user_input))
            journal_history.append(("assistant", reply))
            continue

        # ── NORMAL MODE ──
        if cmd in ["quit", "exit", "bye"]:
            print(colors.system("Goodbye Sir! 👋"))
            break

        if cmd == "start journal":
            JOURNAL_MODE = True
            journal_history = []
            enter_journal_mode()
            continue

        if cmd == "clear":
            os.system('cls' if os.name == 'nt' else 'clear')
            show_startup()
            continue

        if cmd == "help":
            show_help()
            continue

        if cmd == "history":
            show_history()
            continue

        if cmd == "summary":
            print(colors.system("\n[Updating your profile...]"))
            if memory.summarize_history():
                print(colors.success("[Profile updated! ✅]\n"))
            else:
                print(colors.error("[Not enough chat history yet!]\n"))
            continue

        if cmd == "delete memory":
            confirm = input(colors.system("Are you sure? This deletes everything (yes/no): ")).strip().lower()
            if confirm == "yes":
                database.delete_all_memory()
                print(colors.success("[Memory cleared! 🧹]"))
            else:
                print(colors.system("[Cancelled.]"))
            continue

        if cmd == "delete summary":
            confirm = input(colors.system("Delete your profile/summary? (yes/no): ")).strip().lower()
            if confirm == "yes":
                memory.delete_summary()
                print(colors.success("[Profile cleared! 🧹]"))
            else:
                print(colors.system("[Cancelled.]"))
            continue

        if cmd == "todos":
            rows = todos.show_todos()
            if not rows:
                print(colors.system("[No todos yet Sir!]"))
            else:
                print(f"\n{colors.Color.SYSTEM}{'─' * 40}")
                print("  YOUR TO-DO LIST")
                print(f"{'─' * 40}{colors.Color.RESET}")
                for row in rows:
                    icon = "✅" if row[2] == "done" else "⏳"
                    print(f"  {icon} [{row[0]}] {row[1]}")
                print(f"{colors.Color.SYSTEM}{'─' * 40}{colors.Color.RESET}\n")
            continue

        if cmd.startswith("add todo "):
            task = user_input[9:].strip()
            if task:
                todos.add_todo(task)
                print(colors.success(f"[Todo added: {task} ✅]"))
            continue

        if cmd.startswith("done "):
            try:
                todo_id = int(user_input.split()[1])
                todos.complete_todo(todo_id)
                print(colors.success(f"[Task {todo_id} marked as done ✅]"))
            except:
                print(colors.error("[Usage: done <number>]"))
            continue

        if cmd.startswith("delete todo "):
            try:
                todo_id = int(user_input.split()[2])
                todos.delete_todo(todo_id)
                print(colors.success(f"[Task {todo_id} deleted 🗑️]"))
            except:
                print(colors.error("[Usage: delete todo <number>]"))
            continue

        if cmd == "notes":
            rows = notes.show_notes()
            if not rows:
                print(colors.system("[No notes yet Sir!]"))
            else:
                print(f"\n{colors.Color.SYSTEM}{'─' * 40}")
                print("  YOUR NOTES")
                print(f"{'─' * 40}{colors.Color.RESET}")
                for row in rows:
                    print(f"  [{row[0]}] {row[1]}")
                    print(f"       {row[2][:80]}{'...' if len(row[2]) > 80 else ''}")
                print(f"{colors.Color.SYSTEM}{'─' * 40}{colors.Color.RESET}\n")
            continue

        if cmd.startswith("add note "):
            rest = user_input[9:].strip()
            if "|" in rest:
                title, content = rest.split("|", 1)
                notes.add_note(title.strip(), content.strip())
                print(colors.success(f"[Note saved: {title.strip()} ✅]"))
            else:
                notes.add_note("Note", rest)
                print(colors.success("[Note saved ✅]"))
            continue

        if cmd.startswith("delete note "):
            try:
                note_id = int(user_input.split()[2])
                notes.delete_note(note_id)
                print(colors.success(f"[Note {note_id} deleted 🗑️]"))
            except:
                print(colors.error("[Usage: delete note <number>]"))
            continue

        if cmd == "reminders":
            rows = reminders.get_all_reminders()
            if not rows:
                print(colors.system("[No reminders yet Sir!]"))
            else:
                print(f"\n{colors.Color.SYSTEM}{'─' * 40}")
                print("  YOUR REMINDERS")
                print(f"{'─' * 40}{colors.Color.RESET}")
                for row in rows:
                    icon = "✅" if row[3] else "🔔"
                    print(f"  {icon} [{row[0]}] {row[1]} — {row[2].strftime('%b %d %I:%M %p')}")
                print(f"{colors.Color.SYSTEM}{'─' * 40}{colors.Color.RESET}\n")
            continue

        if cmd.startswith("remind ") and " at " in cmd:
            parts = user_input.split(" at ", 1)
            msg = parts[0][7:].strip()
            time_str = parts[1].strip()
            remind_at = reminders.parse_reminder_time(time_str)
            if remind_at:
                reminders.add_reminder(msg, remind_at)
                print(colors.success(f"[Reminder set: '{msg}' at {remind_at.strftime('%I:%M %p')} ✅]"))
            else:
                print(colors.error("[Could not parse time. Try: remind call mom at 5pm]"))
            continue

        if cmd.startswith("delete reminder "):
            try:
                r_id = int(user_input.split()[2])
                reminders.delete_reminder(r_id)
                print(colors.success(f"[Reminder {r_id} deleted 🗑️]"))
            except:
                print(colors.error("[Usage: delete reminder <number>]"))
            continue

        # ── VISION COMMANDS ──
        vision_result = vision.handle_vision_command(user_input)
        if vision_result is not None:
            print(colors.assistant(f"\n{vision_result}\n"))
            continue

        # ── COMPUTER COMMANDS ──
        computer_result = computer.handle_computer_command(user_input)
        if computer_result is not None:
            print(colors.success(computer_result))
            continue

        # ── AI CHAT ──
        mood = detect_mood(user_input)
        summary = memory.get_summary()
        history = database.get_recent_messages(limit=HISTORY_LIMIT)

        messages = [{"role": "system", "content": SYSTEM_PROMPT.format(
            summary=summary,
            datetime=datetime.now().strftime("%A, %B %d %Y %I:%M %p"),
            mood=mood,
            todos=todos.get_todos_text(),
            notes=notes.get_notes_text()
        )}]
        for role, content in history:
            messages.append({"role": role, "content": content})
        messages.append({"role": "user", "content": user_input})

        print(f"\n{colors.Color.ASSISTANT}Assistant: ", end="", flush=True)
        reply = ollama.chat_with_ollama(messages)
        print(colors.Color.RESET)

        database.save_message("user", user_input)
        database.save_message("assistant", reply)

        count = database.get_message_count()
        if count % SUMMARIZE_EVERY == 0:
            print(colors.system("\n[Auto-updating your profile...]"))
            memory.summarize_history()
            print(colors.success("[Profile updated! ✅]\n"))

if __name__ == "__main__":
    main()