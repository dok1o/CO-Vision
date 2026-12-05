# Alert server and browser push (PWA)

A small FastAPI app that:

- serves a one-page PWA: the district comes from browser geolocation or a list, one button picks the appliance, it shows tonight's risk card (what / when / how reliable / what to do) and subscribes to push alerts;
- sends system notifications with Web Push (VAPID), even when the tab is closed;
- exposes `POST /api/alert` for the dashboard's **Send alert** button (Telegram + push);
- sends the daily alert at 18:00 Asia/Almaty, only for red nights with confidence ≥ 60%.

## Run

```bash
pip install -r requirements.txt
python web/gen_vapid.py          # paste the two lines into .env
# in .env also set TELEGRAM_BOT_TOKEN and ALERT_API_TOKEN
uvicorn web.server:app --port 8000
```

Open http://localhost:8000. Push works on `localhost` without HTTPS.

## Demo on phones (HTTPS)

Push needs HTTPS on any address other than localhost. Use a tunnel:

```bash
ngrok http 8000                  # set PUBLIC_URL in .env to the https URL it prints
```

- **Android / Windows / macOS** (Chrome, Edge, Firefox): open the URL, tap **Enable alerts**, allow notifications.
- **iPhone** (iOS 16.4+): Share → **Add to Home Screen**, open CO-Vision from the Home Screen, then enable alerts.

Check before the defence: **Send a test alert** on each device; the system notification must appear with the tab closed.

## API

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/config` | VAPID public key, districts, appliances, languages |
| GET | `/api/locate?lat=&lon=` | Nearest district (or `null` outside Almaty) |
| GET | `/api/risk?district=&device=` | Risk object ([contract](../docs/CONTRACT.md)) |
| POST | `/api/subscribe` | Save a push subscription with district, appliance, language and label |
| POST | `/api/unsubscribe` | Remove a push subscription |
| POST | `/api/test-push` | Send tonight's alert to the caller's own subscription |
| POST | `/api/alert` | Dashboard button; needs `X-Alert-Token` ([details](../docs/CONTRACT.md#alert-api)) |
| GET | `/health` | Liveness check |

Set `ALERT_SCHEDULE=off` to disable the daily job (for example on a second copy of the server).
