"""Translate weather engineer inputs into model features and risk cards."""
import argparse
import gzip
import hashlib
import json
import zipfile
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urlencode

from data.weather import (ENDPOINTS, FIELDS as WEATHER_FIELDS, ROOT, atomic_write, district_points,
                          request_weather as fetch_weather)
from .index import (ALMATY, DEVICES, RED, Hour, MissingWeather, agreement, alert_eligible,
                    epoch, index_points, night_features, summarise)

FIELDS = WEATHER_FIELDS[:6]
ENSEMBLE_SIZE = 31


def save_json(path, obj):
    atomic_write(path, (json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode())


def request_weather(kind, point, start, end):
    # Preserve the exact URL keys of the model team's frozen ERA5 pilot snapshot.
    pilot = ROOT / "model/data/pilot_era5.zip"
    if kind == "archive" and pilot.is_file():
        endpoint, model = ENDPOINTS[kind]
        fields = [f for f in FIELDS if f != "temperature_850hPa"]
        params = dict(latitude=point[0], longitude=point[1], hourly=",".join(fields), models=model,
                      start_date=start.isoformat(), end_date=end.isoformat(), timezone="GMT",
                      timeformat="unixtime", wind_speed_unit="ms")
        url = endpoint + "?" + urlencode(params)
        member = hashlib.sha256(url.encode()).hexdigest() + ".json.gz"
        with zipfile.ZipFile(pilot) as archive:
            if member in archive.namelist():
                return json.loads(gzip.decompress(archive.read(member)))
    return fetch_weather(kind, point, start, end)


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
    expired = det.get("cache_status") == "expired"
    try:
        ens = request_weather("ensemble", point, today - timedelta(days=1), today + timedelta(days=2))
        ensemble_url, ensemble_time = ens["url"], ens["retrieved_utc"]
        expired = expired or ens.get("cache_status") == "expired"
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
    except (OSError, ValueError) as exc:
        ensemble_error = str(exc)
    confidence = agreement(red, complete, ENSEMBLE_SIZE)
    return dict(district=district, lat=point[0], lon=point[1], device=device, night=night.isoformat(),
                timezone=ALMATY.key, **forecast, confidence=confidence,
                weather_expired=expired, should_alert=not expired and alert_eligible(forecast["night_index"], confidence),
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
