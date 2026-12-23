import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes

# Ключи уже вставлены сюда
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "9156419508:AAF5qiFUD4HzEvO5b-p5FLVdHzoY+k66HLE")
DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "sk-d6ea3be742774ee5afa3188e41bff568")
DEEPSEEK_URL = "https://api.deepseek.com/chat/completions"

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text

    if user_text == "/start":
        await update.message.reply_text("Привет! Я твой умный бот 🐹 Напиши мне любой вопрос!")
        return

    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": "Ты дружелюбный помощник."},
            {"role": "user", "content": user_text}
        ]
    }

    try:
        response = requests.post(DEEPSEEK_URL, headers=headers, json=data, timeout=60)
        result = response.json()
        answer = result["choices"][0]["message"]["content"]
        await update.message.reply_text(answer)
    except Exception:
        await update.message.reply_text("Ой, я задумался и не смог ответить. Попробуй ещё раз чуть позже!")

def keep_alive():
    port = int(os.environ.get("PORT", "8000"))
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Bot is alive")
        def log_message(self, format, *args):
            pass
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()

if "PORT" in os.environ:
    threading.Thread(target=keep_alive, daemon=True).start()

app = (
    ApplicationBuilder()
    .token(TELEGRAM_TOKEN)
    .connect_timeout(30)
    .read_timeout(30)
    .write_timeout(30)
    .build()
)

app.add_handler(MessageHandler(filters.TEXT, handle_message))

print("Бот запущен!")
app.run_polling()