"""
DermaMatch AI -- Cosmetic Product & Human Facial Skin Biocompatibility Analyzer
=============================================================================
1. Scans cosmetic product ingredients (OCR / Label Vision / Presets / Text)
2. Scans human face skin (Computer Vision: Skin type, Acne, Redness, Bags, Barrier)
3. Evaluates cross-compatibility and gives a definitive Verdict:
   [USE KARNA CHAHIYE YA NAHI?]
4. Exhaustively defines 'Kiya Waja Hai' from both Face & Product perspectives.
"""

import os
import io
import cv2
import numpy as np
import streamlit as st
from PIL import Image

# Import custom core modules
from skin_analyzer import FaceSkinAnalyzer
from product_analyzer import CosmeticProductAnalyzer
from matcher_engine import SkincareMatcherEngine
from report_generator import SkincareReportGenerator
from ingredients_db import PRODUCT_PRESETS, INGREDIENTS_DB
from gemini_enhancer import analyze_with_gemini

# -----------------------------------------------------------------------------
# STREAMLIT PAGE CONFIGURATION
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="DermaMatch AI | Skin & Cosmetic Biocompatibility Analyzer",
    page_icon="🧴",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------------------------------------------------------
# CUSTOM LUXURY DERMATOLOGICAL STYLING (CSS)
# -----------------------------------------------------------------------------
st.markdown("""
<style>
    /* Main container background */
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f172a 100%);
        color: #f1f5f9;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Cards */
    .derma-card {
        background: rgba(30, 41, 59, 0.7);
        border: 1px solid rgba(148, 163, 184, 0.15);
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
        backdrop-filter: blur(8px);
        margin-bottom: 20px;
    }

    .derma-card-highlight {
        background: linear-gradient(145deg, rgba(30, 58, 138, 0.4) 0%, rgba(15, 23, 42, 0.8) 100%);
        border: 1px solid rgba(59, 130, 246, 0.3);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
    }

    /* Verdict Badges */
    .verdict-box-recommended {
        background: linear-gradient(135deg, #065f46 0%, #047857 100%);
        border: 2px solid #10b981;
        border-radius: 16px;
        padding: 22px;
        text-align: center;
        color: #ecfdf5;
        box-shadow: 0 10px 25px -5px rgba(16, 185, 129, 0.4);
    }

    .verdict-box-caution {
        background: linear-gradient(135deg, #78350f 0%, #b45309 100%);
        border: 2px solid #f59e0b;
        border-radius: 16px;
        padding: 22px;
        text-align: center;
        color: #fffbeb;
        box-shadow: 0 10px 25px -5px rgba(245, 158, 11, 0.4);
    }

    .verdict-box-danger {
        background: linear-gradient(135deg, #881337 0%, #be123c 100%);
        border: 2px solid #f43f5e;
        border-radius: 16px;
        padding: 22px;
        text-align: center;
        color: #fff1f2;
        box-shadow: 0 10px 25px -5px rgba(244, 63, 94, 0.4);
    }

    /* Metrics pill */
    .metric-pill {
        display: inline-block;
        background: rgba(51, 65, 85, 0.8);
        border: 1px solid rgba(148, 163, 184, 0.2);
        border-radius: 20px;
        padding: 6px 14px;
        margin: 4px;
        font-size: 0.85rem;
        font-weight: 500;
    }

    .metric-pill-red {
        background: rgba(136, 19, 55, 0.6);
        border: 1px solid #f43f5e;
        color: #ffe4e6;
    }

    .metric-pill-green {
        background: rgba(6, 95, 70, 0.6);
        border: 1px solid #10b981;
        color: #d1fae5;
    }

    .metric-pill-amber {
        background: rgba(120, 53, 15, 0.6);
        border: 1px solid #f59e0b;
        color: #fef3c7;
    }

    /* Roman Urdu Banner */
    .urdu-banner {
        background: rgba(15, 23, 42, 0.7);
        border-left: 4px solid #38bdf8;
        padding: 12px 18px;
        border-radius: 0 8px 8px 0;
        margin: 10px 0;
        font-style: italic;
        color: #bae6fd;
    }

    /* Progress bar styling */
    .stProgress > div > div > div > div {
        background-color: #38bdf8;
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# INITIALIZE ENGINES & SESSION STATE
# -----------------------------------------------------------------------------
@st.cache_resource
def load_skin_analyzer():
    return FaceSkinAnalyzer()

@st.cache_resource
def load_product_analyzer():
    return CosmeticProductAnalyzer()

@st.cache_resource
def load_matcher_engine():
    return SkincareMatcherEngine()

@st.cache_resource
def load_report_generator():
    return SkincareReportGenerator()

skin_analyzer = load_skin_analyzer()
product_analyzer = load_product_analyzer()
matcher_engine = load_matcher_engine()
report_generator = load_report_generator()

# Initialize session state variables
if "product_data" not in st.session_state:
    st.session_state.product_data = None
if "face_data" not in st.session_state:
    st.session_state.face_data = None
if "match_data" not in st.session_state:
    st.session_state.match_data = None
if "face_raw_img" not in st.session_state:
    st.session_state.face_raw_img = None
if "product_raw_img" not in st.session_state:
    st.session_state.product_raw_img = None

# -----------------------------------------------------------------------------
# SIDEBAR CONTROLS & INFO
# -----------------------------------------------------------------------------
with st.sidebar:
    st.image("https://images.unsplash.com/photo-1556228720-195a672e8a03?auto=format&fit=crop&w=600&q=80", use_container_width=True)
    st.title("DermaMatch AI 🔬")
    st.markdown("**Cosmetic & Skin Biocompatibility AI**")
    st.caption("Scan cosmetic formula & human facial skin to determine usage safety.")

    st.markdown("---")
    st.markdown("### ⚙️ Engine Settings")
    api_key = st.text_input("Gemini API Key (Optional Multimodal)", type="password", help="Offline AI runs 100% locally. Enter API key if you want extra cloud dermatologist insights.")
    
    st.markdown("---")
    st.markdown("### 🧪 Quick Presets (1-Click Test)")
    st.caption("Pehle se tayar samples se test karein:")
    
    col_pre1, col_pre2 = st.columns(2)
    with col_pre1:
        if st.button("Acne Face 🔴", use_container_width=True):
            sample_p = os.path.join("files", "acne", "0", "front.jpg")
            if os.path.exists(sample_p):
                img = Image.open(sample_p)
                st.session_state.face_raw_img = img
                st.session_state.face_data = skin_analyzer.analyze_face_image(img)
                st.success("Acne Face Loaded!")

        if st.button("Redness Face 🟠", use_container_width=True):
            sample_p = os.path.join("files", "redness", "20", "front.jpg")
            if os.path.exists(sample_p):
                img = Image.open(sample_p)
                st.session_state.face_raw_img = img
                st.session_state.face_data = skin_analyzer.analyze_face_image(img)
                st.success("Redness Face Loaded!")

    with col_pre2:
        if st.button("Eye Bags Face 🔵", use_container_width=True):
            sample_p = os.path.join("files", "bags", "10", "front.jpeg")
            if os.path.exists(sample_p):
                img = Image.open(sample_p)
                st.session_state.face_raw_img = img
                st.session_state.face_data = skin_analyzer.analyze_face_image(img)
                st.success("Bags Face Loaded!")

        if st.button("Pore Clogger ❌", use_container_width=True):
            st.session_state.product_data = product_analyzer.analyze_product_image_or_text(
                preset_name="Heavy Pore-Clogging Coconut & Shea Night Butter"
            )
            st.success("Heavy Butter Loaded!")

    if st.button("Safe BHA Exfoliant ✅", use_container_width=True):
        st.session_state.product_data = product_analyzer.analyze_product_image_or_text(
            preset_name="Paula's Choice 2% BHA Liquid Exfoliant"
        )
        st.success("BHA Exfoliant Loaded!")

    st.markdown("---")
    if st.button("🔄 Reset / Clear All", use_container_width=True):
        st.session_state.product_data = None
        st.session_state.face_data = None
        st.session_state.match_data = None
        st.session_state.face_raw_img = None
        st.session_state.product_raw_img = None
        st.rerun()

# -----------------------------------------------------------------------------
# MAIN APP HEADER & WORKFLOW TABS
# -----------------------------------------------------------------------------
st.title("DermaMatch AI : Cosmetic vs Skin Analyzer")
st.markdown("""
Is project ka maqsad yeh maloom karna hai ke **kya aapko yeh cosmetic product istemaal karna chahiye ya nahi**, 
aur iski **har aik scientific wajah** chehre ki skin condition aur cosmetic ke ajza (ingredients) ke mutabiq wazeh karna hai.
""")

tab_scan_prod, tab_scan_skin, tab_verdict, tab_knowledge = st.tabs([
    "1️⃣ 🧴 Cosmetic Product Scanner",
    "2️⃣ 👤 Human Face Skin Scanner",
    "3️⃣ ⚖️ Compatibility Verdict & 'Kiya Waja Hai'",
    "4️⃣ 📚 Ingredients & Safety Database"
])

# =============================================================================
# TAB 1: COSMETIC PRODUCT SCANNER
# =============================================================================
with tab_scan_prod:
    st.subheader("Pehle Cosmetic Product Ko Scan Karein")
    st.caption("Product ki bottle, dabba ya ingredients label ki tasveer upload karein, camera se khainchein, ya preset muntakhib karein.")

    col_p_in1, col_p_in2 = st.columns([1, 1])

    with col_p_in1:
        st.markdown("#### Input Method Muntakhib Karein:")
        p_mode = st.radio(
            "Product Input Mode",
            ["📸 Upload Product Image", "📷 Live Camera Snapshot", "🧪 Choose Skincare Preset", "✍️ Manual Ingredients Text"],
            horizontal=True,
            label_visibility="collapsed"
        )

        p_img_to_process = None
        preset_choice = None
        manual_text = None

        if p_mode == "📸 Upload Product Image":
            uploaded_p_file = st.file_uploader("Product Label / Box Image", type=["jpg", "jpeg", "png", "webp"])
            if uploaded_p_file:
                p_img_to_process = Image.open(uploaded_p_file)
                st.session_state.product_raw_img = p_img_to_process

        elif p_mode == "📷 Live Camera Snapshot":
            cam_p_file = st.camera_input("Product Bottle / Label Ki Photo Lain")
            if cam_p_file:
                p_img_to_process = Image.open(cam_p_file)
                st.session_state.product_raw_img = p_img_to_process

        elif p_mode == "🧪 Choose Skincare Preset":
            preset_choice = st.selectbox("Select Popular Market Product:", list(PRODUCT_PRESETS.keys()))
            preset_info = PRODUCT_PRESETS[preset_choice]
            st.info(f"**Brand:** {preset_info.get('brand')} | **Category:** {preset_info.get('category')}\n\n*{preset_info.get('description')}*")

        elif p_mode == "✍️ Manual Ingredients Text":
            manual_text = st.text_area(
                "Paste Ingredients List (Commas ya Newlines):",
                placeholder="Water, Glycerin, Niacinamide, Salicylic Acid, Coconut Oil, Fragrance, Alcohol Denat...",
                height=150
            )

        if st.button("🔍 Analyze Cosmetic Product Now", type="primary", use_container_width=True):
            with st.spinner("Analyzing cosmetic formula, scanning OCR & rating comedogenicity..."):
                try:
                    if p_mode == "🧪 Choose Skincare Preset" and preset_choice:
                        p_res = product_analyzer.analyze_product_image_or_text(preset_name=preset_choice)
                    elif p_mode == "✍️ Manual Ingredients Text" and manual_text:
                        p_res = product_analyzer.analyze_product_image_or_text(raw_text=manual_text)
                    elif p_img_to_process:
                        p_res = product_analyzer.analyze_product_image_or_text(image_input=p_img_to_process)
                    else:
                        st.warning("Pehle product ki tasveer ya ingredients provide karein.")
                        p_res = None

                    if p_res:
                        st.session_state.product_data = p_res
                        st.success("Cosmetic Product Ka Tajzia Mukammal Ho Gaya! (Analysis Complete)")
                except Exception as e:
                    st.error(f"Error during product scanning: {str(e)}")

    with col_p_in2:
        if st.session_state.product_data:
            p_data = st.session_state.product_data
            p_ana = p_data["analysis"]

            st.markdown(f"### 🧴 {p_data['product_name']}")
            st.markdown(f"**Category:** `{p_data['category']}` | **Vibe:** `{p_ana['product_vibe']}`")

            # Metrics Row
            m_col1, m_col2, m_col3 = st.columns(3)
            with m_col1:
                st.metric("Total Ingredients", p_ana["total_ingredients_scanned"])
            with m_col2:
                com_val = p_ana["max_comedogenic_rating"]
                st.metric("Max Pore Clog (0-5)", f"{com_val}/5", delta="High Risk" if com_val >= 3 else "Safe", delta_color="inverse")
            with m_col3:
                safety_val = p_ana["overall_safety_score"]
                st.metric("Safety Score", f"{safety_val}/100")

            # Warnings & Flags
            if p_ana["comedogenic_flags"]:
                st.markdown("#### ⚠️ High Pore-Clogging Ingredients Detected:")
                for cf in p_ana["comedogenic_flags"]:
                    st.markdown(f"- `<span class='metric-pill metric-pill-red'>{cf['name']}</span>` : **Comedogenic {cf['rating']}/5** ({cf['risk']})", unsafe_allow_html=True)

            if p_ana["drying_alcohol_detected"]:
                st.error("⚠️ **Drying Alcohol Detected (Alcohol Denat / Isopropyl Alcohol)**: Yeh skin se qudrati nami ura deta hai aur redness barhata hai.")

            if p_ana["fragrance_detected"]:
                st.warning("⚠️ **Fragrance / Parfum Detected**: Khushboo sensitive skin aur acne par jalan aur allergy paida karti hai.")

            if p_ana["actives_detected"]:
                st.markdown("#### ✨ Active & Beneficial Ingredients:")
                for act in p_ana["actives_detected"]:
                    st.markdown(f"- `<span class='metric-pill metric-pill-green'>{act}</span>`", unsafe_allow_html=True)

            # Roman Urdu Explanation
            st.markdown("<div class='urdu-banner'><b>Roman Urdu Wazahat:</b> " + p_data["urdu_product_summary"] + "</div>", unsafe_allow_html=True)

            with st.expander("📋 View All Extracted Ingredients & Safety Ratings"):
                if p_ana["matched_details"]:
                    for item in p_ana["matched_details"]:
                        st.markdown(f"**{item['inci']}** (`{item['category']}`)")
                        st.caption(f"Comedogenic: {item['comedogenic_rating']}/5 | Irritancy: {item['irritancy_rating']}/5 | Urdu: {item['urdu_desc']}")
                        st.divider()
                else:
                    st.write(p_data["ingredients_list"])
        else:
            st.info("👈 Baen taraf se product scan karein taake yahan uski mukammal details aur chemical breakdown nazar aaye.")

# =============================================================================
# TAB 2: HUMAN FACE SKIN SCANNER
# =============================================================================
with tab_scan_skin:
    st.subheader("Ab Human Face Skin Ko Scan Karein")
    st.caption("Face ki tasveer upload karein ya live camera se snapshot lein taake skin type, acne, redness aur eye bags ka computer vision analysis ho sake.")

    col_f_in1, col_f_in2 = st.columns([1, 1])

    with col_f_in1:
        f_mode = st.radio(
            "Face Input Mode",
            ["📸 Upload Face Photo", "📷 Live Webcam Selfie", "👤 Choose Dataset Sample Face"],
            horizontal=True
        )

        f_img_to_process = None

        if f_mode == "📸 Upload Face Photo":
            uploaded_f = st.file_uploader("Upload Clear Frontal Face Photo", type=["jpg", "jpeg", "png", "webp"])
            if uploaded_f:
                f_img_to_process = Image.open(uploaded_f)
                st.session_state.face_raw_img = f_img_to_process

        elif f_mode == "📷 Live Webcam Selfie":
            cam_f = st.camera_input("Take Live Face Photo")
            if cam_f:
                f_img_to_process = Image.open(cam_f)
                st.session_state.face_raw_img = f_img_to_process

        elif f_mode == "👤 Choose Dataset Sample Face":
            sample_type = st.selectbox("Select Sample Skin Condition:", [
                "Acne / Breakout Face (files/acne/0/front.jpg)",
                "Sensitive Redness Face (files/redness/20/front.jpg)",
                "Eye Bags Face (files/bags/10/front.jpeg)"
            ])
            if "Acne" in sample_type:
                p_path = os.path.join("files", "acne", "0", "front.jpg")
            elif "Redness" in sample_type:
                p_path = os.path.join("files", "redness", "20", "front.jpg")
            else:
                p_path = os.path.join("files", "bags", "10", "front.jpeg")

            if os.path.exists(p_path):
                f_img_to_process = Image.open(p_path)
                st.session_state.face_raw_img = f_img_to_process
                st.image(f_img_to_process, caption="Selected Sample Face", width=240)

        if st.button("🔬 Scan Face Skin Now", type="primary", use_container_width=True):
            if f_img_to_process or st.session_state.face_raw_img:
                target_img = f_img_to_process or st.session_state.face_raw_img
                with st.spinner("Running Facial Computer Vision, Mapping T-Zone/U-Zone, Detecting Lesions & Redness..."):
                    try:
                        f_res = skin_analyzer.analyze_face_image(target_img)
                        st.session_state.face_data = f_res
                        st.success("Human Face Skin Ka Computer Vision Tajzia Mukammal Ho Gaya!")
                    except Exception as e:
                        st.error(f"Error analyzing face: {str(e)}")
            else:
                st.warning("Pehle face photo upload karein ya camera se snapshot lein.")

    with col_f_in2:
        if st.session_state.face_data:
            f_data = st.session_state.face_data

            st.markdown("### 👤 Facial Diagnostic Overlays")
            st.image(f_data["annotated_image_rgb"], caption="AI Annotated Diagnostic Map (Red=Acne, Orange=Redness, Cyan=Eye Bags)", use_container_width=True)

            # Metrics
            st.markdown(f"#### 🏷️ Skin Type: **{f_data['skin_type']}**")
            st.markdown(f"**Skin Barrier Health:** `{f_data['barrier_status']}`")

            fm_col1, fm_col2, fm_col3 = st.columns(3)
            with fm_col1:
                st.metric("Acne Score", f"{f_data['acne_score']}/100", f"{f_data['acne_spot_count']} spots", delta_color="inverse")
            with fm_col2:
                st.metric("Redness Index", f"{f_data['redness_score']}/100", f"{f_data['redness_level']}", delta_color="inverse")
            with fm_col3:
                st.metric("Under-Eye Bags", f"{f_data['eye_bag_score']}/100", f"{f_data['eye_bag_level']}")

            st.markdown("<div class='urdu-banner'><b>Roman Urdu Face Summary:</b> " + f_data["urdu_skin_type"] + "<br>" + f_data["urdu_acne"] + "<br>" + f_data["urdu_redness"] + "</div>", unsafe_allow_html=True)
        else:
            st.info("👈 Baen taraf se face scan karein taake yahan AI annotated map aur diagnostics display hon.")

# =============================================================================
# TAB 3: CROSS-COMPATIBILITY VERDICT & "KIYA WAJA HAI"
# =============================================================================
with tab_verdict:
    st.subheader("3️⃣ AI Cross-Compatibility Engine (Product vs Human Face)")
    st.caption("Dono scan results ko aik sath mila kar scientific faisla kiya ja raha hai.")

    # Check if both are ready
    ready_prod = st.session_state.product_data is not None
    ready_face = st.session_state.face_data is not None

    col_status1, col_status2 = st.columns(2)
    with col_status1:
        if ready_prod:
            st.success(f"✅ Product Scanned: {st.session_state.product_data['product_name']}")
        else:
            st.warning("⚠️ Step 1 mein Cosmetic Product Scan karein")

    with col_status2:
        if ready_face:
            st.success(f"✅ Face Scanned: {st.session_state.face_data['skin_type']}")
        else:
            st.warning("⚠️ Step 2 mein Human Face Skin Scan karein")

    if ready_prod and ready_face:
        if st.button("⚡ Compare & Generate Verdict ('Kiya Waja Hai')", type="primary", use_container_width=True):
            with st.spinner("Evaluating cross-compatibility, matching chemical formula against epidermal state..."):
                m_result = matcher_engine.evaluate_compatibility(st.session_state.face_data, st.session_state.product_data)
                st.session_state.match_data = m_result

    if st.session_state.match_data:
        m = st.session_state.match_data
        v_code = m["verdict_code"]

        st.markdown("---")

        # 1. VERDICT BANNER
        if v_code == "RECOMMENDED":
            st.markdown(f"""
            <div class="verdict-box-recommended">
                <h1 style="margin:0; font-size: 2.2rem;">✅ {m['urdu_verdict_title']}</h1>
                <h3 style="margin-top:8px; font-weight:400;">{m['english_verdict_title']}</h3>
                <div style="font-size:1.4rem; font-weight:700; margin-top:10px;">Compatibility Match: {m['compatibility_score']}%</div>
                <p style="margin-top:6px; opacity:0.9;">{m['verdict_advice']}</p>
            </div>
            """, unsafe_allow_html=True)
        elif v_code == "CAUTION":
            st.markdown(f"""
            <div class="verdict-box-caution">
                <h1 style="margin:0; font-size: 2.2rem;">⚠️ {m['urdu_verdict_title']}</h1>
                <h3 style="margin-top:8px; font-weight:400;">{m['english_verdict_title']}</h3>
                <div style="font-size:1.4rem; font-weight:700; margin-top:10px;">Compatibility Match: {m['compatibility_score']}%</div>
                <p style="margin-top:6px; opacity:0.9;">{m['verdict_advice']}</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="verdict-box-danger">
                <h1 style="margin:0; font-size: 2.2rem;">❌ {m['urdu_verdict_title']}</h1>
                <h3 style="margin-top:8px; font-weight:400;">{m['english_verdict_title']}</h3>
                <div style="font-size:1.4rem; font-weight:700; margin-top:10px;">Compatibility Match: {m['compatibility_score']}% (Severe Mismatch)</div>
                <p style="margin-top:6px; opacity:0.9;">{m['verdict_advice']}</p>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # 2. KIYA WAJA HAI (EXHAUSTIVE JUSTIFICATIONS)
        st.markdown("### ❓ Is Faislay Ki 'Kiya Waja Hai'? (Detailed Reasons)")

        col_waj_u, col_waj_e = st.columns(2)

        with col_waj_u:
            st.markdown("<div class='derma-card'>", unsafe_allow_html=True)
            st.markdown("#### 🇵🇰 Roman Urdu Mein Mukammal Wajahat:")
            for pt in m["waja_points_urdu"]:
                st.markdown(f"- {pt}")
            st.markdown("</div>", unsafe_allow_html=True)

        with col_waj_e:
            st.markdown("<div class='derma-card'>", unsafe_allow_html=True)
            st.markdown("#### 🇬🇧 Clinical English Reasons:")
            for pt in m["waja_points_english"]:
                st.markdown(f"- {pt}")
            st.markdown("</div>", unsafe_allow_html=True)

        # 3. DUAL PERSPECTIVE DEEP BREAKDOWN
        st.markdown("### 🔍 Har Aik Cheez Define Karein (Dual Perspective)")

        col_dp_face, col_dp_prod = st.columns(2)

        with col_dp_face:
            st.markdown("<div class='derma-card-highlight'>", unsafe_allow_html=True)
            st.markdown("#### 👤 1. Human Face Ke Hawale Se:")
            f_sum = m["human_face_summary"]
            st.markdown(f"- **Skin Type:** `{f_sum['skin_type']}`")
            st.markdown(f"- **Acne & Keel Mahasay:** `{f_sum['acne_status']}`")
            st.markdown(f"- **Redness / Erythema:** `{f_sum['redness_status']}`")
            st.markdown(f"- **Under-Eye Condition:** `{f_sum['eye_status']}`")
            st.markdown(f"- **Skin Moisture Barrier:** `{f_sum['barrier_status']}`")
            st.caption("Aapka chehra is waqt jin cheezon se mutasir ho sakta hai: Pore congestion, inflammatory flares, aur transepidermal moisture loss.")
            st.markdown("</div>", unsafe_allow_html=True)

        with col_dp_prod:
            st.markdown("<div class='derma-card-highlight'>", unsafe_allow_html=True)
            st.markdown("#### 🧴 2. Cosmetic Product Ke Hawale Se:")
            p_sum = m["cosmetic_summary"]
            st.markdown(f"- **Product Name:** `{p_sum['name']}`")
            st.markdown(f"- **Formula Category:** `{p_sum['category']}`")
            st.markdown(f"- **Max Comedogenic Rating:** `{p_sum['max_comedogenic']}/5`")
            st.markdown(f"- **Drying Alcohol:** `{'Yes (Hazard)' if p_sum['has_alcohol'] else 'None (Safe)'}`")
            st.markdown(f"- **Fragrance / Perfume:** `{'Yes (Irritant)' if p_sum['has_fragrance'] else 'Fragrance-Free'}`")
            st.markdown(f"- **Beneficial Actives Count:** `{p_sum['actives_count']}`")
            st.caption("Cosmetic chemical profile, vehicle viscosity aur safety index ka tajzia.")
            st.markdown("</div>", unsafe_allow_html=True)

        # 4. APPLICATION PROTOCOL & SAFER ALTERNATIVES
        st.markdown("### 📌 Usage Protocol & Recommended Actions")
        rec = m["routine_recommendation"]

        col_act1, col_act2 = st.columns(2)
        with col_act1:
            st.markdown("<div class='derma-card'>", unsafe_allow_html=True)
            st.markdown(f"#### ⏰ Routine Timing: `{rec.get('time', 'N/A')}`")
            st.markdown(f"**Step:** {rec.get('step', 'N/A')}")
            st.markdown(f"**Urdu Hidayat:** {rec.get('protocol_urdu', 'N/A')}")
            st.markdown(f"**Clinical English:** {rec.get('protocol_english', 'N/A')}")
            st.markdown("</div>", unsafe_allow_html=True)

        with col_act2:
            st.markdown("<div class='derma-card'>", unsafe_allow_html=True)
            st.markdown("#### 🌿 Safer Alternative Actives (Behtar Mutabadil):")
            if m["safer_alternatives"]:
                for alt in m["safer_alternatives"]:
                    st.markdown(f"- `<span class='metric-pill metric-pill-green'>{alt}</span>`", unsafe_allow_html=True)
            else:
                st.markdown("Aapka moojooda product already safe hai!")
            st.markdown("</div>", unsafe_allow_html=True)

        # 5. OPTIONAL GEMINI VISION ENHANCEMENT
        if api_key and st.session_state.face_raw_img:
            with st.expander("🤖 View Gemini Multimodal Cloud Consultation"):
                with st.spinner("Generating deep generative dermatological consultation..."):
                    gem_res = analyze_with_gemini(
                        st.session_state.face_raw_img,
                        st.session_state.product_raw_img,
                        st.session_state.product_data.get("extracted_text", ""),
                        api_key=api_key
                    )
                    st.markdown(gem_res)

        # 6. DOWNLOAD CLINICAL PDF REPORT
        st.markdown("---")
        pdf_path = "DermaMatch_Clinical_Report.pdf"
        report_generator.generate_pdf_report(
            st.session_state.face_data,
            st.session_state.product_data,
            st.session_state.match_data,
            pdf_path
        )
        if os.path.exists(pdf_path):
            with open(pdf_path, "rb") as f:
                pdf_bytes = f.read()
            st.download_button(
                label="📥 Download Clinical Diagnostic PDF Report",
                data=pdf_bytes,
                file_name="DermaMatch_Skin_Report.pdf",
                mime="application/pdf",
                type="primary",
                use_container_width=True
            )

# =============================================================================
# TAB 4: INGREDIENTS & SAFETY DATABASE EXPLORER
# =============================================================================
with tab_knowledge:
    st.subheader("📚 Cosmetic Ingredients & Comedogenic Ratings Encyclopedia")
    st.caption("Dermatology database of over 150+ cosmetic ingredients with pore-clogging (0-5) and irritancy ratings.")

    search_query = st.text_input("Search Ingredient (e.g. Salicylic Acid, Coconut Oil, Niacinamide, Retinol):")

    filtered_db = INGREDIENTS_DB
    if search_query:
        q = search_query.lower().strip()
        filtered_db = {k: v for k, v in INGREDIENTS_DB.items() if q in k or q in v["inci"].lower() or q in v["category"].lower()}

    st.write(f"Showing **{len(filtered_db)}** ingredients:")

    for k, info in list(filtered_db.items())[:25]:
        with st.container():
            st.markdown(f"#### {info['inci']}")
            st.caption(f"**Category:** {info['category']}")

            c1, c2, c3 = st.columns([1, 1, 2])
            with c1:
                cr = info["comedogenic_rating"]
                st.markdown(f"Pore-Clogging: **{cr}/5** " + ("🔴 High" if cr >= 3 else "🟢 Low/Zero"))
            with c2:
                ir = info["irritancy_rating"]
                st.markdown(f"Irritancy: **{ir}/5** " + ("🔴 High" if ir >= 3 else "🟢 Mild/Safe"))
            with c3:
                st.markdown(f"**Benefits:** {info['primary_benefits']}")

            st.markdown(f"**Roman Urdu:** *{info['urdu_desc']}*")
            st.divider()
