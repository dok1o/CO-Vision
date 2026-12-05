# CO-Vision model and validation

The model turns district weather into an hourly chimney-draft risk index and two nightly forecast cards. Indoor concentration in ppm requires a CO sensor. A green weather card gives no assurance about the air inside a home.

## Use in the dashboard or bot

From the repository root, run `python -m model.weather` to refresh [forecast.json](forecast.json). The saved file contains an actual forecast for the evenings of **5 and 6 December 2026**, local time. For an offline demo, display the evening date and retrieval time from the saved card. The bot should fetch a fresh card for the intended night before dispatch.

```python
from model.index import compute_night

card = compute_night("Nauryzbay", "stove")
print(card["what"], card["window"], card["confidence"], card["action"])
```

Supply an optional ISO evening date as the third argument for tomorrow. Appliance keys are `stove`, `open_chamber` and `closed_chamber`. To refresh a single device or district, use `python -m model.weather --device stove --district Bostandyk --output stove.json`. The importer uses `data/districts.csv` with columns `district,lat,lon` when supplied, and otherwise uses [the eight project points](data/districts.csv). Each point falls within its named district in the published Almaty boundary polygons. The two southern points sample the foothills. Grid weather can be identical across nearby districts. [District geometry, derived from OpenStreetMap](https://github.com/akilbekov/almaty.geo.json)

| Question for the resident | JSON fields and display rule |
|---|---|
| What is happening? | Display `what` and `level`. Show `contributions` as index points at `peak_time`. The six raw `factors` are on a 0–1 scale. |
| When? | Show `night` in `timezone`. An empty `window` means no red hour. For a split window, use `red_hours` to show gaps. The two endpoints refer to sampled hours. |
| How reliable? | Show `ensemble.red / ensemble.expected` members reaching red. A zero means zero red scenarios. A null `confidence` means incomplete ensemble data. |
| What to do? | Display `action`. A CO alarm or suspected exposure calls for immediate evacuation and an emergency call from outside, whatever the weather score. |
| Send a weather advisory? | Read `should_alert` on a fresh card. The deterministic night must be red and at least 60% of members must reach red. This model returns the decision to the messaging component. |

The prototype uses preventive text and Kazakhstan's emergency number 112. [CO safety guidance](https://www.cpsc.gov/Safety-Education/Safety-Education-Centers/Carbon-Monoxide-Information-Center) · [Kazakhstan emergency numbers](https://beta.egov.kz/situations/55/199?lang=ru)

## What the index measures

The six expert weights for draft, thaw, inversion, fog, gust and frost are **0.30, 0.20, 0.20, 0.10, 0.10 and 0.10**. Commit `a23c514` fixes the equation, inclusive red threshold of 60, device assumptions and pilot cohort before historical scoring. Each factor is clipped to [0, 1]. The stack calculation uses a 5 m chimney, 92,000 Pa, a reference outdoor temperature of −10 °C and a flue temperature of 200 °C for a stove or 120 °C for gas. It measures relative weakening of ideal stack pressure. Actual draft also depends on the building, combustion, ventilation and exhaust system.

The night is identified by its **local evening date**. The maximum over the 13 hourly samples from 20:00 through 08:00 (inclusive, on an ordinary night) sets the nightly level. Frost uses up to three consecutive completed local calendar days with a minimum below −15 °C. Thaw compares temperatures 24 elapsed hours apart. Calculations retain full scores at the green/yellow and yellow/red boundaries. The closed-chamber multiplier of 0.4 caps that appliance at 40 in v0, so a red advisory is impossible for this class. An equipment fault can still produce CO.

The weather adapter scores NOAA GFS ensemble members independently, including the control run. All members use the same deterministic temperature history before local midnight on the forecast date. Later hours use each member's own weather. The numerator counts members with a red night. Missing hours or variables in any of the expected 31 members make agreement unavailable and suppress the advisory. Missing deterministic inputs raise an error. Forecast responses are cached for two hours. Every card includes dated source URLs and UTC retrieval times. Agreement measures weather-scenario agreement, not household poisoning probability. [Forecast variables](https://open-meteo.com/en/docs) · [Ensemble API](https://open-meteo.com/en/docs/ensemble-api)

## Historical evidence

The expanded [incident registry](data/incident_registry.csv) contains 21 unique reported location-dates from 2021–2024, plus one explicitly marked duplicate report. Each record links to a public source. We retain daytime events and events with a date but no time. Only six unique incidents have source reports placing the event in the model's 20:00–08:00 window. These six form the [overnight evaluation cohort](data/pilot_incidents.csv). One case time is approximate. A report after midnight belongs to the preceding evening. Cases with a stated equipment fault stay in the cohort. Each row represents one location-night, regardless of the number of people affected. Coordinates represent settlements, not homes. No names or residential addresses are included.

We matched other evenings in the same month, year and weekday at the same location, excluding other known incident dates at that point. Control nights have unknown true incident status. Both groups use hourly ERA5 weather, local historical time-zone offsets and the same index. The archive returned nulls for the 850 hPa field in the test query. All archived hours therefore use humidity above 95% together with wind below 2 m/s as a proxy for inversion. This overlaps the fog factor and can change the score relative to the live 850 hPa calculation. Each source URL, local date and matched score appears in the [machine-readable results](backtest_results.json). [ERA5 via Open-Meteo](https://open-meteo.com/en/docs/historical-weather-api)

| Outcome | Incident nights | Matched control nights |
|---|---:|---:|
| Nights | 6 | 21 |
| Mean peak index, points | 13.51 | 15.48 |
| Red nights | 0 / 6 | 0 / 21 |

The mean within-case difference is **−2.20 points**, giving each incident equal weight. The Taraz case was added after the initial five-case pilot had been scored. The six-case result is therefore exploratory and susceptible to selection bias, not an independent holdout test. The expanded registry is not equivalent to 21 model validation examples: fifteen unique events are daytime or lack a reliable overnight time and cannot test this overnight index. This remains a small, geographically selective sample and offers no evidence that the current threshold identifies poisoning nights. No conditional logistic regression was fitted to six strata. Household faults, time of use and ventilation are unmeasured. Reanalysis uses reconstructed weather and the nightly peak may follow the reported event. Forecast lead time and notification delivery were not evaluated.

![Index in the week before and after each reported incident](case_studies.svg)

For winter **1 December 2025 through 28 February 2026**, the archive model flagged **0 of 90 evenings** in any of eight Almaty districts for an open-chamber gas appliance. This covers 720 district-nights. The winter figure measures weather flags. We have no representative Almaty incident register for this period, so citywide incident coverage is unknown. The [12 weight variations](sensitivity.json) changed each weight by ±20% in turn, renormalising the total to one. No variation produced a red incident, control or city winter night. The unchanged red sets reflect a threshold that never fired on these samples.

## Reproduce or extend the pilot

```bash
python -m unittest discover -v
python -m model.backtest
python -m model.backtest --incidents data/incidents.csv --winter-start 2025 --output-dir results
```

The default run reads the 14 pinned compressed ERA5 responses in [pilot_era5.zip](data/pilot_era5.zip) and reproduces the results offline. Other dates or coordinates require network access on the first run. Output files are replaced only after all requested nights are scored. The weather adapter stores extra requests under `.model-cache/`. To regenerate the optional case figure, install `reportlab` and run `python -m model.plot_cases`.

For the researcher handoff, provide CSV columns `place,lat,lon,night_start,device,source`. Optional columns are `id,timezone,report_time_local`. The timezone defaults to Asia/Almaty and must be supplied for historical events in other time zones. Use canonical device keys and carry the original source URL. If a column named `date` already represents the verified evening date, pass `--date-is-night-start`. Date-only press releases do not establish a night of exposure. Unknown appliances, unverified nights, duplicate location-nights and missing sources are listed under `excluded`. A control table is derived from the canonical evening dates. The `studies` field supplies controls and the ±7-night timeline for each case.

## English answers for the analyst

**How accurate is it?** “We compiled 21 unique documented incident location-dates. Six reports establish an overnight event time. Our red threshold flagged zero of those six nights. We added the sixth case after an initial five-case pilot, so this result is exploratory, not an independent validation. A household CO alarm is still essential.”

**How did you choose the weights?** “We fixed six expert weights in Git before testing. Changing each weight by 20% in either direction still missed all six overnight incidents.”

**How often would Almaty get an alert?** “Across eight districts last winter, the archive model found zero red nights. We need archived forecast scenarios and delivery logs to estimate actual messages.”

**What would you do next?** “Obtain timestamped, de-identified CO alarm activations and appliance types from the Emergency Department. Calibrate on early winters and reserve a later winter and new districts for prospective evaluation.”

## Dashboard evidence panel

Run `python -m model.export_dashboard` after a backtest, then `powershell -File scripts/build_preview.ps1`. The Backtest & replay section reads the bundled result files offline, including all six timelines, matched controls, winter counts and all twelve sensitivity variations.
