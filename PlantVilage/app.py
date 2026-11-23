import os
import sys
import random
import glob
import warnings
from PIL import Image
import pandas as pd
import streamlit as st

# Suppress background logs and warnings
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
warnings.filterwarnings("ignore")

import torch
from transformers import AutoImageProcessor, AutoModelForImageClassification
from disease_info import get_disease_info, DISEASE_DATA

# Page Configuration
st.set_page_config(
    page_title="PlantVillage AI | Crop Disease Diagnosis",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling
st.markdown("""
<style>
    .main-title {
        font-size: 2.3rem;
        font-weight: 700;
        color: #1b5e20;
        margin-bottom: 0.2rem;
    }
    .sub-title {
        font-size: 1.1rem;
        color: #388e3c;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background-color: #f1f8e9;
        border-radius: 10px;
        padding: 1.2rem;
        border-left: 6px solid #4caf50;
        margin-bottom: 1rem;
    }
    .status-healthy {
        background-color: #e8f5e9;
        color: #2e7d32;
        padding: 0.4rem 0.8rem;
        border-radius: 20px;
        font-weight: 600;
        display: inline-block;
    }
    .status-diseased {
        background-color: #ffebee;
        color: #c62828;
        padding: 0.4rem 0.8rem;
        border-radius: 20px;
        font-weight: 600;
        display: inline-block;
    }
    .info-box {
        background-color: #ffffff;
        border: 1px solid #e0e0e0;
        border-radius: 10px;
        padding: 1.2rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 5px rgba(0,0,0,0.05);
    }
</style>
""", unsafe_allow_html=True)

# Cache Model and Processor
@st.cache_resource(show_spinner=False)
def load_model():
    model_name = "linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification"
    processor = AutoImageProcessor.from_pretrained(model_name)
    model = AutoModelForImageClassification.from_pretrained(model_name)
    model.eval()
    return processor, model

# Prediction function
def predict_image(image: Image.Image, processor, model, top_k=5):
    inputs = processor(images=image.convert("RGB"), return_tensors="pt")
    with torch.no_grad():
        outputs = model(**inputs)
        probs = torch.nn.functional.softmax(outputs.logits, dim=-1)[0]
        top_probs, top_indices = torch.topk(probs, top_k)
    
    results = []
    for prob, idx in zip(top_probs, top_indices):
        label = model.config.id2label[idx.item()]
        results.append({
            "label": label,
            "confidence": float(prob.item() * 100),
            "probability": float(prob.item())
        })
    return results

# Helper: Scan local dataset
@st.cache_data
def get_local_dataset_summary(data_dir="PlantVillageData"):
    if not os.path.isdir(data_dir):
        return {}
    classes = {}
    for folder in sorted(os.listdir(data_dir)):
        folder_path = os.path.join(data_dir, folder)
        if os.path.isdir(folder_path):
            files = [f for f in os.listdir(folder_path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
            classes[folder] = {
                "count": len(files),
                "path": folder_path,
                "samples": files[:15]
            }
    return classes

# Load Model
with st.spinner("Initializing Deep Learning Engine..."):
    processor, model = load_model()

dataset_classes = get_local_dataset_summary()

# Sidebar Navigation
with st.sidebar:
    st.image("https://images.unsplash.com/photo-1530595467537-0b5996c41f2d?w=400&auto=format&fit=crop&q=80", use_container_width=True)
    st.title("🌿 PlantVillage AI")
    st.caption("Deep Learning Plant Pathology & Agronomy Assistant")
    st.markdown("---")
    
    app_mode = st.radio(
        "Choose Mode:",
        ["🔍 Leaf Disease Diagnosis", "🖼️ Dataset Explorer & Samples", "📖 Disease Encyclopedia", "ℹ️ System & Architecture"],
        index=0
    )
    
    st.markdown("---")
    st.subheader("Dataset Quick Stats")
    total_imgs = sum(c["count"] for c in dataset_classes.values()) if dataset_classes else 0
    st.metric("Total Local Images", f"{total_imgs:,}")
    st.metric("Disease Categories", len(dataset_classes))
    st.caption("Supported Crops: Bell Pepper, Potato, Tomato")

# TAB 1: Leaf Disease Diagnosis
if app_mode == "🔍 Leaf Disease Diagnosis":
    st.markdown('<div class="main-title">🌿 Intelligent Plant Disease Diagnosis</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">Upload a leaf image or select a sample from the local PlantVillage dataset for instant pathology analysis and treatment advice.</div>', unsafe_allow_html=True)

    input_method = st.radio("Choose Leaf Image Source:", ["📤 Upload Leaf Image", "📁 Select from Local Dataset Samples"], horizontal=True)

    selected_image = None
    image_name = ""

    if input_method == "📤 Upload Leaf Image":
        uploaded_file = st.file_uploader("Upload a clear leaf photo (JPG, PNG, JPEG)", type=["jpg", "jpeg", "png"])
        if uploaded_file is not None:
            selected_image = Image.open(uploaded_file)
            image_name = uploaded_file.name
    else:
        if dataset_classes:
            col_sel1, col_sel2 = st.columns([1, 1])
            with col_sel1:
                class_choices = list(dataset_classes.keys())
                # Format prettier labels
                pretty_labels = {c: c.replace("___", " - ").replace("__", " - ").replace("_", " ") for c in class_choices}
                chosen_folder = st.selectbox("1. Select Crop & Category:", class_choices, format_func=lambda x: pretty_labels.get(x, x))
            
            with col_sel2:
                sample_files = dataset_classes[chosen_folder]["samples"]
                if sample_files:
                    chosen_file = st.selectbox("2. Select Sample Leaf Image:", sample_files)
                    if chosen_file:
                        full_sample_path = os.path.join(dataset_classes[chosen_folder]["path"], chosen_file)
                        selected_image = Image.open(full_sample_path)
                        image_name = f"{chosen_folder} / {chosen_file}"
        else:
            st.warning("No local 'PlantVillageData' folder found. Please upload an image directly.")

    if selected_image is not None:
        st.markdown("---")
        col_img, col_diag = st.columns([1, 1.3])

        with col_img:
            st.subheader("📸 Leaf Image")
            st.image(selected_image, caption=f"Selected: {image_name}", use_container_width=True)

        with col_diag:
            st.subheader("🔬 Diagnostic Results")
            with st.spinner("Analyzing foliar patterns using MobileNetV2..."):
                predictions = predict_image(selected_image, processor, model, top_k=5)
            
            top_pred = predictions[0]
            top_name = top_pred["label"]
            confidence = top_pred["confidence"]
            
            # Fetch Agronomic Details
            info = get_disease_info(top_name)
            is_healthy = info["status"] == "Healthy"
            
            # Status Badge
            if is_healthy:
                st.markdown(f'<span class="status-healthy">✅ STATUS: HEALTHY ({confidence:.1f}% Confidence)</span>', unsafe_allow_html=True)
            else:
                st.markdown(f'<span class="status-diseased">⚠️ STATUS: {info["status"].upper()} ({confidence:.1f}% Confidence)</span>', unsafe_allow_html=True)
            
            st.markdown(f"### **{top_name}**")
            st.markdown(f"**Target Crop:** {info['crop']} &nbsp;|&nbsp; **Severity:** {info['severity']}")
            
            # Confidence Progress Bar
            st.progress(min(1.0, top_pred["probability"]))

            # Top 3 Confidence Distribution
            with st.expander("📊 View Probability Distribution (Top 5 Matches)", expanded=False):
                chart_df = pd.DataFrame({
                    "Diagnosis": [p["label"] for p in predictions],
                    "Confidence (%)": [round(p["confidence"], 2) for p in predictions]
                }).set_index("Diagnosis")
                st.bar_chart(chart_df)

        # Full agronomy guide cards
        st.markdown("---")
        st.subheader("📋 Comprehensive Agronomy & Pathology Report")

        tab_symptom, tab_cause, tab_organic, tab_chemical = st.tabs([
            "🔍 Symptoms & Identification",
            "🦠 Pathogen & Contributing Factors",
            "🍃 Prevention & Organic Control",
            "💊 Chemical & Targeted Treatment"
        ])

        with tab_symptom:
            st.markdown(f"**Primary Pathogen / Agent:** `{info['pathogen']}`")
            st.markdown("#### Clinical Symptoms:")
            for s in info["symptoms"]:
                st.markdown(f"- {s}")

        with tab_cause:
            st.markdown("#### Environmental & Biological Triggers:")
            for c in info["causes"]:
                st.markdown(f"- {c}")

        with tab_organic:
            st.markdown("#### Cultural & Organic Management Practices:")
            for o in info["organic_prevention"]:
                st.markdown(f"- 🌿 {o}")

        with tab_chemical:
            st.markdown("#### Recommended Chemical & Fungicide/Bactericide Treatments:")
            for ch in info["chemical_treatment"]:
                st.markdown(f"- 🧪 {ch}")

# TAB 2: Dataset Explorer & Samples
elif app_mode == "🖼️ Dataset Explorer & Samples":
    st.markdown('<div class="main-title">📁 PlantVillage Local Dataset Explorer</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">Explore images across all 15 local categories present in the PlantVillageData directory.</div>', unsafe_allow_html=True)

    if not dataset_classes:
        st.error("No PlantVillageData folder detected.")
    else:
        crop_filter = st.selectbox("Filter by Plant Type:", ["All Crops", "Tomato", "Potato", "Pepper"])
        
        filtered_classes = {}
        for k, v in dataset_classes.items():
            if crop_filter == "All Crops" or crop_filter.lower() in k.lower():
                filtered_classes[k] = v
        
        st.markdown(f"**Showing {len(filtered_classes)} Categories**")
        
        for class_name, data in filtered_classes.items():
            friendly_name = class_name.replace("___", " - ").replace("__", " - ").replace("_", " ")
            with st.expander(f"🌿 {friendly_name} ({data['count']} images)", expanded=False):
                col_info, col_grid = st.columns([1, 3])
                with col_info:
                    st.write(f"**Folder:** `{class_name}`")
                    st.write(f"**Total Samples:** {data['count']}")
                    info = get_disease_info(friendly_name)
                    st.write(f"**Status:** {info['status']}")
                    st.write(f"**Severity:** {info['severity']}")
                
                with col_grid:
                    sample_imgs = data["samples"][:4]
                    if sample_imgs:
                        cols = st.columns(len(sample_imgs))
                        for idx, s_img in enumerate(sample_imgs):
                            with cols[idx]:
                                img_path = os.path.join(data["path"], s_img)
                                st.image(img_path, caption=s_img[:20], use_container_width=True)

# TAB 3: Disease Encyclopedia
elif app_mode == "📖 Disease Encyclopedia":
    st.markdown('<div class="main-title">📖 Plant Disease Encyclopedia & Care Index</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">Reference guide for symptoms, pathogens, and pest/disease management strategies.</div>', unsafe_allow_html=True)

    search_query = st.text_input("🔍 Search by disease or crop name:", "")

    for disease_name, details in DISEASE_DATA.items():
        if search_query.lower() in disease_name.lower() or search_query.lower() in details["crop"].lower():
            status_color = "🟢" if details["status"] == "Healthy" else "🔴"
            with st.expander(f"{status_color} {disease_name} — ({details['crop']})", expanded=False):
                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown(f"**Status:** {details['status']}")
                    st.markdown(f"**Pathogen:** `{details['pathogen']}`")
                    st.markdown(f"**Severity Level:** {details['severity']}")
                    st.markdown("**Typical Symptoms:**")
                    for sym in details["symptoms"]:
                        st.markdown(f"- {sym}")
                with col_b:
                    st.markdown("**Organic & Preventive Care:**")
                    for org in details["organic_prevention"]:
                        st.markdown(f"- {org}")
                    st.markdown("**Chemical / Targeted Treatments:**")
                    for chem in details["chemical_treatment"]:
                        st.markdown(f"- {chem}")

# TAB 4: System & Architecture
elif app_mode == "ℹ️ System & Architecture":
    st.markdown('<div class="main-title">ℹ️ Technical Architecture & Specifications</div>', unsafe_allow_html=True)
    st.markdown("""
    ### 🔬 Deep Learning Architecture
    - **Backbone Network:** MobileNetV2 (1.0x multiplier, 224x224 input resolution)
    - **Framework:** PyTorch & HuggingFace Transformers
    - **Inference Latency:** ~25ms per image on CPU
    - **Parameters:** ~3.5 Million Parameters
    - **Transfer Learning Source:** Pretrained on ImageNet-1k, fine-tuned on the PlantVillage Benchmark dataset.
    
    ### 📊 Dataset Details
    - **Dataset:** PlantVillage (David P. Hughes & Marcel Salathé, Penn State University)
    - **Local Dataset Classes:** 15 classes covering:
        1. *Capsicum annuum* (Bell Pepper): Bacterial Spot, Healthy
        2. *Solanum tuberosum* (Potato): Early Blight, Late Blight, Healthy
        3. *Solanum lycopersicum* (Tomato): Bacterial Spot, Early Blight, Late Blight, Leaf Mold, Septoria Leaf Spot, Spider Mites, Target Spot, Yellow Leaf Curl Virus, Mosaic Virus, Healthy
    - **Total Local Samples:** 20,638 high-resolution leaf images
    """)
