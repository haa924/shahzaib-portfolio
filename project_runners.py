"""Live Python runners and UI input schemas for projects in haa924/shahzaib-portfolio.

Each runner imports/executes the synced repository project cleanly on demand,
lazy-loading heavy models so startup stays fast on local machines and Hugging Face Spaces.
"""

from __future__ import annotations

import contextlib
import importlib
import io
import json
import os
import pickle
import random
import sys
import time
from pathlib import Path
from typing import Any

import httpx
import numpy as np
import pandas as pd
from PIL import Image

_CACHE: dict[str, Any] = {}


@contextlib.contextmanager
def _project_sys_path(folder: Path):
    """Temporarily prepend a project folder to sys.path without polluting global imports."""
    folder_str = str(folder)
    inserted = False
    if folder_str not in sys.path:
        sys.path.insert(0, folder_str)
        inserted = True
    try:
        yield
    finally:
        if inserted and folder_str in sys.path:
            sys.path.remove(folder_str)


def _load_pickle_or_joblib(path: Path) -> Any:
    import joblib

    try:
        with open(path, "rb") as fh:
            return pickle.load(fh)
    except Exception:
        return joblib.load(path)


def describe_known_project(project_dir: Path, raw_id: str) -> dict[str, Any] | None:
    """Return enriched metadata, input schema, and runner key for known GitHub projects."""
    key = raw_id.lower()

    if key == "translation":
        return {
            "name": "AI Machine Translation System",
            "description": "Multilingual neural translation across English, Urdu, Hindi, French, German, Spanish, and Chinese.",
            "runner_type": "live-python",
            "runner_key": "translation",
            "input_mode": "form",
            "runnable": True,
            "fields": [
                {"name": "text", "label": "Text to Translate", "type": "textarea", "default": "Hello, welcome to my AI portfolio!", "placeholder": "Enter text..."},
                {"name": "source_lang", "label": "Source Language", "type": "select", "default": "Auto Detect", "options": ["Auto Detect", "English", "Urdu", "Hindi", "French", "German", "Spanish", "Chinese"]},
                {"name": "target_lang", "label": "Target Language", "type": "select", "default": "Urdu", "options": ["Urdu", "English", "Hindi", "French", "German", "Spanish", "Chinese"]},
            ],
        }

    if key == "competition":
        return {
            "name": "Flood Forecasting & Risk Model",
            "description": "Predicts flood risk from rainfall, river level, humidity, and soil moisture using the trained scikit-learn model.pkl.",
            "runner_type": "sklearn",
            "runner_key": "competition",
            "input_mode": "form",
            "runnable": True,
            "fields": [
                {"name": "rainfall", "label": "Rainfall (mm)", "type": "number", "default": 120.5},
                {"name": "river_level", "label": "River Level (m)", "type": "number", "default": 6.8},
                {"name": "humidity", "label": "Humidity (%)", "type": "number", "default": 85.0},
                {"name": "soil_moisture", "label": "Soil Moisture (%)", "type": "number", "default": 72.0},
            ],
        }

    if key == "project":
        return {
            "name": "ESP32 8-Channel Pressure Sensor System",
            "description": "Simulates real-time 8-channel analog pressure sensor acquisition and computes live channel analytics.",
            "runner_type": "live-python",
            "runner_key": "esp32",
            "input_mode": "form",
            "runnable": True,
            "fields": [
                {"name": "num_samples", "label": "Number of Samples (10 - 100)", "type": "number", "default": 20},
            ],
        }

    if key == "ai-doctor":
        return {
            "name": "Al-Shifa AI Smart Hospital",
            "description": "Smart OPD symptom triage & specialist doctor consultation engine in Roman Urdu with prescription guidance.",
            "runner_type": "live-python",
            "runner_key": "ai_doctor",
            "input_mode": "form",
            "runnable": True,
            "fields": [
                {"name": "patient_name", "label": "Patient Name", "type": "text", "default": "Ahmed"},
                {"name": "age", "label": "Age", "type": "number", "default": 28},
                {"name": "symptoms", "label": "Symptoms / Takleef", "type": "textarea", "default": "Mujhe bukhar aur gala kharab hai", "placeholder": "Describe symptoms in English or Roman Urdu..."},
            ],
        }

    if key == "skin":
        return {
            "name": "DermaMatch AI (Skin & Cosmetic Analyzer)",
            "description": "Computer-vision facial skin analysis + cosmetic ingredient biocompatibility verdict ('Kiya Waja Hai').",
            "runner_type": "live-python",
            "runner_key": "skin",
            "input_mode": "image+form",
            "runnable": True,
            "fields": [
                {"name": "product_preset", "label": "Cosmetic Product Preset", "type": "select", "default": "CeraVe Hydrating Cleanser", "options": ["CeraVe Hydrating Cleanser", "The Ordinary Niacinamide 10% + Zinc 1%", "Paula's Choice 2% BHA Liquid Exfoliant", "Heavy Coconut Cream (Comedogenic Test)", "Harsh Alcohol & Fragrance Toner", "Custom Ingredients"]},
                {"name": "custom_ingredients", "label": "Custom Ingredients (optional)", "type": "textarea", "default": "", "placeholder": "Aqua, Niacinamide, Salicylic Acid, Coconut Oil..."},
            ],
        }

    if key == "plantvilage":
        return {
            "name": "PlantVillage AI (Crop Disease Diagnosis)",
            "description": "MobileNetV2 deep learning leaf pathology classifier with agronomic symptoms and organic/chemical treatment plans.",
            "runner_type": "transformers-vision",
            "runner_key": "plantvillage",
            "input_mode": "image",
            "runnable": True,
            "fields": [],
        }

    if key == "challange":
        return {
            "name": "AgriSmart AI (Multilingual Farm Advisor)",
            "description": "Flan-T5 agriculture expert assistant answering farmer questions in English, Urdu, and Hindi.",
            "runner_type": "transformers-nlp",
            "runner_key": "agrismart",
            "input_mode": "form",
            "runnable": True,
            "fields": [
                {"name": "query", "label": "Agriculture Question", "type": "textarea", "default": "How to protect wheat crop from rust disease?", "placeholder": "Ask a farming or crop question..."},
                {"name": "language", "label": "Response Language", "type": "select", "default": "en", "options": ["en", "ur", "hi"]},
            ],
        }

    if key == "student-queries":
        return {
            "name": "QnA Academic Chatbot",
            "description": "Bilingual (English / Roman Urdu) academic assistant for curriculum, admissions, and study program queries.",
            "runner_type": "live-python",
            "runner_key": "student_qna",
            "input_mode": "form",
            "runnable": True,
            "fields": [
                {"name": "question", "label": "Academic Question", "type": "textarea", "default": "What subjects are covered in the AI & Informatics curriculum?", "placeholder": "Ask about admissions, courses, or AI subjects..."},
            ],
        }

    if key == "classification-of-mod-main":
        return {
            "name": "OralScan AI (Oral Disease Classifier & RAG)",
            "description": "InceptionResNetV2 7-class oral disease image classifier paired with FAISS medical RAG retrieval.",
            "runner_type": "pytorch-vision",
            "runner_key": "oralscan",
            "input_mode": "image",
            "runnable": True,
            "fields": [],
        }

    if key == "image-generation":
        return {
            "name": "AI Image Generation (Stable Diffusion v1.5)",
            "description": "Text-to-image generation pipeline supporting Realistic, Anime, Oil Painting, Cyberpunk, and Watercolor styles.",
            "runner_type": "diffusion",
            "runner_key": "image_gen",
            "input_mode": "form",
            "runnable": True,
            "fields": [
                {"name": "prompt", "label": "Prompt", "type": "textarea", "default": "Futuristic smart city at sunset, ultra detailed, 8k", "placeholder": "Describe the image to generate..."},
                {"name": "style", "label": "Style", "type": "select", "default": "Realistic", "options": ["Realistic", "Anime", "Oil Painting", "Cyberpunk", "Watercolor"]},
            ],
        }

    return None


