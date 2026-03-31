import os
import subprocess
import platform
import shutil
import psutil
import re
from pathlib import Path

SYSTEM = platform.system()

# ─── SAFETY ───────────────────────────────────────────────
def confirm(action):
    answer = input(f"⚠️  Are you sure you want to {action}? (yes/no): ").strip().lower()
    return answer == "yes"

# ─── APP MAP ──────────────────────────────────────────────
APP_MAP = {
    "chrome":        "zen",
    "google chrome": "zen",
    "browser":       "zen",
    "notepad":       "notepad",
    "explorer":      "explorer",
    "file explorer": "explorer",
    "calculator":    "calc",
    "calc":          "calc",
    "spotify":       "spotify",
    "vscode":        "code",
    "vs code":       "code",
    "visual studio code": "code",
    "terminal":      "cmd",
    "cmd":           "cmd",
    "command prompt":"cmd",
    "paint":         "mspaint",
    "word":          "winword",
    "excel":         "excel",
    "task manager":  "taskmgr",
    "discord":       "discord",
    "whatsapp":      "whatsapp",
    "vlc":           "vlc",
    "steam":         "steam",
}

FOLDER_MAP = {
    "downloads":  Path.home() / "Downloads",
    "desktop":    Path.home() / "Desktop",
    "documents":  Path.home() / "Documents",
    "pictures":   Path.home() / "Pictures",
    "music":      Path.home() / "Music",
    "videos":     Path.home() / "Videos",
}

# ─── ACTIONS ──────────────────────────────────────────────
def open_app(app_name):
    cmd = APP_MAP.get(app_name.lower(), app_name)
    try:
        subprocess.Popen(cmd, shell=True)
        return f"✅ Opened {app_name}"
    except Exception as e:
        return f"❌ Could not open {app_name}: {e}"

def open_folder(folder_name):
    path = FOLDER_MAP.get(folder_name.lower(), folder_name)
    try:
        os.startfile(str(path)) if SYSTEM == "Windows" else subprocess.Popen(["xdg-open", str(path)])
        return f"✅ Opened {folder_name} folder"
    except Exception as e:
        return f"❌ Could not open folder: {e}"

def get_system_stats():
    cpu = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    return f"""
  💻 SYSTEM STATS
  ─────────────────────────
  CPU Usage    : {cpu}%
  RAM Used     : {ram.used // (1024**2)} MB / {ram.total // (1024**2)} MB ({ram.percent}%)
  Disk Used    : {disk.used // (1024**3)} GB / {disk.total // (1024**3)} GB ({disk.percent}%)
"""

def get_battery():
    try:
        battery = psutil.sensors_battery()
        if battery:
            status = "Charging ⚡" if battery.power_plugged else "On Battery 🔋"
            return f"  🔋 Battery: {battery.percent:.0f}% — {status}"
        return "  Battery info not available."
    except:
        return "  Battery info not available."

def get_running_processes(limit=10):
    procs = []
    for p in psutil.process_iter(['pid', 'name', 'cpu_percent']):
        try:
            procs.append(p.info)
        except:
            pass
    procs = sorted(procs, key=lambda x: x['cpu_percent'], reverse=True)[:limit]
    result = "\n  🔄 TOP PROCESSES\n  ─────────────────────────\n"
    for p in procs:
        result += f"  [{p['pid']}] {p['name']} — {p['cpu_percent']}% CPU\n"
    return result

def find_file(filename, search_path=None):
    search_path = search_path or str(Path.home())
    results = []
    try:
        for root, dirs, files in os.walk(search_path):
            dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['AppData', 'Windows', 'Program Files']]
            for f in files:
                if filename.lower() in f.lower():
                    results.append(os.path.join(root, f))
                if len(results) >= 5:
                    break
            if len(results) >= 5:
                break
    except PermissionError:
        pass
    if not results:
        return f"  ❌ No file found matching '{filename}'"
    result = f"  🔍 Found {len(results)} result(s):\n"
    for r in results:
        result += f"  → {r}\n"
    return result

def list_folder(path=None):
    path = path or os.getcwd()
    try:
        items = os.listdir(path)
        result = f"  📁 Contents of {path}:\n  ─────────────────────────\n"
        for item in sorted(items):
            full = os.path.join(path, item)
            icon = "📁" if os.path.isdir(full) else "📄"
            result += f"  {icon} {item}\n"
        return result
    except Exception as e:
        return f"  ❌ Error: {e}"

def shutdown_pc():
    if SYSTEM == "Windows":
        subprocess.run(["shutdown", "/s", "/t", "10"])
        return "  ⚠️ Shutting down in 10 seconds!"
    else:
        subprocess.run(["shutdown", "-h", "now"])
        return "  ⚠️ Shutting down now!"

