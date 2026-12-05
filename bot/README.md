# Telegram bot

Users subscribe to CO alerts for a home: district, appliance, language (EN / RU / KZ). The "relative" mode watches the parents' home instead of your own.

## Run

```bash
pip install -r requirements.txt
cp .env.example .env            # set TELEGRAM_BOT_TOKEN (from @BotFather)
python -m bot.bot               # from the repo root
```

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

This process only handles the conversation. Alerts (daily at 18:00 Asia/Almaty, or the dashboard's **Send alert** button) are sent by the alert server [`web/server.py`](../web/server.py) through the Bot API, so **run the server too**. Both processes share `data/notify.db`.

Alert texts live in [`notify/messages.py`](../notify/messages.py) (≤ 160 characters); interface texts live in [`texts.py`](texts.py). Kazakh texts still need a native speaker's check.
