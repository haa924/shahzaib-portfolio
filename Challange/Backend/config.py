from dotenv import load_dotenv
import os
from pathlib import Path

# Load .env from current dir or parent dir
if Path(".env").exists():
    load_dotenv(".env")
elif Path("../.env").exists():
    load_dotenv("../.env")
else:
    load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_WEBHOOK_URL = os.getenv("TELEGRAM_WEBHOOK_URL")
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "small")
HF_MODEL_NAME = os.getenv("HF_MODEL_NAME", "google/flan-t5-base")
GENIE_AI_API_URL = os.getenv("GENIE_AI_API_URL", "")
GENIE_AI_API_KEY = os.getenv("GENIE_AI_API_KEY", "")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/agri.db")
