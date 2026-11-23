from transformers import pipeline

class ModelWrapper:
    def __init__(self):
        self.generator = pipeline(
            "text2text-generation",
            model="google/flan-t5-base",
            device=-1
        )

    def generate(self, query, language="en"):

        if language == "ur":
            lang_instruction = "جواب صرف اردو میں دیں۔"
        elif language == "hi":
            lang_instruction = "उत्तर केवल हिंदी में दें।"
        else:
            lang_instruction = "Answer only in English."

        prompt = f"""
You are AgriSmart AI, an agriculture expert.

Follow rules strictly:
- Only agriculture related answer
- Simple language for farmers
- Clear practical solution
- {lang_instruction}

Format exactly like this:
Problem:
Cause:
Solution:

Question:
{query}
"""

        output = self.generator(
            prompt,
            max_new_tokens=200,
            do_sample=False   # ✅ IMPORTANT
        )

        return output[0]["generated_text"].strip()
