import requests
import json
from config import OLLAMA_URL, OLLAMA_HEALTH_URL, CHAT_MODEL

def check_connection():
    try:
        response = requests.get(OLLAMA_HEALTH_URL, timeout=3)
        return response.status_code == 200
    except:
        return False

def chat_with_ollama(messages, model=None):
    from config import CHAT_MODEL
    model = model or CHAT_MODEL
    try:
        response = requests.post(OLLAMA_URL, json={
            "model": model,
            "stream": True,
            "messages": messages
        }, stream=True, timeout=120)

        full_reply = ""
        for line in response.iter_lines():
            if line:
                data = json.loads(line)
                chunk = data.get("message", {}).get("content", "")
                print(chunk, end="", flush=True)
                full_reply += chunk
                if data.get("done"):
                    break
        return full_reply

    except requests.exceptions.ConnectionError:
        return "[ERROR: Cannot connect to Ollama. Make sure it's running!]"
    except requests.exceptions.Timeout:
        return "[ERROR: Ollama timed out. Try again!]"
    except Exception as e:
        return f"[ERROR: {str(e)}]"