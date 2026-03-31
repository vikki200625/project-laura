def detect_mood(text):
    text = text.lower()
    if any(w in text for w in ["angry", "frustrated", "stupid", "hate", "annoying", "ugh"]):
        return "angry"
    elif any(w in text for w in ["sad", "depressed", "lonely", "upset", "cry", "tired"]):
        return "sad"
    elif any(w in text for w in ["haha", "lol", "funny", "joke", "roast"]):
        return "playful"
    elif any(w in text for w in ["help", "stuck", "problem", "issue", "error", "how"]):
        return "frustrated"
    else:
        return "neutral"
