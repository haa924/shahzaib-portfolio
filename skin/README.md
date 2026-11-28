# DermaMatch AI: Cosmetic Product & Human Facial Skin Biocompatibility Analyzer 🧴🔬

A complete, clinical-grade AI system that:
1. **Scans Cosmetic Products** (Label OCR, ingredient breakdown, comedogenic pore-clogging ratings 0-5, safety scores, irritant detection).
2. **Scans Human Facial Skin** (Computer Vision detection of Skin Type, Acne count & severity, Redness/Erythema index, Under-eye bags, and Moisture Barrier status).
3. **Cross-Evaluates Compatibility**:
   - Gives a definitive verdict: **[HAAN, ISTEMAAL KAREIN]** vs **[EHTIYAT KE SATH ISTEMAAL KAREIN]** vs **[NAHI! HARGIZ ISTEMAAL NA KAREIN]**.
   - Exhaustively defines **"Kiya Waja Hai"** (Clinical reasons) in both **Roman Urdu** and **English**.
   - Breaks down everything from **Human Face** perspective and **Cosmetic Product** perspective.
4. Generates downloadable **Clinical Diagnostic PDF Reports**.

---

## 🚀 Quick Start (Kaise Run Karein)

The web dashboard is already live! You can run it anytime with:
```bash
streamlit run app.py
```
Open your browser at: `http://localhost:8501`

---

## 🛠️ System Architecture & Modules

| File | Purpose |
|---|---|
| [`app.py`](file:///c:/Users/HAIER/Desktop/skin/app.py) | Modern Luxury Dermatological UI (Streamlit Web App) with 4 tabs, live webcam support, diagnostic overlays, and PDF export. |
| [`skin_analyzer.py`](file:///c:/Users/HAIER/Desktop/skin/skin_analyzer.py) | Computer Vision Facial Engine (OpenCV). Analyzes T-Zone/U-Zone, detects Acne spots, Redness differential, Eye Bags, Specular shine & Skin type. |
| [`product_analyzer.py`](file:///c:/Users/HAIER/Desktop/skin/product_analyzer.py) | Vision & OCR Cosmetic Engine (EasyOCR). Extracts ingredient labels, classifies product category, and computes chemical hazard indices. |
| [`ingredients_db.py`](file:///c:/Users/HAIER/Desktop/skin/ingredients_db.py) | Knowledge base of 150+ cosmetic ingredients, Comedogenic scale (0 to 5), irritancy scale, and scientific Roman Urdu descriptions. |
| [`matcher_engine.py`](file:///c:/Users/HAIER/Desktop/skin/matcher_engine.py) | Clinical Biocompatibility Decision Matrix. Evaluates chemical contraindications, synergies, and generates point-by-point 'Kiya Waja Hai' justifications. |
| [`report_generator.py`](file:///c:/Users/HAIER/Desktop/skin/report_generator.py) | Generates downloadable clinical PDF reports with patient telemetry and dual-language consultation notes. |
| [`gemini_enhancer.py`](file:///c:/Users/HAIER/Desktop/skin/gemini_enhancer.py) | Optional Google Gemini multimodal cloud integration if an API key is provided. |

---

## 📋 Features Breakdown

### 1. Cosmetic Product Scanner
- **Input options**: Upload image, Live camera snapshot, popular market presets (CeraVe, Paula's Choice, The Ordinary, Heavy Coconut Cream, Harsh Alcohol Toner), or manual text paste.
- **Deep Formula Analysis**:
  - Max Comedogenic Score (0 = Non-pore clogging, 5 = Extreme acne trigger).
  - Volatile Drying Alcohol detection (Alcohol Denat).
  - Fragrance / Parfum allergen detection.
  - Beneficial active classification (BHA, AHA, Retinoids, Ceramides, Niacinamide, Peptides).

### 2. Human Face Skin Scanner
- **Input options**: Upload face photo, Live webcam selfie, or sample dataset faces from `files/acne`, `files/redness`, `files/bags`.
- **Facial Computer Vision**:
  - Skin Type Classification: Oily, Dry, Combination, Normal, Sensitive.
  - Acne Detection: Counts spots and grades severity (Clear, Mild, Moderate, Severe).
  - Redness / Erythema Index: Measures inflammatory vascular response.
  - Eye Bags & Dark Circles: Evaluates under-eye puffiness and shadow contrast.
  - Interactive Diagnostic Overlay: Renders visual bounding circles and heat contours over facial regions.

### 3. Cross-Compatibility & Verdict ("Kiya Waja Hai")
- **Verdict 1: 🟢 RECOMMENDED (Haan, Istemaal Karein)**
  - Formula matches the face's moisture balance and provides beneficial actives without clogging pores or irritating skin.
- **Verdict 2: 🟡 CONDITIONAL / CAUTION (Ehtiyat Ke Sath Istemaal Karein)**
  - Formula has partial benefits but carries mild irritants or requires patch testing.
- **Verdict 3: 🔴 DO NOT USE (Hargiz Istemaal Na Karein)**
  - Formula directly conflicts with current face condition (e.g. Comedogenic ratings 4/5 like Coconut Oil on Acne/Oily skin, or Alcohol Denat on inflamed/red barrier).
- **Dual-Perspective Breakdown**:
  - Detailed status of the human face (epidermal barrier, existing lesions).
  - Detailed status of cosmetic product (chemical composition, irritants).
  - Point-by-point justifications in Roman Urdu and English.
  - Personalized application routine (AM/PM) and safer alternative ingredient suggestions.