def _run_translation(payload: dict[str, Any]) -> dict[str, Any]:
    from deep_translator import GoogleTranslator

    languages = {
        "Auto Detect": "auto",
        "English": "en",
        "Urdu": "ur",
        "Hindi": "hi",
        "French": "fr",
        "German": "de",
        "Spanish": "es",
        "Chinese": "zh-CN",
    }
    text = str(payload.get("text", "")).strip()
    if not text:
        raise ValueError("Please enter text to translate.")

    source_lang = str(payload.get("source_lang", "Auto Detect"))
    target_lang = str(payload.get("target_lang", "Urdu"))
    src = languages.get(source_lang, "auto")
    tgt = languages.get(target_lang, "ur")

    provider = "deep-translator (Google)"
    try:
        translated = GoogleTranslator(source=src, target=tgt).translate(text)
    except Exception:
        # Fallback to MyMemory public translation API if Google rate-limits shared IPs
        src_mm = "en" if src == "auto" else src
        resp = httpx.get(
            "https://api.mymemory.translated.net/get",
            params={"q": text, "langpair": f"{src_mm}|{tgt}"},
            timeout=15.0,
        )
        resp.raise_for_status()
        translated = resp.json().get("responseData", {}).get("translatedText", "")
        provider = "MyMemory Translator (fallback)"

    return {
        "runtime": f"Python Backend ({provider})",
        "source_language": source_lang,
        "target_language": target_lang,
        "original_text": text,
        "translated_text": translated,
    }


