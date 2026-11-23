from dotenv import load_dotenv
import os

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_WEBHOOK_URL = os.getenv("TELEGRAM_WEBHOOK_URL")
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "small")
HF_MODEL_NAME = os.getenv("HF_MODEL_NAME", "gpt2")
GENIE_AI_API_URL = os.getenv("OPENAI_API_KEY")
GENIE_AI_API_KEY = os.getenv("GENIE_AI_API_KEY")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/agri.db")
