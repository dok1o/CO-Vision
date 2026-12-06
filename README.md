# CO-Vision — carbon monoxide early warning for Almaty

**CO-Vision forecasts nights when weather is likely to reverse chimney draft in private homes, and warns residents and the Emergency Department before carbon monoxide (CO) builds up.**

Built for AIH 2026, "Carbon Monoxide" case.

> Status: in development. Sections marked *(planned)* describe work that is not built yet.

## The problem

Carbon monoxide has no colour and no smell. People can die in their sleep before they notice any symptoms. Many poisonings in private houses happen even when the stove or boiler works and the chimney is clean. The trigger is the weather: a sudden thaw, a temperature inversion, fog, calm air or strong gusts can weaken or reverse the chimney draft, and the exhaust gases go back into the room.

Almaty is especially exposed. The city has many private houses that heat with gas. Winter air is often calm, with frequent inversions and fog, and at night cold air flows down from the mountains into the foothill districts. Sources for all figures are listed in [References](#references).

CO alarms are essential, but they react only once gas is already in the room. CO-Vision adds a warning about a day earlier.

## What the system answers

For every district and every night, the system answers the four questions of the case:

| Question | Example output |
|---|---|
| **What is happening** | Warm air above cold air (inversion) + thaw of +9 °C in 24 h |
| **When it turns dangerous** | Tonight 22:00–06:00 |
| **How reliable** | 38 of 50 forecast scenarios agree → 76% confidence |
| **What to do** | Don't close the stove damper, ventilate before sleep, test your CO alarm |

## How it works

```
Open-Meteo forecast ──► physics of draft + weather factors ──► risk index 0–100 ──► alert
Open-Meteo ensemble ──► same index per scenario ──────────────► confidence
ERA5 archive ─────────► index on past incident nights ─────────► backtest
```

### Risk model v0

The model is a transparent index, not a black box: you can explain every number in it.

The index is computed for every hour of the night (20:00–08:00). Each factor is scaled to 0–1:

| Factor | How it is computed | Weight |
|---|---|---|
| Weakened draft (physics) | Stack-effect draft at the current outdoor temperature vs. draft at −10 °C: `1 − current / reference` | 0.30 |
| Sudden thaw | Temperature rise over 24 h / 8 °C | 0.20 |
| Inversion | (T at 850 hPa − T at 2 m) / 5 °C | 0.20 |
| Fog / humidity | 1 if fog code (45, 48) or humidity > 95% with wind < 2 m/s | 0.10 |
| Wind gusts | (gust − 10 m/s) / 10 | 0.10 |
| Frost series | Consecutive days with a minimum below −15 °C / 3 | 0.10 |

Stack-effect draft (Pa), where `h` is the chimney height (default 5 m), `P` is the air pressure in Pa, and temperatures are in kelvin:

```
ΔP ≈ 0.0342 · P · h · (1/T_out − 1/T_flue)
```

- **Hourly index** = 100 × Σ(weight × factor) × appliance coefficient.
- **Appliance coefficient**: stove or open-chamber gas appliance = 1.0; closed-chamber (turbo) boiler = 0.4.
- **Night index** = the maximum over 20:00–08:00. Levels: 0–34 green, 35–59 yellow, 60+ red.
- **Danger window** = the first and last hour with an index above 60.
- **Confidence** = the share of ensemble scenarios in which the night is also red.
- **Alert rule**: an alert is sent only if the night is red **and** confidence is at least 60%. This keeps alert fatigue low.

The weights and appliance coefficients are expert priors. They were fixed in a commit before the backtest was run, so they are not fitted to the answer. The next step is calibration on Emergency Department incident data.

## Validation (backtest)

We use a case-crossover design on CO poisoning cases in Kazakhstan from 2021–2026, collected from public sources: Emergency Ministry press releases and news sites.

1. Each case is compared with control nights at the same place, in the same month and year, on the same weekday. The house, the family and the season stay the same; only the weather changes.
2. We compute the same night index from the ERA5 archive for case nights and control nights.
3. We compare the mean index and the share of red nights. If the data allow, we add conditional logistic regression for the effect of each factor.

Results are saved to `model/backtest_results.json` and shown on the dashboard. The five-case pilot in that file is a descriptive check, not a calibrated result; the 35-case table is the input for the next run, which should report the case–control difference with a confidence interval.

### Incident dataset

The curated table is [`data/incidents.csv`](data/incidents.csv). It follows the model contract used by `model/backtest.py`:

`id, night_start, place, lat, lon, timezone, device, report_time_local, injured, deaths, reported_equipment_issue, source`

The table follows the same contract as `model/backtest.py`: required columns are present, every source is an http(s) URL, coordinates are in range, `device` is a known category, and `report_time_local`, when present, is the time assigned to that night. The model's 20:00–08:00 window then excludes only the Astana 2023 case (08:50); the other 34 cases pass `read_cases`. `make_case_control.py` uses the same window, and its 113 control nights reproduce `collect()` exactly: same settlement, month, year and weekday, with every other known incident night at that point also dropped.

- **35 cases** from 2021 to 2026, across 14 regions and cities and four IANA time zones (`Asia/Almaty`, `Asia/Qostanay`, `Asia/Atyrau`, `Asia/Aqtau`), with **46 deaths** and **107 people injured**. All 35 are catalogued; 34 fall inside the model's 20:00–08:00 window and are scored. Kazakhstan moved to UTC+5 nationwide in March 2024; storing the IANA zone lets the model apply the offset that was valid on each night.
- Two extra columns, `region` and `notes`, support human review. The model ignores them.
- `night_start` is the local evening on which the exposure night began. Reports between 00:00 and 08:00 belong to the previous calendar day; daytime discoveries belong to the previous evening; reports from 20:00 belong to the same day. A report after 08:00 stays in the catalogue but is outside the overnight cohort.
- `report_time_local` is filled only when the source states the exact time and it falls between 20:00 and 08:00.
- `device` is one of `stove`, `open_chamber`, `closed_chamber`. Most cases are solid-fuel stoves; seven are open-chamber gas appliances (gas-fired stoves and boilers). Where a report says only "gas equipment" without the chamber type, the case is recorded as `open_chamber`; there are no confirmed closed-chamber (turbo) cases.
- Every row has a public `source` URL. No case is invented, and no row is a duplicate.

The case-crossover controls are in [`data/case_control.csv`](data/case_control.csv): 113 control nights, 3–4 per scored case, matched on settlement, calendar month, year and weekday; `collect()` also drops every other known incident night at the same point. [`data/make_case_control.py`](data/make_case_control.py) validates the incident table against the contract and regenerates the controls:

```bash
python data/make_case_control.py           # validate and rewrite controls
python data/make_case_control.py --check   # validate only
```

**Inclusion rules.** A case is included only if a public report confirms carbon monoxide poisoning, the event falls in 2021–2026, and the settlement can be located. We exclude fires, transport incidents, intentional poisoning, natural-gas-only leaks, and cases with no CO confirmation. When a report names an equipment fault (blocked chimney, cracked stove, closed damper, missing draft), the case is kept and the fault is recorded in `reported_equipment_issue`; the backtest does not use this field.

**Exclusions.** Examples of cases checked and rejected: a 2026 Shymkent death where the emergency service found no CO; a 2026 Aktobe case that remained an unconfirmed gas incident; a 2023 Ayagoz and a 2026 Karaganda fire; a 2025 train incident in Almaty; and cases before 2021.

**Approximations.** Settlement coordinates come from OpenStreetMap Nominatim and are the settlement centre, not the exact house. Only 8 of the 35 cases have an explicit source time; the other 27 are documented night by night in `notes`. Each note says whether the night comes from an event time, a discovery or admission time, a next-day report, or a publication-date inference. Publication-date-only rows are kept as approximations (for example Gorkoye 2021, Ulken Naryn 2022, Baskamys 2023 and Karaturyk 2024). Where a report states an after-midnight discovery or admission time, the exposure night is placed on the preceding evening (Taraz 2023, Turkestan 2021); a report received the next morning is assigned to the previous night (Antonovka 2024). The Saryagash 2025 event is located in Akzhar village, Saryagash district, on the night of 24 November, following the Otyrar report of a morning incident. Two reports name only a district (Ulan 2024, Terenkol 2026); the district centre is used and the rows say so. Taraz 2023 is recorded as `open_chamber` because the source names a heating stove running on natural gas; the Nura pilot labels the same case `stove`, and the difference is fuel type, not equipment class.

### Replay cases

The dashboard replay uses three illustrative nights with different regions, seasons and appliances:

| Case | Night | Outcome | Why this case |
|---|---|---|---|
| Karaganda | 2021-02-28 → 2021-03-01 | 4 injured | Exact call time (01:45), solid-fuel stove, the pilot baseline case |
| Shymkent, Yntymak-2 | 2023-10-26 → 2023-10-27 | 5 dead | Open-chamber gas boiler illegally reconnected, no chimney or ventilation |
| Karynsaldy | 2024-11-16 → 2024-11-17 | 4 dead, 2 injured | Kostanay region, November, multi-person family event |

Replay is descriptive: it shows the reconstructed night index and the factors behind it. It is not a forecast and does not claim that the model would have prevented the event.

## Project structure

| Folder | Contents |
|---|---|
| `data/` | Weather client (`weather.py`), district points (`districts.csv`), curated incident database (`incidents.csv`: 35 cases, 34 scored), case-crossover controls (`case_control.csv`: 113 nights), validator and control generator (`make_case_control.py`), API cache |
| `model/` | Risk index (`index.py`), backtest (`backtest.py`), results |
| `app/` | Streamlit dashboard (`app.py`): district map, risk card, "why" chart, Emergency Dept view, replay, backtest |
| `bot/` | Telegram bot: subscription by district, appliance and language (EN / RU / KZ) |
| `hardware/` | CO sensor prototype *(optional)* |

All components share one JSON contract per district and night:

```json
{
  "district": "Nauryzbay",
  "lat": 43.19, "lon": 76.80,
  "device": "open_chamber",
  "night_index": 72,
  "level": "red",
  "window": ["2026-12-06T22:00", "2026-12-07T05:00"],
  "confidence": 0.76,
  "factors": {"draft": 0.6, "thaw": 0.9, "inv": 0.8, "fog": 0, "gust": 0, "frost": 0},
  "what": "Inversion + thaw of +9 °C in 24 h",
  "action": "Don't close the stove damper, ventilate before sleep, test your CO alarm"
}
```

## Getting started *(planned)*

```bash
pip install -r requirements.txt
streamlit run app/app.py      # dashboard
python bot/bot.py             # Telegram bot (needs TELEGRAM_BOT_TOKEN in the environment)
```

The weather data comes from Open-Meteo, which is free and needs no API key. Every API response is cached, so the dashboard also works offline from the last forecast.

## Limitations

- The incident sample has 35 cases from public reports, not a population-based registry. Mild cases and cases in remote settlements are under-reported, and fatal multi-person events are over-represented.
- Reporting is uneven across regions and years, and several reports give only a discovery date. `night_start` is therefore approximate for some rows, as noted in the `notes` column.
- Coordinates are settlement centres, so the weather grid point may be several kilometres from the house. This adds exposure misclassification but is unlikely to bias case and control nights in opposite directions.
- The news does not report every case, and some reports conflict on the date or the number of victims; the dataset chooses the most specific verified report.
- Weather comes from a model grid, not from the individual house.
- Weights and appliance coefficients are expert assumptions until we calibrate them on official data.
- If the historical archive has no 850 hPa temperature, the backtest replaces inversion with a "calm + high humidity" proxy.

## Roadmap

1. Pilot with the Almaty Emergency Department.
2. Calibrate the model on CO-alarm activation logs.
3. Deliver alerts through the existing SMS 112 / Cell Broadcast channels, which reach even button phones.
4. Scale to all of Kazakhstan and Central Asia. The model only needs coordinates.

## Data sources

- [Open-Meteo Forecast API](https://open-meteo.com/en/docs): hourly forecast
- [Open-Meteo Ensemble API](https://open-meteo.com/en/docs/ensemble-api): forecast scenarios for confidence
- [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api): ERA5 archive for the backtest
- Kazakhstan Emergency Ministry and regional Emergency Departments (gov.kz), Tengrinews, Zakon.kz, NUR.KZ, Kazinform, Sputnik Kazakhstan, Kazakhstan Today, Informburo, Astana TV, Lada.kz, Azh.kz, Total.kz, Baribar.kz, Egemen.kz: incident reports
- OpenStreetMap Nominatim: settlement coordinates for each incident (settlement centre, not the exact house)

## References

- Dataset: [`data/incidents.csv`](data/incidents.csv) (35 cases, 34 scored) and [`data/case_control.csv`](data/case_control.csv) (113 matched control nights). Every incident row links to its public source in the `source` column.
- Kazakhstan Emergency Ministry and regional Emergency Departments: [gov.kz](https://www.gov.kz/memleket/entities/emer?lang=en) press releases. The 2023 incidents in Mankent, Zhylandy, Ust-Kamenogorsk, Petropavl, Astana, Novoishimskoye and Semey come from these releases.
- News sources used for specific cases: [Tengrinews](https://tengrinews.kz), [Zakon.kz](https://www.zakon.kz), [NUR.KZ](https://www.nur.kz), [Kazinform](https://qazinform.com), [Sputnik Kazakhstan](https://ru.sputnik.kz), [Kazakhstan Today](https://www.kt.kz), [Informburo](https://informburo.kz), [Astana TV](https://astanatv.kz), [Lada.kz](https://www.lada.kz), [Azh.kz](https://azh.kz), [Total.kz](https://total.kz), [Baribar.kz](https://baribar.kz), [Egemen.kz](https://egemen.kz). The exact URL for each case is in `data/incidents.csv`.
- Case-crossover method: Maclure M. *The case-crossover design: a method for studying transient effects on the risk of acute events.* American Journal of Epidemiology, 1991. [doi:10.1093/oxfordjournals.aje.a115853](https://doi.org/10.1093/oxfordjournals.aje.a115853)
- Carbon monoxide health effects and prevention: [CDC CO poisoning](https://www.cdc.gov/co/), World Health Organization air-quality guidelines.
- QazaqGaz: gas appliance incident statistics and gasification of Almaty.
