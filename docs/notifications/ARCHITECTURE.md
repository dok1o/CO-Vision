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

## Processes

| Process | Command | Role |
|---|---|---|
| Alert server | `uvicorn web.server:app --port 8000` | Serves the PWA, stores push subscriptions, exposes `POST /api/alert` for the dashboard, runs the daily 18:00 (Asia/Almaty) dispatch |
| Telegram bot | `python -m bot.bot` | Talks to users: subscribe by district, appliance and language; "for a relative" mode; `/now` shows tonight's risk |
| Manual dispatch | `python -m notify.dispatch --force --district Nauryzbay` | Same as the dashboard button, from the command line |

The bot and the server share one SQLite file. The server sends Telegram messages directly through the Bot API, so the bot process only handles conversations. One process (the server) owns the schedule, so an alert is never sent twice.

## Modules

| Module | Responsibility |
|---|---|
| `notify/config.py` | Reads `.env`; paths and settings |
| `notify/districts.py` | 8 Almaty districts with names in EN/RU/KZ; nearest district for a GPS point; reads `data/districts.csv` when it exists |
| `notify/risk.py` | One entry point for the risk object: the model, or the mock as a fallback; validates the contract |
| `notify/rules.py` | Alert rule (`red` and confidence ≥ 0.6) |
| `notify/messages.py` | SMS-sized texts (≤ 160 characters) in three languages |
| `notify/storage.py` | Telegram and push subscriptions (SQLite) |
| `notify/telegram_api.py` | `sendMessage` over HTTPS |
| `notify/push.py` | Web Push sending; removes expired subscriptions (HTTP 404/410) |
| `notify/dispatch.py` | Builds and sends alerts for every subscription; returns a report |
| `bot/bot.py`, `bot/texts.py` | Telegram conversation and its texts |
| `web/server.py` | FastAPI app: PWA, subscribe and unsubscribe, risk, locate, alert, daily scheduler |
| `web/static/` | `index.html`, `app.js`, `sw.js`, `manifest.webmanifest`, `style.css` |
| `web/gen_vapid.py` | Generates VAPID keys for `.env` |

## Design decisions

- **Mock first.** Every part works on `data/mock_risk.json` today. When `model/index.py` provides `compute_night`, the `auto` source switches to it, and no change is needed in the alert code.
- **Robust demo.** If the model throws an error, `auto` logs it and falls back to the mock, so the stage demo never shows a stack trace.
- **One alert rule** in `notify/rules.py`, shared by the bot, the server and the CLI.
- **Messages stay within 160 characters.** Tests check every district, language, appliance and label combination. Note: a real SMS in Cyrillic (UCS-2) holds only 70 characters per segment, so SMS 112 delivery would need a shorter RU/KZ variant.
- **Secrets only in `.env`** (bot token, VAPID private key, alert token). `.env` and `data/notify.db` are git-ignored.
- **Protected alert endpoint.** `POST /api/alert` needs the `X-Alert-Token` header. If no token is configured, the endpoint is disabled (HTTP 503). It does not trust "localhost", because behind ngrok every request looks local.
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
| `ALERT_TIME`, `ALERT_TZ` | Daily send time, default `18:00` `Asia/Almaty` |
| `PUBLIC_URL` | Public HTTPS address (ngrok); used in notification links |
| `NOTIFY_DB` | SQLite path, default `data/notify.db` |
