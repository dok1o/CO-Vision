"""CO-Vision alert server: PWA for browser push, alert API, scheduler, Telegram bot.

Run from the repo root:  uvicorn web.server:app --port 8000

This one process does everything users need without opening any app:
- checks the forecast every evening (18:00-23:00, hourly) and alerts each
  subscription at most once per night (Telegram + browser push);
- runs the Telegram bot (subscriptions) when TELEGRAM_BOT_TOKEN is set.
"""
import asyncio
import logging
import secrets
from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from pathlib import Path
from typing import Literal, Optional
from zoneinfo import ZoneInfo

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from notify import config, dispatch, districts, messages, push, telegram_api
from notify.risk import get_risk
from notify.rules import DEVICES
from notify.storage import Store

log = logging.getLogger("web.server")
STATIC = Path(__file__).resolve().parent / "static"
DASHBOARD = Path(__file__).resolve().parent / "dashboard"
store = Store()


# Evening schedule: first check at ALERT_TIME, re-check until ALERT_RECHECK_UNTIL
def _minutes(hhmm: str) -> int:
    hour, minute = (int(x) for x in hhmm.split(":"))
    return hour * 60 + minute


def check_minutes(start: str, until: str, step: int) -> list:
    first, last = _minutes(start), max(_minutes(until), _minutes(start))
    return list(range(first, last + 1, max(step, 1)))


def seconds_to_next_check(now: datetime = None) -> float:
    zone = ZoneInfo(config.env("ALERT_TZ", "Asia/Almaty"))
    now = now.astimezone(zone) if now else datetime.now(zone)
    minutes = check_minutes(config.env("ALERT_TIME", "18:00"), config.env("ALERT_RECHECK_UNTIL", "23:00"),
                            int(config.env("ALERT_RECHECK_MINUTES", "60")))
    midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
    for day in (0, 1):
        for m in minutes:
            target = midnight + timedelta(days=day, minutes=m)
            if target > now:
                return (target - now).total_seconds()
    raise RuntimeError("no check time")


async def alert_loop():
    while True:
        await asyncio.sleep(seconds_to_next_check())
        try:
            report = await asyncio.to_thread(dispatch.run)
            log.info("Scheduled check: %s", report)
        except Exception:
            log.exception("Scheduled check failed")
        await asyncio.sleep(1)


async def start_bot():
    """Run the Telegram bot in this process, so one server is all we host."""
    token = config.env("TELEGRAM_BOT_TOKEN")
    if not token or config.env("RUN_BOT", "on").lower() == "off":
        log.info("Telegram bot not started (no token or RUN_BOT=off)")
        return None
    from bot.bot import build_app

    bot_app = build_app(token)
    await bot_app.initialize()
    await bot_app.start()
    await bot_app.updater.start_polling(drop_pending_updates=False)
    log.info("Telegram bot started")
    return bot_app


WARM_EVERY = timedelta(minutes=60)  # weather cache stays fresh for 2 h (data/weather.py)


async def warm_loop():
    """Keep the forecast cache warm so the dashboard never waits on a cold Open-Meteo fetch.

    A cold start sends eight parallel fetches and can take 20-30 s; one district at a time
    in the background keeps every /api/risk call on the cached path.
    """
    while True:
        for d in districts.all_districts():
            try:
                await asyncio.to_thread(get_risk, d.key, "open_chamber")
            except Exception:  # noqa: BLE001 - warming is best effort; requests still work
                log.warning("Cache warm-up failed for %s", d.key, exc_info=True)
        await asyncio.sleep(WARM_EVERY.total_seconds())


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not logging.getLogger().handlers:
        logging.basicConfig(level=logging.INFO, format="%(levelname)s:     %(name)s: %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)  # its log lines contain the bot token
    task = None
    if config.env("ALERT_SCHEDULE", "on").lower() != "off":
        task = asyncio.create_task(alert_loop())
        log.info("Alert checks %s-%s %s", config.env("ALERT_TIME", "18:00"),
                 config.env("ALERT_RECHECK_UNTIL", "23:00"), config.env("ALERT_TZ", "Asia/Almaty"))
    warm = None
    if config.env("RISK_SOURCE", "auto").lower() != "mock" and config.env("WARM_CACHE", "on").lower() != "off":
        warm = asyncio.create_task(warm_loop())
    bot_app = await start_bot()
    yield
    if bot_app:
        await bot_app.updater.stop()
        await bot_app.stop()
        await bot_app.shutdown()
    for t in (task, warm):
        if t:
            t.cancel()


app = FastAPI(title="CO-Vision alerts", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=STATIC), name="static")


