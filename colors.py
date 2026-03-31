class Color:
    USER      = "\033[96m"
    ASSISTANT = "\033[93m"
    SYSTEM    = "\033[90m"
    SUCCESS   = "\033[92m"
    ERROR     = "\033[91m"
    WARNING   = "\033[95m"
    RESET     = "\033[0m"

def user(text):
    return f"{Color.USER}{text}{Color.RESET}"

def assistant(text):
    return f"{Color.ASSISTANT}{text}{Color.RESET}"

def system(text):
    return f"{Color.SYSTEM}{text}{Color.RESET}"

def success(text):
    return f"{Color.SUCCESS}{text}{Color.RESET}"

def error(text):
    return f"{Color.ERROR}{text}{Color.RESET}"

def warning(text):
    return f"{Color.WARNING}{text}{Color.RESET}"
