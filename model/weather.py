"""Open-Meteo adapter used by the model until team weather services are available."""
import argparse
import csv
import gzip
import hashlib
import json
import os
import tempfile
import zipfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from .index import (ALMATY, DEVICES, RED, Hour, MissingWeather, agreement, alert_eligible,
                    epoch, index_points, night_features, summarise)

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ("temperature_2m", "temperature_850hPa", "relative_humidity_2m",
          "wind_speed_10m", "wind_gusts_10m", "weather_code")
ENSEMBLE_SIZE = 31
ENDPOINTS = {
    "forecast": ("https://api.open-meteo.com/v1/forecast", "best_match"),
    "ensemble": ("https://ensemble-api.open-meteo.com/v1/ensemble", "gfs_seamless"),
    "archive": ("https://archive-api.open-meteo.com/v1/archive", "era5"),
}


def district_points():
    path = ROOT / "data/districts.csv"
    if not path.exists():
        path = ROOT / "model/data/districts.csv"
    with path.open(encoding="utf-8-sig", newline="") as f:
        return {r["district"]: (float(r["lat"]), float(r["lon"])) for r in csv.DictReader(f)}


def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        name = f.name
        try:
            f.write(data)
        except BaseException:
            f.close()
            os.unlink(name)
            raise
    try:
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def save_json(path, obj):
    atomic_write(path, (json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode())


def request_weather(kind, point, start, end):
    endpoint, model = ENDPOINTS[kind]
    fields = [f for f in FIELDS if kind != "archive" or f != "temperature_850hPa"]
    params = dict(latitude=point[0], longitude=point[1], hourly=",".join(fields), models=model,
                  start_date=start.isoformat(), end_date=end.isoformat(), timezone="GMT",
                  timeformat="unixtime", wind_speed_unit="ms")
    url = endpoint + "?" + urlencode(params)
    key = hashlib.sha256(url.encode()).hexdigest()
    pilot_archive = ROOT / "model/data/pilot_era5.zip"
    if kind == "archive" and pilot_archive.is_file():
        with zipfile.ZipFile(pilot_archive) as snapshot:
            member = key + ".json.gz"
            if member in snapshot.namelist():
                return json.loads(gzip.decompress(snapshot.read(member)))
    cache = ROOT / ".model-cache" / (key + ".json.gz")
    now = datetime.now(timezone.utc)
    if cache.is_file():
        try:
            payload = json.loads(gzip.decompress(cache.read_bytes()))
            age = now - datetime.fromisoformat(payload["retrieved_utc"])
            if kind == "archive" or timedelta(0) <= age < timedelta(hours=2):
                return payload
        except (OSError, EOFError, KeyError, ValueError):
            pass
    req = Request(url, headers={"User-Agent": "CO-Vision/0.1 (AIH Almaty student project)"})
    try:
        with urlopen(req, timeout=35) as response:
            data = json.load(response)
    except HTTPError as exc:
        raise OSError(f"Open-Meteo {kind}: HTTP {exc.code}: {exc.read(500).decode(errors='replace')}") from exc
    units = data["hourly_units"]
    for field, unit in (("wind_gusts_10m", "m/s"), ("wind_speed_10m", "m/s"), ("temperature_2m", "°C")):
        if units.get(field) != unit:
            raise ValueError(f"Unexpected {field} unit: {units.get(field)}")
    payload = dict(url=url, retrieved_utc=now.isoformat(timespec="seconds"), data=data)
    atomic_write(cache, gzip.compress(json.dumps(payload, separators=(",", ":")).encode()))
    return payload


def hourly_series(payload, suffix=""):
    hourly = payload["data"]["hourly"]
    times = hourly["time"]
    cols = [hourly.get(var + suffix, [None] * len(times)) for var in FIELDS]
    if any(len(col) != len(times) for col in cols) or len(times) != len(set(times)):
        raise ValueError("Invalid Open-Meteo hourly time axis")
    return {t: Hour(*row) for t, row in zip(times, zip(*cols))}


def archive_weather(point, first_night, last_night):
    # UTC dates padded for three full local days of inputs and the following morning.
    data = request_weather("archive", point, first_night - timedelta(days=4), last_night + timedelta(days=1))
    return hourly_series(data), data["url"]


def forecast_card(district, point, night, device):
    today = datetime.now(ALMATY).date()
    if night not in (today, today + timedelta(days=1)):
        raise ValueError("Choose tonight or tomorrow night for the live forecast")
    det = request_weather("forecast", point, today - timedelta(days=4), today + timedelta(days=2))
    series = hourly_series(det)
    forecast = summarise(night_features(series, night, device), device)
    red, complete = 0, 0
    ensemble_error = None
    ensemble_url = None
    ensemble_time = None
    try:
        ens = request_weather("ensemble", point, today - timedelta(days=1), today + timedelta(days=2))
        ensemble_url, ensemble_time = ens["url"], ens["retrieved_utc"]
        # All members share the deterministic temperature history before local midnight.
        # From midnight onward every field, including the control run, is member-specific.
        cutoff = epoch(today, 0, ALMATY)
        shared = {t: row for t, row in series.items() if t < cutoff}
        for member in range(ENSEMBLE_SIZE):
            suffix = "" if member == 0 else f"_member{member:02d}"
            member_series = shared.copy()
            member_series.update((t, row) for t, row in hourly_series(ens, suffix).items() if t >= cutoff)
            try:
                profile = night_features(member_series, night, device)
            except MissingWeather:
                continue
            complete += 1
            red += max(index_points(f, device) for _, f in profile) >= RED
    except (OSError, URLError, ValueError) as exc:
        ensemble_error = str(exc)
    confidence = agreement(red, complete, ENSEMBLE_SIZE)
    return dict(district=district, lat=point[0], lon=point[1], device=device, night=night.isoformat(),
                timezone=ALMATY.key, **forecast, confidence=confidence,
                should_alert=alert_eligible(forecast["night_index"], confidence),
                ensemble=dict(model="gfs_seamless", red=red, complete=complete, expected=ENSEMBLE_SIZE,
                              error=ensemble_error), forecast_retrieved_utc=det["retrieved_utc"],
                ensemble_retrieved_utc=ensemble_time, sources=dict(forecast=det["url"], ensemble=ensemble_url))


def main():
    parser = argparse.ArgumentParser(description="Generate two local nights of CO weather risk cards.")
    parser.add_argument("--district", choices=list(district_points()))
    parser.add_argument("--device", choices=DEVICES, default="open_chamber")
    parser.add_argument("--output", type=Path, default=ROOT / "model/forecast.json")
    args = parser.parse_args()
    tonight = datetime.now(ALMATY).date()
    cards = [forecast_card(name, point, tonight + timedelta(days=d), args.device)
             for name, point in district_points().items() if not args.district or name == args.district
             for d in range(2)]
    save_json(args.output, cards)


if __name__ == "__main__":
    main()
