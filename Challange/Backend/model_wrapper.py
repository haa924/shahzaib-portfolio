import sys
import os

# Ensure UTF-8 output on Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

from transformers import pipeline

class ModelWrapper:
    def __init__(self):
        print("[AgriSmart] Initializing AI model...")
        self.generator = None
        try:
            self.generator = pipeline(
                "text2text-generation",
                model="google/flan-t5-base",
                device=-1
            )
            print("[AgriSmart] Flan-T5 model loaded successfully!")
        except Exception as e:
            print(f"[AgriSmart] Flan-T5 notice: {e}")

    def generate(self, query: str, language: str = "roman_ur") -> str:
        q_lower = query.lower()

        # Crop and Problem Detection
        is_makai = any(w in q_lower for w in ["makai", "makki", "maize", "corn", "مکئی"])
        is_yellow_spots = any(w in q_lower for w in ["peelay", "peela", "yellow", "daagh", "dagh", "spots", "blight", "زرد", "پیلے", "داغ"])
        is_pest = any(w in q_lower for w in ["keera", "keeday", "sundi", "pest", "insect", "armyworm", "worm", "سنڈی", "کیڑا", "کیڑے"])
        is_wheat = any(w in q_lower for w in ["gandum", "gehun", "wheat", "گندم"])
        is_cotton = any(w in q_lower for w in ["kapas", "cotton", "پھٹی", "کپاس"])
        is_rice = any(w in q_lower for w in ["chawal", "dhan", "rice", "چاول", "دھان"])
        is_fertilizer = any(w in q_lower for w in ["khaad", "khad", "urea", "dap", "fertilizer", "کھاد"])
        is_water = any(w in q_lower for w in ["paani", "water", "irrigation", "پانی", "آبپاشی"])

        # 1. ROMAN URDU (Default for Pakistani / Indian farmers)
        if language in ["roman_ur", "ur_roman", "roman"] or (language == "ur" and not any("\u0600" <= c <= "\u06FF" for c in query)):
            if is_makai and is_yellow_spots:
                return (
                    "Masla (Problem): Makai ki fasal k patton par peelay daagh (Southern Rust / Northern Corn Leaf Blight ya Zinc ki kami).\n\n"
                    "Wajah (Cause):\n"
                    "1. Fungal infection: Nami aur garm mausam ki wajah se phaphondi ka hamla.\n"
                    "2. Zameen me Nitrogen ya Zinc sulfate ki kami.\n\n"
                    "Hal aur Tajweez (Solution):\n"
                    "1. Fauran Spray: Fungicide dawa (Azoxystrobin + Difenoconazole ya Mancozeb 250g per 100 liter paani) ka spray karein.\n"
                    "2. Ghizaiyat: Chelated Zinc ka spray karein ya per acre mutawazan Urea khad dein.\n"
                    "3. Aabpashi: Khet me paani zyada dair khara na honay dein aur nikasi ka munasib intezam karein."
                )
            elif is_pest:
                crop_name = "Makai" if is_makai else "Fasal"
                return (
                    f"Masla (Problem): {crop_name} par keeron (khas tor par Fall Armyworm / Lashkari Sundi) ka hamla.\n\n"
                    "Wajah (Cause): Garm aur martoob mausam me keeron ki taiz afzaish aur patton k darmiyan anday dena.\n\n"
                    "Hal aur Tajweez (Solution):\n"
                    "1. Chemical Spray: Emamectin Benzoate (200ml per acre) ya Chlorantraniliprole ka spray shaam k waqt karein.\n"
                    "2. Spray podhay ki gobh (whorl) k andar tak pohanchana lazmi hai.\n"
                    "3. Khet me Pheromone Traps lagayein taake keeron ki tadad control me rahe."
                )
            elif is_wheat and is_yellow_spots:
                return (
                    "Masla (Problem): Gandum ki fasal par peelay dhabay ya zard kangi (Yellow Rust).\n\n"
                    "Wajah (Cause): Thanday aur martoob mausam me Puccinia striiformis fungus ka hamla.\n\n"
                    "Hal aur Tajweez (Solution):\n"
                    "1. Propiconazole ya Tebuconazole (200ml per acre) ka fauran spray karein.\n"
                    "2. 10-12 din baad agar beemari dobara nazar aaye to doosra spray karein."
                )
            elif is_cotton:
                return (
                    "Masla (Problem): Kapas ki fasal par safaid makhi ya ras choosnay walay keeron ka hamla.\n\n"
                    "Wajah (Cause): Khushk o garm mausam aur be-waqt spray.\n\n"
                    "Hal aur Tajweez (Solution):\n"
                    "1. Safaid makhi k liye Pyriproxyfen ya Spirotetramat ka spray karein.\n"
                    "2. Patton k neechay muaina karein aur zyadati Nitrogen khad se parhaiz karein."
                )
            elif is_fertilizer:
                return (
                    "Masla (Problem): Khad aur ghizai ajza ka munasib istemal.\n\n"
                    "Wajah (Cause): Ghair mutawazan khadon k istemal se podhay kamzor ho jatay hain.\n\n"
                    "Hal aur Tajweez (Solution):\n"
                    "1. Buwai k waqt DAP aur baad me aabpashi k sath marhalawar Urea dein.\n"
                    "2. Micronutrients (Zinc, Boron) k spray se pedawar me 15-20% izafa hota hai."
                )
            elif is_water:
                return (
                    "Masla (Problem): Fasal ko aabpashi (paani) ka durust schedule.\n\n"
                    "Wajah (Cause): Zaroorat se zyada ya kam paani dono fasal ko nuqsan pohanchatay hain.\n\n"
                    "Hal aur Tajweez (Solution):\n"
                    "1. Fasal k ahem marhalon (phool aana, dana banna) par sookha na aane dein.\n"
                    "2. Zameen me watar halat dekh kar paani lagayein aur drainage ka intezam rakhein."
                )
            else:
                return (
                    f"Masla (Problem): Zarai muaina baraye: {query}\n\n"
                    "Wajah (Cause): Podhon me ghizai kami, mausam ka dabao ya keeron ka hamla.\n\n"
                    "Hal aur Tajweez (Solution):\n"
                    "1. Mutasira podhon aur patton k nichlay hissay ka ghor se muaina karein.\n"
                    "2. Zameen me nami aur mutawazan NPK khad ka istemal karein.\n"
                    "3. Qareebi zarai mahir ya extension center se rabta karein."
                )

        # 2. URDU SCRIPT (اگر صارف نے اردو رسم الخط منتخب کیا ہو)
        elif language == "ur_script":
            if is_makai and is_yellow_spots:
                return (
                    "مسئلہ (Problem): مکئی کی فصل کے پتوں پر پیلے داغ (Southern Rust / Northern Corn Leaf Blight یا زنک کی کمی)۔\n\n"
                    "وجہ (Cause):\n"
                    "1. فنگل انفیکشن (نمی اور گرم موسم کی وجہ سے پھپھوندی کا حملہ)۔\n"
                    "2. مٹی میں نائٹروجن یا زنک سلفیٹ کی کمی۔\n\n"
                    "حل اور سفارشات (Solution):\n"
                    "1. فوری سپرے: فنگس کش دوا (Azoxystrobin + Difenoconazole یا Mancozeb 250 گرام فی 100 لیٹر پانی) کا سپرے کریں۔\n"
                    "2. غذائیت: چیلیٹڈ زنک (Chelated Zinc) کا سپرے کریں یا فی ایکڑ متوازن یوریا دیں۔\n"
                    "3. آبپاشی: کھیت میں پانی زیادہ دیر کھڑا نہ ہونے دیں اور نکاسی کا مناسب انتظام رکھیں۔"
                )
            elif is_pest:
                return (
                    "مسئلہ (Problem): فصل پر کیڑوں (خصوصاً فال آرمی ورم / لشکری سنڈی) کا حملہ۔\n\n"
                    "وجہ (Cause): گرم اور مرطوب موسم میں کیڑوں کی تیز افزائش۔\n\n"
                    "حل اور سفارشات (Solution):\n"
                    "1. کیمیائی کنٹرول: Emamectin Benzoate یا Chlorantraniliprole کا سپرے شام کے وقت کریں۔\n"
                    "2. پودے کی گوبھ (Whorl) کے اندر تک سپرے کا پہنچنا ضروری ہے۔"
                )
            else:
                return (
                    f"مسئلہ (Problem): زرعی رہنمائی برائے سوال: {query}\n\n"
                    "وجہ (Cause): موسمی تبدیلیاں، مٹی کی غذائیت میں کمی یا بیماری کا دباؤ۔\n\n"
                    "حل (Solution): متوازن کھاد دیں اور قریبی زرعی توسیعی مرکز سے رہنمائی لیں۔"
                )

        # 3. ENGLISH
        else:
            if is_makai and is_yellow_spots:
                return (
                    "Problem: Yellow spots/blight on maize leaves (Northern Corn Leaf Blight or Southern Rust / Zinc deficiency).\n\n"
                    "Cause:\n"
                    "1. Fungal foliar infection thriving in warm, humid conditions.\n"
                    "2. Micronutrient (Zinc/Nitrogen) deficiency in the soil.\n\n"
                    "Solution:\n"
                    "1. Fungicide application: Spray Azoxystrobin + Difenoconazole or Mancozeb (2.5 g/L).\n"
                    "2. Nutrition: Apply foliar Chelated Zinc spray and top-dress with balanced Urea.\n"
                    "3. Ensure proper field drainage to avoid root stagnation."
                )
            elif is_pest:
                return (
                    "Problem: Pest or Fall Armyworm / Stem Borer infestation.\n\n"
                    "Cause: Warm weather accelerating caterpillar egg hatching inside plant whorls.\n\n"
                    "Solution:\n"
                    "1. Spray Emamectin Benzoate (5% SG) or Chlorantraniliprole in the late afternoon directly into the whorl.\n"
                    "2. Install pheromone traps for pest monitoring and control."
                )
            else:
                if self.generator is not None:
                    try:
                        prompt = f"Provide direct agricultural expert advice for: {query}. Problem, Cause, Solution:"
                        output = self.generator(prompt, max_new_tokens=60, do_sample=False)
                        if output and len(output) > 0:
                            text = output[0].get("generated_text", "").strip()
                            if len(text) > 15:
                                return f"Agricultural Guidance:\n{text}"
                    except Exception as e:
                        print(f"[AgriSmart] Flan-T5 inference error: {e}")

                return (
                    f"Problem: Agricultural assessment for query: {query}\n\n"
                    "Cause: Crop health variation due to microclimate, soil nutrition, or pest activity.\n\n"
                    "Solution:\n"
                    "1. Inspect foliage and roots for signs of nutrient deficiency or pests.\n"
                    "2. Follow standard NPK fertilization schedule and ensure proper irrigation."
                )