def _run_competition(folder: Path, payload: dict[str, Any]) -> dict[str, Any]:
    model_path = folder / "backend" / "model.pkl"
    if not model_path.is_file():
        raise FileNotFoundError("competition/backend/model.pkl not found in synced repository.")

    model = _CACHE.get("competition_model")
    if model is None:
        model = _load_pickle_or_joblib(model_path)
        _CACHE["competition_model"] = model

    row = {
        "rainfall": float(payload.get("rainfall", 0)),
        "river_level": float(payload.get("river_level", 0)),
        "humidity": float(payload.get("humidity", 0)),
        "soil_moisture": float(payload.get("soil_moisture", 0)),
    }
    df = pd.DataFrame([row])
    pred = int(model.predict(df)[0])

    predictions = []
    if hasattr(model, "predict_proba"):
        probs = model.predict_proba(df)[0]
        labels = ["Low Flood Risk (0)", "High Flood Risk (1)"]
        predictions = sorted(
            [{"label": labels[i] if i < len(labels) else f"Class {i}", "score": float(probs[i])} for i in range(len(probs))],
            key=lambda r: r["score"],
            reverse=True,
        )
    else:
        label = "High Flood Risk (1)" if pred == 1 else "Low Flood Risk (0)"
        predictions = [{"label": label, "score": 1.0}]

    return {
        "runtime": "Python Backend (Flood Forecasting model.pkl)",
        "inputs": row,
        "risk": pred,
        "verdict": "HIGH FLOOD RISK" if pred == 1 else "LOW FLOOD RISK",
        "predictions": predictions,
        "top_prediction": predictions[0],
    }


def _run_esp32(payload: dict[str, Any]) -> dict[str, Any]:
    num_samples = max(5, min(100, int(float(payload.get("num_samples", 20)))))
    rows = []
    for _ in range(num_samples):
        ts = time.strftime("%H:%M:%S")
        sensors = [random.randint(100, 900) for _ in range(8)]
        entry = {"Timestamp": ts}
        for i, val in enumerate(sensors, 1):
            entry[f"Sensor_{i}"] = val
        rows.append(entry)

    df = pd.DataFrame(rows)
    channel_means = {f"Sensor_{i}": round(float(df[f"Sensor_{i}"].mean()), 2) for i in range(1, 9)}
    return {
        "runtime": "Python Backend (ESP32 Telemetry Simulator)",
        "samples_acquired": num_samples,
        "channel_averages": channel_means,
        "sample_rows": rows[:10],
    }


