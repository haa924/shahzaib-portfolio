from fastapi import APIRouter
from datetime import datetime
import db
from model_wrapper import ModelWrapper

router = APIRouter()
model = ModelWrapper()

@router.post("/chat")
def chat_endpoint(payload: dict):
    query = payload.get("query", "")
    user_id = payload.get("user_id", 0)
    language = payload.get("language", "en")

    if not query.strip():
        return {"response": "سوال درج کریں" if language == "ur" else "Please enter a question"}

    response = model.generate(query, language)

    try:
        db.db["interactions"].insert({
            "user_id": user_id,
            "query": query,
            "response": response,
            "timestamp": datetime.utcnow().isoformat()
        })
    except Exception as e:
        print(f"Database write error: {e}")

    return {"response": response}
