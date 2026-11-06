import streamlit as st
import os
import io
import time
from datetime import datetime
from PIL import Image

# Import our comprehensive hospital backend
import hospital_backend as hb

# Page configuration
st.set_page_config(
    page_title="Al-Shifa AI Smart Hospital | Virtual OPD",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Hospital CSS Styling
st.markdown("""
<style>
    /* Main Layout Styling */
    .hospital-header {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        color: white;
        padding: 24px 30px;
        border-radius: 16px;
        margin-bottom: 25px;
        border-left: 8px solid #0284c7;
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.15);
    }
    .hospital-header h1 {
        color: #ffffff !important;
        font-size: 2.1rem;
        font-weight: 800;
        margin: 0;
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .hospital-header p {
        color: #94a3b8;
        font-size: 1rem;
        margin-top: 6px;
        margin-bottom: 12px;
    }
    .status-strip {
        display: flex;
        flex-wrap: wrap;
        gap: 15px;
        margin-top: 10px;
    }
    .status-tag {
        background: rgba(255, 255, 255, 0.1);
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 500;
        color: #e2e8f0;
        display: flex;
        align-items: center;
        gap: 6px;
    }
    
    /* Room Card Grid Styling */
    .room-card {
        background: #ffffff;
        border: 2px solid #e2e8f0;
        border-radius: 14px;
        padding: 18px;
        margin-bottom: 16px;
        transition: all 0.25s ease-in-out;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.04);
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .room-card:hover {
        border-color: #0284c7;
        transform: translateY(-3px);
        box-shadow: 0 10px 20px rgba(2, 132, 199, 0.12);
    }
    .room-badge {
        font-size: 0.8rem;
        font-weight: 700;
        padding: 4px 10px;
        border-radius: 8px;
        text-transform: uppercase;
        display: inline-block;
        margin-bottom: 8px;
    }
    .doctor-name {
        font-size: 1.15rem;
        font-weight: 700;
        color: #0f172a;
        margin: 0 0 4px 0;
    }
    .doctor-title {
        font-size: 0.85rem;
        color: #64748b;
        margin-bottom: 8px;
    }
    .room-summary {
        font-size: 0.85rem;
        color: #334155;
        background: #f8fafc;
        padding: 8px 10px;
        border-radius: 6px;
        margin-bottom: 12px;
        line-height: 1.4;
    }
    
    /* Active Doctor Consultation Cabin */
    .cabin-header {
        background: #f0fdf4;
        border: 2px solid #86efac;
        border-radius: 14px;
        padding: 20px;
        margin-bottom: 20px;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    .cabin-title {
        color: #14532d;
        font-size: 1.5rem;
        font-weight: 800;
        margin: 0;
    }
    .cabin-subtitle {
        color: #166534;
        font-size: 0.95rem;
        margin: 4px 0 0 0;
    }
    
    /* Chat message balloons */
    .user-bubble {
        background: #0284c7;
        color: white;
        padding: 12px 16px;
        border-radius: 14px 14px 2px 14px;
        margin: 10px 0;
        max-width: 85%;
        margin-left: auto;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
    }
    .doctor-bubble {
        background: #f8fafc;
        color: #0f172a;
        border: 1.5px solid #cbd5e1;
        padding: 14px 18px;
        border-radius: 14px 14px 14px 2px;
        margin: 10px 0;
        max-width: 85%;
        box-shadow: 0 2px 5px rgba(0,0,0,0.05);
    }
    .doctor-bubble strong {
        color: #0369a1;
    }
    
    /* Receptionist alert box */
    .triage-alert {
        background: #eff6ff;
        border-left: 6px solid #2563eb;
        border-radius: 10px;
        padding: 16px;
        margin: 15px 0;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# SESSION STATE INITIALIZATION
# ==========================================

if "patient_registered" not in st.session_state:
    st.session_state.patient_registered = False

if "patient_info" not in st.session_state:
    st.session_state.patient_info = {
        "name": "Ali Raza",
        "age": "32",
        "gender": "Male",
        "blood_group": "B+",
        "token": f"SHIFA-{int(time.time()) % 10000}",
        "vitals": "BP: 120/80 mmHg | Pulse: 74 bpm | Temp: 98.6°F"
    }

if "active_room" not in st.session_state:
    st.session_state.active_room = "triage"  # Start at Reception / Triage

if "room_chats" not in st.session_state:
    # Separate chat history for every single doctor room!
    st.session_state.room_chats = {room_id: [] for room_id in hb.DOCTORS.keys()}

if "gemini_api_key" not in st.session_state:
    st.session_state.gemini_api_key = os.environ.get("GEMINI_API_KEY", "")

if "last_prescriptions" not in st.session_state:
    st.session_state.last_prescriptions = {}


# ==========================================
# SIDEBAR: HOSPITAL CONTROL & PATIENT FILE
# ==========================================

with st.sidebar:
    st.markdown("### 🏥 Al-Shifa Patient Card")
    
    with st.expander("👤 Patient Details & Vitals", expanded=not st.session_state.patient_registered):
        with st.form("patient_reg_form"):
            p_name = st.text_input("Mareez Ka Naam (Name)", value=st.session_state.patient_info["name"])
            c1, c2 = st.columns(2)
            with c1:
                p_age = st.text_input("Umer (Age)", value=st.session_state.patient_info["age"])
            with c2:
                p_gender = st.selectbox("Jins (Gender)", ["Male", "Female", "Other"], index=0 if st.session_state.patient_info["gender"] == "Male" else 1)
            
            p_blood = st.selectbox("Blood Group", ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"], index=2)
            p_vitals = st.text_input("Vitals (BP / Pulse / Sugar)", value=st.session_state.patient_info["vitals"])
            
            reg_btn = st.form_submit_button("💾 Save / Update Patient Record")
            if reg_btn and p_name:
                st.session_state.patient_info.update({
                    "name": p_name,
                    "age": p_age,
                    "gender": p_gender,
                    "blood_group": p_blood,
                    "vitals": p_vitals
                })
                st.session_state.patient_registered = True
                st.success("✅ Patient profile updated!")
                st.rerun()

    # Active Patient Badge
    st.info(
        f"**Token:** `{st.session_state.patient_info['token']}`\n\n"
        f"**Patient:** {st.session_state.patient_info['name']} ({st.session_state.patient_info['age']} yrs, {st.session_state.patient_info['gender']})\n\n"
        f"**Vitals:** {st.session_state.patient_info['vitals']}"
    )

    st.markdown("---")
    st.markdown("### 🚪 Quick Room Directory")
    
    # Reception button
    if st.button("🏢 Reception & Triage Desk", use_container_width=True, type="primary" if st.session_state.active_room == "triage" else "secondary"):
        st.session_state.active_room = "triage"
        st.rerun()

    st.caption("Specialist Consultation Rooms:")
    for r_id, doc in hb.DOCTORS.items():
        if r_id == "triage":
            continue
        btn_label = f"{doc['icon']} {doc['room_no']}: {doc['badge']}"
        is_active = (st.session_state.active_room == r_id)
        if st.button(btn_label, key=f"side_{r_id}", use_container_width=True, type="primary" if is_active else "secondary"):
            st.session_state.active_room = r_id
            st.rerun()

    st.markdown("---")
    with st.expander("⚙️ Gemini AI Settings"):
        api_input = st.text_input("Gemini API Key (Optional)", value=st.session_state.gemini_api_key, type="password")
        if api_input != st.session_state.gemini_api_key:
            st.session_state.gemini_api_key = api_input
            st.success("API Key updated!")
        
        if st.session_state.gemini_api_key:
            st.caption("🟢 Using Gemini Cloud Live Engine")
        else:
            st.caption("🟢 Using Al-Shifa Clinical Knowledge Engine (Offline Mode Active)")


# ==========================================
# MAIN HOSPITAL HEADER
# ==========================================

st.markdown("""
<div class="hospital-header">
    <h1>🏥 AL-SHIFA INTERNATIONAL AI SMART HOSPITAL</h1>
    <p>Virtual OPD & Multi-Specialist Clinical Complex — ہر مریض کے لیے اس کا متعلقہ اسپیشلسٹ روم</p>
    <div class="status-strip">
        <span class="status-tag">🟢 10 OPD Rooms Open</span>
        <span class="status-tag">🚨 Emergency 24/7 Active (UAN: 1122)</span>
        <span class="status-tag">💊 In-House Digital Pharmacy & QR Prescriptions</span>
        <span class="status-tag">🔬 Diagnostic Imaging & Reports Lab</span>
    </div>
</div>
""", unsafe_allow_html=True)


# ==========================================
# VIEW 1: RECEPTION & HOSPITAL FLOOR MAP
# ==========================================

if st.session_state.active_room == "triage":
    st.markdown("## 🏢 Hospital Reception & Triage Desk (استقبالیہ اور رجسٹریشن)")
    st.write("Jaisay hi mareez hospital aata hai, sab se pehle Reception par apni takleef batata hai. Receptionist AI aapki alamat dekh kar aapko munasib Doctor ke kamre (OPD Room) me bhejti hai.")
    
    col_triage_left, col_triage_right = st.columns([1.1, 0.9])
    
    with col_triage_left:
        st.markdown("### 🗣️ Receptionist Se Baat Karein (Triage Checkup)")
        triage_chat = st.session_state.room_chats["triage"]
        
        # Display reception chat
        if not triage_chat:
            st.markdown("""
            <div class="triage-alert">
                <strong>👩‍💼 Sister Sara (Hospital Chief Triage):</strong><br>
                <em>"Assalam o Alaikum! Al-Shifa Hospital me khush aamdeed. Aapko kya takleef hai? Apni alamat (symptoms) neeche likhein, taake mai aapko sahi Doctor ke room me bhej sakoon."</em>
            </div>
            """, unsafe_allow_html=True)
        else:
            for msg in triage_chat:
                if msg["role"] == "user":
                    st.markdown(f"<div class='user-bubble'>👤 <b>Aap:</b> {msg['content']}</div>", unsafe_allow_html=True)
                else:
                    st.markdown(f"<div class='doctor-bubble'>👩‍💼 <b>Sister Sara (Reception):</b> {msg['content']}</div>", unsafe_allow_html=True)
                    
        with st.form("triage_symptom_form", clear_on_submit=True):
            user_symptom = st.text_input("💬 Apni takleef ya alamat yahan likhein (e.g., 'Mujhe seene me shadeed dard hai' ya 'Sar me shadeed dard aur chakkar'):")
            triage_submit = st.form_submit_button("🚑 Checkup Karwayein & Doctor Dhoondein")
            
            if triage_submit and user_symptom.strip():
                # Append user message
                triage_chat.append({"role": "user", "content": user_symptom})
                
                # Analyze with triage router
                triage_result = hb.triage_patient(user_symptom)
                rec_doc = triage_result["doctor_info"]
                
                # Reply
                reply = (
                    f"Aapki batayi hui alamat ke mutabiq aapko foran **{rec_doc['room_no']}: {rec_doc['name']} ({rec_doc['specialty']})** ke paas jana chahiye.\n\n"
                    f"👉 **Waja:** {triage_result['reason']}\n\n"
                    f"Aapka token #{st.session_state.patient_info['token']} unke system par bhej diya gaya hai."
                )
                triage_chat.append({"role": "doctor", "content": reply})
                st.session_state.recommended_room = triage_result["recommended_room"]
                st.rerun()

        # If a recommendation was generated, show direct entrance button
        if "recommended_room" in st.session_state and st.session_state.recommended_room in hb.DOCTORS:
            rec_id = st.session_state.recommended_room
            rec_d = hb.DOCTORS[rec_id]
            st.success(f"🎯 **Triage Recommendation Ready:** {rec_d['room_no']} - {rec_d['name']}")
            if st.button(f"➡️ Enter {rec_d['room_no']}: {rec_d['badge']} Now", type="primary", use_container_width=True):
                st.session_state.active_room = rec_id
                st.rerun()

    with col_triage_right:
        st.markdown("### 📋 Quick Emergency & Triage Shortcuts")
        st.write("Agar aap seedhe kisi makhsoos doctor ke office jana chahte hain to neeche click karein:")
        
        q_cols = st.columns(2)
        with q_cols[0]:
            if st.button("❤️ Dil / Seene Ka Dard\n(Room 102 - Cardiology)", use_container_width=True):
                st.session_state.active_room = "room_102"
                st.rerun()
            if st.button("🧠 Sar Dard / Chakkar\n(Room 103 - Neurology)", use_container_width=True):
                st.session_state.active_room = "room_103"
                st.rerun()
            if st.button("🧴 Kharish / Skin Masail\n(Room 105 - Dermatology)", use_container_width=True):
                st.session_state.active_room = "room_105"
                st.rerun()
            if st.button("🦴 Jor / Kamar Ka Dard\n(Room 107 - Orthopedic)", use_container_width=True):
                st.session_state.active_room = "room_107"
                st.rerun()
        with q_cols[1]:
            if st.button("🩺 Bukhar, Nazla, Zukaam\n(Room 101 - General OPD)", use_container_width=True):
                st.session_state.active_room = "room_101"
                st.rerun()
            if st.button("🫁 Khansi / Dama / Saans\n(Room 104 - Pulmonology)", use_container_width=True):
                st.session_state.active_room = "room_104"
                st.rerun()
            if st.button("🥗 Pait / Gas / Teezabiyat\n(Room 106 - Gastro)", use_container_width=True):
                st.session_state.active_room = "room_106"
                st.rerun()
            if st.button("🚨 Emergency / Chot\n(Emergency Ward)", use_container_width=True, type="secondary"):
                st.session_state.active_room = "room_911"
                st.rerun()

    st.markdown("---")
    st.markdown("## 🏥 Hospital Floor Map — All Doctor Office Rooms")
    st.caption("Har doctor ka apna alag office room aur chat block hai:")

    # Render interactive room cards in a 3-column grid
    room_keys = [k for k in hb.DOCTORS.keys() if k != "triage"]
    cols = st.columns(3)
    
    for idx, r_id in enumerate(room_keys):
        doc = hb.DOCTORS[r_id]
        with cols[idx % 3]:
            st.markdown(f"""
            <div class="room-card" style="border-top: 5px solid {doc['border_color']};">
                <div>
                    <span class="room-badge" style="background:{doc['bg_color']}; color:{doc['border_color']};">
                        {doc['icon']} {doc['room_no']} • {doc['status']}
                    </span>
                    <h3 class="doctor-name">{doc['name']}</h3>
                    <div class="doctor-title">{doc['title']}</div>
                    <div style="font-size:0.82rem; font-weight:600; color:{doc['border_color']}; margin-bottom:6px;">
                        {doc['department']}
                    </div>
                    <div class="room-summary">
                        <strong>Checkup For:</strong> {doc['summary']}
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            if st.button(f"🚪 Walk into {doc['room_no']}", key=f"grid_btn_{r_id}", use_container_width=True):
                st.session_state.active_room = r_id
                st.rerun()


# ==========================================
# VIEW 2: ACTIVE DOCTOR CONSULTATION CABIN
# ==========================================

else:
    active_doc = hb.DOCTORS[st.session_state.active_room]
    room_id = active_doc["id"]
    current_chat = st.session_state.room_chats[room_id]
    
    # Doctor Cabin Header
    c_head1, c_head2 = st.columns([3, 1])
    with c_head1:
        st.markdown(f"""
        <div class="cabin-header" style="background:{active_doc['bg_color']}; border-color:{active_doc['border_color']};">
            <div>
                <h2 class="cabin-title" style="color:{active_doc['border_color']};">
                    {active_doc['icon']} {active_doc['room_no']} — {active_doc['name']}
                </h2>
                <p class="cabin-subtitle">
                    <strong>{active_doc['title']}</strong> | {active_doc['specialty']} ({active_doc['department']})
                </p>
                <div style="margin-top:6px; font-size:0.85rem; color:#475569;">
                    👤 <strong>Consulting Patient:</strong> {st.session_state.patient_info['name']} (Age: {st.session_state.patient_info['age']}) | 
                    🎫 <strong>Token:</strong> {st.session_state.patient_info['token']} | 
                    🟢 <strong>Doctor Status:</strong> {active_doc['status']}
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    with c_head2:
        if st.button("🏢 Return to Reception", use_container_width=True):
            st.session_state.active_room = "triage"
            st.rerun()
        if st.button("🧹 Clear This Room Chat", use_container_width=True):
            st.session_state.room_chats[room_id] = []
            st.rerun()

    # Room Content: Two columns (Consultation Chat on left, Prescription/Reports on right)
    col_chat, col_tools = st.columns([1.2, 0.8])
    
    with col_chat:
        st.markdown(f"### 💬 Consultation with {active_doc['name']}")
        
        # Initial greeting if chat is empty
        if not current_chat:
            welcome_msg = (
                f"Assalam o Alaikum {st.session_state.patient_info['name']}! "
                f"Mai {active_doc['name']} ({active_doc['specialty']}) hoon. "
                f"{active_doc['room_no']} me aapka khair-maqdam hai. "
                f"Aap aaraam se baithiye aur batayein ke aapko kya takleef hai?"
            )
            current_chat.append({"role": "doctor", "content": welcome_msg})
            
        # Display consultation messages
        for msg in current_chat:
            if msg["role"] == "user":
                st.markdown(f"<div class='user-bubble'>👤 <b>Aap:</b> {msg['content']}</div>", unsafe_allow_html=True)
            else:
                st.markdown(f"<div class='doctor-bubble'>{active_doc['avatar']} <b>{active_doc['name']}:</b><br><br>{msg['content']}</div>", unsafe_allow_html=True)
        
        # Chat Input Form
        with st.form(f"chat_form_{room_id}", clear_on_submit=True):
            user_msg = st.text_input(
                f"Apna sawal ya alamat {active_doc['name']} ko batayein (Roman Urdu / English):",
                placeholder="Doctor sahab, mujhe..."
            )
            chat_submit = st.form_submit_button("🩺 Doctor Ko Checkup Karwayein (Send)")
            
            if chat_submit and user_msg.strip():
                # Add user message
                current_chat.append({"role": "user", "content": user_msg.strip()})
                
                # Generate Doctor response
                with st.spinner(f"{active_doc['name']} aapki alamat dekh kar tajweez tayyar kar rahe hain..."):
                    doctor_reply = hb.get_doctor_reply(
                        room_id=room_id,
                        chat_history=current_chat,
                        patient_info=st.session_state.patient_info,
                        api_key=st.session_state.gemini_api_key
                    )
                    current_chat.append({"role": "doctor", "content": doctor_reply})
                    st.rerun()

        # Doctor Voice Note (TTS)
        last_doctor_msg = None
        for m in reversed(current_chat):
            if m["role"] == "doctor":
                last_doctor_msg = m["content"]
                break
                
        if last_doctor_msg:
            with st.expander("🔊 Doctor Ki Awaz Sunein (Voice Consultation)"):
                if st.button("🎧 Play Voice Advice"):
                    with st.spinner("Generating voice audio..."):
                        mp3_path = hb.text_to_speech_mp3(last_doctor_msg)
                        if mp3_path and os.path.exists(mp3_path):
                            st.audio(mp3_path, format="audio/mp3")
                        else:
                            st.warning("Audio synthesis unavailable in current environment.")

    # Right Column: Diagnostic Reports & Official Prescription Pad
    with col_tools:
        st.markdown("### 🔬 Test Report / Scan / X-Ray Station")
        with st.expander("📷 Upload Medical Report / Image", expanded=False):
            uploaded_file = st.file_uploader("X-Ray, Blood Report ya Skin Photo upload karein:", type=["jpg", "jpeg", "png"])
            if uploaded_file:
                image = Image.open(uploaded_file)
                st.image(image, caption="Uploaded Patient Report", use_container_width=True)
                report_note = st.text_input("Report ke baare me koi wazahat:")
                if st.button("📤 Submit Report to Doctor"):
                    current_chat.append({
                        "role": "user",
                        "content": f"[Report Uploaded: {uploaded_file.name}] {report_note if report_note else 'Doctor sahab yeh meri report dekhein.'}"
                    })
                    st.success("Report doctor ke pass submit ho gayi hai.")
                    st.rerun()

        st.markdown("---")
        st.markdown("### 📄 Official Hospital Prescription (نسخہ)")
        st.caption("Doctor ke checkup ke baad official hospital prescription generate karein:")

        # Derive initial diagnosis and treatment from doctor's messages if available
        def extract_sections(text):
            diag = "Clinical checkup ongoing / Symptomatic evaluation"
            treat = "Tab Paracetamol 500mg, oral hydration, rest"
            tests = "Routine CBC, BP monitoring"
            prec = "Cold water avoid karein, oily food avoid karein, proper rest lein"
            
            if "tashkhees" in text.lower() or "diagnosis" in text.lower():
                diag = "Suspected condition based on OPD consultation."
            if "dawayi" in text.lower() or "prescription" in text.lower():
                treat = "Prescribed medications as advised in consultation."
            return diag, treat, tests, prec

        default_diag, default_treat, default_tests, default_prec = extract_sections(last_doctor_msg or "")

        with st.form("prescription_form"):
            presc_diag = st.text_area("Tashkhees (Diagnosis)", value=default_diag, height=68)
            presc_treat = st.text_area("Dawayi o Ilaj (Medications & Dosage)", value=default_treat, height=85)
            presc_tests = st.text_input("Zaroori Lab Tests", value=default_tests)
            presc_prec = st.text_input("Parhez o Hidayat (Diet & Lifestyle)", value=default_prec)
            
            gen_pdf = st.form_submit_button("🖨️ Generate Official Prescription PDF with QR Code")
            
            if gen_pdf:
                with st.spinner("Generating official Al-Shifa prescription slip..."):
                    pdf_file = hb.generate_hospital_prescription_pdf(
                        doctor_info=active_doc,
                        patient_info=st.session_state.patient_info,
                        diagnosis=presc_diag,
                        treatment=presc_treat,
                        lab_tests=presc_tests,
                        precautions=presc_prec
                    )
                    st.session_state.last_prescriptions[room_id] = pdf_file
                    st.success("✅ Prescription generated successfully!")

        if room_id in st.session_state.last_prescriptions:
            pdf_path = st.session_state.last_prescriptions[room_id]
            if os.path.exists(pdf_path):
                with open(pdf_path, "rb") as f:
                    pdf_bytes = f.read()
                st.download_button(
                    label="📥 Download Official Prescription PDF (with QR Code)",
                    data=pdf_bytes,
                    file_name=f"{st.session_state.patient_info['name']}_{active_doc['room_no']}_Prescription.pdf",
                    mime="application/pdf",
                    type="primary",
                    use_container_width=True
                )

        st.markdown("---")
        st.markdown("### 🔄 Refer Patient to Another Room")
        st.caption("Agar mareez ko kisi doosre specialist ki zaroorat ho:")
        
        referral_target = st.selectbox(
            "Muntakhib karein:",
            [r for r in hb.DOCTORS.keys() if r != room_id and r != "triage"],
            format_func=lambda x: f"{hb.DOCTORS[x]['room_no']}: {hb.DOCTORS[x]['name']} ({hb.DOCTORS[x]['badge']})"
        )
        if st.button("➡️ Transfer Token & Case to Selected Doctor"):
            target_doc = hb.DOCTORS[referral_target]
            # Transfer note
            transfer_msg = f"🔄 *[System Referral Note]*: Mareez ko {active_doc['name']} ({active_doc['room_no']}) ne transfer kiya hai."
            st.session_state.room_chats[referral_target].append({"role": "doctor", "content": transfer_msg})
            st.session_state.active_room = referral_target
            st.rerun()