def _run_ai_doctor(folder: Path, payload: dict[str, Any]) -> dict[str, Any]:
    with _project_sys_path(folder):
        hb = importlib.import_module("hospital_backend")
        importlib.reload(hb)

    patient_name = str(payload.get("patient_name", "Patient")).strip() or "Patient"
    age = str(int(float(payload.get("age", 28))))
    symptoms = str(payload.get("symptoms", "")).strip()
    if not symptoms:
        raise ValueError("Please enter symptoms or a health query.")

    triage = hb.triage_patient(symptoms)
    room_id = triage["recommended_room"]
    patient_info = {"name": patient_name, "age": age, "gender": "Not specified"}
    advice = hb.get_doctor_reply(room_id, [{"role": "user", "content": symptoms}], patient_info)
    doc = triage["doctor_info"]

    return {
        "runtime": "Python Backend (Al-Shifa AI Hospital Engine)",
        "urgency": triage.get("urgency", "Normal"),
        "recommended_room": doc.get("room_no", room_id),
        "department": doc.get("department", "General Medicine"),
        "doctor_name": doc.get("name", "Specialist"),
        "triage_reason": triage.get("reason", ""),
        "consultation_response": advice,
    }


def _run_skin(folder: Path, image_bytes: bytes | None, payload: dict[str, Any]) -> dict[str, Any]:
    if not image_bytes:
        raise ValueError("Please select a face image to analyze with DermaMatch AI.")

    with _project_sys_path(folder):
        sa = importlib.import_module("skin_analyzer")
        pa = importlib.import_module("product_analyzer")
        me = importlib.import_module("matcher_engine")
        idb = importlib.import_module("ingredients_db")

        face_analyzer = _CACHE.get("skin_face_analyzer") or sa.FaceSkinAnalyzer()
        _CACHE["skin_face_analyzer"] = face_analyzer
        prod_analyzer = _CACHE.get("skin_prod_analyzer") or pa.CosmeticProductAnalyzer()
        _CACHE["skin_prod_analyzer"] = prod_analyzer
        matcher = _CACHE.get("skin_matcher") or me.SkincareMatcherEngine()
        _CACHE["skin_matcher"] = matcher

        pil_img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        face_result = face_analyzer.analyze_face_image(pil_img)

        preset = str(payload.get("product_preset", "")).strip()
        custom = str(payload.get("custom_ingredients", "")).strip()
        if custom:
            product_result = prod_analyzer.analyze_product_image_or_text(raw_text=custom)
        else:
            preset_keys = list(idb.PRODUCT_PRESETS.keys())
            matched = next((k for k in preset_keys if k.lower() == preset.lower() or preset.lower().split()[0] in k.lower()), preset_keys[0])
            product_result = prod_analyzer.analyze_product_image_or_text(preset_name=matched)

        match_result = matcher.evaluate_compatibility(face_result, product_result)

    return {
        "runtime": "Python Backend (DermaMatch AI Computer Vision)",
        "verdict": match_result.get("verdict_badge") or match_result.get("urdu_verdict_title"),
        "compatibility_score": match_result.get("compatibility_score"),
        "skin_profile": {
            "skin_type": face_result.get("skin_type"),
            "acne_score": face_result.get("acne_score"),
            "redness_index": face_result.get("redness_score"),
            "barrier_status": face_result.get("barrier_status"),
        },
        "product_name": product_result.get("product_name"),
        "waja_points_urdu": match_result.get("waja_points_urdu", []),
        "waja_points_english": match_result.get("waja_points_english", []),
        "conflicts": match_result.get("conflicts", []),
        "synergies": match_result.get("synergies", []),
    }


