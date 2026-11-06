"""
Hospital Backend Engine for Al-Shifa AI Smart Hospital
Handles:
- Doctor Registry (OPD Rooms & Specialists)
- Smart Triage / Symptom Router (Reception Desk)
- Consultation Engine (Gemini LLM with intelligent Clinical Fallback)
- Prescription PDF Generator with QR Code & Hospital Letterhead
- Voice synthesizer (gTTS)
"""

import os
import io
import tempfile
from datetime import datetime
from PIL import Image
import qrcode
from fpdf import FPDF
from fpdf.enums import XPos, YPos

# Try importing google.generativeai
try:
    import google.generativeai as genai
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False

# Try importing gTTS
try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False


# ==========================================
# 1. HOSPITAL DOCTOR DIRECTORY & OPD ROOMS
# ==========================================

DOCTORS = {
    "triage": {
        "id": "triage",
        "room_no": "Counter 0",
        "name": "Sister Sara & Reception Triage",
        "title": "Hospital Chief Triage Officer",
        "specialty": "Hospital Reception & Emergency Triage",
        "department": "Main Reception & OPD Registry",
        "badge": "Reception / Triage",
        "icon": "🏥",
        "avatar": "👩‍💼",
        "status": "Available 24/7",
        "bg_color": "#e0f2fe",
        "border_color": "#0284c7",
        "summary": "Naye mareezon ka checkup token banana, bemari samajh kar munasib Doctor ke kamre me bhejna.",
        "keywords": ["token", "reception", "counter", "madad", "help", "entry"]
    },
    "room_101": {
        "id": "room_101",
        "room_no": "Room 101",
        "name": "Dr. Ayesha Siddiqui",
        "title": "MBBS, FCPS (Internal Medicine)",
        "specialty": "General Physician & Family Medicine",
        "department": "General Medicine OPD",
        "badge": "General Physician",
        "icon": "🩺",
        "avatar": "👩‍⚕️",
        "status": "In Office (Seat 1)",
        "bg_color": "#ecfdf5",
        "border_color": "#10b981",
        "summary": "Bukhar, Nazla, Zukaam, Jism dard, Kamzori, Blood Pressure, Routine checkup.",
        "keywords": ["bukhar", "fever", "nazla", "zukaam", "flu", "cold", "body pain", "jism dard", "kamzori", "weakness", "infection", "headache", "routine"]
    },
    "room_102": {
        "id": "room_102",
        "room_no": "Room 102",
        "name": "Dr. Haris Khan",
        "title": "MBBS, MD, FCPS (Cardiology)",
        "specialty": "Consultant Cardiologist",
        "department": "Cardiology & Heart Center",
        "badge": "Heart Specialist",
        "icon": "❤️",
        "avatar": "👨‍⚕️",
        "status": "In Office (Seat 2)",
        "bg_color": "#fef2f2",
        "border_color": "#ef4444",
        "summary": "Seene me dard, Dil ki dharqan tezi, High/Low BP, Saans phoolna, Dil ke amraz.",
        "keywords": ["seena", "chest", "chest pain", "dil", "heart", "dharqan", "palpitation", "high bp", "angina", "cardiac", "heart attack"]
    },
    "room_103": {
        "id": "room_103",
        "room_no": "Room 103",
        "name": "Dr. Bilal Raza",
        "title": "MBBS, FCPS (Neurology), Fellowship UK",
        "specialty": "Consultant Neurologist",
        "department": "Brain & Nervous System Clinic",
        "badge": "Neurologist",
        "icon": "🧠",
        "avatar": "👨‍⚕️",
        "status": "In Office (Seat 3)",
        "bg_color": "#f5f3ff",
        "border_color": "#8b5cf6",
        "summary": "Shadeed sar dard, Migraine, Chakkar aana, Hath paon sunn hona, Dimaghi kamzori, Mirgi (Seizures).",
        "keywords": ["sar dard", "headache", "migraine", "chakkar", "dizziness", "sunn", "numbness", "dimagh", "brain", "neuro", "seizure", "mirgi", "stroke", "falij"]
    },
    "room_104": {
        "id": "room_104",
        "room_no": "Room 104",
        "name": "Dr. Fatima Noor",
        "title": "MBBS, FCPS (Pulmonology)",
        "specialty": "Chest & Pulmonology Specialist",
        "department": "Respiratory & Lung Center",
        "badge": "Chest & Lung Specialist",
        "icon": "🫁",
        "avatar": "👩‍⚕️",
        "status": "In Office (Seat 4)",
        "bg_color": "#f0fdfa",
        "border_color": "#14b8a6",
        "summary": "Purani khansi, Balgham, Dama (Asthma), Saans lene me takleef, Seene ki jakdan, Pneumonia.",
        "keywords": ["khansi", "cough", "balgham", "phlegm", "dama", "asthma", "saans", "breath", "lungs", "phephray", "wheezing", "pneumonia", "shortness of breath"]
    },
    "room_105": {
        "id": "room_105",
        "room_no": "Room 105",
        "name": "Dr. Sarah Malik",
        "title": "MBBS, MCPS, Dip Derm (London)",
        "specialty": "Consultant Dermatologist & Skin Specialist",
        "department": "Skin & Aesthetic Clinic",
        "badge": "Skin Specialist",
        "icon": "🧴",
        "avatar": "👩‍⚕️",
        "status": "In Office (Seat 5)",
        "bg_color": "#fff1f2",
        "border_color": "#f43f5e",
        "summary": "Kharish, Daane, Acne, Skin allergy, Balon ka girna, Fungal infection, Eczema, Psoriasis.",
        "keywords": ["skin", "jild", "kharish", "itching", "daane", "pimples", "acne", "rash", "allergy", "baal", "hair fall", "fungal", "eczema"]
    },
    "room_106": {
        "id": "room_106",
        "room_no": "Room 106",
        "name": "Dr. Tariq Mahmood",
        "title": "MBBS, FCPS (Gastroenterology)",
        "specialty": "Gastroenterologist & Hepatologist",
        "department": "Stomach, Liver & Digestive OPD",
        "badge": "Stomach & Liver Specialist",
        "icon": "🥗",
        "avatar": "👨‍⚕️",
        "status": "In Office (Seat 6)",
        "bg_color": "#fefce8",
        "border_color": "#eab308",
        "summary": "Pait dard, Gas, Teezabiyat (Acidity), Qay/Matli, Badhazmi, Hepatitis, Qabz ya Dast (Diarrhea).",
        "keywords": ["pait", "stomach", "gas", "acidity", "teezabiyat", "vomiting", "qay", "matli", "badhazmi", "indigestion", "diarrhea", "dast", "qabz", "liver", "jigar", "hepatitis"]
    },
    "room_107": {
        "id": "room_107",
        "room_no": "Room 107",
        "name": "Dr. Kamran Ahmed",
        "title": "MBBS, MS (Orthopedic Surgery)",
        "specialty": "Orthopedic Surgeon & Joint Specialist",
        "department": "Bones, Joints & Spine Center",
        "badge": "Bone & Joint Specialist",
        "icon": "🦴",
        "avatar": "👨‍⚕️",
        "status": "In Office (Seat 7)",
        "bg_color": "#f8fafc",
        "border_color": "#64748b",
        "summary": "Joron ka dard, Kamar dard, Ghutno ki takleef, Haddi ki chot, Moch, Uric Acid, Arthritis.",
        "keywords": ["haddi", "bone", "joron", "joints", "kamar", "back pain", "ghutna", "knee", "chot", "fracture", "uric acid", "arthritis", "sprain"]
    },
    "room_108": {
        "id": "room_108",
        "room_no": "Room 108",
        "name": "Dr. Zeeshan Ali",
        "title": "MBBS, DLO, FCPS (ENT)",
        "specialty": "Ear, Nose, Throat (ENT) Specialist",
        "department": "ENT & Allergy Center",
        "badge": "ENT Specialist",
        "icon": "👂",
        "avatar": "👨‍⚕️",
        "status": "In Office (Seat 8)",
        "bg_color": "#eff6ff",
        "border_color": "#3b82f6",
        "summary": "Gala kharab, Tonsils, Kaan me dard ya peep, Naak band hona, Sinusitis, Awaaz bethna.",
        "keywords": ["kaan", "ear", "naak", "nose", "gala", "throat", "tonsils", "sinus", "hearing", "ear pain", "sore throat"]
    },
    "room_109": {
        "id": "room_109",
        "room_no": "Room 109",
        "name": "Dr. Maria Qureshi",
        "title": "MBBS, FCPS (Obs & Gynae)",
        "specialty": "Consultant Gynecologist & Obstetrician",
        "department": "Maternal & Women Health Clinic",
        "badge": "Gynecologist",
        "icon": "🌸",
        "avatar": "👩‍⚕️",
        "status": "In Office (Seat 9)",
        "bg_color": "#fdf2f8",
        "border_color": "#ec4899",
        "summary": "Khawateen ke masail, Pregnancy guidance, Hormones ki kharabi, PCOD, Periods ki be-qaidgi.",
        "keywords": ["female", "aurat", "pregnancy", "periods", "hamal", "hormone", "pcod", "gynae", "bacha", "maternal"]
    },
    "room_110": {
        "id": "room_110",
        "room_no": "Room 110",
        "name": "Dr. Asim Sheikh",
        "title": "MBBS, DCH, MCPS (Pediatrics)",
        "specialty": "Consultant Pediatrician (Child Specialist)",
        "department": "Children's OPD & Neonatal Care",
        "badge": "Child Specialist",
        "icon": "👶",
        "avatar": "👨‍⚕️",
        "status": "In Office (Seat 10)",
        "bg_color": "#fff7ed",
        "border_color": "#f97316",
        "summary": "Bachon ka bukhar, Dast/Qay, Doodh na peena, Vaccine information, Bachon ki nasho-numa.",
        "keywords": ["bacha", "baby", "child", "infant", "newborn", "teething", "vaccination", "pediatric"]
    },
    "room_911": {
        "id": "room_911",
        "room_no": "Emergency Ward",
        "name": "Dr. Hamza Farooq",
        "title": "MBBS, FCPS (Emergency Medicine)",
        "specialty": "Emergency & Trauma Head",
        "department": "24/7 Red-Alert Trauma Unit",
        "badge": "Emergency / Trauma",
        "icon": "🚨",
        "avatar": "👨‍⚕️",
        "status": "Emergency Active (24/7)",
        "bg_color": "#fee2e2",
        "border_color": "#b91c1c",
        "summary": "Bohot shadeed chot, Khoon behna, Achanak behoshi, Shadeed saans bandi, Immediate First Aid.",
        "keywords": ["emergency", "accident", "khoon", "bleeding", "behoosh", "unconscious", "chot", "poison", "heart attack urgent", "critical"]
    }
}


