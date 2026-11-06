import google.generativeai as genai

# Configure with your API key
genai.configure(api_key="AIzaSyDr2X5N-hHt9EqUNy7JCm58aG1FpeGVpgs")

# List all available models
for m in genai.list_models():
    print(m.name, " -> ", m.supported_generation_methods)