def _run_plantvillage(folder: Path, image_bytes: bytes | None) -> dict[str, Any]:
    if not image_bytes:
        raise ValueError("Please select a leaf image to run PlantVillage AI.")

    model_name = "linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification"
    predictions: list[dict[str, Any]] = []
    runtime_name = "Python Backend (MobileNetV2 PlantVillage)"

    try:
        import torch
        from transformers import AutoImageProcessor, AutoModelForImageClassification

        if "plantvillage_bundle" not in _CACHE:
            processor = AutoImageProcessor.from_pretrained(model_name)
            model = AutoModelForImageClassification.from_pretrained(model_name)
            model.eval()
            _CACHE["plantvillage_bundle"] = (processor, model)

        processor, model = _CACHE["plantvillage_bundle"]
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        inputs = processor(images=img, return_tensors="pt")
        with torch.no_grad():
            outputs = model(**inputs)
            probs = torch.nn.functional.softmax(outputs.logits, dim=-1)[0]
            top_probs, top_indices = torch.topk(probs, 5)

        predictions = [
            {"label": model.config.id2label[idx.item()], "score": float(prob.item())}
            for prob, idx in zip(top_probs, top_indices)
        ]
    except ImportError:
        hf_token = os.getenv("HF_TOKEN", "").strip()
        if not hf_token:
            raise ValueError(
                "PyTorch/Transformers is disabled in lightweight free-tier mode. Set HF_TOKEN in environment variables to run PlantVillage via Hugging Face Inference API."
            )
        resp = httpx.post(
            f"https://router.huggingface.co/hf-inference/models/{model_name}",
            headers={"Authorization": f"Bearer {hf_token}"},
            content=image_bytes,
            timeout=40.0,
        )
        resp.raise_for_status()
        predictions = [{"label": r["label"], "score": float(r["score"])} for r in resp.json()[:5]]
        runtime_name = "Hugging Face Inference API (PlantVillage)"

    agronomy = {}
    with _project_sys_path(folder):
        try:
            di = importlib.import_module("disease_info")
            agronomy = di.get_disease_info(predictions[0]["label"])
        except Exception:
            agronomy = {}

    return {
        "runtime": runtime_name,
        "predictions": predictions,
        "top_prediction": predictions[0],
        "agronomy_report": agronomy,
    }


def _run_agrismart(folder: Path, payload: dict[str, Any]) -> dict[str, Any]:
    query = str(payload.get("query", "")).strip()
    language = str(payload.get("language", "en")).strip()
    if not query:
        raise ValueError("Please enter an agriculture question.")

    try:
        wrapper = _CACHE.get("agrismart_wrapper")
        if wrapper is None:
            backend_dir = folder / "Backend"
            with _project_sys_path(backend_dir):
                mw = importlib.import_module("model_wrapper")
                wrapper = mw.ModelWrapper()
                _CACHE["agrismart_wrapper"] = wrapper

        answer = wrapper.generate(query, language)
        runtime_name = "Python Backend (google/flan-t5-base)"
    except ImportError:
        hf_token = os.getenv("HF_TOKEN", "").strip()
        if not hf_token:
            raise ValueError(
                "PyTorch/Transformers is disabled in lightweight free-tier mode. Set HF_TOKEN in environment variables to run AgriSmart via Hugging Face Inference API."
            )
        resp = httpx.post(
            "https://router.huggingface.co/hf-inference/models/google/flan-t5-base",
            headers={"Authorization": f"Bearer {hf_token}"},
            json={"inputs": f"As an agriculture expert ({language}), answer clearly with Problem, Cause, Solution: {query}"},
            timeout=30.0,
        )
        resp.raise_for_status()
        out = resp.json()
        answer = out[0].get("generated_text", "") if isinstance(out, list) and out else str(out)
        runtime_name = "Hugging Face Inference API (flan-t5-base)"

    return {
        "runtime": runtime_name,
        "language": language,
        "query": query,
        "response": answer,
    }


