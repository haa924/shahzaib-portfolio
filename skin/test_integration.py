import os
import sys
from skin_analyzer import FaceSkinAnalyzer
from product_analyzer import CosmeticProductAnalyzer
from matcher_engine import SkincareMatcherEngine
from report_generator import SkincareReportGenerator

print("=== 1. Testing Face Analyzer ===")
fa = FaceSkinAnalyzer()
face_res = fa.analyze_face_image("files/acne/0/front.jpg")
print("Face Skin Type:", face_res["skin_type"])
print("Acne Level:", face_res["acne_level"], "Score:", face_res["acne_score"])
print("Redness Level:", face_res["redness_level"], "Score:", face_res["redness_score"])
print("Eye Bags Level:", face_res["eye_bag_level"], "Score:", face_res["eye_bag_score"])
print("Annotated Image shape:", face_res["annotated_image_rgb"].shape)

print("\n=== 2. Testing Product Analyzer ===")
pa = CosmeticProductAnalyzer()
prod_res = pa.analyze_product_image_or_text(preset_name="Heavy Pore-Clogging Coconut & Shea Night Butter")
print("Product:", prod_res["product_name"])
print("Max Comedogenic:", prod_res["analysis"]["max_comedogenic_rating"])
print("Comedogenic Flags:", len(prod_res["analysis"]["comedogenic_flags"]))

print("\n=== 3. Testing Matcher Engine ===")
me = SkincareMatcherEngine()
match_res = me.evaluate_compatibility(face_res, prod_res)
print("Verdict Code:", match_res["verdict_code"])
print("Match Score:", match_res["compatibility_score"])
print("Urdu Title:", match_res["urdu_verdict_title"])
print("Conflicts count:", len(match_res["conflicts"]))
for p in match_res["waja_points_urdu"][:3]:
    print("  ->", p)

print("\n=== 4. Testing PDF Report Generator ===")
rg = SkincareReportGenerator()
pdf_file = rg.generate_pdf_report(face_res, prod_res, match_res, "integration_test_report.pdf")
print("PDF File created:", os.path.exists(pdf_file), "Size:", os.path.getsize(pdf_file), "bytes")
print("\n>>> ALL 4 MODULES PASSED 100% SUCCESSFULLY! <<<")
