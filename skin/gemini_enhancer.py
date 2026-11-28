"""
Optional Gemini Vision Multimodal Skincare Enhancer
If Google Gemini API Key is provided by user or environment, this module
adds extra clinical consultation insights. Completely optional -- system works
100% offline without it.
"""

import os
from typing import Dict, Any, Optional
from PIL import Image

def analyze_with_gemini(
    face_img: Image.Image,
    product_img: Optional[Image.Image],
    extracted_text: str,
    api_key: Optional[str] = None
) -> Optional[str]:
    """Generates an enhanced multimodal dermatologist consultation if API key is provided."""
    key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key:
        return None

    try:
        from google import genai
        client = genai.Client(api_key=key)

        prompt = f"""
You are an expert board-certified cosmetic dermatologist.
Evaluate this human facial skin image against this cosmetic skincare product.
Cosmetic product text/ingredients: {extracted_text}

Provide:
1. Clear Verdict: RECOMMENDED or NOT RECOMMENDED or CAUTION.
2. 'Kiya Waja Hai' (Detailed explanation in easy-to-understand Roman Urdu and English).
3. Detailed breakdown from Human Face perspective (Skin barrier, acne, redness, oiliness).
4. Detailed breakdown from Cosmetic Product perspective (Ingredients, comedogenic risk, safety).
5. Application instructions or alternative recommendations.
"""
        contents = [face_img]
        if product_img:
            contents.append(product_img)
        contents.append(prompt)

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=contents
        )
        return response.text
    except Exception as e:
        return f"Gemini enhancement unavailable: {str(e)}"
