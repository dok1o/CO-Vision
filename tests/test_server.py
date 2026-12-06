from datetime import datetime
from zoneinfo import ZoneInfo

from fastapi.testclient import TestClient

from notify import push
from web import server

client = TestClient(server.app)
SUB = {"endpoint": "https://push.example/xyz", "keys": {"p256dh": "k", "auth": "a"}}
ORIGIN = {"Origin": "http://testserver", "X-Alert-Token": "test-token"}  # TestClient is not loopback


def test_pages_served():
    assert "leaflet" in client.get("/").text.lower()  # dashboard
    assert "/static/app.js" in client.get("/alerts").text  # push page
    sw = client.get("/sw.js")
    assert sw.status_code == 200 and "javascript" in sw.headers["content-type"]
    assert client.get("/manifest.webmanifest").status_code == 200


def test_config_and_locate_and_risk():
    assert client.get("/api/config").json()["vapid_public_key"] == "test-public"
    assert client.get("/api/locate", params={"lat": 43.19, "lon": 76.80}).json() == {"district": "Nauryzbay"}
    assert client.get("/api/risk", params={"district": "nauryzbay"}).json()["level"] == "red"
    assert client.get("/api/risk", params={"district": "Nowhere"}).status_code == 400


def test_subscribe_validates_input():
    bad = client.post("/api/subscribe", json={"subscription": {**SUB, "endpoint": "http://x"}, "district": "Medeu"})
    assert bad.status_code == 422
    ok = client.post("/api/subscribe", json={"subscription": SUB, "district": "Medeu", "lang": "xx"})
    assert ok.status_code == 200
    assert server.store.get_push(SUB["endpoint"])["lang"] == "en"
    assert client.post("/api/unsubscribe", json={"endpoint": SUB["endpoint"]}).json()["removed"] == 1


def test_alert_requires_same_origin(monkeypatch):
    assert client.post("/api/alert", json={}).status_code == 403
    calls = []
    monkeypatch.setattr(server.dispatch, "run", lambda **kw: calls.append(kw) or server.dispatch.Report(telegram_sent=1))
    r = client.post("/api/alert", json={"district": "nauryzbay", "force": True}, headers=ORIGIN)
    assert r.status_code == 200 and r.json()["telegram_sent"] == 1
    assert calls[0]["districts"] == ["Nauryzbay"] and calls[0]["force"] is True
    assert calls[0]["channels"] == ("telegram",)


def test_alert_disabled_without_token(monkeypatch):
    monkeypatch.setenv("ALERT_API_TOKEN", "")
    assert client.post("/api/alert", json={}, headers=ORIGIN).status_code == 503


def test_telegram_test_sends_selected_status_once_per_chat(monkeypatch):
    server.store.add_tg(101, "Nauryzbay", "stove", "en")
    server.store.add_tg(101, "Nauryzbay", "open_chamber", "en")
    server.store.add_tg(202, "Medeu", "stove", "en")
    sent = []
    monkeypatch.setattr(server.telegram_api, "send_message", lambda chat_id, message: sent.append((chat_id, message)) or True)
    response = client.post(
        "/api/telegram-test",
        json={"status": "high_risk", "district": "nauryzbay"},
        headers=ORIGIN,
    )
    assert response.status_code == 200
    assert response.json() == {"telegram_sent": 1, "skipped": 0, "errors": 0}
    assert sent[0][0] == 101
    assert "HIGH DANGER" in sent[0][1] and "ВЫСОКАЯ ОПАСНОСТЬ" in sent[0][1]


def test_telegram_test_requires_same_origin_and_valid_status():
    assert client.post("/api/telegram-test", json={"status": "all_clear"}).status_code == 403
    assert client.post("/api/telegram-test", json={"status": "custom"}, headers=ORIGIN).status_code == 422


def test_test_push_only_to_own_subscription(monkeypatch):
    client.post("/api/subscribe", json={"subscription": SUB, "district": "Nauryzbay"})
    sent = []
    monkeypatch.setattr(server.push, "send", lambda sub, payload: sent.append(sub["endpoint"]) or push.OK)
    assert client.post("/api/test-push", json={"endpoint": SUB["endpoint"]}).json() == {"result": "ok"}
    assert sent == [SUB["endpoint"]]
    assert client.post("/api/test-push", json={"endpoint": "https://other"}).status_code == 404


def test_evening_checks_every_hour_until_23():
    tz = ZoneInfo("Asia/Almaty")
    assert server.seconds_to_next_check(datetime(2026, 12, 6, 17, 0, tzinfo=tz)) == 3600
    assert server.seconds_to_next_check(datetime(2026, 12, 6, 18, 30, tzinfo=tz)) == 1800  # 19:00
    assert server.seconds_to_next_check(datetime(2026, 12, 6, 23, 30, tzinfo=tz)) == 18.5 * 3600  # 18:00 next day


def test_warm_loop_fetches_every_district_and_survives_errors(monkeypatch):
    import asyncio

    import pytest

    seen = []

    def fake_get_risk(district, device):
        seen.append(district)
        if district == "Almaly":
            raise OSError("Open-Meteo down")

    async def stop(_seconds):
        raise asyncio.CancelledError

    monkeypatch.setattr(server, "get_risk", fake_get_risk)
    monkeypatch.setattr(server.asyncio, "sleep", stop)
    with pytest.raises(asyncio.CancelledError):
        asyncio.run(server.warm_loop())
    assert len(seen) == 8 and "Zhetysu" in seen


def test_dashboard_controls_require_configured_origin():
    from types import SimpleNamespace

    allowed = SimpleNamespace(headers={"origin": "http://testserver"}, base_url="http://testserver/")
    server._require_dashboard_origin(allowed, "test-token")

    denied = SimpleNamespace(headers={"origin": "https://other.example"}, base_url="http://testserver/")
    try:
        server._require_dashboard_origin(denied)
        assert False, "foreign origin must be rejected"
    except Exception as error:
        assert error.status_code == 403


def test_public_address_needs_token_only_when_enabled(monkeypatch):
    from types import SimpleNamespace

    import pytest
    from fastapi import HTTPException

    def req(host, extra=None):
        headers = {"origin": "http://localhost:8000", **(extra or {})}
        return SimpleNamespace(client=SimpleNamespace(host=host), headers=headers, base_url="http://localhost:8000/")

    proxied = {"x-forwarded-for": "203.0.113.5"}
    server._require_dashboard_origin(req("127.0.0.1", proxied))  # demo default: one click via ngrok too
    monkeypatch.setenv("ALERT_PUBLIC_TOKEN", "on")
    server._require_dashboard_origin(req("127.0.0.1"))  # operator laptop: never a token
    with pytest.raises(HTTPException) as e:  # ngrok: loopback + forwarding header, forged Origin
        server._require_dashboard_origin(req("127.0.0.1", {"x-forwarded-for": "203.0.113.5"}))
    assert e.value.status_code == 401
    server._require_dashboard_origin(req("127.0.0.1", {"x-forwarded-for": "203.0.113.5"}), "test-token")
