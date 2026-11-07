# This module shows how to plug GENIE.AI conversational flows.
# Replace the placeholders with actual GENIE.AI client/SDK calls.

from config import GENIE_AI_API_URL, GENIE_AI_API_KEY
import requests

def query_genie(context_text, user_meta=None):
    """
    Send the prompt/context to GENIE.AI framework, receive back structured response.
    If you have GENIE.AI SDK, replace this with SDK call.
    """
    if not GENIE_AI_API_URL:
        return None

    headers = {"Authorization": f"Bearer {GENIE_AI_API_KEY}"}
    payload = {
        "context": context_text,
        "metadata": user_meta or {}
    }
    resp = requests.post(GENIE_AI_API_URL + "/api/v1/query", json=payload, headers=headers, timeout=20)
    if resp.status_code == 200:
        return resp.json()
    else:
        return {"error": resp.text, "status_code": resp.status_code}