def _run_student_qna(payload: dict[str, Any]) -> dict[str, Any]:
    question = str(payload.get("question", "")).strip()
    if not question:
        raise ValueError("Please enter an academic question.")

    urdu_markers = ("kya", "kaise", "hai", "batao", "mujhe", "ke", "ka", "ki", "ho", "ha")
    lang = "Roman Urdu" if any(w in question.lower().split() for w in urdu_markers) else "English"

    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if api_key:
        resp = httpx.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "model": "openai/gpt-4o-mini",
                "messages": [
                    {"role": "system", "content": f"You are an academic advisor for an Informatics & AI Study Program. Reply clearly in {lang}."},
                    {"role": "user", "content": question},
                ],
            },
            timeout=25.0,
        )
        if resp.status_code == 200:
            answer = resp.json()["choices"][0]["message"]["content"]
            return {"runtime": "Python Backend (OpenRouter LLM)", "detected_language": lang, "answer": answer}

    # Clean deterministic academic fallback when OPENROUTER_API_KEY is not configured
    q_low = question.lower()
    if any(k in q_low for k in ("subject", "course", "curriculum", "ai", "ml", "program")):
        answer = (
            "The Data Science & Informatics curriculum covers Python Programming, Data Structures, "
            "Database Systems, Probability & Statistics, Machine Learning, Deep Learning, Computer Vision, NLP, and Capstone AI Deployment."
        )
    elif any(k in q_low for k in ("admission", "apply", "eligib", "fee")):
        answer = (
            "Admissions require intermediate/high-school completion with Mathematics, followed by an entry test and merit evaluation. "
            "Set OPENROUTER_API_KEY in environment secrets to enable full live LLM academic counseling."
        )
    else:
        answer = (
            f"Detected language: {lang}. Your question '{question}' has been routed by the Academic QnA engine. "
            "Set OPENROUTER_API_KEY in Space Secrets for live generative responses."
        )

    return {
        "runtime": "Python Backend (Academic QnA Engine)",
        "detected_language": lang,
        "answer": answer,
    }


def _is_lfs_pointer(path: Path) -> bool:
    if not path.is_file() or path.stat().st_size > 1024:
        return False
    text = path.read_text(encoding="utf-8", errors="ignore")
    return "https://git-lfs.github.com/spec/v1" in text


