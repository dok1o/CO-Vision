# Project context: the single source of truth

This file is distilled from the AIH 2026 Regulations and the team plan, so agents do not need to open either. Only the Architect edits it.

## 1. Event facts

- **Dates.** Cases were published 2026-12-05 at 11:00, with 24 hours to solve. The in-person defense is 2026-12-06 at QSI Almaty International School. The slot is **7 min: 5 min presentation + 2 min live demo, then 3 min Q&A**; the organizers announce the exact time.
- **Language.** English for all materials, the presentation and the defense (Reg. 1.5, 5.6, 6.3).
- **Defense.** At least 2 team members present (3.5); any member may answer questions (6.5).
- **Sources.** Third-party material is allowed only with citation (5.7). Plagiarism is grounds for disqualification (11.2).
- **Scoring.** 100 points, judged as the mean across jurors (7.4). The criteria are in `team/RUBRIC.md`.
- **Tie-break order** (7.7): Q&A → MVP → Solution → Feasibility → Impact. A working demo and strong answers beat pretty slides.
- **The case asks four questions**, and every risk card must answer them in this order:
  1. What is happening?
  2. When does it turn dangerous?
  3. How reliable is the forecast?
  4. What should people do?
  Say it aloud in the pitch: "Our system answers the four questions of the case."

## 2. Product

**CO-Vision.** It gives a weather-driven chimney-draft and CO-poisoning risk outlook for Almaty's 8 districts, for the next night or 48 hours. It sends alerts through Telegram and browser push; in production that would also cover the Emergency Ministry's SMS 112 and Cell Broadcast.

- **Customer.** The Emergency Ministry (ДЧС Almaty) and akimats, not individual grandmothers.
- **Positioning.** "Sensors are the last line of defence; we add the first one." A forecast does not replace a CO alarm.

## 3. Branches and ownership (state at 2026-12-05 19:00)

| Branch | Owner (area) | Contents |
|---|---|---|
| `main` | Architect | README only |
| `feature/notifications` | Aisar (alerts) | `notify/*` (risk adapter, rules, dispatch, push, storage, Telegram API), `bot/`, `web/server.py` (FastAPI: `/api/risk`, `/api/alert`, `/api/subscribe`, scheduler 18:00–23:00), `web/static/` (push PWA), `tests/`, `docs/CONTRACT.md`, `data/mock_risk.json`, `scripts/start-demo.ps1` (ngrok) |
| `origin/Nura` | Nura (model) | `model/index.py` (frozen v0, `compute_night`), `model/weather.py` (Open-Meteo plus a **GFS 31-member** ensemble, 2 h cache), `model/backtest.py`, `backtest_results.json`, `sensitivity.json`, `forecast.json`, `data/pilot_incidents.csv` (5 cases), `case_studies.svg`, tests |
| `origin/elmir` | Elmir (dashboard) | `web/index.html`, `web/app.js` (computes its own JS risk, **ECMWF 51** ensemble), `web/styles.css`, Leaflet map with OSM district polygons, EN/RU/KZ, `web/preview.html` (generated), `scripts/fetch_districts.ps1`, `scripts/build_preview.ps1` |
| `origin/mansur` | ? | Empty: no commits beyond `main` |
| `demo` | Architect | Integration branch, still to be created (task T01) |

## 4. Architecture (target)

```
Open-Meteo forecast + GFS ensemble ─▶ model.weather ─▶ model.index.compute_night(district, device, night)
     └─▶ risk card JSON (docs/CONTRACT.md + extra fields) ─▶ notify.risk.get_risk ─┬─▶ GET /api/risk ─▶ dashboard (web/)
                                                                                  ├─▶ scheduler 18:00 ─▶ Telegram + Web Push
                                                                                  └─▶ POST /api/alert (dashboard "Send alert")
```

## 5. Frozen model v0 (commit `a23c514`)

- **Factors** (each clipped to 0–1):

