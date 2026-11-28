"""
Clinical Report Generator
Generates clinical diagnostic summary PDFs and Markdown exports
containing complete face metrics, cosmetic analysis, and compatibility verdict.
"""

import os
from typing import Dict, Any
from fpdf import FPDF

class SkincareReportGenerator:
    def __init__(self):
        pass

    def generate_pdf_report(self, face_data: Dict[str, Any], product_data: Dict[str, Any], match_data: Dict[str, Any], output_path: str = "skin_compatibility_report.pdf") -> str:
        """Generates clean, aesthetic clinical PDF report."""
        pdf = FPDF(orientation="P", unit="mm", format="A4")
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()

        # Header Title
        pdf.set_fill_color(30, 41, 59) # Slate Dark
        pdf.rect(0, 0, 210, 32, 'F')
        
        pdf.set_font("Helvetica", "B", 18)
        pdf.set_text_color(255, 255, 255)
        pdf.set_xy(10, 8)
        pdf.cell(0, 10, "DERMA-AI : CLINICAL COMPATIBILITY REPORT", ln=True, align="L")
        
        pdf.set_font("Helvetica", "I", 10)
        pdf.set_xy(10, 18)
        pdf.cell(0, 8, "Facial Diagnostics & Cosmetic Formulation Biocompatibility Assessment", ln=True, align="L")

        pdf.set_text_color(20, 20, 20)
        pdf.ln(15)

        # 1. FINAL VERDICT BANNER
        v_code = match_data.get("verdict_code", "UNKNOWN")
        v_badge = match_data.get("verdict_badge", "VERDICT")
        v_score = match_data.get("compatibility_score", 0)

        if v_code == "RECOMMENDED":
            pdf.set_fill_color(209, 250, 229) # Light Emerald
            pdf.set_draw_color(16, 185, 129)
        elif v_code == "CAUTION":
            pdf.set_fill_color(254, 243, 199) # Light Amber
            pdf.set_draw_color(245, 158, 11)
        else:
            pdf.set_fill_color(254, 226, 226) # Light Rose
            pdf.set_draw_color(239, 68, 68)

        pdf.set_line_width(0.8)
        pdf.rect(10, 40, 190, 24, 'FD')

        pdf.set_font("Helvetica", "B", 14)
        pdf.set_xy(15, 43)
        pdf.cell(140, 8, f"FINAL VERDICT: {v_badge}", ln=False)
        pdf.set_font("Helvetica", "B", 16)
        pdf.cell(40, 8, f"MATCH: {v_score}%", ln=True, align="R")

        pdf.set_font("Helvetica", "", 10)
        pdf.set_xy(15, 52)
        pdf.cell(180, 8, match_data.get("english_verdict_title", ""), ln=True)

        pdf.ln(8)

        # 2. SIDE BY SIDE PROFILES (Face vs Product)
        y_profiles = 70
        # Box 1: Face Profile
        pdf.set_fill_color(248, 250, 252)
        pdf.set_draw_color(203, 213, 225)
        pdf.rect(10, y_profiles, 92, 50, 'FD')
        
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_xy(14, y_profiles + 4)
        pdf.cell(84, 6, "HUMAN FACE DIAGNOSTIC PROFILE", ln=True)
        pdf.set_font("Helvetica", "", 9)
        pdf.set_xy(14, y_profiles + 12)
        pdf.cell(84, 5, f"Skin Type: {face_data.get('skin_type')}", ln=True)
        pdf.set_xy(14, y_profiles + 18)
        pdf.cell(84, 5, f"Acne: {face_data.get('acne_level')} ({face_data.get('acne_score')}/100, spots: {face_data.get('acne_spot_count')})", ln=True)
        pdf.set_xy(14, y_profiles + 24)
        pdf.cell(84, 5, f"Redness: {face_data.get('redness_level')} ({face_data.get('redness_score')}/100)", ln=True)
        pdf.set_xy(14, y_profiles + 30)
        pdf.cell(84, 5, f"Eye Bags: {face_data.get('eye_bag_level')} ({face_data.get('eye_bag_score')}/100)", ln=True)
        pdf.set_xy(14, y_profiles + 36)
        pdf.cell(84, 5, f"Barrier: {face_data.get('barrier_status')}", ln=True)

        # Box 2: Product Profile
        pdf.rect(108, y_profiles, 92, 50, 'FD')
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_xy(112, y_profiles + 4)
        p_name = product_data.get("product_name", "Cosmetic")[:28]
        pdf.cell(84, 6, f"PRODUCT: {p_name}", ln=True)
        pdf.set_font("Helvetica", "", 9)
        p_analysis = product_data.get("analysis", {})
        pdf.set_xy(112, y_profiles + 12)
        pdf.cell(84, 5, f"Category: {product_data.get('category')}", ln=True)
        pdf.set_xy(112, y_profiles + 18)
        pdf.cell(84, 5, f"Max Comedogenic Rating: {p_analysis.get('max_comedogenic_rating')}/5", ln=True)
        pdf.set_xy(112, y_profiles + 24)
        pdf.cell(84, 5, f"Safety Score: {p_analysis.get('overall_safety_score')}/100", ln=True)
        pdf.set_xy(112, y_profiles + 30)
        alcohol_txt = "Detected (Risk)" if p_analysis.get('drying_alcohol_detected') else "None (Safe)"
        pdf.cell(84, 5, f"Drying Alcohol: {alcohol_txt}", ln=True)
        pdf.set_xy(112, y_profiles + 36)
        fragrance_txt = "Detected (Allergen)" if p_analysis.get('fragrance_detected') else "Fragrance-Free"
        pdf.cell(84, 5, f"Fragrance: {fragrance_txt}", ln=True)

        # 3. CLINICAL JUSTIFICATIONS ('KIYA WAJA HAI')
        pdf.set_xy(10, 126)
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(190, 8, "DECISION JUSTIFICATIONS & CAUSES (KIYA WAJA HAI):", ln=True)
        
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(50, 50, 50)
        
        y_curr = 136
        for point in match_data.get("waja_points_english", [])[:5]:
            pdf.set_xy(12, y_curr)
            pdf.multi_cell(186, 5, f"- {point}")
            y_curr = pdf.get_y() + 2

        # Roman Urdu Translation Block
        pdf.ln(4)
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(190, 6, "ROMAN URDU WAZAHAT (Detailed Explanation):", ln=True)
        
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(70, 70, 70)
        for point in match_data.get("waja_points_urdu", [])[:4]:
            pdf.multi_cell(186, 5, f"- {point}")
            pdf.ln(1)

        # 4. USAGE & PROTOCOL
        pdf.ln(4)
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(190, 6, "APPLICATION PROTOCOL & SAFETY GUIDANCE:", ln=True)
        
        rec = match_data.get("routine_recommendation", {})
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(50, 50, 50)
        pdf.multi_cell(186, 5, f"Recommended Protocol: {rec.get('protocol_english', 'N/A')}")
        pdf.multi_cell(186, 5, f"Urdu Hidayat: {rec.get('protocol_urdu', 'N/A')}")

        # Footer
        pdf.set_y(-20)
        pdf.set_font("Helvetica", "I", 8)
        pdf.set_text_color(128, 128, 128)
        pdf.cell(0, 10, "Derma-AI Diagnostic Assistant -- For cosmetic evaluation purposes. Consult a dermatologist for medical conditions.", align="C")

        pdf.output(output_path)
        return output_path
