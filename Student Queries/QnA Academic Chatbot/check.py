import google.generativeai as genai

genai.configure(api_key="AIzaSyC9ion5v3BigLF6y2dK6Gy6BXeirWO3zwA")

try:
    model = genai.GenerativeModel("gemini-pro")
    response = model.generate_content("Hello, test!")
    print("✅ Working!")
    print(response.text)
except Exception as e:
    print(f"❌ Error: {e}")