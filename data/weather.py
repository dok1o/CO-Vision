"""Open-Meteo inputs for the Almaty forecast and retrospective study."""
import argparse
import csv
import gzip
import hashlib
import json
import os
import tempfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

DATA = Path(__file__).resolve().parent
ROOT = DATA.parent
ALMATY = ZoneInfo("Asia/Almaty")
FIELDS = ("temperature_2m", "temperature_850hPa", "relative_humidity_2m",
          "wind_speed_10m", "wind_gusts_10m", "weather_code", "pressure_msl")
ENDPOINTS = {
    "forecast": ("https://api.open-meteo.com/v1/forecast", "best_match"),
    "ensemble": ("https://ensemble-api.open-meteo.com/v1/ensemble", "gfs_seamless"),
    "archive": ("https://archive-api.open-meteo.com/v1/archive", "era5"),
}
DAY = timedelta(days=1)
CACHE = ROOT / ".model-cache"
DEMO = DATA / "demo_cache"


def district_points():
    with (DATA / "districts.csv").open(encoding="utf-8-sig", newline="") as f:
        return {r["district"]: (float(r["lat"]), float(r["lon"])) for r in csv.DictReader(f)}


def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        name = Path(f.name)
    try:
        name.write_bytes(data)
        os.replace(name, path)
    finally:
        name.unlink(missing_ok=True)


def request_weather(kind, point, start, end, *, offline=False, refresh=False, cache=CACHE):
    endpoint, model = ENDPOINTS[kind]
    params = dict(latitude=float(point[0]), longitude=float(point[1]), models=model,
                  hourly=",".join(FIELDS), start_date=start.isoformat(), end_date=end.isoformat(),
                  timezone="GMT", timeformat="unixtime", wind_speed_unit="ms")
    url = endpoint + "?" + urlencode(params)
    filename = hashlib.sha256(url.encode()).hexdigest() + ".json.gz"
    cached = None
    now = datetime.now(timezone.utc)
    for folder in dict.fromkeys((cache, DEMO)):
        try:
            candidate = json.loads(gzip.decompress((folder / filename).read_bytes()))
            if candidate["url"] != url or not candidate["data"]["hourly"]["time"]:
                continue
            age = now - datetime.fromisoformat(candidate["retrieved_utc"])
            fresh = kind == "archive" or timedelta(0) <= age < timedelta(hours=2)
            cached = dict(candidate, cache_status="cached" if fresh else "expired")
            break
        except (OSError, EOFError, KeyError, TypeError, ValueError):
            continue
    if cached and (offline or (not refresh and fresh)):
        return cached
    if offline:
        raise FileNotFoundError(f"No cached {kind} for {point}, {start} to {end}")
    try:
        with urlopen(Request(url, headers={"User-Agent": "CO-Vision/1.0"}), timeout=25) as response:
            data = json.load(response)
        hourly, units = data["hourly"], data["hourly_units"]
        first = int(datetime.combine(start, datetime.min.time(), timezone.utc).timestamp())
        expected = list(range(first, first + ((end-start).days+1)*86400, 3600))
        if hourly["time"] != expected:
            raise ValueError(f"Incomplete {kind} time axis")
        suffixes = [""] + ([f"_member{i:02d}" for i in range(1, 31)] if kind == "ensemble" else [])
        for suffix in suffixes:
            for field in FIELDS:
                if len(hourly[field + suffix]) != len(expected):
                    raise ValueError(f"Invalid hourly column {field}{suffix}")
        for field, unit in (("wind_speed_10m", "m/s"), ("wind_gusts_10m", "m/s"),
                            ("temperature_2m", "°C"), ("pressure_msl", "hPa")):
            if units.get(field) != unit:
                raise ValueError(f"Unexpected unit for {field}")
    except (OSError, URLError, KeyError, ValueError) as exc:
        if cached and not refresh:
            return cached
        raise OSError(f"Open-Meteo {kind} {point} {start} to {end}: {exc}") from exc
    payload = dict(url=url, retrieved_utc=now.isoformat(timespec="seconds"), data=data)
    atomic_write(cache / filename, gzip.compress(json.dumps(payload, separators=(",", ":")).encode(), mtime=0))
    return dict(payload, cache_status="live")


def get_history(lat, lon, date, **options):
    """Return UTC hours covering the local night, preceding frost days and next morning."""
    night = datetime.fromisoformat(str(date)).date()
    return request_weather("archive", (lat, lon), night - 4*DAY, night + DAY, **options)


def load_bundle(night, history_night, **options):
    result = {}
    for district, point in district_points().items():
        result[district] = dict(
            forecast=request_weather("forecast", point, night - 4*DAY, night + 2*DAY, **options),
            ensemble=request_weather("ensemble", point, night - DAY, night + 2*DAY, **options),
            history=get_history(*point, history_night, **options),
        )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--night", type=date.fromisoformat, help="Local evening date in Almaty")
    parser.add_argument("--history-date", type=date.fromisoformat)
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--refresh", action="store_true")
    parser.add_argument("--cache-dir", type=Path, default=CACHE)
    parser.add_argument("--output", type=Path, help="Write all hourly data, including each GFS member, to JSON")
    args = parser.parse_args()
    manifest = args.cache_dir / "latest.json"
    last = next((json.loads(p.read_text()) for p in (manifest, DEMO / "latest.json") if p.is_file()), {})
    def replay():
        if not last:
            raise FileNotFoundError("No complete offline snapshot available")
        n = args.night or date.fromisoformat(last["night"])
        h = args.history_date or date.fromisoformat(last["history_date"])
        return n, h, load_bundle(n, h, offline=True, cache=args.cache_dir)

    try:
        if args.offline:
            night, hist, bundle = replay()
        else:
            night = args.night or datetime.now(ALMATY).date()
            hist = args.history_date or night - 14*DAY
            try:
                bundle = load_bundle(night, hist, refresh=args.refresh, cache=args.cache_dir)
            except OSError:
                if not last or args.refresh:
                    raise
                night, hist, bundle = replay()
            atomic_write(manifest, json.dumps(dict(night=str(night), history_date=str(hist))).encode())
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Weather unavailable: {exc}\n")
    if args.output:
        atomic_write(args.output, json.dumps(dict(night=str(night), history_date=str(hist),
                                                  districts=bundle), separators=(",", ":")).encode())
    print(f"Almaty night {night} | ERA5 night {hist} | timestamps UTC | wind m/s | pressure hPa")
    for district, payloads in bundle.items():
        print(district, *(f"{k}={v['cache_status']}@{v['retrieved_utc']}" for k, v in payloads.items()))


if __name__ == "__main__":
    main()
