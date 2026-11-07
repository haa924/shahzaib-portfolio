import streamlit as st
import requests

API = "http://localhost:8000/chat"

# Language mapping
LANG_MAP = {
    "Roman Urdu (رومن اردو)": "roman_ur",
    "English": "en",
    "Urdu Script (اردو رسم الخط)": "ur_script"
}

st.set_page_config(
    page_title="AgriSmart - Zarai AI Muawin",
    page_icon="🌱",
    layout="wide"
)

# Custom Styling
st.markdown("""
<style>
    .main-title {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1b5e20;
        margin-bottom: 0.2rem;
    }
    .sub-title {
        font-size: 1.05rem;
        color: #4f5b66;
        margin-bottom: 1.2rem;
    }
    .stChatMessage {
        border-radius: 12px;
        padding: 0.8rem;
        margin-bottom: 0.6rem;
    }
</style>
""", unsafe_allow_html=True)

# Session State Initialization
if "chat" not in st.session_state:
    st.session_state.chat = [
        {
            "role": "assistant",
            "content": "Assalam-o-Alaikum! Main AgriSmart Zarai AI Muawin hoon. Apni fasal ki beemari, keeray, khad ya aabpashi k baray me sawal poochein ya neechay diye gaye aam sawalat me se kisi par click karein.",
            "avatar": "🌱"
        }
    ]
if "farmer_name" not in st.session_state:
    st.session_state.farmer_name = "Kisan"
if "farmer_loc" not in st.session_state:
    st.session_state.farmer_loc = "Punjab"
if "farmer_lang" not in st.session_state:
    st.session_state.farmer_lang = "Roman Urdu (رومن اردو)"

# Function to query backend API
def ask_agrismart(question_text: str):
    if not question_text or not question_text.strip():
        return

    q = question_text.strip()
    # Add user message to chat
    st.session_state.chat.append({
        "role": "user",
        "content": q,
        "avatar": "👤"
    })

    lang_code = LANG_MAP.get(st.session_state.farmer_lang, "roman_ur")
    payload = {
        "query": q,
        "language": lang_code,
        "user_id": 1
    }

    try:
        r = requests.post(API, json=payload, timeout=20)
        if r.status_code == 200:
            reply = r.json().get("response", "Jawab hasil nahi ho saka.")
        else:
            reply = f"⚠️ Server Error (Code: {r.status_code})"
    except requests.exceptions.Timeout:
        reply = "⚠️ Server ne jawab dene me zyada waqt lia. Barah-e-karam dobara koshish karein."
    except requests.exceptions.ConnectionError:
        reply = "⚠️ Backend server (http://localhost:8000) se connection nahi ho saka. Barah-e-karam check karein k backend chal raha hai."
    except Exception as ex:
        reply = f"⚠️ Error: {str(ex)}"

    st.session_state.chat.append({
        "role": "assistant",
        "content": reply,
        "avatar": "🌱"
    })

# --- SIDEBAR ---
with st.sidebar:
    st.markdown("### 🌱 AgriSmart AI")
    st.markdown("Faslon ki beemari aur zarai mashwaray")
    st.markdown("---")

    st.subheader("⚙️ Settings")
    st.session_state.farmer_name = st.text_input("Aapka Naam:", value=st.session_state.farmer_name)
    st.session_state.farmer_loc = st.text_input("Ilaqa / Shehr:", value=st.session_state.farmer_loc)
    st.session_state.farmer_lang = st.selectbox(
        "Zaban (Language):",
        list(LANG_MAP.keys()),
        index=list(LANG_MAP.keys()).index(st.session_state.farmer_lang)
    )

    st.markdown("---")
    st.markdown("##### 📌 Aam Sawalat (Quick Questions):")
    sample_queries = [
        "Meri makai ki fasal pe peelay daagh aa rahe hain",
        "Makai ki fasal par lashkari sundi ka hamla hai",
        "Gandum ki fasal pe peeli kangi ka ilaj kya hai?",
        "Kapas ki safaid makhi ka spray konsa hai?",
        "Fasal k liye behtareen khad ka schedule kya hai?"
    ]

    for sq in sample_queries:
        if st.button(sq, key=f"btn_{sq}", use_container_width=True):
            ask_agrismart(sq)
            st.rerun()

    st.markdown("---")
    if st.button("🗑️ Chat Clear Karein", use_container_width=True):
        st.session_state.chat = [
            {
                "role": "assistant",
                "content": "Assalam-o-Alaikum! Chat reset ho gayi hai. Apni fasal k baray me sawal poochein.",
                "avatar": "🌱"
            }
        ]
        st.rerun()

# --- MAIN CONTENT ---
st.markdown('<div class="main-title">🌱 AgriSmart AI - Zarai Muawin</div>', unsafe_allow_html=True)
st.markdown(
    f'<div class="sub-title">Khush Aamdeed <b>{st.session_state.farmer_name}</b> ({st.session_state.farmer_loc})! '
    f'Zaban: <b>{st.session_state.farmer_lang}</b></div>',
    unsafe_allow_html=True
)

# Display Chat History (in natural chronological order)
for msg in st.session_state.chat:
    with st.chat_message(msg["role"], avatar=msg.get("avatar")):
        st.markdown(msg["content"])

# Chat Input at bottom (responds to Enter key or Send button)
user_input = st.chat_input("Apna sawal yahan likhein aur Enter dabayein (e.g. Meri makai ki fasal pe peelay daagh aa rahe hain)...")

if user_input:
    ask_agrismart(user_input)
    st.rerun()
