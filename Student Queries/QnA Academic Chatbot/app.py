import gradio as gr
import requests
import json, os
from datetime import datetime

# ======================
# 0. API SETUP
# ======================
OPENROUTER_API_KEY = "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"

USERS_FILE = "users.json"
CHAT_HISTORY_FILE = "chat_history.json"

for file in [USERS_FILE, CHAT_HISTORY_FILE]:
    if not os.path.exists(file):
        with open(file, "w") as f:
            json.dump({}, f)

# ======================
# 1. USER FUNCTIONS
# ======================
def load_users():
    return json.load(open(USERS_FILE))

def save_users(users):
    json.dump(users, open(USERS_FILE, "w"), indent=2)

def verify_login(sid, pw):
    users = load_users()
    return sid in users and users[sid]["password"] == pw

def register_user(sid, name, email, pw, cpw):
    users = load_users()

    if not all([sid, name, email, pw, cpw]):
        return False, "❌ All fields required"

    if sid in users:
        return False, "❌ Student already exists"

    if len(pw) < 6:
        return False, "❌ Password must be 6+ characters"

    if pw != cpw:
        return False, "❌ Password mismatch"

    users[sid] = {"name": name, "email": email, "password": pw}
    save_users(users)
    return True, f"✅ Account created! Welcome {name}"

# ======================
# 2. CHAT HISTORY
# ======================
def save_chat(sid, q, a):
    data = json.load(open(CHAT_HISTORY_FILE))
    data.setdefault(sid, []).append({
        "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "q": q,
        "a": a
    })
    json.dump(data, open(CHAT_HISTORY_FILE, "w"), indent=2)

def load_history(sid):
    data = json.load(open(CHAT_HISTORY_FILE))
    return data.get(sid, [])

def format_history(hist):
    if not hist:
        return "📝 No chat history yet."
    txt = "## 📚 Chat History\n\n"
    for i, h in enumerate(reversed(hist[-5:]), 1):
        txt += f"### {i}. **Q:** {h['q']}\n**A:** {h['a'][:150]}...\n*{h['time']}*\n\n---\n\n"
    return txt

# ======================
# 3. LANGUAGE DETECT
# ======================
def detect_lang(q):
    urdu = ["kya", "kaise", "hai", "batao", "mujhe", "ke", "ka", "ki", "ho", "ha"]
    return "urdu" if any(w in q.lower() for w in urdu) else "english"

# ======================
# 4. CHATBOT WITH OPENROUTER
# ======================
def chatbot(question, sid):
    if not sid:
        return "❌ Please login first", ""

    if not question.strip():
        return "⚠️ Please ask a valid question", ""

    try:
        lang = detect_lang(question)

        system_prompt = """You are an academic assistant for  Informatics Study Program.

Answer questions about:
- Program vision and mission
- Admission requirements and process
- Curriculum, courses, and subjects (AI, Programming, Database, etc.)
- Facilities and laboratories
- Career opportunities for graduates
- Academic policies (attendance, exams, grading)
- Student services and support

Be clear, accurate, and helpful. Keep answers concise (2-4 sentences)."""

        user_prompt = f"""User Question ({lang}): {question}

Instructions:
- If Roman Urdu question → answer in simple English
- Be factual and informative
- If uncertain → say "I don't have specific information about this"
"""

        # OpenRouter API Call
        url = "https://openrouter.ai/api/v1/chat/completions"
        
        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": "openai/gpt-3.5-turbo",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.7
        }

        response = requests.post(url, headers=headers, json=data, timeout=30)
        
        if response.status_code == 200:
            answer = response.json()["choices"][0]["message"]["content"]
            save_chat(sid, question, answer)
            return answer, format_history(load_history(sid))
        else:
            return f"❌ API Error: {response.status_code} - {response.text}", ""

    except requests.exceptions.Timeout:
        return "❌ Request timed out. Please try again.", ""
    except Exception as e:
        print(f"❌ Chatbot Error: {e}")
        return f"❌ Error: {str(e)}", ""

# ======================
# 5. LOGIN/SIGNUP FUNCTIONS
# ======================
def signup(sid, name, email, pw, cpw):
    success, msg = register_user(sid, name, email, pw, cpw)
    
    if success:
        return (
            gr.update(visible=True), gr.update(visible=False),
            msg, "", "", "", "", ""
        )
    else:
        return (
            gr.update(visible=False), gr.update(visible=True),
            msg, sid, name, email, "", ""
        )

