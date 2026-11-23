from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import db
from model_wrapper import ModelWrapper

app = FastAPI(title="AgriSmart AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

model = ModelWrapper()

@app.post("/chat")
def chat(payload: dict):
    query = payload.get("query", "")
    user_id = payload.get("user_id", 1)
    language = payload.get("language", "ur")

    if not query.strip():
        return {"response": "سوال درج کریں"}

    response = model.generate(query, language)

    try:
        db.db["interactions"].insert({
            "user_id": user_id,
            "query": query,
            "response": response,
            "timestamp": datetime.utcnow().isoformat()
        })
    except Exception:
        pass

    return {"response": response}

@app.get("/")
def root():
    return {"status": "AgriSmart API running ✅"}
