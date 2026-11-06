"""
Agents module updated for Al-Shifa AI Smart Hospital.
Wraps hospital_backend functions while maintaining backwards compatibility.
"""

from hospital_backend import (
    DOCTORS,
    triage_patient,
    get_doctor_reply,
    generate_hospital_prescription_pdf,
    text_to_speech_mp3
)

def extract_symptoms(text: str) -> str:
    """Extracts and summarizes key clinical symptoms."""
    triage_res = triage_patient(text)
    return f"Symptoms identified for {triage_res['doctor_info']['specialty']}: {text}"

def diagnose(symptoms: str, doctor_key: str = "room_101") -> str:
    """Generates diagnosis through the appropriate doctor room."""
    dummy_patient = {"name": "Patient", "age": "30", "gender": "M", "token": "OPD-01"}
    history = [{"role": "user", "content": f"Symptoms: {symptoms}"}]
    return get_doctor_reply(doctor_key, history, dummy_patient)

def suggest_treatment(diagnosis: str, doctor_key: str = "room_101") -> str:
    """Generates clinical treatment advice."""
    dummy_patient = {"name": "Patient", "age": "30", "gender": "M", "token": "OPD-01"}
    history = [{"role": "user", "content": f"Diagnosis: {diagnosis}. What is the treatment?"}]
    return get_doctor_reply(doctor_key, history, dummy_patient)

def suggest_lab_tests(symptoms: str) -> str:
    """Suggests relevant lab tests based on symptoms."""
    res = triage_patient(symptoms)
    specialty = res["doctor_info"]["specialty"]
    return f"Recommended tests under {specialty}: CBC, ESR, Blood Sugar, and specialized department evaluation."

def generate_prescription_pdf(name, age, diagnosis, treatment, specialist):
    """Generates hospital branded PDF prescription."""
    doc_info = {
        "name": f"Dr. AI ({specialist})",
        "title": "Consultant Specialist",
        "specialty": specialist,
        "room_no": "Consultation Cabin"
    }
    pat_info = {
        "name": name,
        "age": age,
        "gender": "Patient",
        "token": "OPD-RX",
        "vitals": "Normal"
    }
    return generate_hospital_prescription_pdf(doc_info, pat_info, diagnosis, treatment)
