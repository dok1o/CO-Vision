from datetime import datetime
from zoneinfo import ZoneInfo

from fastapi.testclient import TestClient

from notify import push
from web import server

client = TestClient(server.app)
SUB = {"endpoint": "https://push.example/xyz", "keys": {"p256dh": "k", "auth": "a"}}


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


def test_alert_requires_token(monkeypatch):
    assert client.post("/api/alert", json={}).status_code == 401
    calls = []
    monkeypatch.setattr(server.dispatch, "run", lambda **kw: calls.append(kw) or server.dispatch.Report(telegram_sent=1))
    r = client.post("/api/alert", json={"district": "nauryzbay", "force": True}, headers={"X-Alert-Token": "test-token"})
    assert r.status_code == 200 and r.json()["telegram_sent"] == 1
    assert calls[0]["districts"] == ["Nauryzbay"] and calls[0]["force"] is True
    assert calls[0]["channels"] == ("telegram",)


def test_alert_disabled_without_token(monkeypatch):
    monkeypatch.setenv("ALERT_API_TOKEN", "")
    assert client.post("/api/alert", json={}, headers={"X-Alert-Token": ""}).status_code == 503


def test_telegram_test_sends_selected_status_once_per_chat(monkeypatch):
    server.store.add_tg(101, "Nauryzbay", "stove", "en")
    server.store.add_tg(101, "Nauryzbay", "open_chamber", "en")
    server.store.add_tg(202, "Medeu", "stove", "en")
    sent = []
    monkeypatch.setattr(server.telegram_api, "send_message", lambda chat_id, message: sent.append((chat_id, message)) or True)
    response = client.post(
        "/api/telegram-test",
        json={"status": "high_risk", "district": "nauryzbay"},
        headers={"X-Alert-Token": "test-token"},
    )
    assert response.status_code == 200
    assert response.json() == {"telegram_sent": 1, "skipped": 0, "errors": 0}
    assert sent[0][0] == 101
    assert "HIGH DANGER" in sent[0][1] and "ВЫСОКАЯ ОПАСНОСТЬ" in sent[0][1]


def test_telegram_test_requires_token_and_valid_status():
    assert client.post("/api/telegram-test", json={"status": "all_clear"}).status_code == 401
    assert client.post("/api/telegram-test", json={"status": "custom"}, headers={"X-Alert-Token": "test-token"}).status_code == 422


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


def test_operator_laptop_needs_no_token_but_ngrok_does():
    from types import SimpleNamespace

    def req(host, headers=None):
        return SimpleNamespace(client=SimpleNamespace(host=host), headers=headers or {})

    assert server._is_operator_laptop(req("127.0.0.1"))
    assert server._is_operator_laptop(req("::1"))
    # ngrok connects from localhost too, but always adds forwarding headers.
    assert not server._is_operator_laptop(req("127.0.0.1", {"x-forwarded-for": "203.0.113.5"}))
    assert not server._is_operator_laptop(req("192.168.1.20"))
    assert not server._is_operator_laptop(None)