def login(sid, pw):
    if verify_login(sid, pw):
        users = load_users()
        name = users[sid]["name"]
        hist = load_history(sid)
        
        return (
            gr.update(visible=False), gr.update(visible=False), gr.update(visible=True),
            f"✅ Welcome, {name}!", sid, format_history(hist)
        )
    else:
        return (
            gr.update(visible=True), gr.update(visible=False), gr.update(visible=False),
            "❌ Invalid credentials!", "", ""
        )

def show_signup():
    return (gr.update(visible=False), gr.update(visible=True), "")

def show_login():
    return (gr.update(visible=True), gr.update(visible=False), "")

def logout():
    return (gr.update(visible=True), gr.update(visible=False), gr.update(visible=False), "", "", "")

# ======================
# 6. GRADIO UI
# ======================
print("🚀 Launching Academic Chatbot...\n")

with gr.Blocks(title="Academic Chatbot") as app:
    student_id_state = gr.State("")
    
    gr.Markdown("# 🎓 Academic Chatbot ")
    
    # LOGIN
    with gr.Column(visible=True) as login_section:
        gr.Markdown("## 🔐 Login")
        login_student_id = gr.Textbox(label="Student ID", placeholder="Enter your ID")
        login_password = gr.Textbox(label="Password", type="password", placeholder="Enter password")
        with gr.Row():
            login_btn = gr.Button("🔓 Login", variant="primary", scale=2)
            signup_link_btn = gr.Button("📝 Sign Up", variant="secondary", scale=1)
        login_status = gr.Markdown("")
    
    # SIGNUP
    with gr.Column(visible=False) as signup_section:
        gr.Markdown("## 📝 Create Account")
        signup_student_id = gr.Textbox(label="Student ID", placeholder="e.g., S001")
        signup_name = gr.Textbox(label="Full Name", placeholder="Your full name")
        signup_email = gr.Textbox(label="Email", placeholder="your@email.com")
        signup_password = gr.Textbox(label="Password (min 6)", type="password")
        signup_confirm_password = gr.Textbox(label="Confirm Password", type="password")
        with gr.Row():
            signup_btn = gr.Button("✅ Create", variant="primary", scale=2)
            login_link_btn = gr.Button("🔙 Login", variant="secondary", scale=1)
        signup_status = gr.Markdown("")
    
    # CHAT
    with gr.Column(visible=False) as chat_section:
        gr.Markdown("### 💬 Ask Your Questions")
        
        with gr.Row():
            with gr.Column(scale=2):
                question_input = gr.Textbox(
                    lines=2,
                    placeholder="English: What is AI?\nUrdu: Vision kya hai?",
                    label="Your Question"
                )
                
                
                with gr.Row():
                    submit_btn = gr.Button("📤 Ask", variant="primary", size="lg")
                    clear_btn = gr.Button("🗑️ Clear")
                    logout_btn = gr.Button("🚪 Logout", variant="stop")
                
                answer_output = gr.Markdown(label="📖 Answer")
            
            with gr.Column(scale=1):
                history_output = gr.Markdown(label="📚 Your History")
    
    # EVENT HANDLERS
    login_btn.click(login, [login_student_id, login_password],
                   [login_section, signup_section, chat_section, login_status, student_id_state, history_output])
    
    signup_link_btn.click(show_signup, [], [login_section, signup_section, signup_status])
    login_link_btn.click(show_login, [], [login_section, signup_section, login_status])
    
    signup_btn.click(signup, [signup_student_id, signup_name, signup_email, signup_password, signup_confirm_password],
                    [login_section, signup_section, signup_status, signup_student_id, signup_name, 
                     signup_email, signup_password, signup_confirm_password])
    
    submit_btn.click(chatbot, [question_input, student_id_state], [answer_output, history_output])
    question_input.submit(chatbot, [question_input, student_id_state], [answer_output, history_output])
    
    clear_btn.click(lambda: ("", ""), [], [question_input, answer_output])
    logout_btn.click(logout, [], [login_section, signup_section, chat_section, login_status, student_id_state, history_output])

if __name__ == "__main__":
    print("=" * 70)
    print("✅ ACADEMIC CHATBOT READY!")
    print("=" * 70)
    print("🌐 URL: http://127.0.0.1:7860")
    print("🤖 Model: GPT-3.5 Turbo (OpenRouter)")
    print("🔐 Features: Login, Signup, Chat History")
    print("🌍 Languages: English & Roman Urdu")
    print("=" * 70)
    
    app.launch(
        share=False,
        server_name="127.0.0.1",
        server_port=7860,
        show_error=True,
        theme=gr.themes.Soft()
    )