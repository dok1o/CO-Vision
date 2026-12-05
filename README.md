# CO-Vision — carbon monoxide early warning for Almaty

**CO-Vision forecasts nights when weather is likely to reverse chimney draft in private homes, and warns residents and the Emergency Department before carbon monoxide (CO) builds up.**

Built for AIH 2026, "Carbon Monoxide" case.

> Status: the map-first web dashboard, 51-member ensemble confidence, 30-minute live refresh and EN/RU/KZ interface are implemented in `web/`. Sections marked *(planned)* describe work assigned to the remaining components.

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
| **How reliable** | 39 of 51 forecast scenarios reach watch or high risk → 76% ensemble probability |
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
- **Ensemble probability** = the share of 51 ECMWF IFS scenarios whose 48-hour peak is green (0–34), watch (35–59), or high (60+). The dashboard reports both `watch + high` and `high` probabilities; it never substitutes a heuristic when the ensemble feed is unavailable.
- **Alert rule**: an alert is sent only if the night is red **and** confidence is at least 60%. This keeps alert fatigue low.

The weights and appliance coefficients are expert priors. They were fixed in a commit before the backtest was run, so they are not fitted to the answer. The next step is calibration on Emergency Department incident data.

## Validation (backtest) *(planned)*

We use a case-crossover design on CO poisoning cases in Kazakhstan from 2021–2026, collected from public sources: Emergency Ministry press releases and news sites.

1. Each case is compared with control nights at the same place, in the same month and year, on the same weekday. The house, the family and the season stay the same; only the weather changes.
2. We compute the same night index from the ERA5 archive for case nights and control nights.
3. We compare the mean index and the share of red nights. If the data allow, we add conditional logistic regression for the effect of each factor.

Results will be saved to `model/backtest_results.json` and shown on the dashboard.

## Project structure

| Folder | Contents |
|---|---|
| `data/` | Weather client (`weather.py`), district points (`districts.csv`), incident database (`incidents.csv`, `case_control.csv`), API cache |
| `model/` | Risk index (`index.py`), backtest (`backtest.py`), results |
| `app/` | Streamlit dashboard (`app.py`): district map, risk card, "why" chart, Emergency Dept view, replay, backtest |
| `web/` | **Implemented foundation:** real Almaty district map, live 48-hour forecast with 30-minute refresh, 51-member ECMWF ensemble distribution, EN/RU/KZ interface, transparent factors and safety actions |
| `scripts/` | Reproducible boundary-data fetcher for the eight Almaty districts using OpenStreetMap/Nominatim |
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
  "ensemble": {"members": 51, "low": 0.24, "watch": 0.61, "high": 0.15, "elevated": 0.76},
  "factors": {"draft": 0.6, "thaw": 0.9, "inv": 0.8, "fog": 0, "gust": 0, "frost": 0},
  "what": "Inversion + thaw of +9 °C in 24 h",
  "action": "Don't close the stove damper, ventilate before sleep, test your CO alarm"
}
```

## Getting started

The implemented foundation needs no build step. Open `web/index.html` directly or serve the repository locally:

```bash
npx --yes serve .
```

The language can be switched in the header or selected directly with `?lang=en`, `?lang=ru`, or `?lang=kk`. District polygons are stored locally in `web/data/`; refresh them with `powershell -File scripts/fetch_districts.ps1` while respecting the OpenStreetMap/Nominatim usage policy.

`web/preview.html` is a generated standalone build used for GitHub HTML preview links. Rebuild it after web changes with `powershell -File scripts/build_preview.ps1`.

The remaining Python services are planned:

```bash
pip install -r requirements.txt
streamlit run app/app.py      # dashboard
python bot/bot.py             # Telegram bot (needs TELEGRAM_BOT_TOKEN in the environment)
```

The weather data comes from Open-Meteo, which is free and needs no API key. Every API response is cached, so the dashboard also works offline from the last forecast.

## Limitations

- The incident sample is small and comes from the news, and the news does not report every case.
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
- Kazakhstan Emergency Ministry and regional Emergency Departments (gov.kz), Tengrinews, Zakon.kz, NUR.KZ, Kazinform: incident reports

## References

<!-- TODO: add a link for every figure used in the pitch (AIH rule 5.7) -->
- QazaqGaz: gas appliance incident statistics, gasification of Almaty
- Kazakhstan Emergency Ministry / East Kazakhstan Emergency Department: incident case reports
- Medical literature on delayed neurological effects of CO poisoning (NEJM, CDC)
