"""Retrospective case-crossover pilot and winter sensitivity analysis."""
import argparse
import calendar
import csv
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from statistics import mean
from zoneinfo import ZoneInfo

from .index import ALMATY, DEVICES, RED, WEIGHTS, index_points, night_features
from .weather import ROOT, archive_weather, district_points, save_json

MODEL_DIR = ROOT / "model"
FREEZE = "a23c514fa167189aa0550b05dc1baf956bbce3b0"


@dataclass
class Case:
    id: str
    place: str
    night: date
    point: tuple[float, float]
    tz: ZoneInfo
    device: str
    source: str


def days(first, last):
    return [first + timedelta(days=i) for i in range((last - first).days + 1)]


def control_nights(night):
    start = night.replace(day=1)
    end = night.replace(day=calendar.monthrange(night.year, night.month)[1])
    return [d for d in days(start, end) if d != night and d.weekday() == night.weekday()]


def read_cases(path, date_is_night_start=False):
    cases, seen, excluded = [], set(), []
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        required = {"lat", "lon", "source", "place", "device"}
        missing = required.difference(reader.fieldnames or ())
        if missing:
            raise ValueError(f"Missing incident columns: {sorted(missing)}")
        for line, row in enumerate(reader, 2):
            key = row.get("id") or f"row-{line}"
            try:
                if not row["source"].startswith(("https://", "http://")):
                    raise ValueError("source URL missing")
                night_text = row.get("night_start") or (row.get("date") if date_is_night_start else None)
                if not night_text:
                    raise ValueError("local night_start is unverified")
                night = date.fromisoformat(night_text)
                lat, lon = float(row["lat"]), float(row["lon"])
                if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                    raise ValueError("invalid coordinates")
                if row["device"] not in DEVICES:
                    raise ValueError("appliance category unknown")
                tz = ZoneInfo(row.get("timezone") or "Asia/Almaty")
                if row.get("report_time_local"):
                    report = datetime.fromisoformat(row["report_time_local"])
                    start = datetime.combine(night, datetime.min.time()).replace(hour=20)
                    if not start <= report <= start + timedelta(hours=12):
                        raise ValueError("report time outside assigned night")
                if key in seen or (lat, lon, night) in seen:
                    raise ValueError("duplicate ID or location-night")
                seen.update([key, (lat, lon, night)])
                cases.append(Case(key, row["place"], night, (lat, lon), tz, row["device"], row["source"]))
            except (ValueError, KeyError, TypeError) as exc:
                excluded.append(dict(id=key, row=line, reason=str(exc)))
    return cases, excluded


def score(profile, device, weights):
    return max(index_points(f, device, weights) for _, f in profile)


def stats(values):
    if not values:
        return dict(n=0, mean_index=None, red_nights=0, red_fraction=None)
    red = sum(v >= RED for v in values)
    return dict(n=len(values), mean_index=round(mean(values), 3), red_nights=red, red_fraction=red/len(values))


def collect(cases, winter_start):
    studies, winter, urls = [], {}, []
    known_dates = defaultdict(set)
    for case in cases:
        known_dates[case.point].add(case.night)
    for case in cases:
        controls = [d for d in control_nights(case.night) if d not in known_dates[case.point]]
        if not controls:
            raise ValueError(f"No eligible control nights for {case.id}")
        timeline = days(case.night - timedelta(days=7), case.night + timedelta(days=7))
        dates = sorted(set(controls + timeline))
        series, source = archive_weather(case.point, dates[0], dates[-1])
        urls.append(source)
        profiles = {d: night_features(series, d, case.device, tz=case.tz, archive_proxy=True) for d in dates}
        studies.append((case, controls, timeline, profiles))
    first = date(winter_start, 12, 1)
    last = date(winter_start + 1, 3, 1) - timedelta(days=1)
    for district, point in district_points().items():
        series, source = archive_weather(point, first, last)
        urls.append(source)
        winter[district] = {d: night_features(series, d, "open_chamber", archive_proxy=True)
                            for d in days(first, last)}
    return studies, winter, urls


def dated_values(dates, scores):
    return [dict(night=d.isoformat(), index=scores[d], red=scores[d] >= RED) for d in dates]


def evaluate(studies, winter, weights, with_details=False):
    incident_values, control_values, paired_diffs, details = [], [], [], []
    for case, controls, timeline, profiles in studies:
        scores = {d: score(p, case.device, weights) for d, p in profiles.items()}
        case_score = scores[case.night]
        matched = [scores[d] for d in controls]
        incident_values.append(case_score)
        control_values.extend(matched)
        paired_diffs.append(case_score - mean(matched))
        if with_details:
            details.append(dict(id=case.id, place=case.place, night=case.night.isoformat(), source=case.source,
                                device=case.device, lat=case.point[0], lon=case.point[1], index=case_score,
                                controls=dated_values(controls, scores), timeline=dated_values(timeline, scores)))
    by_district, all_red = {}, set()
    for district, profiles in winter.items():
        reds = {d.isoformat() for d, profile in profiles.items() if score(profile, "open_chamber", weights) >= RED}
        by_district[district] = dict(nights=len(profiles), red_nights=len(reds), dates=sorted(reds))
        all_red.update(reds)
    result = dict(cases=stats(incident_values), controls=stats(control_values),
                  mean_within_case_difference=round(mean(paired_diffs), 3) if paired_diffs else None,
                  winter_city_red_dates=sorted(all_red))
    if with_details:
        result.update(studies=details, winter_by_district=by_district)
    return result


