#!/usr/bin/env python3
"""Build and validate the CO-Vision incident dataset.

The incident table (``incidents.csv``) is curated by hand from public reports.
This script validates it against the model contract and derives the
case-crossover control table (``case_control.csv``).

Control definition (AIH 2026 plan, role 3):
  same settlement, same calendar month and year, same weekday as the case
  night, excluding the case night and every other known incident night at
  that settlement point.

Usage:
    python data/make_case_control.py            # validate + write controls
    python data/make_case_control.py --check    # validate only

The model reads ``night_start`` as the local evening date on which the
exposure night began (20:00 local time). Reports after midnight belong to
the preceding evening. ``report_time_local`` is optional and, when present,
must fall between 20:00 on ``night_start`` and 08:00 the next morning. Rows
outside that window stay in the catalogue but are excluded from the
overnight cohort and from the generated controls.
"""
from __future__ import annotations

import argparse
import calendar
import csv
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent
INCIDENTS = DATA_DIR / "incidents.csv"
CONTROLS = DATA_DIR / "case_control.csv"

DEVICES = {"stove", "open_chamber", "closed_chamber"}
REQUIRED = {
    "id", "night_start", "place", "lat", "lon", "timezone",
    "device", "injured", "deaths", "source",
}
CONTROL_FIELDS = [
    "case_id", "place", "case_night", "control_night",
    "weekday", "month", "year", "source",
]
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = REQUIRED.difference(reader.fieldnames or ())
        if missing:
            raise SystemExit(f"{path.name}: missing columns {sorted(missing)}")
        rows = []
        for line_no, row in enumerate(reader, start=2):
            if None in row:
                raise SystemExit(
                    f"{path.name}: line {line_no} has more fields than the header "
                    "(check for an unquoted comma in notes)"
                )
            rows.append(row)
        return rows


def in_overnight_window(row: dict[str, str]) -> bool:
    """Return True when a row belongs to the scored 20:00-08:00 cohort.

    Rows without ``report_time_local`` are accepted: the field is optional
    and the night is assigned from the source text. Rows with an explicit
    time are scored only when the time lies inside the model window.
    """
    if not row.get("report_time_local"):
        return True
    night = date.fromisoformat(row["night_start"])
    report = datetime.fromisoformat(row["report_time_local"])
    start = datetime.combine(night, datetime.min.time()).replace(hour=20)
    return start <= report <= start + timedelta(hours=12)


def validate(rows: list[dict[str, str]]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    outside_window: list[str] = []
    seen_ids: set[str] = set()
    seen_points: set[tuple[float, float, str]] = set()

    for line, row in enumerate(rows, start=2):
        key = row.get("id") or f"row-{line}"
        try:
            if not row["source"].startswith(("https://", "http://")):
                raise ValueError("source is not an http(s) URL")
            night = date.fromisoformat(row["night_start"])
            lat, lon = float(row["lat"]), float(row["lon"])
            if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                raise ValueError("invalid coordinates")
            if row["device"] not in DEVICES:
                raise ValueError(f"unknown device {row['device']!r}")
            int(row["injured"])
            int(row["deaths"])
            if key in seen_ids:
                raise ValueError("duplicate id")
            point_night = (round(lat, 4), round(lon, 4), night.isoformat())
            if point_night in seen_points:
                raise ValueError("duplicate location-night")
            seen_ids.add(key)
            seen_points.add(point_night)
            if not in_overnight_window(row):
                outside_window.append(key)
        except (ValueError, KeyError, TypeError) as exc:
            errors.append(f"line {line} ({key}): {exc}")

    if not 30 <= len(rows) <= 60:
        errors.append(f"sample size {len(rows)} is outside the planned 30-60 range")
    return errors, outside_window


def build_controls(rows: list[dict[str, str]]) -> list[dict[str, object]]:
    known: dict[tuple[float, float], set[str]] = defaultdict(set)
    for row in rows:
        point = (round(float(row["lat"]), 4), round(float(row["lon"]), 4))
        known[point].add(row["night_start"])

    controls: list[dict[str, object]] = []
    for row in rows:
        if not in_overnight_window(row):
            continue
        night = date.fromisoformat(row["night_start"])
        point = (round(float(row["lat"]), 4), round(float(row["lon"]), 4))
        last_day = calendar.monthrange(night.year, night.month)[1]
        for day in range(1, last_day + 1):
            candidate = date(night.year, night.month, day)
            iso = candidate.isoformat()
            if candidate.weekday() != night.weekday():
                continue
            if iso == row["night_start"] or iso in known[point]:
                continue
            controls.append({
                "case_id": row["id"],
                "place": row["place"],
                "case_night": row["night_start"],
                "control_night": iso,
                "weekday": WEEKDAYS[candidate.weekday()],
                "month": night.month,
                "year": night.year,
                "source": row["source"],
            })
    controls.sort(key=lambda item: (str(item["case_id"]), str(item["control_night"])))
    return controls


def write_controls(controls: list[dict[str, object]]) -> None:
    with CONTROLS.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=CONTROL_FIELDS, lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(controls)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="validate without writing controls")
    args = parser.parse_args()

    rows = read_rows(INCIDENTS)
    errors, outside_window = validate(rows)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    controls = build_controls(rows)
    if not args.check:
        write_controls(controls)

    years: dict[str, int] = defaultdict(int)
    for row in rows:
        years[row["night_start"][:4]] += 1
    print(f"incidents: {len(rows)}")
    print(f"scored overnight cases: {len(rows) - len(outside_window)}")
    if outside_window:
        print(f"catalogue-only, outside 20:00-08:00: {', '.join(outside_window)}")
    print(f"year counts: {dict(sorted(years.items()))}")
    print(f"deaths: {sum(int(r['deaths']) for r in rows)}")
    print(f"injured: {sum(int(r['injured']) for r in rows)}")
    if args.check:
        print(f"controls (not written): {len(controls)}")
    else:
        print(f"controls written: {len(controls)} -> {CONTROLS.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
