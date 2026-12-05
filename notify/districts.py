"""Almaty districts: points, localized names, nearest-district lookup.

The built-in points are approximate placeholders. When the team adds
data/districts.csv (columns: district,lat,lon), its points are used instead.
"""
import csv
import math
from dataclasses import dataclass
from functools import lru_cache

from notify.config import DATA_DIR

# Farther than this from every district point = outside Almaty.
MAX_DISTANCE_KM = 25.0


@dataclass(frozen=True)
class District:
    key: str
    lat: float
    lon: float
    names: dict  # lang -> display name

    def name(self, lang: str) -> str:
        return self.names.get(lang, self.key)


# Approximate points (foothill points for Nauryzbay and upper Bostandyk).
_BUILTIN = {
    "Alatau": (43.28, 76.82, "Алатауский р-н", "Алатау ауданы"),
    "Almaly": (43.25, 76.92, "Алмалинский р-н", "Алмалы ауданы"),
    "Auezov": (43.22, 76.85, "Ауэзовский р-н", "Әуезов ауданы"),
    "Bostandyk": (43.18, 76.90, "Бостандыкский р-н", "Бостандық ауданы"),
    "Medeu": (43.20, 76.98, "Медеуский р-н", "Медеу ауданы"),
    "Nauryzbay": (43.19, 76.80, "Наурызбайский р-н", "Наурызбай ауданы"),
    "Turksib": (43.34, 76.95, "Турксибский р-н", "Түрксіб ауданы"),
    "Zhetysu": (43.29, 76.94, "Жетысуский р-н", "Жетісу ауданы"),
}


def _names(key: str) -> dict:
    _, _, ru, kk = _BUILTIN.get(key, (0, 0, key, key))
    return {"en": key, "ru": ru, "kk": kk}


@lru_cache(maxsize=1)
def all_districts() -> tuple:
    csv_path = DATA_DIR / "districts.csv"
    if csv_path.exists():
        with open(csv_path, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        if rows:
            return tuple(
                District(r["district"].strip(), float(r["lat"]), float(r["lon"]), _names(r["district"].strip()))
                for r in rows
            )
    return tuple(District(k, lat, lon, _names(k)) for k, (lat, lon, _, _) in _BUILTIN.items())


def keys() -> list:
    return [d.key for d in all_districts()]


def get(key: str) -> District:
    for d in all_districts():
        if d.key.lower() == key.lower():
            return d
    raise KeyError(f"Unknown district: {key}")


def _haversine_km(lat1, lon1, lat2, lon2) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(a))


def nearest(lat: float, lon: float):
    """Nearest district to a point, or None if the point is outside Almaty."""
    best = min(all_districts(), key=lambda d: _haversine_km(lat, lon, d.lat, d.lon))
    if _haversine_km(lat, lon, best.lat, best.lon) > MAX_DISTANCE_KM:
        return None
    return best
