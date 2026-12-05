"""Frozen v0 risk index. Public entry point: compute_night(district, device)."""
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from math import isfinite
from zoneinfo import ZoneInfo

WEIGHTS = dict(draft=0.30, thaw=0.20, inv=0.20, fog=0.10, gust=0.10, frost=0.10)
# (flue temperature in Celsius, appliance multiplier)
DEVICES = {"stove": (200, 1.0), "open_chamber": (120, 1.0), "closed_chamber": (120, 0.4)}
RED = 60
ALERT_AGREEMENT = 0.60
ALMATY = ZoneInfo("Asia/Almaty")


class MissingWeather(ValueError):
    """The requested night cannot be scored with complete inputs."""


@dataclass(frozen=True)
class Hour:
    temperature: float
    t850: float | None
    humidity: float
    wind: float
    gust: float
    code: float


def draft_pa(t_out_c, t_flue_c=120, h=5, p=92000):
    """Ideal stack pressure difference in pascals, with Celsius inputs."""
    if min(t_out_c, t_flue_c) <= -273.15 or min(h, p) <= 0:
        raise ValueError("Invalid stack pressure input")
    return 0.0342 * p * h * (1 / (t_out_c + 273.15) - 1 / (t_flue_c + 273.15))


def clip(value):
    return min(1.0, max(0.0, value))


def valid(value):
    return isinstance(value, (int, float)) and isfinite(value)


def factors_for_hour(hour, previous_temp, frost_days, device, *, archive_proxy=False):
    values = [hour.temperature, previous_temp, hour.humidity, hour.wind, hour.gust, hour.code]
    if not all(valid(v) for v in values) or not 0 <= hour.humidity <= 100 or min(hour.wind, hour.gust) < 0:
        raise MissingWeather("Missing or invalid surface weather")
    calm_humid = hour.humidity > 95 and hour.wind < 2
    if archive_proxy:
        inversion = float(calm_humid)
    elif valid(hour.t850):
        inversion = clip((hour.t850 - hour.temperature) / 5)
    else:
        raise MissingWeather("Missing 850 hPa temperature")
    flue, _ = DEVICES[device]
    return dict(
        draft=clip(1 - draft_pa(hour.temperature, flue) / draft_pa(-10, flue)),
        thaw=clip((hour.temperature - previous_temp) / 8),
        inv=inversion,
        fog=float(hour.code in (45, 48) or calm_humid),
        gust=clip((hour.gust - 10) / 10),
        frost=clip(frost_days / 3),
    )


def index_points(factors, device, weights=WEIGHTS):
    # Round only floating-point noise before the inclusive thresholds.
    return round(100 * DEVICES[device][1] * sum(w * factors[k] for k, w in weights.items()), 10)


def level(index):
    if index >= RED:
        return "red"
    return "yellow" if index >= 35 else "green"


def epoch(day, hour, tz):
    return int(datetime.combine(day, time(hour), tzinfo=tz).timestamp())


def required(series, stamp):
    if stamp not in series:
        raise MissingWeather(f"Missing hourly timestamp {stamp}")
    return series[stamp]


def frost_run(series, day, tz):
    """Use the three most recent completed local days, without future temperatures."""
    count = 0
    for offset in (1, 2, 3):
        prior = day - timedelta(days=offset)
        hours = range(epoch(prior, 0, tz), epoch(prior + timedelta(days=1), 0, tz), 3600)
        temps = [required(series, stamp).temperature for stamp in hours]
        if not all(valid(t) for t in temps):
            raise MissingWeather("Incomplete daily temperature history")
        if min(temps) >= -15:
            break
        count += 1
    return count


def night_features(series, night, device, *, tz=ALMATY, archive_proxy=False):
    """Return hourly factors from local 20:00 through 08:00 inclusive."""
    if device not in DEVICES:
        raise ValueError(f"Unknown device {device!r}. Choose from {list(DEVICES)}")
    next_day = night + timedelta(days=1)
    frost = {d: frost_run(series, d, tz) for d in (night, next_day)}
    profile = []
    for stamp in range(epoch(night, 20, tz), epoch(next_day, 8, tz) + 1, 3600):
        local = datetime.fromtimestamp(stamp, tz)
        factors = factors_for_hour(required(series, stamp), required(series, stamp - 86400).temperature,
                                   frost[local.date()], device, archive_proxy=archive_proxy)
        profile.append((local.isoformat(timespec="minutes"), factors))
    return profile


LABELS = {"draft": "Weaker stack draft", "thaw": "Rapid warming over 24 hours",
          "inv": "Warmer air aloft", "fog": "Fog or very humid calm air",
          "gust": "Strong gusts", "frost": "Consecutive severe frosts"}


def summarise(profile, device):
    hours = [(t, index_points(f, device), f) for t, f in profile]
    peak_time, peak, factors = max(hours, key=lambda row: row[1])
    points = {k: round(100 * DEVICES[device][1] * w * factors[k], 4) for k, w in WEIGHTS.items()}
    ranked = [k for k in sorted(points, key=points.get, reverse=True) if points[k] > 0]
    what = " and ".join(LABELS[k] for k in ranked[:2]) or "No elevated model factors"
    action = "Check that your CO alarm works and keep appliance vents clear."
    if "gust" in ranked[:2] or "frost" in ranked[:2]:
        action = "Keep vents clear and have a qualified technician check suspected flue obstructions."
    action += " If a CO alarm sounds or you suspect exposure, get outside immediately and call 112 from outside."
    red_hours = [t for t, value, _ in hours if value >= RED]
    return dict(night_index=peak, level=level(peak), peak_time=peak_time,
                window=[red_hours[0], red_hours[-1]] if red_hours else [],
                red_hours=red_hours, factors=factors, contributions=points, what=what, action=action,
                hourly=[{"time": t, "index": v} for t, v, _ in hours])


def agreement(red_members, complete_members, expected_members):
    if expected_members < 1 or complete_members != expected_members:
        return None
    return red_members / complete_members


def alert_eligible(night_index, confidence):
    return night_index >= RED and confidence is not None and confidence >= ALERT_AGREEMENT


def compute_night(district, device="open_chamber", night=None):
    """Compute the dashboard contract for a named district and a local evening date."""
    from .weather import district_points, forecast_card
    night = date.fromisoformat(night) if isinstance(night, str) else night
    return forecast_card(district, district_points()[district], night or datetime.now(ALMATY).date(), device)
