"""Send a Telegram message through the Bot API (used by the dispatcher)."""
import logging

import requests

from notify import config

log = logging.getLogger(__name__)


def send_message(chat_id: int, text: str, token: str = None) -> bool:
    token = token or config.env("TELEGRAM_BOT_TOKEN")
    if not token:
        log.error("TELEGRAM_BOT_TOKEN is not set")
        return False
    try:
        r = requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": chat_id, "text": text},
            timeout=10,
        )
    except requests.RequestException as e:
        log.error("Telegram send to %s failed: %s", chat_id, type(e).__name__)
        return False
    if not r.ok:
        log.error("Telegram send to %s failed: HTTP %s %s", chat_id, r.status_code, r.text[:200])
    return r.ok