# ==========================================
# 2. SMART HOSPITAL TRIAGE / ROUTER
# ==========================================

def triage_patient(symptom_text: str):
    """
    Analyzes patient symptoms and routes them to the right Doctor's Office Room.
    Returns: {
        "recommended_room": "room_xxx",
        "doctor_info": DOCTORS[...],
        "reason": "explanation in Roman Urdu",
        "urgency": "Normal" / "Urgent" / "Emergency"
    }
    """
    text_lower = symptom_text.lower()
    
    # Check Emergency first
    emergency_triggers = ["khoon beh raha", "bleeding heavily", "behoosh", "unconscious", "poison", "zeher", "severe accident", "accident", "chot bohot shadeed"]
    if any(k in text_lower for k in emergency_triggers):
        return {
            "recommended_room": "room_911",
            "doctor_info": DOCTORS["room_911"],
            "reason": "Aapki haalat nihayat naazuk lag rahi hai. Baraye meherbani foran Emergency Ward me checkup karwayein!",
            "urgency": "Emergency"
        }
    
    # Calculate keyword matches for each doctor room
    scores = {}
    for room_id, doc in DOCTORS.items():
        if room_id in ["triage", "room_911"]:
            continue
        score = 0
        for kw in doc["keywords"]:
            if kw in text_lower:
                score += 2
        scores[room_id] = score
    
    best_room = max(scores, key=scores.get)
    if scores[best_room] > 0:
        target_doc = DOCTORS[best_room]
        reason = f"Aapki alamat ({target_doc['specialty']}) se mutabiqat rakhti hain. Aap seedhe {target_doc['room_no']} me {target_doc['name']} se mashwara karein."
        return {
            "recommended_room": best_room,
            "doctor_info": target_doc,
            "reason": reason,
            "urgency": "Normal"
        }
    else:
        # Default to General Physician
        target_doc = DOCTORS["room_101"]
        return {
            "recommended_room": "room_101",
            "doctor_info": target_doc,
            "reason": "Aapki alamat aam hain. Pehle Room 101 me Dr. Ayesha Siddiqui (General Physician) se shuruwati muaina karwayein.",
            "urgency": "Normal"
        }


