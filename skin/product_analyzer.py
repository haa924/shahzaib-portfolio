"""
Cosmetic Product Vision & Ingredients Analyzer
Scans cosmetic product labels, bottles, and boxes using EasyOCR.
Extracts ingredients list, brand/product title, and computes
clinical chemical profile, pore-clogging index, and safety rating.
"""

import re
import os
import cv2
import numpy as np
from typing import Dict, List, Any, Optional, Union, Tuple
from PIL import Image

from ingredients_db import (
    parse_ingredients_from_text,
    analyze_cosmetic_formula,
    PRODUCT_PRESETS,
    INGREDIENTS_DB,
    match_ingredient_to_db
)

class CosmeticProductAnalyzer:
    def __init__(self):
        self._reader = None

    @property
    def reader(self):
        """Lazy load EasyOCR reader so app starts instantaneously."""
        if self._reader is None:
            import easyocr
            self._reader = easyocr.Reader(['en'], gpu=False, verbose=False)
        return self._reader

    def preprocess_label_image(self, img_bgr: np.ndarray) -> np.ndarray:
        """Enhances contrast and text sharpness for high-accuracy OCR."""
        # Resize if too small or overly large
        h, w = img_bgr.shape[:2]
        target_w = 1200
        if w < 600 or w > 1800:
            scale = target_w / w
            img_bgr = cv2.resize(img_bgr, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_CUBIC)

        gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)

        # Bilateral filter to smooth texture while preserving sharp text edges
        filtered = cv2.bilateralFilter(gray, 9, 75, 75)

        # CLAHE (Contrast Limited Adaptive Histogram Equalization)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(filtered)

        return enhanced

    def extract_text_from_image(self, image_input: Any) -> Tuple[str, List[str]]:
        """Runs OCR on image and extracts full text string and bounding blocks."""
        # Convert to BGR array
        if isinstance(image_input, str):
            img_bgr = cv2.imread(image_input)
            if img_bgr is None:
                raise ValueError(f"Could not load image from {image_input}")
        elif isinstance(image_input, Image.Image):
            img_rgb = np.array(image_input.convert("RGB"))
            img_bgr = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2BGR)
        elif isinstance(image_input, np.ndarray):
            if len(image_input.shape) == 2:
                img_bgr = cv2.cvtColor(image_input, cv2.COLOR_GRAY2BGR)
            elif image_input.shape[2] == 4:
                img_bgr = cv2.cvtColor(image_input, cv2.COLOR_RGBA2BGR)
            else:
                img_bgr = image_input.copy()
        else:
            raise TypeError("Unsupported image input type")

        enhanced_gray = self.preprocess_label_image(img_bgr)
        ocr_results = self.reader.readtext(enhanced_gray)

        # Sort OCR results vertically then horizontally
        sorted_results = sorted(ocr_results, key=lambda item: (item[0][0][1], item[0][0][0]))

        lines = [r[1].strip() for r in sorted_results if len(r[1].strip()) > 0]
        full_text = " ".join(lines)
        return full_text, lines

    def infer_product_category(self, text: str) -> str:
        """Infers product category (cleanser, serum, moisturizer, sunscreen, etc.)."""
        t = text.lower()
        if any(w in t for w in ["cleanser", "face wash", "foam", "cleansing"]):
            return "Facial Cleanser"
        elif any(w in t for w in ["sunscreen", "spf", "sunblock", "uv"]):
            return "Sunscreen / UV Protection"
        elif any(w in t for w in ["serum", "dropper", "treatment", "booster"]):
            return "Active Treatment Serum"
        elif any(w in t for w in ["toner", "astringent", "essence", "clarifying lotion"]):
            return "Toner / Astringent"
        elif any(w in t for w in ["cream", "lotion", "gel", "moisturizer", "balm"]):
            return "Moisturizer / Cream"
        elif any(w in t for w in ["eye", "dark circle", "under-eye", "orbital"]):
            return "Eye Care Product"
        elif any(w in t for w in ["mask", "peel", "sheet"]):
            return "Face Mask / Peel"
        else:
            return "Cosmetic Skincare Product"

    def analyze_product_image_or_text(
        self,
        image_input: Optional[Any] = None,
        raw_text: Optional[str] = None,
        preset_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Main analysis method. Accepts either an image, raw text, or preset name.
        Returns complete cosmetic formula assessment.
        """
        extracted_text = ""
        ocr_lines = []
        product_name = "Custom Cosmetic Product"
        brand = "Detected Skincare"
        category = "Cosmetic Formulation"
        parsed_ingredients = []

        # 1. Preset Path
        if preset_name and preset_name in PRODUCT_PRESETS:
            preset = PRODUCT_PRESETS[preset_name]
            product_name = preset_name
            brand = preset.get("brand", "Skincare Brand")
            category = preset.get("category", "Cosmetic")
            parsed_ingredients = preset.get("ingredients", [])
            extracted_text = ", ".join(parsed_ingredients)

        # 2. Image OCR Path
        elif image_input is not None:
            extracted_text, ocr_lines = self.extract_text_from_image(image_input)
            parsed_ingredients = parse_ingredients_from_text(extracted_text)
            category = self.infer_product_category(extracted_text)

            # Guess product name from top OCR lines
            if len(ocr_lines) > 0:
                product_name = " ".join(ocr_lines[:2])
                brand = ocr_lines[0]

        # 3. Raw Text Path
        elif raw_text:
            extracted_text = raw_text
            parsed_ingredients = parse_ingredients_from_text(raw_text)
            category = self.infer_product_category(raw_text)
            lines = [l.strip() for l in raw_text.splitlines() if l.strip()]
            if lines:
                product_name = lines[0][:40]

        else:
            raise ValueError("Must provide either image_input, raw_text, or preset_name")

        # Fallback if no ingredients were extracted via OCR
        if not parsed_ingredients and extracted_text:
            # Try splitting words
            words = re.findall(r"\b[A-Za-z]{3,}\b", extracted_text)
            for w in words:
                if match_ingredient_to_db(w):
                    parsed_ingredients.append(w)

        # Dermatological formula analysis
        analysis_data = analyze_cosmetic_formula(parsed_ingredients)

        # Roman Urdu summary of product formula
        urdu_product_summary = []
        urdu_product_summary.append(f"Is product ko '{category}' ke tor par detect kiya gaya hai.")

        if analysis_data["max_comedogenic_rating"] >= 4:
            urdu_product_summary.append(
                f"⚠️ KHATRAK (Pore Clogging): Is formula mein shadeed pores band karne wale ajza (Comedogenic Rating {analysis_data['max_comedogenic_rating']}/5) hain jaise {', '.join([c['name'] for c in analysis_data['comedogenic_flags']])}."
            )
        elif analysis_data["max_comedogenic_rating"] == 0:
            urdu_product_summary.append("✅ Non-Comedogenic: Is product ke ajza pores ko jam/clog nahi karte.")

        if analysis_data["drying_alcohol_detected"]:
            urdu_product_summary.append("⚠️ Drying Alcohol Mojood: Is mein tezi se khushk karne wala alcohol hai jo jild ko sookha aur red kar sakta hai.")

        if analysis_data["fragrance_detected"]:
            urdu_product_summary.append("⚠️ Fragrance / Parfum Mojood: Khushboo sensitive skin par allergy aur daaney paida kar sakti hai.")

        if analysis_data["actives_detected"]:
            urdu_product_summary.append(f"Faydemand Actives: {', '.join(analysis_data['actives_detected'])}.")

        return {
            "product_name": product_name,
            "brand": brand,
            "category": category,
            "extracted_text": extracted_text,
            "ocr_lines": ocr_lines,
            "ingredients_list": parsed_ingredients,
            "analysis": analysis_data,
            "urdu_product_summary": " ".join(urdu_product_summary)
        }
