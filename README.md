# 🔴 Live AI Assistant

A chatbot you can talk to that **looks up current information on the internet before answering**, and **remembers what you've talked about** even after you close it and come back later.

This document explains everything from scratch — what the project is, how it works, and exactly how to get it running on your own computer, even if you've never run a Python program before.

---

## Table of Contents

1. [What does this project actually do?](#1-what-does-this-project-actually-do)
2. [Why is it called "Live"?](#2-why-is-it-called-live)
3. [How it works, in plain English](#3-how-it-works-in-plain-english)
4. [What's in this project (file guide)](#4-whats-in-this-project-file-guide)
5. [Before you start: things you need](#5-before-you-start-things-you-need)
6. [Step-by-step setup](#6-step-by-step-setup)
7. [Getting your free API keys](#7-getting-your-free-api-keys)
8. [Running the assistant](#8-running-the-assistant)
9. [How "memory" works](#9-how-memory-works)
10. [Testing that everything is wired up correctly](#10-testing-that-everything-is-wired-up-correctly)
11. [Troubleshooting](#11-troubleshooting)
12. [Frequently asked questions](#12-frequently-asked-questions)
13. [Project status / known limitations](#13-project-status--known-limitations)

---

## 1. What does this project actually do?

It's a chatbot — similar in spirit to ChatGPT — that you can either use in your terminal (a plain black-and-white text window) or in your web browser (with a nicer chat interface).

You type a question, and the assistant answers it. What makes it different from just asking a normal chatbot is:

- **It can search the web.** If you ask something that could have changed recently (today's news, the current price of something, who holds a certain job right now, etc.), the assistant automatically performs a live web search behind the scenes and bases its answer on the fresh search results — instead of guessing from older training data.
- **It remembers your conversations — and keeps them separate.** Every question you ask and every answer it gives is saved to your computer. The web version even lets you keep multiple named conversations side by side (like ChatGPT's chat history sidebar) and switch between them, starting a brand-new one whenever you like.
- **It admits when it doesn't know.** The assistant is instructed to say "I couldn't verify this" rather than making something up, and to point out if different search results disagree with each other.

## 2. Why is it called "Live"?

"Live" refers to **live information from the internet** — not voice or audio. This is a **text-based** chatbot (you type, it types back). There is no microphone or speaker involved anywhere in this project.

## 3. How it works, in plain English

Think of it as three components working together:

```
   You type a question
          │
          ▼
 ┌────────────────────┐
 │   Google Gemini     │   ← the "brain" (an AI language model, like the
 │   (the AI model)    │     one behind ChatGPT, made by Google)
 └─────────┬───────────┘
           │ "I need current info to answer this — let me search"
           ▼
 ┌────────────────────┐
 │   Tavily             │  ← a web search service designed for AI tools.
 │   (web search tool)  │    Gemini calls this automatically when needed.
 └─────────┬───────────┘
           │ search results
           ▼
 ┌────────────────────┐
 │   Google Gemini     │   ← reads the search results and writes a
 │   (the AI model)    │     final answer for you, in plain English
 └─────────┬───────────┘
           │
           ▼
   Answer is shown to you,
   AND saved into that conversation's
   file inside the chat_history folder
```

Concretely:

1. You ask a question (in the terminal or in the browser).
2. The question is sent to **Google Gemini**, an AI language model (the "brain" that understands language and generates answers), using Google's `gemini-2.5-flash` model.
3. Gemini has been given access to a special tool called `web_search`. If Gemini decides your question needs up-to-date information, it automatically calls this tool — you don't have to ask it to search, it decides on its own based on rules it's been given (see below).
4. The `web_search` tool sends your query to **Tavily**, a search API built specifically for AI applications, and gets back a handful of relevant, current web results.
5. Gemini reads those results and writes a normal, human-readable answer, mentioning where the information came from when relevant.
6. The full conversation (your question + the AI's answer) is saved to a local file inside a folder called `chat_history/`, so it can be reloaded the next time you open that conversation.

The AI is also given a specific set of instructions ("system instructions") that tell it, among other things:
- Always search the web for anything time-sensitive (news, prices, current job-holders, etc.), even if it thinks it already knows the answer.
- Base its answer on the search results, not on its own possibly-outdated knowledge.
- Explicitly say so if different search results disagree.
- Say "I couldn't verify this" instead of guessing, if it can't find a clear answer.
- Skip searching for timeless facts (math, definitions, etc.) that don't change over time.

## 4. What's in this project (file guide)

| File | What it is | Do you need to touch it? |
|---|---|---|
| `agent.py` | The **command-line (terminal) version** of the assistant. Run this to chat in a plain text window. Resumes your most recent conversation automatically. | Run it, don't need to edit it |
| `app.py` | The **web browser version** of the assistant, built with a tool called Streamlit. Same brain, plus a sidebar for managing multiple separate conversations. | Run it, don't need to edit it |
| `memory.py` | A small helper file that knows how to create, list, load, and save conversations as files inside the `chat_history/` folder. Used by both `agent.py` and `app.py`. | No need to touch |
| `chat_history/` | A folder holding one `.json` file per saved conversation (e.g. `chat_20260701_102656.json`). Each file stores that conversation's title, all its messages, and when it was last updated. Created automatically the first time you chat — you don't need to create it yourself. It is *not* uploaded to GitHub (see `.gitignore`) because it's personal data. | No need to touch |
| `memory.json` | **Legacy file from an earlier version** of this project. It's no longer read or written by `agent.py` or `app.py` — all conversation storage now lives in `chat_history/` instead. Safe to delete. | Safe to delete |
| `test_chat.py` | A tiny script that just checks your Gemini API key works, by asking it to say hello. | Optional, useful for troubleshooting |
| `test_search.py` | A tiny script that just checks your Tavily API key works, by running one test search. | Optional, useful for troubleshooting |
| `requirements.txt` | The list of external Python packages (libraries) this project depends on, so they can all be installed with one command. | No need to touch |
| `.env` | **You create this yourself.** Holds your private API keys. Never shared or uploaded anywhere — it's excluded from git via `.gitignore`. | You create/edit this |
| `.gitignore` | Tells Git (the version-control tool) which files to never track/upload (like your `.env` secrets, the `chat_history/` folder, and temporary Python cache files). | No need to touch |

## 5. Before you start: things you need

- **A computer running Windows** (these instructions use PowerShell, which comes built into Windows).
- **Python** installed (version 3.9 or newer is recommended). If you're not sure whether you have it, see [step 1](#step-1-check-if-python-is-installed) below.
- **An internet connection** (needed both to install packages and for the assistant to actually search the web).
- **Two free API keys** — think of these as personal passwords that let this program use Google's AI and Tavily's search service on your behalf. Getting them is free and takes a couple of minutes; instructions are in [section 7](#7-getting-your-free-api-keys).
- No coding knowledge is required to *run* this project — just the ability to copy/paste commands into a terminal.

## 6. Step-by-step setup

Open **PowerShell** (search for "PowerShell" in the Windows Start menu) and navigate to the project folder:

```powershell
cd "E:\project\Live AI Assistant"
```

### Step 1: Check if Python is installed

```powershell
python --version
```

If you see something like `Python 3.11.5`, you're good — skip to Step 2.

If instead you get an error, or it opens the Microsoft Store, you need to install Python first: go to [python.org/downloads](https://www.python.org/downloads/), download the latest version, run the installer, and **make sure to check the box that says "Add Python to PATH"** during installation. Then reopen PowerShell and try the command again.

### Step 2: Install the required packages

This project depends on a few external libraries (pre-written code that this project builds on top of, instead of writing everything from scratch):

- `google-generativeai` — lets Python talk to Google's Gemini AI model
- `tavily-python` — lets Python talk to Tavily's web search service
- `streamlit` — powers the browser-based chat interface (`app.py`)
- `python-dotenv` — lets the program securely read your API keys from a `.env` file

Install all of them in one go with:

```powershell
pip install -r requirements.txt
```

This may take a minute or two. You'll see download/progress text scroll by — that's normal.

### Step 3: Create your `.env` file (your private API keys)

In the project folder, create a new file literally named `.env` (yes, starting with a dot, no other name). You can do this in PowerShell:

```powershell
New-Item -ItemType File -Path ".env"
```

Then open it in Notepad:

```powershell
notepad .env
```

Paste in the following, replacing the placeholder text with the real keys you'll get in the next section:

```
GEMINI_API_KEY=your_actual_gemini_key_here
TAVILY_API_KEY=your_actual_tavily_key_here
```

Save and close Notepad. **Never share this file or paste its contents anywhere public** — these keys are like passwords tied to your account and could be used by others to rack up usage on your behalf if leaked.

## 7. Getting your free API keys

### Google Gemini API key
1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey) and sign in with a Google account.
2. Click **"Create API key"**.
3. Copy the key it generates and paste it as the value of `GEMINI_API_KEY` in your `.env` file.

Gemini offers a free usage tier that's more than enough for personal experimentation with this project.

### Tavily API key
1. Go to [tavily.com](https://tavily.com) and sign up for a free account.
2. Once logged in, find your API key on your account/dashboard page.
3. Copy it and paste it as the value of `TAVILY_API_KEY` in your `.env` file.

Tavily also has a generous free tier for personal projects.

## 8. Running the assistant

You can run either version — they share the same "brain" and the same `chat_history/` storage, just with a different interface. Make sure you've completed [section 6](#6-step-by-step-setup) first (packages installed, `.env` file created with real keys).

### Option A: Terminal (command-line) version

```powershell
python agent.py
```

You'll see:
```
AI: Hi! I remember our past conversations. Type 'exit' to quit.
You:
```

Type your question after `You:` and press Enter. The assistant's reply appears after `AI:`. Keep chatting for as long as you like. When you're done, type:

```
exit
```

and press Enter — this saves your conversation and closes the program.

### Option B: Web browser version

```powershell
streamlit run app.py
```

This will automatically open a new tab in your default web browser at an address like `http://localhost:8501` (if it doesn't open automatically, copy that address into your browser manually). You'll see a page titled **"🔴 Live AI Assistant"** with:

- A **sidebar on the left** ("💬 Conversations") listing all your previously saved conversations by title, plus a **"➕ New Chat"** button at the top to start a fresh, empty conversation.
- A **chat box at the bottom** of the main area — type your question there and press Enter.

Click any conversation title in the sidebar to reopen it exactly where you left off. Click "➕ New Chat" any time to start an unrelated conversation without losing the old one — both are kept as separate files and both remain available afterward.

To stop the web app, go back to the PowerShell window and press `Ctrl + C`.

> **Note:** "localhost" means the web page is only running on *your own computer* — nobody else on the internet can access it unless you specifically set that up. It's not being published anywhere.

## 9. How "memory" works

Conversations are stored as individual files inside a folder called `chat_history/`, which is created automatically the first time you chat. Each conversation gets its own file, named after the moment it was started, for example:

```
chat_history/
├── chat_20260701_102656.json
└── chat_20260701_102847.json
```

Each file contains:
- **`title`** — a short label for the conversation, automatically generated from the first ~40 characters of your first message (so your sidebar entries are recognizable at a glance).
- **`messages`** — the full back-and-forth of that conversation (your messages and the AI's replies).
- **`updated`** — a timestamp of when the conversation was last added to, used to sort your conversation list with the most recently active one first.

The conversation is saved to disk after **every single message**, not just when you close the program — so if it crashes or you close the window unexpectedly, you don't lose anything.

- **In the web app (`app.py`):** the sidebar lists every file in `chat_history/` by its title. Clicking one reloads that exact conversation, including its full message history, so the AI picks up right where it left off. Clicking "➕ New Chat" creates a brand-new file and starts an empty conversation without touching your other ones.
- **In the terminal app (`agent.py`):** there's no sidebar (it's just plain text), so it automatically resumes whichever conversation was updated most recently. If none exist yet, it starts a new one.

If you want to delete a single conversation, just delete its file:
```powershell
Remove-Item chat_history\chat_20260701_102656.json
```

If you want to wipe **all** saved conversations and start completely fresh, delete the whole folder — it'll be recreated automatically the next time you chat:
```powershell
Remove-Item -Recurse chat_history
```

> **Note:** You may also see a file called `memory.json` sitting in the project folder — that's left over from an earlier version of this project that stored everything in one single file. It is no longer read or written by either `agent.py` or `app.py`, so it's safe to ignore or delete.

## 10. Testing that everything is wired up correctly

If you want to check your API keys are working *before* trying the full chatbot, two small test scripts are included:

```powershell
python test_chat.py
```
This just asks Gemini to say hello in one sentence and prints the response. If you see a friendly sentence printed, your `GEMINI_API_KEY` is working.

```powershell
python test_search.py
```
This runs one test web search ("who won the latest T20 World Cup") through Tavily and prints the raw results. If you see a block of search result data printed (not an error), your `TAVILY_API_KEY` is working.

## 11. Troubleshooting

**`python` is not recognized as a command**
Python isn't installed, or wasn't added to your system PATH. Reinstall from [python.org](https://www.python.org/downloads/) and make sure to check "Add Python to PATH" during setup.

**`ModuleNotFoundError: No module named 'google.generativeai'`** (or similar for `tavily`, `streamlit`, `dotenv`)
The required packages aren't installed. Run `pip install -r requirements.txt` again from inside the project folder.

**An error mentioning `API key not valid`, `401`, or `Unauthorized`**
Double check your `.env` file — make sure there are no extra spaces, quotes, or typos around your keys, and that you copied the *entire* key from Google AI Studio / Tavily.

**Nothing happens / blank response**
Check your internet connection — both Gemini and Tavily require an active connection to work, since they're cloud services, not something running locally on your computer.

**The web page at `localhost:8501` won't load**
Make sure the `streamlit run app.py` command is still running in PowerShell (don't close that window). If you accidentally closed it, just run the command again.

**I want to see exactly what search Gemini is running**
The terminal version (`agent.py`) prints `🔍 Searching for: <query>` in the console every time it performs a web search, so you can watch it happen live.

**My sidebar conversation list looks empty even though I've chatted before**
Make sure you're running the app from inside the project folder (`E:\project\Live AI Assistant`) — the `chat_history/` folder is looked for relative to wherever you launched `streamlit run app.py` from. If you launched it from a different folder, it would create/look for `chat_history/` there instead.

## 12. Frequently asked questions

**Do I need to know how to code to use this?**
No — you only need to be able to copy/paste a handful of commands into PowerShell, as described in [section 6](#6-step-by-step-setup) and [section 8](#8-running-the-assistant).

**Is this the same as ChatGPT?**
No. It uses Google's Gemini model instead of OpenAI's, and it's a small custom project, not a commercial product. It adds two extra abilities on top of a plain AI model: live web search and persistent memory across sessions.

**Is my data private?**
Your conversations are stored locally on your own computer, as files inside the `chat_history/` folder — they aren't uploaded anywhere by this project. However, each message you send is naturally transmitted to Google's Gemini service (and, when a search happens, to Tavily's service) in order to generate a response, the same way any AI chatbot works. Refer to Google's and Tavily's own privacy policies for how they handle data sent to their APIs.

**Can I have more than one conversation at a time?**
Yes, in the web version — click "➕ New Chat" in the sidebar to start a new one at any time, and switch between all your saved conversations by clicking their titles. The terminal version only keeps one conversation active at a time (it automatically continues your most recent one).

**Does this cost money?**
Both Gemini and Tavily offer free tiers that are sufficient for personal, everyday use of this project. Heavy or commercial use could exceed free limits — check each provider's current pricing pages if you're concerned.

**Can I use this on Mac or Linux?**
Yes — the underlying Python code is not Windows-specific. You'd just use a regular Terminal app instead of PowerShell, and the setup commands are nearly identical (`python3` instead of `python` on some systems).

## 13. Project status / known limitations

This is a small, actively-evolving personal project, not a polished product. A few things worth knowing:

- There is no authentication/login system — anyone with access to your computer and this folder can read your saved conversations in `chat_history/` and (if they open the `.env` file) your API keys.
- The web version (`app.py`) is meant to be run locally on your own machine; it has not been configured or hardened for deployment to the public internet.
- There's no way to rename or delete a conversation from within the app yet — you'd need to rename/delete its file directly inside the `chat_history/` folder (see [section 9](#9-how-memory-works)).
- Occasionally a saved message may appear blank in a conversation file — this happens for turns where the AI only made a web-search tool call without also returning visible text; it doesn't affect how the assistant behaves, just how that one entry looks if you open the raw file.
