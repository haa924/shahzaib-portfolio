import telebot
from config import TELEGRAM_BOT_TOKEN
import requests

bot = telebot.TeleBot(TELEGRAM_BOT_TOKEN)
API_BASE = "http://localhost:8000"

@bot.message_handler(func=lambda m: True)
def handle_message(message):
    user_id = message.from_user.id
    text = message.text or ""
    payload = {"user_id": user_id, "query": text}
    try:
        resp = requests.post(f"{API_BASE}/chat", json=payload, timeout=30)
        data = resp.json()
        reply = data.get("response", "Sorry, no response.")
    except Exception as e:
        reply = "Server error: " + str(e)
    bot.reply_to(message, reply)

if __name__ == "__main__":
    bot.infinity_polling()
