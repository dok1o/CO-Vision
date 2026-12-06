# Alert server and browser push (PWA)

A small FastAPI app that:

- serves a one-page PWA: the district comes from browser geolocation or a list, one button picks the appliance, it shows tonight's risk card (what / when / how reliable / what to do) and subscribes to push alerts;
- sends system notifications with Web Push (VAPID), even when the tab is closed;
- exposes `POST /api/alert` for the dashboard's **Send alert** button (Telegram + push);
- checks the forecast every evening from 18:00 to 23:00 Asia/Almaty and alerts each subscription at most once per night, only for red nights with confidence ≥ 60%;
- runs the Telegram bot in the same process when `TELEGRAM_BOT_TOKEN` is set.

Users subscribe once and never need to open the page again. The server must run 24/7, see [Run 24/7](#run-247).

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

Use the free **static** ngrok domain (dashboard.ngrok.com → Domains), not a random URL. Push subscriptions are bound to the site's address, so a URL that changes on every restart breaks all subscriptions.

```powershell
# once: put NGROK_DOMAIN=<your-domain>.ngrok-free.app into .env
.\scripts\start-demo.ps1        # starts the server + bot and the tunnel
```

The free plan shows an ngrok warning page on the first visit from each browser: press **Visit Site**. Push notifications themselves do not go through ngrok.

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
| POST | `/api/alert` | Same-origin dashboard control; secret remains in server `.env` ([details](../docs/CONTRACT.md#alert-api)) |
| GET | `/health` | Liveness check |

Set `ALERT_SCHEDULE=off` to disable the evening checks (for example on a second copy of the server).

## Run 24/7

Alerts work without anyone opening an app only while this server is running. You need:

- an always-on machine with a **persistent disk** (subscriptions live in `data/notify.db`): a small VPS, or a cloud app with a volume. Free tiers that sleep or wipe the disk will lose alerts;
- **HTTPS** at a stable address (`PUBLIC_URL`), because push subscriptions are bound to the site's address;
- the same `.env`. Keep the VAPID keys: if they change, every browser has to subscribe again.

For the hackathon a laptop with ngrok is enough. Keep it awake and plugged in for the whole demo day.
