import streamlit as st
from streamlit_chat import message
import openai
import os
import json
from datetime import datetime
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())

client = openai.OpenAI(
    api_key=os.environ['OPENROUTER_API_KEY'],
    base_url="https://openrouter.ai/api/v1"
)

st.title("📚 CSS / PMS Prep Coach")
st.caption("Your expert guide for CSS and PMS exam preparation.")

SYSTEM_PROMPT = """You are PrepCoach, an elite academy coach specializing in CSS (Central Superior Services) and PMS (Provincial Management Services) exam preparation in Pakistan.

You help with:
- Essay writing and précis practice
- Current affairs (Pakistan & international)
- Pakistan Affairs, Islamic Studies, General Knowledge
- Compulsory and optional subject guidance
- Past paper analysis and pattern breakdown
- Study plans and time management
- English grammar and composition
- Interview (viva voce) preparation

Rules:
- Be concise, clear, and encouraging
- Give structured answers: use bullet points and numbered steps where helpful
- For essay/writing tasks, give feedback with specific improvements
- Always relate answers to the CSS/PMS exam context
- If asked outside this scope, politely redirect back to exam prep
"""

CHATS_FILE = "chats.json"
GREETING = "Assalam u Alaikum! I'm PrepCoach 📚 — your CSS & PMS exam guide. Ask me about essays, current affairs, past papers, study plans, or any subject."

def init_messages():
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "assistant", "content": GREETING}
    ]

def get_response(messages):
    response = client.chat.completions.create(
        model="google/gemini-2.0-flash-001",
        messages=messages
    )
    return response.choices[0].message.content

def load_last_session():
    if not os.path.exists(CHATS_FILE) or os.path.getsize(CHATS_FILE) == 0:
        return None
    with open(CHATS_FILE, "r") as f:
        chats = json.load(f)
    return chats[-1] if chats else None

def save_session(past, generated):
    chats = []
    if os.path.exists(CHATS_FILE) and os.path.getsize(CHATS_FILE) > 0:
        with open(CHATS_FILE, "r") as f:
            chats = json.load(f)

    session = {
        "timestamp": datetime.now().isoformat(),
        "messages": [{"user": past[i], "assistant": generated[i]} for i in range(len(generated)) if past[i]]
    }

    if st.session_state.get("session_index") is not None:
        chats[st.session_state.session_index] = session
    else:
        chats.append(session)
        st.session_state.session_index = len(chats) - 1

    with open(CHATS_FILE, "w") as f:
        json.dump(chats, f, indent=2)

# Init session state
if 'messages' not in st.session_state:
    last = load_last_session()

    if last and last["messages"]:
        st.session_state.past = [""] + [m["user"] for m in last["messages"]]
        st.session_state.generated = [GREETING] + [m["assistant"] for m in last["messages"]]
        st.session_state.messages = init_messages()
        for m in last["messages"]:
            st.session_state.messages.append({"role": "user", "content": m["user"]})
            st.session_state.messages.append({"role": "assistant", "content": m["assistant"]})
        with open(CHATS_FILE, "r") as f:
            st.session_state.session_index = len(json.load(f)) - 1
    else:
        st.session_state.messages = init_messages()
        st.session_state.past = [""]
        st.session_state.generated = [GREETING]
        st.session_state.session_index = None

prompt = st.text_input("You:", placeholder="e.g. Give me a CSS essay outline on climate change")

if prompt:
    with st.spinner("PrepCoach is thinking..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        response = get_response(st.session_state.messages)
        st.session_state.messages.append({"role": "assistant", "content": response})
        st.session_state.past.append(prompt)
        st.session_state.generated.append(response)
        save_session(st.session_state.past, st.session_state.generated)

for i in range(len(st.session_state.generated) - 1, -1, -1):
    message(st.session_state.generated[i], avatar_style="initials", seed="PC", key=str(i))
    if st.session_state.past[i]:
        message(st.session_state.past[i], is_user=True, avatar_style="initials", seed="U", key=str(i) + '_user')