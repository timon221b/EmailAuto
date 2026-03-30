from flask import Flask, request
import subprocess
import os
import requests

app = Flask(__name__)

# TELEGRAM BOT TOKEN
BOT_TOKEN = "INSERT_TOKEN_HERE"

# ALLOWED USERS
AUTHORIZED_CHAT_IDS = [INSERT_CHAT_IDs]

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def send_message(chat_id, text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, json={
        "chat_id": chat_id,
        "text": text
    })


@app.route('/telegram', methods=['POST'])
def telegram_webhook():

    data = request.json
    print("DATA RECEIVED:", data)

    if "message" not in data:
        return "ok"

    chat_id = data["message"]["chat"]["id"]
    text = data["message"].get("text", "")

    print("CHAT ID:", chat_id)
    print("TEXT:", text)

    if chat_id not in AUTHORIZED_CHAT_IDS:
        return "Unauthorized"

    if text == "/run":

        send_message(chat_id, "🚀 Automation started")

        result = subprocess.run(
            ["python3", os.path.join(BASE_DIR, "main.py")],
            capture_output=True,
            text=True
        )

        print(result.stdout)
        print(result.stderr)

        send_message(chat_id, "✅ Automation finished")

        return "started"

    return "ok"