def perturbed_weights(factor, multiplier):
    changed = WEIGHTS.copy()
    changed[factor] *= multiplier
    total = sum(changed.values())
    return {k: v/total for k, v in changed.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--incidents", type=Path, default=MODEL_DIR / "data/pilot_incidents.csv")
    parser.add_argument("--date-is-night-start", action="store_true",
                        help="Accept date as local evening date only for a verified source table.")
    parser.add_argument("--winter-start", type=int, default=2025, help="December year of a completed winter")
    parser.add_argument("--output-dir", type=Path, default=MODEL_DIR)
    args = parser.parse_args()
    if date(args.winter_start + 1, 3, 1) > datetime.now(ALMATY).date():
        parser.error("Choose a completed December-February winter")
    cases, excluded = read_cases(args.incidents, args.date_is_night_start)
    if not cases:
        parser.error("No valid incident nights remain after validation")
    registry_path = MODEL_DIR / "data/incident_registry.csv"
    with registry_path.open(encoding="utf-8-sig", newline="") as f:
        registry = list(csv.DictReader(f))
    unique_registry = [r for r in registry if not r["case_id"].endswith("-duplicate")]
    eligible_registry = [r for r in unique_registry if r["night_backtest_eligible"] == "yes"]
    registry_summary = dict(reports=len(registry), unique_incident_location_dates=len(unique_registry),
                            overnight_eligible=len(eligible_registry),
                            daytime_or_time_unresolved=len(unique_registry)-len(eligible_registry),
                            duplicate_reports=len(registry)-len(unique_registry),
                            eligible_ids=[r["case_id"] for r in eligible_registry],
                            excluded_ids=[r["case_id"] for r in unique_registry if r["night_backtest_eligible"] != "yes"],
                            note="Only cases with a source reporting an event within 20:00–08:00 enter the night model. Date-only and daytime events are catalogued but do not count as overnight validation examples.")
    studies, winter, sources = collect(cases, args.winter_start)
    base = evaluate(studies, winter, WEIGHTS, with_details=True)
    baseline_red = set(base.pop("winter_city_red_dates"))
    districts = base.pop("winter_by_district")
    winter_dates = sorted(next(iter(winter.values())))
    base["winter"] = dict(start=winter_dates[0].isoformat(), end=winter_dates[-1].isoformat(),
                          nights=len(winter_dates), device="open_chamber", city_rule="any district red",
                          city_red_nights=len(baseline_red), city_red_dates=sorted(baseline_red),
                          districts=districts, verified_city_incident_coverage=None,
                          coverage_note="A population-based Almaty incident series is unavailable.")
    base.update(model_freeze=FREEZE, weights=WEIGHTS, red_threshold=RED,
                incident_input=args.incidents.name, excluded=excluded, incident_registry=registry_summary,
                cohort_selection_note="The Taraz case was added after the initial five-case pilot had been scored. The six-case result is exploratory and susceptible to selection bias, not an independent holdout validation. Weights and threshold remained fixed.",
                design="Same point, weekday, month and year of local evening. Other known incident nights at the point excluded.",
                interpretation="Retrospective weather reconstruction. A full-night peak can occur after an incident. "
                               "Red nights estimate weather flags only. Historical ensemble alert delivery was not evaluated.",
                inversion="All archive hours use RH >95% and wind <2 m/s as an inversion proxy. "
                          "It overlaps the fog factor. Forecast cards use 850 hPa temperatures.",
                conditional_logit="Not estimated in this descriptive pilot.",
                weather_urls=sources)
    variants = []
    for factor in WEIGHTS:
        for mult in (0.8, 1.2):
            weights = perturbed_weights(factor, mult)
            metrics = evaluate(studies, winter, weights)
            red = set(metrics.pop("winter_city_red_dates"))
            variants.append(dict(factor=factor, relative_change=round(mult-1, 1), weights=weights, **metrics,
                                 winter_city_red_nights=len(red), city_dates_added=sorted(red-baseline_red),
                                 city_dates_removed=sorted(baseline_red-red)))
    save_json(args.output_dir / "backtest_results.json", base)
    save_json(args.output_dir / "sensitivity.json", dict(model_freeze=FREEZE,
              method="Vary one expert weight by ±20%, then renormalise all six weights to sum to one.",
              baseline=dict(cases=base["cases"], controls=base["controls"], city_red_dates=sorted(baseline_red)),
              variants=variants))


if __name__ == "__main__":
    main()