def restart_pc():
    if SYSTEM == "Windows":
        subprocess.run(["shutdown", "/r", "/t", "10"])
        return "  ⚠️ Restarting in 10 seconds!"
    return "  ⚠️ Restarting now!"

def cancel_shutdown():
    if SYSTEM == "Windows":
        subprocess.run(["shutdown", "/a"])
    return "  ✅ Shutdown cancelled!"

# ─── NATURAL LANGUAGE PARSER ──────────────────────────────
def parse_natural_language(text):
    t = text.lower().strip()

    # ── OPEN APP ──
    open_patterns = [
        r"open (?:up )?(.+)",
        r"launch (.+)",
        r"start (.+)",
        r"can you open (.+)",
        r"hey,? open (.+)",
        r"please open (.+)",
        r"could you open (.+)",
        r"open (.+) for me",
        r"open (.+) please",
    ]
    for pattern in open_patterns:
        match = re.search(pattern, t)
        if match:
            target = match.group(1).strip().rstrip("?. ")
            # Remove filler words
            for filler in [" for me", " please", " now", " up"]:
                target = target.replace(filler, "").strip()
            if target in FOLDER_MAP:
                return open_folder(target)
            if target in APP_MAP or target.replace(" ", "") in APP_MAP:
                return open_app(target)
            # Try anyway
            return open_app(target)

    # ── BATTERY ──
    if any(p in t for p in ["battery", "how much charge", "charging", "power level"]):
        return get_battery()

    # ── SYSTEM STATS ──
    if any(p in t for p in ["system stats", "cpu", "ram usage", "memory usage", "disk space", "how is my pc", "pc performance", "system info", "system performance"]):
        return get_system_stats()

    # ── PROCESSES ──
    if any(p in t for p in ["processes", "running apps", "what's running", "whats running", "top processes"]):
        return get_running_processes()

    # ── FIND FILE ──
    find_patterns = [
        r"find (?:file )?(.+)",
        r"search for (?:file )?(.+)",
        r"where is (?:file )?(.+)",
        r"locate (?:file )?(.+)",
    ]
    for pattern in find_patterns:
        match = re.search(pattern, t)
        if match:
            filename = match.group(1).strip().rstrip("?. ")
            return find_file(filename)

    # ── SHUTDOWN ──
    if any(p in t for p in ["shutdown", "shut down", "turn off", "power off"]):
        if confirm("shutdown your PC"):
            return shutdown_pc()
        return "  [Cancelled.]"

    # ── RESTART ──
    if any(p in t for p in ["restart", "reboot", "restart pc"]):
        if confirm("restart your PC"):
            return restart_pc()
        return "  [Cancelled.]"

    # ── CANCEL SHUTDOWN ──
    if any(p in t for p in ["cancel shutdown", "abort shutdown"]):
        return cancel_shutdown()

    # ── LIST FOLDER ──
    list_patterns = [
        r"list (?:contents of )?(.+)",
        r"show (?:me )?(?:files in )?(.+) folder",
        r"what(?:'s| is) in (?:my )?(.+)(?: folder)?",
    ]
    for pattern in list_patterns:
        match = re.search(pattern, t)
        if match:
            path = match.group(1).strip().rstrip("?. ")
            if path in FOLDER_MAP:
                return list_folder(str(FOLDER_MAP[path]))
            return list_folder(path)

    return None  # Not a computer command

# ─── MAIN HANDLER ─────────────────────────────────────────
def handle_computer_command(user_input):
    # Try hardcoded commands first
    cmd = user_input.lower().strip()

    if cmd.startswith("open "):
        target = user_input[5:].strip()
        if target.lower() in FOLDER_MAP:
            return open_folder(target)
        return open_app(target)

    if cmd in ["system stats", "stats", "system info"]:
        return get_system_stats()

    if cmd in ["battery", "battery status"]:
        return get_battery()

    if cmd in ["processes", "running apps", "top processes"]:
        return get_running_processes()

    if cmd.startswith("find file "):
        return find_file(user_input[10:].strip())

    if cmd.startswith("list "):
        path = user_input[5:].strip()
        if path.lower() in FOLDER_MAP:
            return list_folder(str(FOLDER_MAP[path.lower()]))
        return list_folder(path)

    if cmd == "shutdown":
        if confirm("shutdown your PC"):
            return shutdown_pc()
        return "  [Cancelled.]"

    if cmd == "restart":
        if confirm("restart your PC"):
            return restart_pc()
        return "  [Cancelled.]"

    if cmd == "cancel shutdown":
        return cancel_shutdown()

    # Try natural language parsing
    return parse_natural_language(user_input)