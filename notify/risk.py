"""Single entry point for the nightly risk object (see docs/CONTRACT.md).

RISK_SOURCE=auto  -> model.index.compute_night, falling back to the mock on any error
RISK_SOURCE=model -> model only (errors propagate)
RISK_SOURCE=mock  -> data/mock_risk.json only
"""
import json
import logging

from notify import config, districts
from notify.rules import DEVICES, LEVELS, level_for

log = logging.getLogger(__name__)

REQUIRED = ("district", "device", "night_index", "level", "window", "confidence", "factors")

# Appliance coefficients from the risk model v0; used only to adapt the mock.
_MOCK_DEVICE_COEF = {"stove": 1.0, "open_chamber": 1.0, "closed_chamber": 0.4}


def validate(risk: dict) -> dict:
    missing = [k for k in REQUIRED if k not in risk]
    if missing:
        raise ValueError(f"Risk object is missing fields: {missing}")
    if risk["level"] not in LEVELS:
        raise ValueError(f"Bad level: {risk['level']!r}")
    if risk["window"] == []:  # the model returns [] when there is no red hour
        risk = {**risk, "window": None}
    window = risk["window"]
    if window is not None and len(window) != 2:
        raise ValueError(f"Bad window: {window!r}")
    return risk


def _from_mock(district: str, device: str) -> dict:
    with open(config.mock_risk_path(), encoding="utf-8") as f:
        records = json.load(f)["districts"]
    for rec in records:
        if rec["district"].lower() == district.lower():
            risk = dict(rec)
            break
    else:
        raise KeyError(f"No mock risk for district {district!r}")
    coef = _MOCK_DEVICE_COEF[device]
    risk["device"] = device
    risk["night_index"] = round(rec["night_index"] * coef)
    risk["level"] = level_for(risk["night_index"])
    if risk["level"] != "red":
        risk["window"] = None
    return risk


def _from_model(district: str, device: str) -> dict:
    from model.index import compute_night  # provided by the modeler (role 2)

    return compute_night(district, device)


def get_risk(district: str, device: str = "open_chamber") -> dict:
    if device not in DEVICES:
        raise ValueError(f"Unknown device: {device!r}; use one of {DEVICES}")
    district = districts.get(district).key
    source = config.env("RISK_SOURCE", "auto").lower()

    if source == "mock":
        return {**validate(_from_mock(district, device)), "source": "mock"}
    if source == "model":
        return {**validate(_from_model(district, device)), "source": "model"}
    try:
        return {**validate(_from_model(district, device)), "source": "model"}
    except ModuleNotFoundError as e:
        if e.name not in ("model", "model.index"):  # model exists but a dependency is missing
            log.exception("model import failed for %s/%s; using mock", district, device)
        # otherwise the model is not written yet: the mock is the expected source
    except Exception:  # keep the demo alive if the model breaks
        log.exception("compute_night failed for %s/%s; using mock", district, device)
    return {**validate(_from_mock(district, device)), "source": "mock"}
