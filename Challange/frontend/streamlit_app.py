import streamlit as st
import requests

API = "http://localhost:8000/chat"
LANG_MAP = {"English": "en", "Urdu": "ur", "Hindi": "hi"}

st.set_page_config(page_title="AgriSmart AI", page_icon="🌱", layout="wide")

# Custom CSS
st.markdown("""
<style>
    .main { background-color: #f0f7f0; }
    .stButton>button {
        background-color: #2d7a2d;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 8px 20px;
    }
    .stButton>button:hover { background-color: #1f5c1f; }
    .chat-user { background:#d4edda; padding:10px; border-radius:10px; margin:5px 0; }
    .chat-ai { background:#fff3cd; padding:10px; border-radius:10px; margin:5px 0; }
</style>
""", unsafe_allow_html=True)

# Session init
if "chat" not in st.session_state:
    st.session_state.chat = []
if "logged" not in st.session_state:
    st.session_state.logged = False

# Sidebar
with st.sidebar:
    st.image("https://em-content.zobj.net/source/twitter/376/seedling_1f331.png", width=80)
    st.title("🌱 AgriSmart AI")
    st.markdown("---")

    if not st.session_state.logged:
        st.subheader("Login")
        name = st.text_input("👤 Name")
        location = st.text_input("📍 Location")
        language = st.selectbox("🌐 Language", LANG_MAP.keys())

        if st.button("🚀 Start Chat"):
            if name.strip() and location.strip():
                st.session_state.logged = True
                st.session_state.name = name
                st.session_state.location = location
                st.session_state.language = language
                st.rerun()
            else:
                st.warning("Please fill all fields")
    else:
        st.markdown(f"**👤** {st.session_state.name}")
        st.markdown(f"**📍** {st.session_state.location}")
        st.markdown(f"**🌐** {st.session_state.language}")
        st.markdown("---")
        if st.button("🔴 Logout"):
            st.session_state.logged = False
            st.session_state.chat = []
            st.rerun()

# Stop app if not logged
if not st.session_state.logged:
    st.markdown("## 🌱 Welcome to AgriSmart AI")
    st.markdown("**Agriculture expert AI for farmers** — Login to start chatting!")
    st.stop()

# Main Chat UI
st.header("💬 Ask AgriSmart AI")
st.markdown("*Agriculture expert AI — Ask about crops, diseases, weather, farming tips*")

col1, col2 = st.columns([4, 1])
with col1:
    query = st.text_input("Type your question (e.g. meri fasal pe peelay daagh aa rahe hain)", key="query_input")
with col2:
    st.markdown("<br>", unsafe_allow_html=True)
    send = st.button("📤 Send")

# Image upload
image = st.file_uploader("📸 Upload crop image (optional)", type=["jpg", "png"])

if send and query:
    payload = {
        "query": query,
        "language": LANG_MAP[st.session_state.language],
        "user_id": 1
    }
    with st.spinner("🤔 AgriSmart is thinking..."):
        try:
            r = requests.post(API, json=payload, timeout=60)
            answer = r.json().get("response", "No response")
        except Exception as e:
            answer = f"⚠️ Backend connection error: {e}"

    st.session_state.chat.append(("You 👤", query))
    st.session_state.chat.append(("AgriSmart 🌱", answer))

# Chat history
if st.session_state.chat:
    st.markdown("---")
    st.subheader("💬 Chat History")
    for role, msg in reversed(st.session_state.chat):
        if role.startswith("You"):
            st.markdown(f'<div class="chat-user"><b>{role}:</b> {msg}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="chat-ai"><b>{role}:</b> {msg}</div>', unsafe_allow_html=True)
