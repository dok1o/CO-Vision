import itertools

import pytest

from notify import districts, messages, push
from notify.dispatch import run
from notify.risk import get_risk, validate
from notify.rules import DEVICES, should_alert
from notify.storage import Store

SUB = {"endpoint": "https://push.example/abc", "keys": {"p256dh": "k", "auth": "a"}}


# Messages
@pytest.mark.parametrize("district,device,lang", list(itertools.product(districts.keys(), DEVICES, messages.LANGS)))
def test_message_fits_sms_with_longest_label(district, device, lang):
    risk = get_risk(district, device)
    for label in (None, "Mom", "x" * 20):
        text = messages.body(risk, lang, label)
        assert len(text) <= messages.MAX_LEN, text
        assert districts.get(district).name(lang) in text


def test_red_message_has_window_and_confidence():
    text = messages.body(get_risk("Nauryzbay", "stove"), "en")
    assert "22:00-05:00" in text and "76%" in text


def test_label_is_prefixed():
    assert messages.body(get_risk("Nauryzbay", "stove"), "ru", "Мама").startswith("Мама: ")


@pytest.mark.parametrize("lang", messages.LANGS)
def test_manual_alert_without_ensemble(lang):
    risk = dict(get_risk("Nauryzbay", "stove"), confidence=None)
    text = messages.body(risk, lang)
    assert "%" not in text and "22:00-05:00" in text


# Rules and risk
def test_alert_rule():
    assert should_alert({"level": "red", "confidence": 0.76})
    assert not should_alert({"level": "red", "confidence": 0.52})
    assert not should_alert({"level": "yellow", "confidence": 0.9})
    assert not should_alert({"level": "red", "confidence": None})
    assert not should_alert({"level": "red", "confidence": 1, "weather_expired": True})


def test_closed_chamber_lowers_risk():
    assert get_risk("Nauryzbay", "stove")["level"] == "red"
    closed = get_risk("Nauryzbay", "closed_chamber")
    assert closed["level"] == "green" and closed["window"] is None


def test_validate_rejects_broken_contract():
    with pytest.raises(ValueError):
        validate({"district": "Almaly"})


def test_unknown_device_rejected():
    with pytest.raises(ValueError):
        get_risk("Almaly", "fireplace")


# Districts
def test_nearest_district():
    assert districts.nearest(43.19, 76.80).key == "Nauryzbay"
    assert districts.nearest(51.17, 71.45) is None  # Astana


# Storage
def test_storage_roundtrip(tmp_path):
    s = Store(tmp_path / "s.db")
    sid = s.add_tg(1, "Medeu", "stove", "en", "Mom")
    s.set_lang(1, "kk")
    assert s.get_lang(1) == "kk" and s.list_tg(1)[0]["lang"] == "kk"
    s.add_push(SUB, "Medeu", "stove", "en")
    s.add_push(SUB, "Almaly", "stove", "ru")  # upsert by endpoint
    assert len(s.list_push()) == 1 and s.list_push()[0]["district"] == "Almaly"
    assert s.remove_tg(1, sid) == 1 and s.remove_push(SUB["endpoint"]) == 1


# Dispatch
def _store(tmp_path):
    s = Store(tmp_path / "d.db")
    s.add_tg(1, "Nauryzbay", "stove", "en")       # red, 76% -> alert
    s.add_tg(2, "Bostandyk", "stove", "ru")       # red, 52% -> skipped by rule
    s.add_tg(3, "Almaly", "stove", "kk")          # green -> skipped
    s.add_push(SUB, "Nauryzbay", "open_chamber", "en", "Mom")
    return s


def test_dispatch_applies_rule(tmp_path):
    sent, pushed = [], []
    report = run(store=_store(tmp_path), tg_send=lambda c, t: sent.append(c) or True,
                 push_send=lambda s, p: pushed.append(p) or push.OK)
    assert sent == [1] and len(pushed) == 1
    assert pushed[0]["body"].startswith("Mom: ")
    assert report.skipped == 2 and report.errors == 0


