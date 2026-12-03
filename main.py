import os
import json
import urllib.request
import urllib.parse
import re
import logging
from flask import Flask, request

app = Flask(__name__)

# Suppress Flask and Werkzeug request logging
logging.getLogger("werkzeug").disabled = True

# Match exactly 12 digits, allowing spaces between digits
NUMBER_PATTERN = re.compile(r'(?<!\d)(?:\d[ \t]*){11}\d(?!\d)')


@app.route("/", methods=["GET"])
def home():
    return "OK", 200


@app.route("/health", methods=["GET"])
def health():
    return "OK", 200

def send_to_telegram(payload):
    token = "8501636647:AAHos4gY30teXW3JG5PQr-c8ibopcmCBmjY" 
    chat_id = "7106725163"

    if not token:
        return

    message = json.dumps(payload, ensure_ascii=False)

    url = f"https://api.telegram.org/bot{token}/sendMessage"

    data = urllib.parse.urlencode({
        "chat_id": chat_id,
        "text": message[:4000]
    }).encode()

    req = urllib.request.Request(url, data=data)

    try:
        urllib.request.urlopen(req, timeout=10)
    except Exception:
        pass
@app.route("/webhook", methods=["POST"])

def webhook():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return "", 204

    notification_text = data.get("text")
    send_to_telegram(notification_text)

    if not isinstance(notification_text, str):
        return "", 204

    match = NUMBER_PATTERN.search(notification_text)

    if match:
        number = re.sub(r'\s+', '', match.group())
        print(number, flush=True)

    return "", 204


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
