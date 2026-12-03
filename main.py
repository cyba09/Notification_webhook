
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


@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return "", 204

    notification_text = data.get("text")

    if not isinstance(notification_text, str):
        return "", 204

    match = NUMBER_PATTERN.search(notification_text)

    if match:
        number = re.sub(r'\s+', '', match.group())
        print(number, flush=True)

    return "", 204


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