def test_dispatch_force_one_district(tmp_path):
    sent = []
    report = run(force=True, districts=["Bostandyk"], store=_store(tmp_path),
                 tg_send=lambda c, t: sent.append(c) or True, push_send=lambda s, p: push.OK)
    assert sent == [2] and report.push_sent == 0


def test_dispatch_can_send_telegram_only(tmp_path):
    sent, pushed = [], []
    report = run(force=True, store=_store(tmp_path), channels=("telegram",),
                 tg_send=lambda c, t: sent.append(c) or True,
                 push_send=lambda s, p: pushed.append(p) or push.OK)
    assert sent == [1, 2, 3] and pushed == []
    assert report.telegram_sent == 3 and report.push_sent == 0


def test_dispatch_removes_expired_push(tmp_path):
    s = _store(tmp_path)
    report = run(store=s, tg_send=lambda c, t: True, push_send=lambda sub, p: push.GONE)
    assert report.removed == 1 and s.list_push() == []


def test_scheduled_alert_once_per_night(tmp_path):
    from datetime import datetime
    from zoneinfo import ZoneInfo
    s, sent = _store(tmp_path), []
    tg = lambda c, t: sent.append(c) or True
    at = lambda h, d=6: datetime(2026, 12, d, h, 0, tzinfo=ZoneInfo("Asia/Almaty"))
    run(store=s, tg_send=tg, push_send=lambda sub, p: push.OK, now=at(18))
    run(store=s, tg_send=tg, push_send=lambda sub, p: push.OK, now=at(19))      # re-check: no repeat
    run(force=True, store=s, tg_send=tg, push_send=lambda sub, p: push.OK)      # demo send always goes
    run(store=s, tg_send=tg, push_send=lambda sub, p: push.OK, now=at(18, 7))   # next night: again
    assert sent == [1, 1, 2, 3, 1]


def test_night_key_after_midnight_belongs_to_evening():
    from datetime import datetime
    from zoneinfo import ZoneInfo
    from notify.dispatch import night_key
    tz = ZoneInfo("Asia/Almaty")
    assert night_key(datetime(2026, 12, 7, 2, 0, tzinfo=tz)) == "2026-12-06"
    assert night_key(datetime(2026, 12, 6, 18, 0, tzinfo=tz)) == "2026-12-06"


def test_model_empty_window_keeps_model_source(monkeypatch):
    card = dict(get_risk("Medeu", "stove"), level="green", window=[])
    monkeypatch.setenv("RISK_SOURCE", "auto")
    monkeypatch.setattr("notify.risk._from_model", lambda d, dev: card)
    risk = get_risk("Medeu", "stove")
    assert risk["source"] == "model" and risk["window"] is None


def test_window_ignores_timezone_offset():
    from notify import messages
    risk = {"window": ["2026-12-06T22:00+05:00", "2026-12-07T06:00+05:00"]}
    assert messages._window(risk) == "22:00-06:00"


@pytest.mark.parametrize("lang", ["en", "ru", "kk"])
@pytest.mark.parametrize("level", ["red", "yellow", "green"])
def test_telegram_card_is_multiline_with_emoji(lang, level):
    from notify import messages
    risk = {"district": "Medeu", "level": level, "confidence": 0.74,
            "window": ["2026-12-06T22:00+05:00", "2026-12-07T06:00+05:00"] if level == "red" else None}
    text = messages.telegram(risk, lang, "Mom")
    lines = text.split("\n")
    assert lines[0].startswith({"red": "🔴", "yellow": "🟡", "green": "🟢"}[level])
    assert "" in lines and any(line.startswith("• ") for line in lines) and "🏠 Mom" in text
    if level == "red":
        assert "22:00–06:00" in text and "74%" in text and "🆘" in text
