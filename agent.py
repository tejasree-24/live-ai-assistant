import os
from dotenv import load_dotenv
import google.generativeai as genai
from tavily import TavilyClient
from memory import list_conversations, load_conversation, save_conversation, new_chat_id

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

def web_search(query: str) -> str:
    """Search the web for current information and return a summary."""
    print(f"🔍 Searching for: {query}")   # add this line
    results = tavily.search(query, max_results=5, include_answer=True)
    return str(results)

model = genai.GenerativeModel(
    "gemini-2.5-flash",
    tools=[web_search],
    system_instruction=(
        "You are a live AI assistant with access to a web_search tool. "
        "Rules you must follow:\n"
        "1. For any question involving current events, dates, prices, people's current roles, "
        "or anything that could have changed recently, ALWAYS call web_search before answering — "
        "even if you think you already know the answer.\n"
        "2. If you get search results, base your answer on them, not on your own prior knowledge.\n"
        "3. If different search results disagree with each other, say so explicitly instead of "
        "picking one silently.\n"
        "4. If you searched and still couldn't find a clear answer, say 'I couldn't verify this' "
        "instead of guessing.\n"
        "5. For timeless facts (math, definitions, general knowledge that doesn't change), "
        "you don't need to search.\n"
        "6. Keep answers concise and mention what source the info came from when relevant."
    )
)

# Resume the most recently updated conversation, or start a new one if none exist
conversations = list_conversations()
if conversations:
    chat_id = conversations[0]["id"]
    past_data = load_conversation(chat_id)
else:
    chat_id = new_chat_id()
    past_data = {"messages": []}

gemini_format_history = [
    {"role": m["role"], "parts": [m["text"]]} for m in past_data["messages"]
]
chat = model.start_chat(
    history=gemini_format_history,
    enable_automatic_function_calling=True
)

print("AI: Hi! I remember our past conversations. Type 'exit' to quit.")

while True:
    user_input = input("You: ")
    if user_input.lower() == "exit":
        save_conversation(chat_id, chat)   # save before quitting
        print("AI: Saved our conversation. Bye!")
        break
    response = chat.send_message(user_input)
    print("AI:", response.text)
    save_conversation(chat_id, chat)   # also save after every message, so nothing's lost if it crashes