import os
import streamlit as st
from dotenv import load_dotenv
import google.generativeai as genai
from tavily import TavilyClient
from memory import list_conversations, load_conversation, save_conversation, new_chat_id

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

st.set_page_config(page_title="Live AI Assistant", page_icon="🔴", layout="wide")

def web_search(query: str) -> str:
    """Search the web for current information and return a summary."""
    results = tavily.search(query, max_results=5, include_answer=True)
    return str(results)

def get_model():
    return genai.GenerativeModel(
        "gemini-2.5-flash",
        tools=[web_search],
        system_instruction=(
            "You are a live AI assistant with access to a web_search tool. "
            "Always search the web for current events, dates, prices, or anything "
            "that could have changed recently. If sources disagree, say so. "
            "If you're unsure, say 'I couldn't verify this' instead of guessing.\n\n"
            "IMPORTANT: You DO have memory of this conversation. The full message "
            "history is provided to you in context. If the user tells you their name "
            "or any fact earlier in this conversation, remember it and use it — do NOT "
            "say things like 'I don't have memory of past conversations.' Treat everything "
            "in this conversation's history as things you genuinely know and remember."
        )
    )

# ---------- SIDEBAR: conversation navigation ----------
with st.sidebar:
    st.markdown("## 💬 Conversations")

    if st.button("➕ New Chat", use_container_width=True):
        st.session_state.chat_id = new_chat_id()
        st.session_state.chat = get_model().start_chat(enable_automatic_function_calling=True)
        st.session_state.messages = []
        st.rerun()

    st.divider()

    conversations = list_conversations()
    for convo in conversations:
        label = convo["title"]
        if st.button(label, key=convo["id"], use_container_width=True):
            st.session_state.chat_id = convo["id"]
            data = load_conversation(convo["id"])
            st.session_state.messages = data["messages"]
            gemini_history = [
                {"role": m["role"], "parts": [m["text"]]} for m in data["messages"]
            ]
            st.session_state.chat = get_model().start_chat(
                history=gemini_history,
                enable_automatic_function_calling=True
            )
            st.rerun()

# ---------- Initialize session on first load ----------
if "chat_id" not in st.session_state:
    st.session_state.chat_id = new_chat_id()
    st.session_state.chat = get_model().start_chat(enable_automatic_function_calling=True)
    st.session_state.messages = []

# ---------- MAIN AREA ----------
if not st.session_state.messages:
    st.markdown(
        """
        <div style="text-align:center; padding-top:60px;">
            <h1>🔴 Live AI Assistant</h1>
            <p style="color:gray; font-size:18px;">
                Ask me anything — I search the web in real time to give you current, verified answers.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
else:
    st.markdown("### 🔴 Live AI Assistant")
    for msg in st.session_state.messages:
        role = "user" if msg["role"] == "user" else "assistant"
        with st.chat_message(role):
            st.write(msg["text"])

# ---------- Chat input ----------
user_input = st.chat_input("Ask me anything")

if user_input:
    with st.chat_message("user"):
        st.write(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Searching and thinking..."):
            response = st.session_state.chat.send_message(user_input)
        st.write(response.text)

    save_conversation(st.session_state.chat_id, st.session_state.chat)
    st.session_state.messages = load_conversation(st.session_state.chat_id)["messages"]
    st.rerun()