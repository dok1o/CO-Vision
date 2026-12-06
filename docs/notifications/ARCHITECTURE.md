# Alerts architecture (Telegram + browser push)

## Overview

```
                        ┌──────────────────────────────┐
 model/index.py ───────►│ notify/risk.py               │◄── data/mock_risk.json (fallback)
 compute_night()        │ get_risk(district, device)   │
                        └──────────────┬───────────────┘
                                       │ risk object (docs/CONTRACT.md)
                        ┌──────────────▼───────────────┐
                        │ notify/dispatch.py           │  rule: red AND confidence ≥ 0.6
                        │ run(force, districts)        │  (force skips the rule)
                        └───────┬──────────────┬───────┘
            notify/messages.py  │              │  notify/messages.py
            (EN / RU / KZ, ≤160)│              │
                ┌───────────────▼──┐      ┌────▼──────────────────┐
                │ notify/telegram  │      │ notify/push.py        │
                │ Bot API sendMsg  │      │ pywebpush + VAPID     │
                └───────┬──────────┘      └────┬──────────────────┘
                        ▼                      ▼
                  Telegram app        browser service worker (web/static/sw.js)
                                       → system notification, even with the tab closed

 Subscriptions: notify/storage.py → SQLite (data/notify.db)
   ▲ written by bot/bot.py (Telegram)   ▲ written by web/server.py (/api/subscribe)
```

## Autonomous operation

Users subscribe **once**: `/start` in the bot, or **Enable alerts** on the page. After that they never need to open anything:

1. Every evening the server checks the forecast at 18:00 and re-checks every hour until 23:00 (Asia/Almaty), so a night that turns red after 18:00 is still caught.
2. For every subscription whose night is red with confidence ≥ 60%, it sends an alert. The Telegram message arrives like any chat message. The push notification is shown by the operating system: the site, the tab and (on Android) even the browser can be closed.
3. Each subscription gets **at most one alert per night** (`sent_log` table), so hourly re-checks never spam.

The only requirement is that **the alert server runs 24/7** on an always-on machine with a persistent disk (for `data/notify.db`).

Limits we cannot remove ourselves, which are why we pitch the pilot:

- Telegram bots can message only users who pressed **Start** once (a Telegram rule).
- Web push needs the user's one-time permission. On desktop the browser must be running (it can sit in the background). On iPhone the site must be added to the Home Screen.
- Reaching **everyone in a district without any subscription** is only possible through the Emergency Ministry's SMS 112 / Cell Broadcast. That is our rollout step: the same risk object feeds their channel.

## Processes

| Process | Command | Role |
|---|---|---|
| Alert server (main) | `uvicorn web.server:app --port 8000` | Everything in one process: PWA and push subscriptions, `POST /api/alert` for the dashboard, evening checks, **and the Telegram bot** (when `TELEGRAM_BOT_TOKEN` is set) |
| Telegram bot alone | `python -m bot.bot` | Only for bot development; set `RUN_BOT=off` on the server, because two bot copies conflict |
| Manual dispatch | `python -m notify.dispatch --force --district Nauryzbay` | Same as the dashboard button, from the command line |

All parts share one SQLite file. The schedule lives in one place (the server), so an alert is never sent twice.

## Modules

| Module | Responsibility |
|---|---|
| `notify/config.py` | Reads `.env`; paths and settings |
| `notify/districts.py` | 8 Almaty districts with names in EN/RU/KZ; nearest district for a GPS point; reads `data/districts.csv` when it exists |
| `notify/risk.py` | One entry point for the risk object: the model, or the mock as a fallback; validates the contract |
| `notify/rules.py` | Alert rule (`red` and confidence ≥ 0.6) |
| `notify/messages.py` | SMS-sized texts (≤ 160 characters) in three languages |
| `notify/storage.py` | Telegram and push subscriptions; log of alerts sent per night (SQLite) |
| `notify/telegram_api.py` | `sendMessage` over HTTPS |
| `notify/push.py` | Web Push sending; removes expired subscriptions (HTTP 404/410) |
| `notify/dispatch.py` | Builds and sends alerts for every subscription; returns a report |
| `bot/bot.py`, `bot/texts.py` | Telegram conversation and its texts |
| `web/server.py` | FastAPI app: PWA, subscribe and unsubscribe, risk, locate, alert, evening scheduler, in-process bot |
| `web/static/` | `index.html`, `app.js`, `sw.js`, `manifest.webmanifest`, `style.css` |
| `web/gen_vapid.py` | Generates VAPID keys for `.env` |

## Design decisions

- **Mock first.** Every part works on `data/mock_risk.json` today. When `model/index.py` provides `compute_night`, the `auto` source switches to it, and no change is needed in the alert code.
- **Robust demo.** If the model throws an error, `auto` logs it and falls back to the mock, so the stage demo never shows a stack trace.
- **One alert rule** in `notify/rules.py`, shared by the bot, the server and the CLI.
- **Messages stay within 160 characters.** Tests check every district, language, appliance and label combination. Note: a real SMS in Cyrillic (UCS-2) holds only 70 characters per segment, so SMS 112 delivery would need a shorter RU/KZ variant.
- **Secrets only in `.env`** (bot token, VAPID private key, alert token). `.env` and `data/notify.db` are git-ignored.
- **Protected alert endpoint.** `POST /api/alert` keeps `ALERT_API_TOKEN` only in the server `.env` and accepts dashboard controls only from the configured `PUBLIC_URL` or direct server origin. If no token is configured, the endpoint is disabled (HTTP 503).
- **Push to self only.** `/api/test-push` sends only to the caller's own subscription.

## Configuration (`.env`)

See [`.env.example`](../../.env.example).

| Variable | Purpose |
|---|---|
| `TELEGRAM_BOT_TOKEN` | Token from @BotFather |
| `VAPID_PUBLIC_KEY`, `VAPID_PRIVATE_KEY` | From `python web/gen_vapid.py` |
| `VAPID_SUBJECT` | `mailto:` address or `https://` URL of the team (required by push services) |
| `ALERT_API_TOKEN` | Shared secret for the dashboard's **Send alert** button |
| `RISK_SOURCE` | `auto` / `model` / `mock` |
| `ALERT_TIME`, `ALERT_RECHECK_UNTIL`, `ALERT_RECHECK_MINUTES`, `ALERT_TZ` | Evening checks: default 18:00 to 23:00, every 60 minutes, `Asia/Almaty` |
| `RUN_BOT` | `on` (default): the bot runs inside the server |
| `PUBLIC_URL` | Public HTTPS address (ngrok); used in notification links |
| `NOTIFY_DB` | SQLite path, default `data/notify.db` |
