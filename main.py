import json
import logging
import os
from datetime import datetime, timezone

from flask import Flask, jsonify, request

app = Flask(__name__)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger("notification-webhook")


@app.get("/")
def index():
    return jsonify({
        "service": "Android Notification Webhook",
        "status": "running",
        "webhook": "/webhook",
        "health": "/health",
    })


@app.get("/health")
def health():
    return jsonify({"status": "ok"}), 200


@app.post("/webhook")
def receive_webhook():
    # Optional shared-secret protection. Configure WEBHOOK_SECRET in Railway
    # and send the same value in the X-Webhook-Secret header from the sender.
    expected_secret = os.environ.get("WEBHOOK_SECRET", "").strip()
    if expected_secret:
        supplied_secret = request.headers.get("X-Webhook-Secret", "")
        if supplied_secret != expected_secret:
            logger.warning("Rejected webhook with invalid/missing secret")
            return jsonify({"error": "unauthorized"}), 401

    payload = request.get_json(silent=True)
    if payload is None:
        raw_body = request.get_data(as_text=True)
        payload = {"raw_body": raw_body}

    received_at = datetime.now(timezone.utc).isoformat()

    logger.info("========== ANDROID NOTIFICATION ==========")
    logger.info("Received at: %s", received_at)
    logger.info("Source IP: %s", request.headers.get("X-Forwarded-For", request.remote_addr))
    logger.info("Payload:\n%s", json.dumps(payload, indent=2, ensure_ascii=False, default=str))
    logger.info("==========================================")

    return jsonify({
        "status": "received",
        "received_at": received_at,
    }), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