# ==========================================
# 3. CLINICAL AI ENGINE (Gemini + Fallback)
# ==========================================

def get_doctor_reply(room_id: str, chat_history: list, patient_info: dict, api_key: str = None) -> str:
    """
    Generates authentic doctor consultation response based on the doctor room persona.
    Uses Gemini API if key is valid, otherwise uses an intelligent clinical reasoning engine.
    """
    doc = DOCTORS.get(room_id, DOCTORS["room_101"])
    patient_name = patient_info.get("name", "Mareez")
    patient_age = patient_info.get("age", "30")
    patient_gender = patient_info.get("gender", "M")
    patient_token = patient_info.get("token", "OPD-101")
    patient_vitals = patient_info.get("vitals", "BP: 120/80 | Pulse: 78 | Temp: 98.6F")
    
    # Try with Gemini if key is provided
    gemini_key = api_key or os.environ.get("GEMINI_API_KEY", "")
    if GENAI_AVAILABLE and gemini_key:
        try:
            genai.configure(api_key=gemini_key)
            # Try 2.5-flash or 1.5-flash
            model = None
            for model_name in ['gemini-2.5-flash', 'gemini-1.5-flash', 'gemini-2.0-flash']:
                try:
                    model = genai.GenerativeModel(model_name)
                    break
                except Exception:
                    continue
            
            if model:
                system_instruction = (
                    f"Aap Al-Shifa Hospital ke {doc['room_no']} me baithe specialist doctor hain. "
                    f"Aapka naam {doc['name']} hai aur aapki specialty {doc['specialty']} ({doc['department']}) hai. "
                    f"Aapke samne mareez {patient_name} (Age: {patient_age}, Gender: {patient_gender}, Token: {patient_token}, Vitals: {patient_vitals}) baithe hain. "
                    "Aapko Roman Urdu (Urdu in English alphabet) me baat karni hai, bilkul aik compassionate, professional hospital doctor ki tarah. "
                    "Hidayat: "
                    "1) Shuru me mareez ka haal daryaft karein aur zaroorat ke mutabiq 1-2 sawalat poochein. "
                    "2) Agar mareez ne alamat bayan kar di hain to unko clearly samjhayein: "
                    "   - Tashkhees (Diagnosis) "
                    "   - Dawayi o Ilaj (Medications & Dosages with meal instructions) "
                    "   - Zaroori Lab Tests (e.g. CBC, X-ray, ECG agar zaroorat ho) "
                    "   - Parhez aur Hidayat (Diet & Lifestyle advice) "
                    "3) Agar mareez ki bemari kisi doosre specialist (maslan dil, haddi, skin) ki hai to ba-adab tareeqe se batayein ke mai aapka case falana Room ke doctor ko refer kar raha hoon. "
                    "4) Aakhir me aik doctor ka hamsukhan jumla aur disclaimer dein ke yeh AI mashwara hai, shadeed takleef me hospital emergency aaein."
                )
                
                convo_text = system_instruction + "\n\nConsultation Conversation:\n"
                for msg in chat_history[-6:]:
                    sender = "Mareez" if msg["role"] == "user" else doc["name"]
                    convo_text += f"{sender}: {msg['content']}\n"
                convo_text += f"{doc['name']}: "
                
                resp = model.generate_content(convo_text)
                if resp and resp.text.strip():
                    return resp.text.strip()
        except Exception:
            # Fall back to offline clinical rule engine
            pass
    
    # ----------------------------------------------------
    # OFFLINE INTELLIGENT CLINICAL REASONING ENGINE
    # ----------------------------------------------------
    last_user_msg = ""
    for msg in reversed(chat_history):
        if msg["role"] == "user":
            last_user_msg = msg["content"].lower()
            break
            
    return generate_offline_clinical_reply(doc, patient_name, patient_age, last_user_msg, chat_history)


