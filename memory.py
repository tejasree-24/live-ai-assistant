import json
import os

MEMORY_FILE = "memory.json"

def load_history():
    """Load past conversation from file, if it exists."""
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r") as f:
            data = json.load(f)
        return data
    return []

def save_history(chat):
    """Save the current chat's full history to file."""
    history = []
    for message in chat.history:
        history.append({
            "role": message.role,
            "text": message.parts[0].text
        })
    with open(MEMORY_FILE, "w") as f:
        json.dump(history, f, indent=2)