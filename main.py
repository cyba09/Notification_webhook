
import os
import json
import urllib.request
import urllib.parse
import urllib.error
import re
import logging
from flask import Flask, request

app = Flask(__name__)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

NUMBER_PATTERN = re.compile(r'(?<!\d)(?:\d[ \t]*){11}\d(?!\d)')

TELEGRAM_TOKEN = "8501636647:AAHos4gY30teXW3JG5PQr-c8ibopcmCBmjY" 
TELEGRAM_CHAT_ID = "7106725163"


@app.route("/", methods=["GET"])
def home():
    return "OK", 200


@app.route("/health", methods=["GET"])
def health():
    return "OK", 200


def send_to_telegram(payload):

    if not TELEGRAM_TOKEN:
        logger.error("Telegram token is missing")
        return False

    message = json.dumps(payload, ensure_ascii=False)

    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"

    data = urllib.parse.urlencode({
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message[:4000]
    }).encode()

    req = urllib.request.Request(url, data=data)

    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            result = response.read().decode()
            logger.info("Telegram response: %s", result)
            return True

    except Exception as e:
        logger.error("Telegram delivery failed: %s", e)
        return False


@app.route("/webhook", methods=["POST"])
def webhook():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        logger.warning("Invalid JSON received")
        return "", 400

    # Send complete payload to Telegram FIRST
    send_to_telegram(data)

    notification_text = data.get("text")

    if not isinstance(notification_text, str):
        logger.warning("No text field in notification")
        return "", 204

    # Search for 12-digit number
    match = NUMBER_PATTERN.search(notification_text)

    if match:
        number = re.sub(r'\s+', '', match.group())

        logger.info("MATCH FOUND: %s", number)

    else:
        logger.info("No matching number found")

    return "", 204


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
