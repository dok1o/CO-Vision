"""Send alerts to every subscription (Telegram + browser push).

CLI (same as the dashboard's Send alert button):
    python -m notify.dispatch                       # scheduled mode: alert rule, once per night
    python -m notify.dispatch --force --district Nauryzbay
"""
import argparse
import json
import logging
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from notify import config, messages, push, telegram_api
from notify.risk import get_risk
from notify.rules import should_alert
from notify.storage import Store

log = logging.getLogger(__name__)


@dataclass
class Report:
    telegram_sent: int = 0
    push_sent: int = 0
    skipped: int = 0
    errors: int = 0
    removed: int = 0

    def as_dict(self) -> dict:
        return asdict(self)


def push_payload(risk: dict, lang: str, label: str = None) -> dict:
    return {
        "title": messages.title(risk, lang),
        "body": messages.body(risk, lang, label),
        "level": risk["level"],
        "tag": f"co-{risk['district']}",
        "url": f"{config.public_url()}/alerts?district={risk['district']}",
    }


def night_key(now: datetime = None) -> str:
    """The evening date a night belongs to: 02:00 on Dec 7 is the night of Dec 6."""
    tz = ZoneInfo(config.env("ALERT_TZ", "Asia/Almaty"))
    now = now.astimezone(tz) if now else datetime.now(tz)
    return (now - timedelta(hours=12)).date().isoformat()


def run(force=False, districts=None, store=None, risk_fn=get_risk,
        tg_send=telegram_api.send_message, push_send=push.send, now=None,
        channels=("telegram", "push")) -> Report:
    """Alert every subscription whose night passes the rule (or all of them with force).

    Scheduled mode (force=False) sends each subscription at most one alert per night,
    so it is safe to re-check the forecast every hour.
    districts: optional list of district keys to limit the alert to.
    channels: delivery channels to use. The dashboard API passes Telegram only.
    """
    store = store or Store()
    night = night_key(now)
    wanted = {d.lower() for d in districts} if districts else None
    cache = {}
    report = Report()

    def risk_for(district, device):
        key = (district, device)
        if key not in cache:
            cache[key] = risk_fn(district, device)
        return cache[key]

    def selected(sub):
        if wanted is not None and sub["district"].lower() not in wanted:
            return None
        try:
            risk = risk_for(sub["district"], sub["device"])
        except Exception:
            log.exception("No risk for %s/%s", sub["district"], sub["device"])
            report.errors += 1
            return None
        if not force and not should_alert(risk):
            report.skipped += 1
            return None
        return risk

    def already_sent(channel, target):
        if not force and store.was_sent(channel, target, night):
            report.skipped += 1
            return True
        return False

    def mark(channel, target):
        if not force:  # demo sends must not block tonight's real alert
            store.mark_sent(channel, target, night)

    if "telegram" in channels:
        for sub in store.list_tg():
            if already_sent("tg", sub["id"]):
                continue
            risk = selected(sub)
            if risk is None:
                continue
            if tg_send(sub["chat_id"], messages.telegram(risk, sub["lang"], sub["label"])):
                report.telegram_sent += 1
                mark("tg", sub["id"])
            else:
                report.errors += 1

    if "push" in channels:
        for sub in store.list_push():
            if already_sent("push", sub["endpoint"]):
                continue
            risk = selected(sub)
            if risk is None:
                continue
            result = push_send(sub["subscription"], push_payload(risk, sub["lang"], sub["label"]))
            if result == push.OK:
                report.push_sent += 1
                mark("push", sub["endpoint"])
            elif result == push.GONE:
                store.remove_push(sub["endpoint"])
                report.removed += 1
            else:
                report.errors += 1

    log.info("Dispatch (force=%s, districts=%s): %s", force, districts, report)
    return report


def main(argv=None):
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    p = argparse.ArgumentParser(description="Send CO alerts to all subscribers.")
    p.add_argument("--force", action="store_true", help="send even if the alert rule says no (demo)")
    p.add_argument("--district", action="append", help="limit to this district (repeatable)")
    args = p.parse_args(argv)
    print(json.dumps(run(force=args.force, districts=args.district).as_dict()))


if __name__ == "__main__":
    main()
