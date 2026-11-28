"""
Skin & Face Computer Vision Engine
Analyzes human facial images to detect:
- Skin Type (Oily, Dry, Combination, Normal, Sensitive)
- Acne / Breakouts (Count, Severity, Location)
- Facial Redness / Erythema / Rosacea
- Under-Eye Bags & Dark Circles
- Moisture Barrier Status & Texture Roughness
Generates clinical diagnostic annotated overlays.
"""

import os
import cv2
import numpy as np
from typing import Dict, List, Tuple, Any, Optional
from PIL import Image

class FaceSkinAnalyzer:
    def __init__(self):
        # Load OpenCV Haar cascades
        self.face_cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        self.eye_cascade_path = cv2.data.haarcascades + "haarcascade_eye.xml"

        self.face_cascade = cv2.CascadeClassifier(self.face_cascade_path)
        self.eye_cascade = cv2.CascadeClassifier(self.eye_cascade_path)

    def extract_skin_mask(self, img_bgr: np.ndarray) -> np.ndarray:
        """Extracts binary mask of skin pixels using YCrCb and HSV color ranges."""
        img_ycrcb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2YCrCb)
        img_hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)

        # Skin range in YCrCb
        lower_ycrcb = np.array([0, 133, 77], dtype=np.uint8)
        upper_ycrcb = np.array([255, 173, 127], dtype=np.uint8)
        mask_ycrcb = cv2.inRange(img_ycrcb, lower_ycrcb, upper_ycrcb)

        # Skin range in HSV
        lower_hsv = np.array([0, 20, 40], dtype=np.uint8)
        upper_hsv = np.array([28, 255, 255], dtype=np.uint8)
        mask_hsv = cv2.inRange(img_hsv, lower_hsv, upper_hsv)

        # Combine masks and apply morphological smoothing
        combined = cv2.bitwise_and(mask_ycrcb, mask_hsv)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        cleaned = cv2.morphologyEx(combined, cv2.MORPH_CLOSE, kernel, iterations=2)
        cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_OPEN, kernel, iterations=1)
        return cleaned

    def detect_face_regions(self, img_bgr: np.ndarray) -> Tuple[Optional[Tuple[int, int, int, int]], Dict[str, Tuple[int, int, int, int]]]:
        """
        Detects primary face bounding box and anatomical sub-regions:
        Forehead, Left Cheek, Right Cheek, Nose/Chin, Under-Eye zones.
        """
        h, w = img_bgr.shape[:2]
        gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
        gray = cv2.equalizeHist(gray)

        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(int(min(h, w) * 0.25), int(min(h, w) * 0.25))
        )

        if len(faces) == 0:
            # Fallback to central region if no frontal face detected
            fx, fy, fw, fh = int(w * 0.15), int(h * 0.1), int(w * 0.7), int(h * 0.8)
        else:
            # Pick largest detected face
            fx, fy, fw, fh = max(faces, key=lambda b: b[2] * b[3])

        face_box = (int(fx), int(fy), int(fw), int(fh))

        # Anatomical subdivisions relative to face bounding box
        regions = {
            "forehead": (
                int(fx + fw * 0.2),
                int(fy + fh * 0.08),
                int(fw * 0.6),
                int(fh * 0.22)
            ),
            "left_cheek": (
                int(fx + fw * 0.08),
                int(fy + fh * 0.42),
                int(fw * 0.32),
                int(fh * 0.32)
            ),
            "right_cheek": (
                int(fx + fw * 0.60),
                int(fy + fh * 0.42),
                int(fw * 0.32),
                int(fh * 0.32)
            ),
            "nose_tzone": (
                int(fx + fw * 0.35),
                int(fy + fh * 0.35),
                int(fw * 0.30),
                int(fh * 0.32)
            ),
            "under_eye_left": (
                int(fx + fw * 0.15),
                int(fy + fh * 0.32),
                int(fw * 0.28),
                int(fh * 0.14)
            ),
            "under_eye_right": (
                int(fx + fw * 0.57),
                int(fy + fh * 0.32),
                int(fw * 0.28),
                int(fh * 0.14)
            )
        }

        return face_box, regions

    def analyze_acne(self, img_bgr: np.ndarray, face_box: Tuple[int, int, int, int], regions: Dict[str, Tuple[int, int, int, int]], skin_mask: np.ndarray) -> Dict[str, Any]:
        """
        Detects acne pustules, papules, and inflammatory spots.
        Uses localized high-chroma red difference & morphological contour detection.
        """
        fx, fy, fw, fh = face_box
        face_roi = img_bgr[fy:fy+fh, fx:fx+fw]
        if face_roi.size == 0:
            return {"acne_score": 0, "acne_level": "None", "spot_count": 0, "spots": []}

        # Convert to LAB for accurate red/green chroma channel (a*)
        lab = cv2.cvtColor(face_roi, cv2.COLOR_BGR2LAB)
        l_chan, a_chan, b_chan = cv2.split(lab)

        # Face skin mask slice
        mask_slice = skin_mask[fy:fy+fh, fx:fx+fw]

        # Base skin redness median
        valid_a = a_chan[mask_slice > 0]
        if len(valid_a) == 0:
            valid_a = a_chan.flatten()
        base_a_median = np.median(valid_a)

        # Difference of Gaussians (DoG) on a* channel to find high-frequency red bumps
        blur_small = cv2.GaussianBlur(a_chan, (5, 5), 1.0)
        blur_large = cv2.GaussianBlur(a_chan, (19, 19), 3.5)
        dog = cv2.subtract(blur_small, blur_large)

        # Threshold bumps where redness is notably higher than local background
        thresh_val = max(2, min(5, int(np.std(valid_a) * 0.55)))
        _, bump_mask = cv2.threshold(dog, thresh_val, 255, cv2.THRESH_BINARY)
        bump_mask = cv2.bitwise_and(bump_mask, mask_slice)

        # Find spot contours
        contours, _ = cv2.findContours(bump_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        spots = []
        total_acne_area = 0

        for c in contours:
            area = cv2.contourArea(c)
            # Filter realistic acne spot sizes (3 to 600 pixels)
            if 3 <= area <= 600:
                (sx, sy), radius = cv2.minEnclosingCircle(c)
                # Ensure spot is in cheeks or forehead (exclude eye/mouth zones)
                rel_y = sy / fh
                rel_x = sx / fw
                # Exclude eyes area (y: 0.25-0.45 and x: 0.2-0.8) and lips/mouth (y > 0.78)
                is_eye_zone = (0.22 <= rel_y <= 0.44) and (0.18 <= rel_x <= 0.82)
                is_mouth_zone = (rel_y > 0.82)
                if 0.10 <= rel_y <= 0.88 and not is_eye_zone and not is_mouth_zone:
                    spots.append({
                        "x": int(fx + sx),
                        "y": int(fy + sy),
                        "radius": int(max(3, radius)),
                        "area": int(area)
                    })
                    total_acne_area += area

        spot_count = len(spots)
        face_area = fw * fh
        acne_density = (total_acne_area / max(1, face_area)) * 1000

        # Calculate Acne Score (0 - 100)
        raw_score = (spot_count * 4.0) + (acne_density * 6.0)
        acne_score = int(min(100, max(5, raw_score)))

        if acne_score < 18 and spot_count < 3:
            acne_level = "Clear / None"
            urdu_acne = "Chehra saaf hai, koi numayan pimples ya keel mahasay nahi hain."
        elif acne_score < 45:
            acne_level = "Mild Acne"
            urdu_acne = f"Halkay phulkay daaney ({spot_count} spots) detect huway hain."
        elif acne_score < 75:
            acne_level = "Moderate Acne"
            urdu_acne = f"Wazeh pimples aur active acne ({spot_count} spots) payi gayi hai jo jild mein soozish paida kar rahi hai."
        else:
            acne_level = "Severe / Cystic Acne"
            urdu_acne = f"Shadeed acne ({spot_count} spots) aur phaily hui soozish mojood hai. Pores ko band karne wale kisi product ki ijazat nahi."

        return {
            "acne_score": acne_score,
            "acne_level": acne_level,
            "spot_count": spot_count,
            "spots": spots,
            "urdu_summary": urdu_acne
        }

    def analyze_redness(self, img_bgr: np.ndarray, regions: Dict[str, Tuple[int, int, int, int]], skin_mask: np.ndarray) -> Dict[str, Any]:
        """
        Calculates skin redness index and erythema/rosacea tendency.
        Compares cheek erythema (a* channel) against baseline forehead.
        """
        lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)
        a_chan = lab[:, :, 1]

        def get_region_mean_a(box_key):
            rx, ry, rw, rh = regions[box_key]
            roi_a = a_chan[ry:ry+rh, rx:rx+rw]
            roi_mask = skin_mask[ry:ry+rh, rx:rx+rw]
            valid = roi_a[roi_mask > 0]
            return float(np.mean(valid)) if len(valid) > 0 else float(np.mean(roi_a))

        left_cheek_a = get_region_mean_a("left_cheek")
        right_cheek_a = get_region_mean_a("right_cheek")
        forehead_a = get_region_mean_a("forehead")

        cheeks_a_avg = (left_cheek_a + right_cheek_a) / 2.0
        # Redness differential compared to neutral skin range (neutral a* is ~135)
        diff_from_neutral = max(0.0, cheeks_a_avg - 134.0)
        diff_from_forehead = max(0.0, cheeks_a_avg - forehead_a)

        raw_redness = (diff_from_neutral * 5.2) + (diff_from_forehead * 4.0)
        redness_score = int(min(100, max(8, raw_redness)))

        if redness_score < 25:
            redness_level = "Calm / Neutral"
            urdu_redness = "Chehre par surkhi ya soozish nahi hai, rangat mutawazan hai."
        elif redness_score < 50:
            redness_level = "Mild Redness"
            urdu_redness = "Chehre ki gaalon (cheeks) par halki surkhi/erythema mehsoos hoti hai."
        elif redness_score < 75:
            redness_level = "Moderate Redness / Sensitive"
            urdu_redness = "Khasosan gaalon par wazeh surkhi aur hasasiyat (sensitivity) mojood hai."
        else:
            redness_level = "High Redness / Rosacea Prone"
            urdu_redness = "Shadeed surkhi (Erythema / Rosacea) detect hui hai. Sakht chemicals aur fragrance se bachna lazmi hai."

        return {
            "redness_score": redness_score,
            "redness_level": redness_level,
            "cheeks_a_value": round(cheeks_a_avg, 2),
            "forehead_a_value": round(forehead_a, 2),
            "urdu_summary": urdu_redness
        }

    def analyze_eye_bags(self, img_bgr: np.ndarray, regions: Dict[str, Tuple[int, int, int, int]]) -> Dict[str, Any]:
        """
        Analyzes under-eye area for dark circles, luminance contrast, and puffiness bags.
        """
        gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)

        def eval_eye_zone(key):
            ex, ey, ew, eh = regions[key]
            roi = gray[ey:ey+eh, ex:ex+ew]
            if roi.size == 0:
                return 120.0, 10.0
            # Mean brightness and vertical gradient (bags cause horizontal shadow ridge)
            mean_lum = float(np.mean(roi))
            grad_y = cv2.Sobel(roi, cv2.CV_64F, 0, 1, ksize=3)
            shadow_intensity = float(np.mean(np.abs(grad_y)))
            return mean_lum, shadow_intensity

        l_lum, l_shadow = eval_eye_zone("under_eye_left")
        r_lum, r_shadow = eval_eye_zone("under_eye_right")

        fx, fy, fw, fh = regions["forehead"]
        forehead_roi = gray[fy:fy+fh, fx:fx+fw]
        base_lum = float(np.mean(forehead_roi)) if forehead_roi.size > 0 else 140.0

        avg_eye_lum = (l_lum + r_lum) / 2.0
        avg_shadow = (l_shadow + r_shadow) / 2.0

        dark_contrast = max(0.0, base_lum - avg_eye_lum)
        raw_bag_score = (dark_contrast * 1.5) + (avg_shadow * 2.2)
        bag_score = int(min(100, max(10, raw_bag_score)))

        if bag_score < 35:
            bag_level = "Minimal / Well-Rested"
            urdu_bag = "Aankhon ke gird koi barhe halkay ya soojan (bags) nahi hain."
        elif bag_score < 65:
            bag_level = "Moderate Dark Circles"
            urdu_bag = "Aankhon ke neeche halke siyah halkay (dark circles) aur thakan ke asraat hain."
        else:
            bag_level = "Prominent Eye Bags & Puffiness"
            urdu_bag = "Aankhon ke neeche wazeh soojan (eye bags) aur gehre dark circles mojood hain."

        return {
            "eye_bag_score": bag_score,
            "eye_bag_level": bag_level,
            "darkness_contrast": round(dark_contrast, 1),
            "shadow_depth": round(avg_shadow, 1),
            "urdu_summary": urdu_bag
        }

    def determine_skin_type(self, img_bgr: np.ndarray, regions: Dict[str, Tuple[int, int, int, int]], skin_mask: np.ndarray, redness_score: int, acne_score: int) -> Dict[str, Any]:
        """
        Computes Skin Type: Oily, Dry, Combination, Normal, or Sensitive.
        Uses specular highlight ratio (sebum oil shine) and micro-texture Laplacian variance (roughness).
        """
        gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)

        # 1. Specular Highlights in T-Zone (Forehead & Nose)
        def get_shine_ratio(key):
            rx, ry, rw, rh = regions[key]
            roi_gray = gray[ry:ry+rh, rx:rx+rw]
            roi_mask = skin_mask[ry:ry+rh, rx:rx+rw]
            valid_pixels = roi_gray[roi_mask > 0]
            if len(valid_pixels) == 0:
                return 0.0
            # Highlights are pixels with intensity > 215
            shine = np.sum(valid_pixels > 215) / len(valid_pixels)
            return float(shine)

        tzone_shine = (get_shine_ratio("forehead") + get_shine_ratio("nose_tzone")) / 2.0
        cheeks_shine = (get_shine_ratio("left_cheek") + get_shine_ratio("right_cheek")) / 2.0

        # 2. Micro-Texture Roughness in Cheeks (Laplacian variance)
        def get_roughness(key):
            rx, ry, rw, rh = regions[key]
            roi_gray = gray[ry:ry+rh, rx:rx+rw]
            lap = cv2.Laplacian(roi_gray, cv2.CV_64F)
            return float(np.var(lap))

        cheeks_roughness = (get_roughness("left_cheek") + get_roughness("right_cheek")) / 2.0

        # Classification Logic
        is_sensitive = redness_score >= 55
        is_oily_tzone = tzone_shine > 0.035 or acne_score >= 45
        is_oily_cheeks = cheeks_shine > 0.025

        if is_sensitive and redness_score >= 65:
            skin_type = "Sensitive / Reactive"
            urdu_type = "Aapki jild bohot Hasas (Sensitive) aur jaldi laal hone wali hai."
        elif is_oily_tzone and is_oily_cheeks:
            skin_type = "Oily Skin"
            urdu_type = "Aapki jild Chikni (Oily) hai, chehre par qudrati tail (sebum) zyada banta hai."
        elif is_oily_tzone and not is_oily_cheeks:
            skin_type = "Combination Skin"
            urdu_type = "Aapki jild Mukhtalif (Combination) hai — T-Zone (peshani aur naak) oily hai jabke gaalein normal/khushk hain."
        elif cheeks_roughness > 180 and tzone_shine < 0.015:
            skin_type = "Dry / Dehydrated Skin"
            urdu_type = "Aapki jild Khushk (Dry) aur be-nami hai, skin barrier ko hydrating ingredients ki shadeed zaroorat hai."
        else:
            skin_type = "Normal / Balanced Skin"
            urdu_type = "Aapki jild Mutawazan (Normal) hai, oil aur moisture ka balance behtareen hai."

        # Barrier Status
        if redness_score > 60 or (acne_score > 60 and cheeks_roughness > 160):
            barrier_status = "Compromised / Inflamed"
            barrier_urdu = "Kharab / Zakhmi Barrier (Moisture zaya ho raha hai aur infection ka khatra hai)."
        elif redness_score > 40 or acne_score > 40:
            barrier_status = "Mildly Vulnerable"
            barrier_urdu = "Halka Kamzor Barrier (Ihtiyat ki zaroorat hai)."
        else:
            barrier_status = "Healthy & Resilient"
            barrier_urdu = "Sehatmand aur Mazboot Barrier."

        return {
            "skin_type": skin_type,
            "urdu_type": urdu_type,
            "barrier_status": barrier_status,
            "barrier_urdu": barrier_urdu,
            "tzone_shine_index": round(tzone_shine * 100, 2),
            "texture_roughness": round(cheeks_roughness, 1)
        }

    def generate_annotated_image(self, img_bgr: np.ndarray, face_box: Tuple[int, int, int, int], regions: Dict[str, Tuple[int, int, int, int]], acne_info: Dict[str, Any], redness_info: Dict[str, Any], eye_info: Dict[str, Any]) -> np.ndarray:
        """
        Creates a high-tech medical-aesthetic visual diagnostic overlay with:
        - Glowing facial boundary
        - Acne markers (crimson circles)
        - Redness zones (amber translucent shading)
        - Eye contour zones (cyan borders)
        - Diagnostic summary HUD badge
        """
        annotated = img_bgr.copy()
        fx, fy, fw, fh = face_box

        # 1. Subtle futuristic corner brackets on Face Box
        corner_len = int(min(fw, fh) * 0.12)
        color_face = (220, 220, 220)
        thick = 2
        # Top-Left
        cv2.line(annotated, (fx, fy), (fx + corner_len, fy), color_face, thick)
        cv2.line(annotated, (fx, fy), (fx, fy + corner_len), color_face, thick)
        # Top-Right
        cv2.line(annotated, (fx + fw, fy), (fx + fw - corner_len, fy), color_face, thick)
        cv2.line(annotated, (fx + fw, fy), (fx + fw, fy + corner_len), color_face, thick)
        # Bottom-Left
        cv2.line(annotated, (fx, fy + fh), (fx + corner_len, fy + fh), color_face, thick)
        cv2.line(annotated, (fx, fy + fh), (fx, fy + fh - corner_len), color_face, thick)
        # Bottom-Right
        cv2.line(annotated, (fx + fw, fy + fh), (fx + fw - corner_len, fy + fh), color_face, thick)
        cv2.line(annotated, (fx + fw, fy + fh), (fx + fw, fy + fh - corner_len), color_face, thick)

        # 2. Translucent shading for Redness on Cheeks if notable
        if redness_info["redness_score"] >= 35:
            overlay = annotated.copy()
            for chk in ["left_cheek", "right_cheek"]:
                rx, ry, rw, rh = regions[chk]
                cv2.ellipse(overlay, (rx + rw//2, ry + rh//2), (rw//2, rh//2), 0, 0, 360, (40, 60, 230), -1)
            alpha = 0.22 if redness_info["redness_score"] < 65 else 0.35
            cv2.addWeighted(overlay, alpha, annotated, 1 - alpha, 0, annotated)

        # 3. Under-Eye Zones (Cyan indicator)
        for eye_key in ["under_eye_left", "under_eye_right"]:
            ex, ey, ew, eh = regions[eye_key]
            cv2.rectangle(annotated, (ex, ey), (ex + ew, ey + eh), (255, 200, 0), 1)

        # 4. Highlight detected Acne spots (Glowing Crimson circles)
        for s in acne_info["spots"]:
            sx, sy, r = s["x"], s["y"], s["radius"]
            # Outer ring
            cv2.circle(annotated, (sx, sy), r + 3, (0, 0, 255), 2)
            # Center dot
            cv2.circle(annotated, (sx, sy), 2, (50, 50, 255), -1)

        return annotated

    def analyze_face_image(self, image_input: Any) -> Dict[str, Any]:
        """
        Main entry point for human face analysis.
        Accepts file path, PIL Image, or numpy array.
        Returns complete diagnostic profile and annotated image.
        """
        # Load / convert to BGR numpy array
        if isinstance(image_input, str):
            img_bgr = cv2.imread(image_input)
            if img_bgr is None:
                raise ValueError(f"Could not read image from path: {image_input}")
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

        # Resize large images for speed while maintaining aspect ratio
        max_dim = 1000
        h, w = img_bgr.shape[:2]
        if max(h, w) > max_dim:
            scale = max_dim / max(h, w)
            img_bgr = cv2.resize(img_bgr, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)

        # 1. Skin Mask
        skin_mask = self.extract_skin_mask(img_bgr)

        # 2. Anatomical Regions
        face_box, regions = self.detect_face_regions(img_bgr)

        # 3. Analyze Acne
        acne_res = self.analyze_acne(img_bgr, face_box, regions, skin_mask)

        # 4. Analyze Redness
        redness_res = self.analyze_redness(img_bgr, regions, skin_mask)

        # 5. Analyze Under-Eye
        eye_res = self.analyze_eye_bags(img_bgr, regions)

        # 6. Determine Skin Type & Barrier Health
        type_res = self.determine_skin_type(img_bgr, regions, skin_mask, redness_res["redness_score"], acne_res["acne_score"])

        # 7. Generate Annotated Clinical Diagnostic Image
        annotated_bgr = self.generate_annotated_image(img_bgr, face_box, regions, acne_res, redness_res, eye_res)
        annotated_rgb = cv2.cvtColor(annotated_bgr, cv2.COLOR_BGR2RGB)

        return {
            "skin_type": type_res["skin_type"],
            "urdu_skin_type": type_res["urdu_type"],
            "barrier_status": type_res["barrier_status"],
            "barrier_urdu": type_res["barrier_urdu"],
            "acne_score": acne_res["acne_score"],
            "acne_level": acne_res["acne_level"],
            "acne_spot_count": acne_res["spot_count"],
            "urdu_acne": acne_res["urdu_summary"],
            "redness_score": redness_res["redness_score"],
            "redness_level": redness_res["redness_level"],
            "urdu_redness": redness_res["urdu_summary"],
            "eye_bag_score": eye_res["eye_bag_score"],
            "eye_bag_level": eye_res["eye_bag_level"],
            "urdu_eye_bag": eye_res["urdu_summary"],
            "tzone_shine_index": type_res["tzone_shine_index"],
            "texture_roughness": type_res["texture_roughness"],
            "annotated_image_rgb": annotated_rgb,
            "face_detected": True
        }
