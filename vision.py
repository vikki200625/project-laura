import base64
import requests
import json
from PIL import ImageGrab
from io import BytesIO
from config import OLLAMA_URL, VISION_MODEL

def take_screenshot():
    screenshot = ImageGrab.grab()
    buffer = BytesIO()
    screenshot.save(buffer, format="PNG")
    buffer.seek(0)
    image_data = base64.b64encode(buffer.read()).decode("utf-8")
    return image_data

def analyze_screen(prompt="Describe everything you see on this screen in detail."):
    print("  📸 Taking screenshot...")
    image_data = take_screenshot()

    print("  🔍 Analyzing screen...")
    try:
        response = requests.post(OLLAMA_URL, json={
            "model": VISION_MODEL,
            "stream": False,
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                    "images": [image_data]
                }
            ]
        })
        result = response.json()
        return result.get("message", {}).get("content", "Could not analyze screen.")
    except Exception as e:
        return f"❌ Vision error: {e}"

def handle_vision_command(user_input):
    cmd = user_input.lower().strip()

    if any(p in cmd for p in ["what's on my screen", "whats on my screen", "what is on my screen"]):
        return analyze_screen("Describe everything you see on this screen in detail.")

    if any(p in cmd for p in ["read my screen", "read the screen", "read this"]):
        return analyze_screen("Read all the text visible on this screen word by word.")

    if any(p in cmd for p in ["explain this error", "what is this error", "whats this error"]):
        return analyze_screen("There is an error on this screen. Explain what the error means and how to fix it.")

    if any(p in cmd for p in ["summarize my screen", "summarize the screen", "summarize this"]):
        return analyze_screen("Give a short summary of what is currently on this screen.")

    if any(p in cmd for p in ["what am i looking at", "what is this", "describe my screen"]):
        return analyze_screen("Describe what the user is currently looking at on their screen.")

    if "screen" in cmd and any(p in cmd for p in ["see", "look", "check", "analyze", "analyse", "tell me"]):
        return analyze_screen("Describe everything you see on this screen and tell me what the user is doing.")

    return None