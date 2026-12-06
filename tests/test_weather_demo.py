from datetime import date
from unittest.mock import Mock

from fastapi.testclient import TestClient

from data.weather import district_points
from model import index, weather
from notify import telegram_api
from notify.storage import Store
from web import server


def test_offline_model_to_telegram_request(monkeypatch, tmp_path):
    """Replay the bundled snapshot through the two endpoints used by the map."""
    monkeypatch.setenv("RISK_SOURCE", "model")
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "rehearsal")
    monkeypatch.setenv("ALERT_API_TOKEN", "rehearsal")
    def no_network(*args, **kwargs):
        raise AssertionError("The offline rehearsal attempted an external weather request")
    from data import weather as inputs
    monkeypatch.setattr(inputs, "urlopen", no_network)
    monkeypatch.setattr(weather, "fetch_weather", lambda *a: inputs.request_weather(*a, offline=True))
    clock = Mock()
    clock.now.return_value.date.return_value = date(2026, 12, 5)
    monkeypatch.setattr(index, "datetime", type("Clock", (index.datetime,), {"now": clock.now}))
    monkeypatch.setattr(weather, "datetime", clock)
    store = Store(tmp_path / "rehearsal.db")
    monkeypatch.setattr(server, "store", store)
    store.add_tg(123, "Medeu", "open_chamber", "en")
    post = Mock(return_value=Mock(ok=True))
    monkeypatch.setattr(telegram_api.requests, "post", post)
    client = TestClient(server.app)
    assert client.get("/").status_code == 200
    for district in district_points():
        card = client.get("/api/risk", params={"district": district}).json()
        assert (card["district"], card["source"], card["ensemble"]["complete"]) == (district, "model", 31)
        assert card["hourly"]
    response = client.post("/api/alert", json={"district": "Medeu", "force": True},
                           headers={"Origin": "http://testserver", "X-Alert-Token": "rehearsal"})
    assert response.json()["telegram_sent"] == 1
    post.assert_called_once()
    payload = post.call_args.kwargs["json"]
    assert payload["chat_id"] == 123 and "Medeu" in payload["text"]
