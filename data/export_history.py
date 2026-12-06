"""Export case and matched control weather to data/history.parquet."""
import argparse
import csv
from collections import defaultdict
from datetime import date, datetime, time, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pyarrow as pa
import pyarrow.parquet as pq

from data.weather import CACHE, DATA, DAY, FIELDS, ROOT, atomic_write, request_weather
from model.backtest import control_nights, read_cases


def pilot_rows(path):
    cases, excluded = read_cases(path)
    if excluded:
        raise ValueError(f"Invalid incident rows: {excluded}")
    known = {(c.point, c.night) for c in cases}
    for case in cases:
        yield case.id, "case", case.point, case.night, case.tz
        for night in control_nights(case.night):
            if (case.point, night) not in known:
                yield case.id, "control", case.point, night, case.tz


def supplied_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            kind = row["kind"].lower().strip()
            if kind not in ("case", "control"):
                raise ValueError(f"Unknown kind {kind}")
            yield (row["case_id"], kind, (float(row["lat"]), float(row["lon"])),
                   date.fromisoformat(row["night_start"]), ZoneInfo(row.get("timezone") or "Asia/Almaty"))


def export(rows, output, **options):
    groups = defaultdict(list)
    seen = set()
    for key, kind, point, night, tz in rows:
        if (key, night) in seen:
            raise ValueError(f"Duplicate case/night {key} {night}")
        seen.add((key, night))
        groups[point, night.year, night.month].append((key, kind, night, tz))
    if not groups:
        raise ValueError("No case or control nights supplied")
    records = []
    for (point, _, _), nights in groups.items():
        dates = [n for _, _, n, _ in nights]
        payload = request_weather("archive", point, min(dates)-4*DAY, max(dates)+DAY, **options)
        hourly = payload["data"]["hourly"]
        for key, kind, night, tz in nights:
            start = datetime.combine(night-3*DAY, time.min, tz).timestamp()
            end = datetime.combine(night+DAY, time(8), tz).timestamp()
            for i, stamp in enumerate(hourly["time"]):
                if start <= stamp <= end:
                    row = {f: hourly[f][i] for f in FIELDS}
                    if any(row[f] is None for f in FIELDS if f != "temperature_850hPa"):
                        raise ValueError(f"Missing ERA5 surface field for {point} at {stamp}")
                    records.append(dict(case_id=key, kind=kind, night_start=night, timezone=tz.key,
                                        lat=point[0], lon=point[1], time_utc=datetime.fromtimestamp(stamp, timezone.utc),
                                        source_url=payload["url"], retrieved_utc=payload["retrieved_utc"], **row))
    table = pa.Table.from_pylist(records)
    # Keep an all-missing upper-air column numeric for downstream models.
    col = "temperature_850hPa"
    table = table.set_column(table.schema.get_field_index(col), col, table[col].cast(pa.float64()))
    buffer = pa.BufferOutputStream()
    pq.write_table(table, buffer, compression="zstd")
    atomic_write(output, buffer.getvalue().to_pybytes())
    print(f"{output}: {len(seen)} nights, {len(table)} hourly rows, "
          f"{len(table)-table[col].null_count} available 850 hPa temperatures")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    src = parser.add_mutually_exclusive_group()
    src.add_argument("--incidents", type=Path)
    src.add_argument("--case-control", type=Path)
    parser.add_argument("--output", type=Path, default=DATA / "history.parquet")
    parser.add_argument("--cache-dir", type=Path, default=CACHE)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    controls = args.case_control or DATA / "case_control.csv"
    incidents = args.incidents or DATA / "incidents.csv"
    if args.case_control or (not args.incidents and controls.exists()):
        rows = supplied_rows(controls)
    else:
        if not args.incidents and not incidents.exists():
            incidents = ROOT / "model/data/pilot_incidents.csv"
        rows = pilot_rows(incidents)
    export(rows, args.output, offline=args.offline, cache=args.cache_dir)


if __name__ == "__main__":
    main()
