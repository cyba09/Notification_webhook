# Android Notification Webhook Server

A small Flask server that receives notification webhooks, prints the received payload to the application logs, and returns JSON.

## Endpoints

- `GET /` — service information
- `GET /health` — health check
- `POST /webhook` — receive and log a notification

## Deploy on Railway

1. Create a **public GitHub repository** and upload these project files.
2. In Railway, choose **New Project → Deploy from GitHub repo**.
3. Select the repository and deploy.
4. In the Railway service, open **Settings → Networking** and generate a public domain.
5. Your notification webhook URL will be:

   `https://YOUR-RAILWAY-DOMAIN.up.railway.app/webhook`

Railway detects the Python dependencies from `requirements.txt`. The `Procfile` starts Gunicorn and binds it to Railway's assigned `PORT`.

## Configure Notification Relay Webhook

Configure the notification app to send an HTTP `POST` request to the `/webhook` URL above. Send JSON if the app supports JSON payloads.

## Optional shared-secret protection

By default, the endpoint accepts requests without authentication, which is convenient for initial testing.

To protect it:

1. Add a Railway service variable named `WEBHOOK_SECRET`.
2. Set it to a long random value.
3. Configure the sending app to include this HTTP header, if supported:

   `X-Webhook-Secret: YOUR_SECRET_VALUE`

Requests without the correct header will receive HTTP `401`.

Do not put secrets in source code or commit a `.env` file.

## Test

Replace the URL with your Railway domain:

```bash
curl -X POST "https://YOUR-RAILWAY-DOMAIN.up.railway.app/webhook" \
  -H "Content-Type: application/json" \
  -d '{"appName":"WhatsApp","title":"Test sender","text":"Hello from Android"}'
```

A successful request returns JSON similar to:

```json
{
  "status": "received",
  "received_at": "2026-12-03T12:00:00+00:00"
}
```

Open the Railway service's **Deployments → View Logs** to see the notification payload.

## Notes

- This is a receiver/logger only. It does not store notifications in a database or forward them to Telegram.
- Railway deployment logs are not permanent storage. Add a database if you later need durable notification history.
- Treat notification content as private: it may contain message previews, names, and other personal information.