def _run_oralscan(folder: Path, image_bytes: bytes | None) -> dict[str, Any]:
    if not image_bytes:
        raise ValueError("Please select an oral/dental image to run OralScan AI.")

    weights = folder / "inceptionresnetv2_teeth.pth"
    if not weights.is_file() or _is_lfs_pointer(weights):
        raise ValueError(
            "OralScan weights (inceptionresnetv2_teeth.pth) are stored as a Git LFS pointer in GitHub. "
            "Include the actual .pth binary or run with Git LFS enabled to execute inference."
        )

    import timm
    import torch
    import torch.nn.functional as F
    from torchvision import transforms

    class_map = [
        "Calculus (CaS)",
        "Tongue Coating (CoS)",
        "Gum Disease (Gingivitis)",
        "Mouth Cancer (MC)",
        "Oral Candidiasis (OC)",
        "Oral Lichen Planus (OLP)",
        "Other (OT)",
    ]

    model = _CACHE.get("oralscan_model")
    if model is None:
        model = timm.create_model("inception_resnet_v2", pretrained=False, num_classes=7)
        model.load_state_dict(torch.load(str(weights), map_location="cpu"), strict=False)
        model.eval()
        _CACHE["oralscan_model"] = model

    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    tf = transforms.Compose([
        transforms.Resize((299, 299)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])
    tensor = tf(img).unsqueeze(0)
    with torch.no_grad():
        probs = F.softmax(model(tensor), dim=1)[0].numpy()

    predictions = sorted(
        [{"label": class_map[i], "score": float(probs[i])} for i in range(len(class_map))],
        key=lambda r: r["score"],
        reverse=True,
    )
    return {
        "runtime": "Python Backend (OralScan InceptionResNetV2)",
        "predictions": predictions,
        "top_prediction": predictions[0],
    }


def _run_image_gen(payload: dict[str, Any]) -> dict[str, Any]:
    import base64
    import urllib.parse

    prompt = str(payload.get("prompt", "")).strip()
    negative_prompt = str(payload.get("negative_prompt", "")).strip()
    style = str(payload.get("style", "Realistic"))
    if not prompt:
        raise ValueError("Please enter an image generation prompt.")

    style_suffix = {
        "Realistic": "highly detailed, 8k, ultra realistic",
        "Anime": "anime style, studio ghibli inspired",
        "Oil Painting": "oil painting, artistic brush strokes",
        "Cyberpunk": "cyberpunk, neon lights, futuristic city",
        "Watercolor": "watercolor painting, soft colors",
    }.get(style, "")

    full_prompt = f"{prompt}, {style_suffix}".strip(", ")
    hf_token = os.getenv("HF_TOKEN", "").strip()
    if hf_token:
        resp = httpx.post(
            "https://router.huggingface.co/hf-inference/models/stabilityai/stable-diffusion-xl-base-1.0",
            headers={"Authorization": f"Bearer {hf_token}"},
            json={"inputs": full_prompt},
            timeout=60.0,
        )
        if resp.status_code == 200 and resp.headers.get("content-type", "").startswith("image/"):
            b64 = base64.b64encode(resp.content).decode("ascii")
            return {
                "runtime": "Hugging Face Inference API (SDXL)",
                "prompt": full_prompt,
                "image_data_url": f"data:{resp.headers['content-type']};base64,{b64}",
            }

    # Free keyless cloud diffusion generation (Pollinations)
    encoded_prompt = urllib.parse.quote(full_prompt)
    seed = random.randint(1, 999999)
    for model_name in ("flux", "turbo"):
        url = (
            f"https://image.pollinations.ai/prompt/{encoded_prompt}"
            f"?width=768&height=768&seed={seed}&nologo=true&model={model_name}"
        )
        if negative_prompt:
            url += f"&negative={urllib.parse.quote(negative_prompt)}"
        try:
            resp = httpx.get(url, follow_redirects=True, timeout=60.0, headers={"User-Agent": "Mozilla/5.0"})
            ctype = resp.headers.get("content-type", "").split(";")[0].strip()
            if resp.status_code == 200 and ctype.startswith("image/") and len(resp.content) > 1000:
                b64 = base64.b64encode(resp.content).decode("ascii")
                return {
                    "runtime": f"Cloud Diffusion ({model_name})",
                    "prompt": full_prompt,
                    "image_data_url": f"data:{ctype};base64,{b64}",
                }
        except Exception:
            continue

    # Optional local Stable Diffusion v1.5 fallback
    if os.getenv("ENABLE_LOCAL_SD", "false").lower() == "true":
        import torch
        from diffusers import StableDiffusionPipeline

        pipe = _CACHE.get("sd_pipe")
        if pipe is None:
            pipe = StableDiffusionPipeline.from_pretrained(
                "runwayml/stable-diffusion-v1-5",
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
            )
            if torch.cuda.is_available():
                pipe = pipe.to("cuda")
            _CACHE["sd_pipe"] = pipe

        img = pipe(full_prompt, negative_prompt=negative_prompt or None, num_inference_steps=20).images[0]
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return {
            "runtime": "Local Stable Diffusion v1.5",
            "prompt": full_prompt,
            "image_data_url": f"data:image/png;base64,{b64}",
        }

    raise RuntimeError(
        "Image generation service did not return an image. Set HF_TOKEN in environment/Space Secrets or ENABLE_LOCAL_SD=true."
    )


def execute_known_runner(
    project: dict[str, Any],
    image_bytes: bytes | None,
    json_payload: dict[str, Any] | None,
) -> dict[str, Any]:
    """Execute the matching live runner for a discovered GitHub project."""
    runner_key = project.get("runner_key")
    folder = Path(project["folder_path"])
    payload = json_payload or {}

    t0 = time.perf_counter()
    if runner_key == "translation":
        result = _run_translation(payload)
    elif runner_key == "competition":
        result = _run_competition(folder, payload)
    elif runner_key == "esp32":
        result = _run_esp32(payload)
    elif runner_key == "ai_doctor":
        result = _run_ai_doctor(folder, payload)
    elif runner_key == "skin":
        result = _run_skin(folder, image_bytes, payload)
    elif runner_key == "plantvillage":
        result = _run_plantvillage(folder, image_bytes)
    elif runner_key == "agrismart":
        result = _run_agrismart(folder, payload)
    elif runner_key == "student_qna":
        result = _run_student_qna(payload)
    elif runner_key == "oralscan":
        result = _run_oralscan(folder, image_bytes)
    elif runner_key == "image_gen":
        result = _run_image_gen(payload)
    else:
        raise ValueError(f"Unsupported runner_key: {runner_key}")

    result["project_id"] = project["id"]
    result["project_name"] = project["name"]
    result["inference_ms"] = round((time.perf_counter() - t0) * 1000)
    return result
