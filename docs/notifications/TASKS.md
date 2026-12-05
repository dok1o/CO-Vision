# Role 5 — Alerts: Telegram and browser

Owner: team member 5. Folders: `bot/`, `web/`, shared code in `notify/`.

**Goal:** make sure a warning actually reaches a person: in a Telegram message and as a system notification in the browser.

## Definition of done

Pressing **Send alert** in the dashboard delivers, within a couple of seconds:

- a Telegram message to the phone on stage, **and**
- a browser push notification on the laptop **and** on a second phone.

## Schedule

| Time | Task | Status |
|---|---|---|
| 17:00–19:00 | Telegram bot: subscription "district + appliance + language"; send a message built from `mock_risk.json` | done (v1) |
| 19:00–20:00 | Message templates ≤ 160 characters in English, Russian and Kazakh (**Kazakh must be checked by a native speaker**); "for a relative" mode that subscribes the parents' home | done (v1); Kazakh check pending |
| 20:00–21:30 | Connect to the real `compute_night`; scheduled send at 18:00 only when the night is red **and** confidence ≥ 60%; manual send for the demo and for the dashboard button | done on our side (auto-switches when `model/index.py` exists) |
| 21:30–23:00 | Browser push: a small PWA (`index.html` + service worker) on FastAPI with `pywebpush` and VAPID keys. Geolocation picks the district, one button picks the appliance, the server stores the subscription, and an alert at 18:00 or on **Send alert** reaches every subscribed device even with the tab closed | done (v1) |
| 23:00–00:30 | With the modeler: sensitivity check (each weight ±20%) → `model/sensitivity.json` | todo |
| 00:30–02:30 | End-to-end test: weather → index → dashboard → button → phone message → LED; record the screen as a backup video | todo |
| 06:30–08:30 | Repeat the end-to-end test on the fresh forecast; charge the hardware and the phone | todo |

## Autonomous alerts

Users subscribe once and never open the app again. The server checks the forecast from 18:00 to 23:00 every hour and alerts each subscription at most once per night. One process (`uvicorn web.server:app`) runs the alerts and the bot. It must run 24/7: see [web/README.md](../../web/README.md#run-247).

## Conditions for the demo

- **HTTPS is required for push.** `localhost` works for testing. For the demo, use free HTTPS hosting or a tunnel (`ngrok http 8000`).
- **iPhone** shows web push only when the site is added to the Home Screen (iOS 16.4+). Chrome, Edge and Firefox work on Android, Windows and macOS.
- Allow notifications in the browser settings **before** the defence and test once at the venue.
- **Fallback:** if push fails, show the same alert in the Telegram bot. Push is the additional channel.
- **Alert-fatigue rule:** scheduled alerts go out only for red nights with confidence ≥ 60%. A manual demo send (`force`) bypasses the rule.
- Everything the jury sees (bot, page, messages) is in English. Russian and Kazakh show how real deployment would work.

## Interfaces with other roles

| Role | What we need / give | Where |
|---|---|---|
| 2. Modeler | `compute_night(district, device) -> dict` following the contract | [docs/CONTRACT.md](../CONTRACT.md) |
| 4. Dashboard | The **Send alert** button calls `POST /api/alert` | [docs/CONTRACT.md](../CONTRACT.md#alert-api) |
| Everyone | `data/districts.csv` with the 8 district points | built-in fallback in `notify/districts.py` |
| Hardware | The LED at the end of the chain *(to be agreed)* | — |