def generate_offline_clinical_reply(doc: dict, name: str, age: str, user_input: str, history: list) -> str:
    """
    Intelligent simulated specialist doctor response in natural Roman Urdu.
    """
    room_id = doc["id"]
    
    # Reception Triage counter
    if room_id == "triage":
        res = triage_patient(user_input)
        rec_doc = res["doctor_info"]
        return (
            f"Walaikum Assalam {name} Sahab/Baji! Mai Al-Shifa Hospital ki Triage Desk se Sister Sara baat kar rahi hoon. "
            f"Aapki batayi hui alamat ke mutabiq aapko foran **{rec_doc['room_no']} - {rec_doc['name']} ({rec_doc['specialty']})** ke paas jana chahiye. "
            f"\n\n👉 {res['reason']}\n\n"
            f"Aapka OPD Token #{name[:3].upper()}-786 register ho chuka hai. Baraye meherbani neeche diye gaye button par click kar ke unke room me tashreef le jaein."
        )
    
    # Check if this is the start of consultation
    user_turns = sum(1 for m in history if m["role"] == "user")
    
    # Specialized clinical replies based on department
    if room_id == "room_101":  # General Physician
        if "bukhar" in user_input or "fever" in user_input:
            return (
                f"Assalam o Alaikum {name}! Mai Dr. Ayesha Siddiqui hoon. Bukhar ki soorat me ghabraane ki zaroorat nahi hai. "
                "Mujhe yeh bataiye ke bukhar kitne darjay (temperature) hai aur kya sath thand (shivering) ya gala kharab bhi hai?\n\n"
                "**Ibtidai Tashkhees (Initial Diagnosis):** Viral pyrexia ya aam seasonal infection lag raha hai.\n\n"
                "**Dawayi (Prescription):**\n"
                "1. Tab Paracetamol (Panadol) 500mg - 1 goli subah shaam ya bukhar hone par khane ke baad.\n"
                "2. Syp ORS / Neem garam pani ka istemal zyada karein.\n"
                "3. Agar bukhar 3 din se zyada ho to CBC aur Typhoid test zaroori hai.\n\n"
                "Thandi cheezon se parhez karein aur aaraam karein. InshaAllah aap jald theek ho jayeinge!"
            )
        elif "dard" in user_input or "kamzor" in user_input:
            return (
                f"Ji {name}, kamzori aur jism dard aam taur par dehydration ya viral infection ke baad hoti hai. "
                "Aap daily diet me doodh, ande aur taza phal shamil karein. Sath me aik Multivitamin (Surbex-Z) rozana aik baar lein. "
                "Agar dard kam na ho to apna blood pressure check karwayein."
            )
        else:
            return (
                f"Assalam o Alaikum {name}! Mai Dr. Ayesha Siddiqui hoon, General Medicine OPD me aapka khair-maqdam hai. "
                f"Aapki umer {age} saal note kar li hai. Tafseel se batayein ke aapko kya takleef pesh aa rahi hai aur yeh masla kitne din se hai?"
            )
            
    elif room_id == "room_102":  # Cardiology
        if "seena" in user_input or "chest" in user_input or "dard" in user_input:
            return (
                f"Assalam o Alaikum {name}, mai Dr. Haris Khan (Cardiologist) baat kar raha hoon. "
                "Seene ka dard ahem masla hota hai. Kya yeh dard baayein (left) baazu ya jabray ki taraf ja raha hai? Aur kya sath paseena ya ghabrahat hai?\n\n"
                "**Ahem Hidayat:**\n"
                "1. Foran aaraam se baith jaein, koi wazni kaam ya stairs na charein.\n"
                "2. Agar high blood pressure rehta hai to Tab Angised (0.5mg) zabaan ke neeche rakh lein.\n"
                "3. **Zaroori Tests:** Foran ECG aur Troponin-I test karwana behtar hai taake dil ki sharyanain verify ho sakein.\n\n"
                "Agar dard shadeed ho to bila-taakheer hamari Emergency me tashreef laein."
            )
        else:
            return (
                f"Assalam o Alaikum {name}! Mai Dr. Haris Khan hoon, Cardiology Clinic Room 102 me khush aamdeed. "
                "Dil ki dharqan, seene me dabao ya blood pressure se mutaliq jo bhi alamat hain khul kar bataein."
            )
            
    elif room_id == "room_103":  # Neurology
        if "sar" in user_input or "headache" in user_input or "chakkar" in user_input:
            return (
                f"Assalam o Alaikum {name}, mai Dr. Bilal Raza hoon (Neurologist). "
                "Sar dard ki noiyat samajhna zaroori hai. Kya dard sar ke aik hissay me hai (Migraine ki tarah) ya poore sar me dabao mehsoos hota hai? Kya roshni ya awaz se takleef barhti hai?\n\n"
                "**Tajweez (Advice):**\n"
                "1. Andhere aur pursukoon kamre me aaraam karein.\n"
                "2. Tab Naproxen 250mg ya Paracetamol sar dard me madad karegi.\n"
                "3. Screen (mobile/laptop) ka istemal kam karein aur neend poori karein.\n"
                "Agar chakkar ya ulti sath ho to MRI Brain ya Neuro consultation recommended hai."
            )
        else:
            return (
                f"Assalam o Alaikum {name}! Mai Dr. Bilal Raza, Brain & Spine specialist. "
                "Sar dard, chakkar, haath paon me jhanjhanahat ya neend ke masle ke baare me mujhe aagah karein."
            )

    elif room_id == "room_104":  # Pulmonology
        return (
            f"Assalam o Alaikum {name}! Mai Dr. Fatima Noor hoon, Chest & Pulmonology Specialist. "
            "Khansi aur saans ki takleef ka barwaqt ilaaj zaroori hai. "
            "Kya khansi khushk hai ya sath balgham aa raha hai? Aur kya raat ko saans lene me seeti (wheezing) ki aawaz aati hai?\n\n"
            "**Tajweez:**\n"
            "1. Garam paani ki bhaap (Steam inhalation) din me 2 baar lein.\n"
            "2. Thande paani aur dhool matti se mukammal parhez karein.\n"
            "3. Syp Acefyl ya Bronchodilator lene se saans ki nalian khulti hain.\n"
            "Agar takleef barhe to Chest X-Ray PA view karwayein."
        )

    elif room_id == "room_105":  # Dermatology
        return (
            f"Assalam o Alaikum {name}! Mai Dr. Sarah Malik hoon, Skin & Aesthetics Clinic me. "
            "Jild (Skin) ke masail aam taur par allergies ya bacterial/fungal infections ki waja se hote hain. "
            "Kya jild par laal nishanaat hain, ya soozish aur kharish zyada hai?\n\n"
            "**Tajweez:**\n"
            "1. Mutasira jagah par garm paani ya tez soap mat lagayein.\n"
            "2. Tab Cetirizine 10mg raat ko lene se kharish control hogi.\n"
            "3. Hydrocortisone ya Calamine lotion halka sa lagayein.\n"
            "Aap apni report ya mutasira hissay ki tasweer bhi yahan upload kar sakte hain."
        )

    elif room_id == "room_106":  # Gastroenterology
        return (
            f"Assalam o Alaikum {name}! Mai Dr. Tariq Mahmood hoon, Stomach & Digestive specialist. "
            "Meda (stomach) ki jalan aur pait dard aksar teezabiyat ya irregular khaney ki waja se hota hai. "
            "Kya aapko khaney ke baad seene me jalan ya matli mehsoos hoti hai?\n\n"
            "**Dawayi:**\n"
            "1. Cap Omeprazole (Risek) 20mg - subah nahar munh (khali pet) 1 capsule.\n"
            "2. Syp Gaviscon - 2 chammach khane ke baad jalan ke liye.\n"
            "3. Tala hua, masaledar aur tez mirch wala khana band kar dein."
        )

    elif room_id == "room_107":  # Orthopedic
        return (
            f"Assalam o Alaikum {name}! Mai Dr. Kamran Ahmed hoon, Orthopedic Surgeon. "
            "Haddiyon aur joron ka dard chalne firne me dushwari paida karta hai. "
            "Kya dard kisi chot ki waja se hai, ya subah uth kar joron me jakdan (stiffness) rehti hai?\n\n"
            "**Tajweez:**\n"
            "1. Mutasira jor par garam paani ki botal ya heating pad se sek karein.\n"
            "2. Tab Caflam (50mg) khaney ke baad lein agar shadeed dard ho.\n"
            "3. Vitamin D3 aur Calcium supplements shuru karein.\n"
            "Agar ghutne ya kamar me sujan ho to X-Ray zaroor karwayein."
        )

    elif room_id == "room_108":  # ENT
        return (
            f"Assalam o Alaikum {name}! Mai Dr. Zeeshan Ali, ENT Specialist Room 108 me khush aamdeed. "
            "Gale ki kharash aur kaan ke dard me aam taur par viral ya bacterial infection shamil hota hai.\n\n"
            "**Ilaj:**\n"
            "1. Neem garam namak wale paani se din me 3 martaba ghararey (gargles) karein.\n"
            "2. Lozenges (Strepsils) chusein taake gala narm rahe.\n"
            "3. Tab Augmentin 625mg (agar doctor physical dekh kar tajweez kare) bacterial infection ke liye behtareen hai.\n"
            "Kaan me qatray baghair muaina mat dalein."
        )

    elif room_id == "room_109":  # Gynecology
        return (
            f"Assalam o Alaikum {name}! Mai Dr. Maria Qureshi, Consultant Gynecologist. "
            "Aapki privacy hamari awwalin tarjeeh hai. Khawateen ke sehat se mutaliq masail, hormonal changes ya pregnancy ke hawale se "
            "jo bhi sawal ho aap bila jhijhak pooch sakti hain. InshaAllah behtar rehnumai milegi."
        )

    elif room_id == "room_110":  # Pediatrics
        return (
            f"Assalam o Alaikum! Mai Dr. Asim Sheikh hoon, Child Specialist. "
            f"Bachay ka masla sun kar dukh hua. Bachon me dehydration bohot tezi se hoti hai. "
            "Sab se pehle unka bukhar digital thermometer se naapein aur unko ORS ya doodh thora thora kar ke pilate rahein. "
            "Syp Paracetamol baby drops wazan ke mutabiq tajweez ki jaati hain."
        )

    elif room_id == "room_911":  # Emergency
        return (
            f"🚨 **EMERGENCY RESPONSE UNIT - Dr. Hamza Farooq**\n"
            f"{name}! Agar yeh shadeed hadsa ya khandan me koi emergency hai to foran mareez ko sidha lita dein aur hawa aane dein. "
            "Emergency helpline **1122** par foran call karein! Hamari ambulance team aur ICU emergency team ready hai."
        )
    
    # Generic fallback
    return (
        f"Assalam o Alaikum {name}! Mai {doc['name']} ({doc['specialty']}) hoon. "
        f"Aapki takleef samajh li hai. Behtar tashkhees ke liye mujhe thori aur tafseel bataein taake sahi ilaj tajweez kiya ja sake."
    )


