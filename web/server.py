"""CO-Vision alert server: PWA for browser push, alert API, daily scheduler.

Run from the repo root:  uvicorn web.server:app --port 8000
"""
import asyncio
import logging
import secrets
from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional
from zoneinfo import ZoneInfo

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from notify import config, dispatch, districts, messages, push
from notify.risk import get_risk
from notify.rules import DEVICES
from notify.storage import Store

log = logging.getLogger("web.server")
STATIC = Path(__file__).resolve().parent / "static"
store = Store()


# Daily scheduled dispatch
def seconds_until(hhmm: str, tz: str, now: datetime = None) -> float:
    zone = ZoneInfo(tz)
    now = now.astimezone(zone) if now else datetime.now(zone)
    hour, minute = (int(x) for x in hhmm.split(":"))
    target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if target <= now:
        target += timedelta(days=1)
    return (target - now).total_seconds()


async def daily_loop():
    while True:
        when, tz = config.env("ALERT_TIME", "18:00"), config.env("ALERT_TZ", "Asia/Almaty")
        await asyncio.sleep(seconds_until(when, tz))
        try:
            report = await asyncio.to_thread(dispatch.run)
            log.info("Scheduled dispatch: %s", report)
        except Exception:
            log.exception("Scheduled dispatch failed")
        await asyncio.sleep(61)  # never fire twice in the same minute


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = None
    if config.env("ALERT_SCHEDULE", "on").lower() != "off":
        task = asyncio.create_task(daily_loop())
        log.info("Daily alerts at %s %s", config.env("ALERT_TIME", "18:00"), config.env("ALERT_TZ", "Asia/Almaty"))
    yield
    if task:
        task.cancel()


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


def _check_district(key: str) -> str:
    try:
        return districts.get(key).key
    except KeyError:
        raise HTTPException(400, f"Unknown district {key!r}")


def _check_device(device: str) -> str:
    if device not in DEVICES:
        raise HTTPException(400, f"Unknown device {device!r}")
    return device


# Pages
@app.get("/", include_in_schema=False)
def index():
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
def api_alert(body: AlertIn, x_alert_token: str = Header(default="")):
    """Dashboard "Send alert" button: alert Telegram and push subscribers."""
    expected = config.env("ALERT_API_TOKEN")
    if not expected:
        raise HTTPException(503, "ALERT_API_TOKEN is not configured on the server")
    if not secrets.compare_digest(x_alert_token.encode(), expected.encode()):
        raise HTTPException(401, "Bad or missing X-Alert-Token")
    district_list = [_check_district(body.district)] if body.district else None
    return dispatch.run(force=body.force, districts=district_list, store=store).as_dict()