# Request bodies
class PushKeys(BaseModel):
    p256dh: str
    auth: str


class PushSubscription(BaseModel):
    endpoint: str = Field(pattern=r"^https://")
    keys: PushKeys


class SubscribeIn(BaseModel):
    subscription: PushSubscription
    district: str
    device: str = "open_chamber"
    lang: str = "en"
    label: Optional[str] = Field(default=None, max_length=20)


class EndpointIn(BaseModel):
    endpoint: str


class AlertIn(BaseModel):
    district: Optional[str] = None
    force: bool = False


class TelegramTestIn(BaseModel):
    status: Literal["all_clear", "high_risk"]
    district: Optional[str] = None


def _check_district(key: str) -> str:
    try:
        return districts.get(key).key
    except KeyError:
        raise HTTPException(400, f"Unknown district {key!r}")


def _check_device(device: str) -> str:
    if device not in DEVICES:
        raise HTTPException(400, f"Unknown device {device!r}")
    return device


LOOPBACK = {"127.0.0.1", "::1", "localhost"}
PROXY_HEADERS = ("x-forwarded-for", "x-forwarded-host", "forwarded", "x-real-ip")


def _is_operator_laptop(request) -> bool:
    """True for the dashboard opened on the server machine itself (http://localhost:8000).

    ngrok also connects from localhost, but it always adds forwarding headers.
    """
    client = getattr(request, "client", None)
    if client is None or client.host not in LOOPBACK:
        return False
    return not any(h in request.headers for h in PROXY_HEADERS)


def _require_dashboard_origin(request: Request, token: str = "") -> None:
    """Accept alert controls only from this dashboard; the public address also needs the token.

    The Origin check stops other web pages from posting here, but any script can forge
    Origin, so requests through ngrok must also carry X-Alert-Token. The operator laptop
    (localhost, no proxy) sends with one click.
    """
    expected = config.env("ALERT_API_TOKEN")
    if not expected:
        raise HTTPException(503, "ALERT_API_TOKEN is not configured on the server")
    origin = request.headers.get("origin", "").rstrip("/")
    allowed = {config.public_url(), str(request.base_url).rstrip("/")}
    if not origin or origin not in allowed:
        raise HTTPException(403, "Dashboard controls are restricted to the same origin")
    # Demo default: the public address sends with one click too. Set ALERT_PUBLIC_TOKEN=on
    # to require X-Alert-Token through ngrok (anyone with the URL could otherwise send).
    public_needs_token = config.env("ALERT_PUBLIC_TOKEN", "off").lower() == "on"
    if public_needs_token and not _is_operator_laptop(request) and not secrets.compare_digest(token.encode(), expected.encode()):
        raise HTTPException(401, "Through the public address, send X-Alert-Token")


# Pages
@app.get("/alerts", include_in_schema=False)
def alerts_page():
    return FileResponse(STATIC / "index.html")


@app.get("/sw.js", include_in_schema=False)
def service_worker():
    # Served from the root so the worker controls the whole site.
    return FileResponse(STATIC / "sw.js", media_type="text/javascript", headers={"Cache-Control": "no-cache"})


@app.get("/manifest.webmanifest", include_in_schema=False)
def manifest():
    return FileResponse(STATIC / "manifest.webmanifest", media_type="application/manifest+json")


# API
@app.get("/health")
def health():
    return {"ok": True}