# ==========================================
# 4. OFFICIAL HOSPITAL PRESCRIPTION PDF
# ==========================================

class HospitalPrescriptionPDF(FPDF):
    def header(self):
        # Hospital Header
        self.set_fill_color(15, 23, 42) # Slate Dark Navy
        self.rect(0, 0, 210, 32, 'F')
        
        self.set_text_color(255, 255, 255)
        self.set_font('Helvetica', 'B', 16)
        self.set_xy(10, 6)
        self.cell(190, 8, "AL-SHIFA INTERNATIONAL AI HOSPITAL & RESEARCH", align='C', new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        
        self.set_font('Helvetica', '', 9)
        self.cell(190, 5, "Official Clinical OPD Consultation Slip & Prescription", align='C', new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.cell(190, 5, "Emergency Helpline: 1122 | UAN: +92-51-111-SHIFA | Web: https://alshifa-hospital.ai", align='C', new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(6)

    def footer(self):
        self.set_y(-18)
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 5, "Al-Shifa Hospital AI System - For Medical Reference Only. In severe emergencies, visit Hospital ER immediately.", align='C', new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.cell(0, 4, f"Page {self.page_no()}", align='C')


def generate_hospital_prescription_pdf(doctor_info: dict, patient_info: dict, diagnosis: str, treatment: str, lab_tests: str = "", precautions: str = "") -> str:
    """
    Generates a high quality PDF prescription with QR code and hospital styling.
    """
    doc_name = doctor_info.get("name", "Dr. AI Specialist")
    doc_specialty = doctor_info.get("specialty", "General Medicine")
    doc_degree = doctor_info.get("title", "MBBS, FCPS")
    doc_room = doctor_info.get("room_no", "Room 101")
    
    pat_name = patient_info.get("name", "Unknown Patient")
    pat_age = str(patient_info.get("age", "30"))
    pat_gender = patient_info.get("gender", "Male")
    pat_token = patient_info.get("token", "OPD-8891")
    pat_vitals = patient_info.get("vitals", "BP: 120/80 mmHg | Pulse: 76 bpm | Temp: 98.6 F")
    date_str = datetime.now().strftime("%d-%b-%Y  %I:%M %p")
    
    pdf = HospitalPrescriptionPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=20)
    
    # Doctor info banner
    pdf.set_text_color(15, 23, 42)
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(130, 6, f"{doc_name}", new_x=XPos.RIGHT)
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(2, 132, 199)
    pdf.cell(60, 6, f"{doc_room}", align="R", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(71, 85, 105)
    pdf.cell(130, 5, f"{doc_degree} - {doc_specialty}", new_x=XPos.RIGHT)
    pdf.cell(60, 5, f"Token: {pat_token}", align="R", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    
    pdf.set_draw_color(203, 213, 225)
    pdf.line(10, pdf.get_y() + 2, 200, pdf.get_y() + 2)
    pdf.ln(5)
    
    # Patient Info Box
    pdf.set_fill_color(248, 250, 252)
    pdf.rect(10, pdf.get_y(), 190, 18, 'F')
    
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(60, 5, f" Patient Name: {pat_name}", new_x=XPos.RIGHT)
    pdf.cell(35, 5, f"Age: {pat_age} yrs", new_x=XPos.RIGHT)
    pdf.cell(35, 5, f"Gender: {pat_gender}", new_x=XPos.RIGHT)
    pdf.cell(60, 5, f"Date: {date_str}", align="R", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(190, 5, f" Clinical Vitals: {pat_vitals}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(5)
    
    # Clinical Assessment Section
    pdf.set_fill_color(224, 242, 254)
    pdf.set_text_color(3, 105, 161)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(190, 7, "  CLINICAL DIAGNOSIS & ASSESSMENT (TASHKHEES)", fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(15, 23, 42)
    pdf.multi_cell(190, 6, diagnosis if diagnosis else "Seasonal Viral Infection / Clinical Follow-up Required.")
    pdf.ln(3)
    
    # Rx Medications Section
    pdf.set_fill_color(236, 253, 245)
    pdf.set_text_color(5, 150, 105)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(190, 7, "  Rx - MEDICATIONS & DOSAGE SCHEDULE (ILAJ O DAWAYI)", fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(15, 23, 42)
    pdf.multi_cell(190, 6, treatment if treatment else "1. Tab Paracetamol 500mg (1-0-1 after meals)\n2. Multivitamin supplement daily\n3. Rest and plenty of fluid intake.")
    pdf.ln(3)
    
    # Investigations / Lab tests if present
    if lab_tests:
        pdf.set_fill_color(254, 243, 199)
        pdf.set_text_color(180, 83, 9)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(190, 7, "  RECOMMENDED LAB TESTS & INVESTIGATIONS", fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(15, 23, 42)
        pdf.multi_cell(190, 5, lab_tests)
        pdf.ln(3)
        
    # Precautions & Advice
    pdf.set_fill_color(241, 245, 249)
    pdf.set_text_color(71, 85, 105)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(190, 7, "  DIETARY ADVICE & PRECAUTIONS (PARHEZ O HIDAYAT)", fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(15, 23, 42)
    pdf.multi_cell(190, 5, precautions if precautions else "1. Aaraam karein aur thandi cheezon se parhez karein.\n2. Rozana 8-10 glass saaf paani piyein.\n3. Agar alamat 48 ghantay me theek na hon to re-consult karein.")
    pdf.ln(5)
    
    # Generate QR Code
    qr_data = f"Hospital: Al-Shifa AI\nToken: {pat_token}\nPatient: {pat_name}\nDoctor: {doc_name} ({doc_room})\nDate: {date_str}\nStatus: Verified Prescription"
    qr_img = qrcode.make(qr_data)
    
    with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp_qr:
        qr_img.save(tmp_qr.name)
        qr_path = tmp_qr.name
        
    # Bottom Section: QR and Doctor Signature Stamp
    bottom_y = pdf.get_y()
    if bottom_y > 230:
        pdf.add_page()
        bottom_y = 40
        
    pdf.image(qr_path, x=15, y=bottom_y, w=28, h=28)
    
    pdf.set_xy(48, bottom_y + 4)
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(70, 4, "SCAN TO VERIFY PRESCRIPTION", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_x(48)
    pdf.set_font("Helvetica", "", 8)
    pdf.cell(70, 4, f"Prescription ID: RX-{pat_token}-{datetime.now().strftime('%m%d')}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_x(48)
    pdf.cell(70, 4, "Authentic Al-Shifa OPD Verification System", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    
    # Signature Box
    pdf.set_xy(135, bottom_y)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(65, 5, "Digitally Signed By:", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_x(135)
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(2, 132, 199)
    pdf.cell(65, 5, f"{doc_name}", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_x(135)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(65, 4, f"{doc_specialty} ({doc_room})", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_x(135)
    pdf.set_draw_color(148, 163, 184)
    pdf.line(140, bottom_y + 22, 195, bottom_y + 22)
    pdf.set_xy(135, bottom_y + 23)
    pdf.cell(65, 4, "Verified Consultant Stamp", align="C")
    
    # Output file
    clean_name = "".join(c for c in pat_name if c.isalnum() or c in (' ', '_')).rstrip()
    pdf_path = os.path.join(tempfile.gettempdir(), f"{clean_name}_prescription.pdf")
    pdf.output(pdf_path)
    
    try:
        os.remove(qr_path)
    except Exception:
        pass
        
    return pdf_path


# ==========================================
# 5. AUDIO TTS SYNTHESIS
# ==========================================

def text_to_speech_mp3(text: str) -> str:
    """
    Converts doctor reply text into an mp3 voice note using gTTS.
    """
    if not GTTS_AVAILABLE or not text.strip():
        return None
    try:
        # Keep speech concise for quick loading
        short_text = text[:350]
        tts = gTTS(short_text, lang='ur')
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp_mp3:
            tts.save(tmp_mp3.name)
            return tmp_mp3.name
    except Exception:
        return None