| Factor | Weight | How it is computed |
|---|---|---|
| draft | 0.30 | `1 − ΔP(T)/ΔP(−10 °C)`, with `ΔP = 0.0342·P·h·(1/T_out − 1/T_flue)`, h = 5 m, P = 92 000 Pa |
| thaw | 0.20 | ΔT over 24 h ÷ 8 °C |
| inv | 0.20 | (T850 − T2m) ÷ 5 °C |
| fog | 0.10 | weather code 45/48, or RH > 95 % with wind < 2 m/s |
| gust | 0.10 | (gust − 10) ÷ 10 |
| frost | 0.10 | consecutive days with a minimum below −15 °C, ÷ 3 |

- **Flue temperature and device multiplier:**

| Device | T_flue | Multiplier |
|---|---|---|
| stove | 200 °C | 1.0 |
| open_chamber | 120 °C | 1.0 |
| closed_chamber | 120 °C | 0.4 (so it can never reach red) |

- **Index.** `100 · Σ(w·f) · device`. The night index is the maximum over the hourly samples 20:00–08:00, local evening date.
- **Levels.** Green 0–34, yellow 35–59, red ≥ 60 (inclusive).
- **Confidence.** The share of the 31 GFS members whose night is red; `null` if any member is incomplete.
- **Alert rule.** Night is red **and** confidence ≥ 0.6. A manual demo send with `force:true` bypasses the rule.
- **Archive limitation.** ERA5 has no 850 hPa, so the backtest replaces inversion with a proxy (RH > 95 % and wind < 2 m/s).

## 6. Data contract

The contract is defined in `docs/CONTRACT.md` on `feature/notifications`. Nura's card also adds `contributions`, `hourly`, `red_hours`, `peak_time`, `ensemble`, `should_alert`, `night` and `timezone`.
District keys: `Alatau, Almaly, Auezov, Bostandyk, Medeu, Nauryzbay, Turksib, Zhetysu`.

## 7. Known inconsistencies (tasks on the board)

1. The dashboard JS uses weights 0.32/0.21/0.22/0.13/0.12, has no frost factor and no device multiplier, uses ECMWF 51 members and takes the peak over 48 h. All of this must follow v0 (T03).
2. The model returns `window: []` when there is no red hour, but `notify.risk.validate` accepts only `null` or 2 items. `get_risk` catches the error and **silently serves the mock** on every calm night (verified in code, T02).
3. With no network, the dashboard shows synthetic "demonstration" data; it should show the cached real forecast (T06).

## 8. Evidence status (be honest in pitch and Q&A)

- **Backtest pilot.** 5 incident nights versus 18 matched control nights. Mean index 13.79 vs 15.10; 0 of 5 and 0 of 18 nights were red.
- **Almaty winter 2025/26.** 0 red nights out of 720 district-nights.
- **Sensitivity.** Changing each weight by ±20 % never produces a red night.
- **What to say.** "v0 is conservative and uncalibrated; the signal is weak on n=5; calibration on ДЧС alarm logs is our pilot request."
- **Demo consequence.** Real nights are green, so the demo shows red only through the labelled simulator (T09) and the manual forced alert.

## 9. Pitch numbers (each needs a source on the slide and in the README, T13)

- 171 000 private houses in Almaty; gasification above 99 %.
- 294 deaths and 1 337 people poisoned by gas appliances in Kazakhstan over 5 years.
- 23–47 % of survivors have delayed neurological sequelae.
- Calm wind on about 80 % of winter days in Almaty.
- About 32 000 CO alarms installed for vulnerable homes; one US study found 40 % failed at hazardous levels.
- About 100 000 homes under ДЧС monitoring.

The sources are in the team doc "AIH 2026 · Early Warning — база проекта"; a person must copy the links.

## 10. Timeline (Almaty time)

| Time | Milestone |
|---|---|
| 22:00 | All on real data; `demo` branch integrated; T02–T05 done |
| 02:00 | End-to-end MUST chain works: forecast → dashboard → Send alert → phone. Backup video recorded. **Then sleep until 06:30.** |
| 06:30–08:30 | Bug fixes only; refresh the forecast cache |
| 08:30 | Freeze: tag `v-final`, then the Architect fast-forwards `main` |
