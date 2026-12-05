"""Web Push sending with VAPID (pywebpush)."""
import json
import logging

from pywebpush import WebPushException, webpush

from notify import config

log = logging.getLogger(__name__)

OK, GONE, ERROR = "ok", "gone", "error"


def send(subscription: dict, payload: dict) -> str:
    """Returns OK, GONE (subscription expired, delete it) or ERROR."""
    private_key = config.env("VAPID_PRIVATE_KEY")
    if not private_key:
        log.error("VAPID_PRIVATE_KEY is not set")
        return ERROR
    try:
        webpush(
            subscription_info=subscription,
            data=json.dumps(payload),
            vapid_private_key=private_key,
            vapid_claims={"sub": config.env("VAPID_SUBJECT", "mailto:team@example.org")},
            ttl=12 * 3600,
            timeout=10,
        )
        return OK
    except WebPushException as e:
        status = getattr(e.response, "status_code", None)
        if status in (404, 410):
            return GONE
        log.error("Push failed: HTTP %s %s", status, str(e)[:200])
        return ERROR
    except Exception as e:  # network errors, bad keys
        log.error("Push failed: %s", type(e).__name__)
        return ERROR
