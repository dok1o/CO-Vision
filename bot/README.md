# Telegram bot

Users subscribe to CO alerts for a home: district, appliance, language (EN / RU / KZ). The "relative" mode watches the parents' home instead of your own.

## Run

The bot runs **inside the alert server**: set `TELEGRAM_BOT_TOKEN` (from @BotFather) in `.env` and start the server:

```bash
pip install -r requirements.txt
cp .env.example .env
uvicorn web.server:app --port 8000
```

For bot-only development, run `python -m bot.bot` and set `RUN_BOT=off` for the server. Two copies of the bot polling at once conflict.

## Commands

| Command | What it does |
|---|---|
| `/start` | Choose the language, then set up the first subscription |
| `/add` | Watch another home: yours (district from the list or 📍 location) or a relative's (with a short name like "Mom") |
| `/now` | Tonight's risk for every subscription |
| `/list` | Subscriptions; tap one to delete it |
| `/lang` | Change the language |
| `/stop` | Delete all subscriptions |

## How alerts reach the user

The user presses **Start** once. After that, alerts arrive on their own: every evening (checks from 18:00 to 23:00 Asia/Almaty, at most one alert per night), or when the dashboard's **Send alert** button is pressed. The user never needs to open the bot again.

Alert texts live in [`notify/messages.py`](../notify/messages.py) (≤ 160 characters); interface texts live in [`texts.py`](texts.py). Kazakh texts still need a native speaker's check.