@app.get("/api/config")
def api_config():
    return {
        "vapid_public_key": config.env("VAPID_PUBLIC_KEY"),
        "districts": [{"key": d.key, "lat": d.lat, "lon": d.lon} for d in districts.all_districts()],
        "devices": list(DEVICES),
        "langs": list(messages.LANGS),
    }


@app.get("/api/locate")
def api_locate(lat: float, lon: float):
    d = districts.nearest(lat, lon)
    return {"district": d.key if d else None}


@app.get("/api/risk")
def api_risk(district: str, device: str = "open_chamber"):
    return get_risk(_check_district(district), _check_device(device))


@app.post("/api/subscribe")
def api_subscribe(body: SubscribeIn):
    district, device = _check_district(body.district), _check_device(body.device)
    lang = body.lang if body.lang in messages.LANGS else "en"
    label = (body.label or "").strip() or None
    store.add_push(body.subscription.model_dump(), district, device, lang, label)
    return {"ok": True, "district": district}


@app.post("/api/unsubscribe")
def api_unsubscribe(body: EndpointIn):
    return {"ok": True, "removed": store.remove_push(body.endpoint)}


@app.post("/api/test-push")
def api_test_push(body: EndpointIn):
    """Send tonight's alert to the caller's own subscription only."""
    sub = store.get_push(body.endpoint)
    if sub is None:
        raise HTTPException(404, "Subscription not found")
    risk = get_risk(sub["district"], sub["device"])
    result = push.send(sub["subscription"], dispatch.push_payload(risk, sub["lang"], sub["label"]))
    if result == push.GONE:
        store.remove_push(sub["endpoint"])
    return {"result": result}


@app.post("/api/alert")
def api_alert(body: AlertIn, request: Request, x_alert_token: str = Header(default="")):
    """Dashboard "Send alert" button: alert Telegram subscribers only."""
    _require_dashboard_origin(request, x_alert_token)
    district_list = [_check_district(body.district)] if body.district else None
    return dispatch.run(force=body.force, districts=district_list, store=store,
                        channels=("telegram",)).as_dict()


@app.post("/api/telegram-test")
def api_telegram_test(body: TelegramTestIn, request: Request, x_alert_token: str = Header(default="")):
    """Send one of two labelled demo statuses to Telegram, never browser push."""
    _require_dashboard_origin(request, x_alert_token)
    district = _check_district(body.district) if body.district else None
    message = "\n".join({
        "all_clear": [
            "🟢 CO-Vision · ALL CLEAR",
            "🧪 DEMO MESSAGE",
            "",
            "ENG · ALL CLEAR: no high weather-related CO risk tonight.",
            "",
            "РУС · Всё хорошо: высокий погодный риск CO не выявлен.",
            "",
            "ҚАЗ · Қауіп жоғары емес: CO бойынша жоғары ауа райы қаупі анықталмады.",
        ],
        "high_risk": [
            "🔴 CO-Vision · HIGH DANGER",
            "🧪 DEMO MESSAGE",
            "",
            "ENG · HIGH DANGER: ventilate the room and check your CO alarm.",
            "🆘 If anyone feels unwell, go outside and call 112.",
            "",
            "РУС · ВЫСОКАЯ ОПАСНОСТЬ: проветрите помещение и проверьте датчик CO.",
            "🆘 При плохом самочувствии выйдите на улицу и звоните 112.",
            "",
            "ҚАЗ · ЖОҒАРЫ ҚАУІП: бөлмені желдетіп, CO датчигін тексеріңіз.",
            "🆘 Жағдай нашарласа, сыртқа шығып, 112-ге қоңырау шалыңыз.",
        ],
    }[body.status])
    chat_ids = {
        sub["chat_id"] for sub in store.list_tg()
        if district is None or sub["district"].lower() == district.lower()
    }
    sent = sum(1 for chat_id in chat_ids if telegram_api.send_message(chat_id, message))
    return {"telegram_sent": sent, "skipped": max(0, len(chat_ids) - sent), "errors": len(chat_ids) - sent}


# Dashboard at "/". Mounted last so every API and page route above takes precedence.
app.mount("/", StaticFiles(directory=DASHBOARD, html=True), name="dashboard")
