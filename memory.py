import json
import os
from datetime import datetime

MEMORY_DIR = "chat_history"

def ensure_dir():
    if not os.path.exists(MEMORY_DIR):
        os.makedirs(MEMORY_DIR)

def list_conversations():
    """Return list of {id, title} for all saved conversations, newest first."""
    ensure_dir()
    convos = []
    for filename in os.listdir(MEMORY_DIR):
        if filename.endswith(".json"):
            path = os.path.join(MEMORY_DIR, filename)
            with open(path, "r") as f:
                data = json.load(f)
            convos.append({
                "id": filename.replace(".json", ""),
                "title": data.get("title", "Untitled chat"),
                "updated": data.get("updated", "")
            })
    convos.sort(key=lambda c: c["updated"], reverse=True)
    return convos

def load_conversation(chat_id):
    path = os.path.join(MEMORY_DIR, f"{chat_id}.json")
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    return {"title": "New chat", "messages": [], "updated": ""}

def save_conversation(chat_id, chat, title=None):
    ensure_dir()
    messages = [
        {"role": m.role, "text": m.parts[0].text} for m in chat.history
    ]
    path = os.path.join(MEMORY_DIR, f"{chat_id}.json")

    # Keep existing title unless a new one is given
    existing_title = title
    if existing_title is None and os.path.exists(path):
        with open(path, "r") as f:
            existing_title = json.load(f).get("title")
    if not existing_title:
        existing_title = messages[0]["text"][:40] + "..." if messages else "New chat"

    data = {
        "title": existing_title,
        "messages": messages,
        "updated": datetime.now().isoformat()
    }
    with open(path, "w") as f:
        json.dump(data, f, indent=2)

def new_chat_id():
    return datetime.now().strftime("chat_%Y%m%d_%H%M%S")