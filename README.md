# CO-Vision — carbon monoxide early warning for Almaty

**CO-Vision estimates weather conditions that could weaken chimney draft in Almaty. The prototype supplies nightly risk cards to the dashboard and alerts team. A household CO alarm is essential for detecting gas indoors.**

Built for AIH 2026, "Carbon Monoxide" case.

## Quick start (Windows)

Requirements: Python 3.10+ (tested on 3.12), Git, and for phone demos [ngrok](https://ngrok.com/download).
All commands run from the repository root in PowerShell.

**1. Install once.**

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env
```

Fill in `.env` (see the comments in [.env.example](.env.example)): `TELEGRAM_BOT_TOKEN` from @BotFather,
VAPID keys from `.venv\Scripts\python web\gen_vapid.py`, any long random `ALERT_API_TOKEN`,
and `NGROK_DOMAIN` (your free static domain, without `https://`). Never commit `.env`.

**2. Check.**

```powershell
.venv\Scripts\python -m pytest -q
```

**3a. Run locally (laptop only).**

```powershell
.venv\Scripts\python -m uvicorn web.server:app --port 8000
```

Open http://localhost:8000. Wait for the "Python model v0 · GFS 31" banner and the eight districts.

**3b. Run the stage demo (server + public HTTPS for phones).** Once per machine run
`ngrok config add-authtoken <token>`, then:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\start-demo.ps1
```

The script starts the server and prints the public address. On the demo phone, open the Telegram bot
and subscribe to a district. Browser push subscriptions (`<address>/alerts`) receive the scheduled
evening alerts. Ctrl+C stops both.

**4. Demo flow.**

1. **Public dashboard**: the map and risk card for each district answer the four case questions. Switch the appliance to see the index change.
2. **Emergency Dept view**: districts sorted by tonight's risk, with "Alert: YES/NO" from the alert rule. Click **Send alert** on a row (that district's subscribers) or **Send alert to all subscribers**. It is one click, on the laptop and through the public ngrok address. Anyone who has the public address can therefore send; after the defense, set `ALERT_PUBLIC_TOKEN=on` in `.env` so the public address asks once for `ALERT_API_TOKEN`. The page shows how many Telegram messages were sent.
3. **Telegram demo**: send a clearly labelled `[DEMO]` "all clear" or "high danger" status through the bot (`POST /api/telegram-test`, same token rule). Use it to show a red alert on a calm night.
4. **Expert view**: hourly weather inputs, model output and the Almaty wind rose behind each score.
5. **Replay** and **Backtest**: past incident nights and the pilot results, shown honestly (the red threshold never fired).

**Offline.** Keep the local server running, disconnect the internet and reload. The dashboard shows the
cached forecast with its retrieval time (`python -m data.weather --offline` replays the bundled snapshot;
see the [weather handoff](data/README.md)). District outlines and scores are local; the street basemap needs the internet.

> More detail: [model and analyst handoff](model/README.md), [alert server](web/README.md), [Telegram bot](bot/README.md), [dashboard](web/dashboard/README.md).

## The problem

Carbon monoxide has no colour or smell. Fuel-burning appliances can allow CO to build up indoors. CO-Vision explores whether weather associated with weakened draft could provide an additional warning in homes that use stoves or boilers. Equipment faults and ventilation also matter. [CO safety information](https://www.cpsc.gov/Safety-Education/Safety-Education-Centers/Carbon-Monoxide-Information-Center)

The prototype covers eight Almaty district points. Weather is one possible contributor to draft conditions; actual exposure also depends on appliances, ventilation and building conditions.

The model looks two nights ahead. Its ability to give advance warning of actual poisonings still requires prospective validation.

## What the system answers

For every district and every night, the system answers the four questions of the case:

| Question | Example output |
|---|---|
| **What is happening** | Warm air above cold air (inversion) + thaw of +9 °C in 24 h |
| **When it turns dangerous** | Tonight 22:00–06:00 |
| **How reliable** | For example, 19 of 31 weather scenarios reach the red threshold |
| **What to do** | Check that your CO alarm works. If it sounds or you suspect exposure, get outside immediately and call 112 from outside. |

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
- **Danger window** = the first and last sampled hour at or above 60. The card also lists the individual red hours.
- **Confidence** = the share of ensemble scenarios in which the night is also red.
- **Alert rule**: an alert is sent only if the night is red **and** confidence is at least 60%. This keeps alert fatigue low.

The weights and appliance coefficients are expert priors. They were fixed in a commit before the backtest was run, so they are not fitted to the answer. The next step is calibration on Emergency Department incident data.

## Validation pilot

We use a case-crossover design on CO poisoning cases in Kazakhstan from 2021–2026, collected from public sources: Emergency Ministry press releases and news sites.

1. Each case is compared with control nights at the same place, in the same month and year, on the same weekday. The house, the family and the season stay the same; only the weather changes.
2. We compute the same night index from the ERA5 archive for case nights and control nights.
3. We compare the mean index and the share of red nights. If the data allow, we add conditional logistic regression for the effect of each factor.

The source-linked registry contains 21 unique incident location-dates. Six have documented overnight timing and are eligible for the night-model test. Across those six case nights and 21 matched controls, the red threshold fired zero times. Mean indices were 13.51 and 15.48. We added the sixth case after an initial five-case pilot, so this expanded result is exploratory rather than independent validation. Date-only and daytime cases remain catalogued, but are not counted as overnight validation examples. The [results](model/backtest_results.json) include matched dates, source links, and the broader registry count.

## Project structure

| Folder | Contents |
|---|---|
| `data/` | Mansur handoff: 35 reported incidents (34 inside the 20:00–08:00 window), 113 matched control nights, validator and control generator; exposure nights require review |
| `model/` | Risk index (`index.py`), backtest (`backtest.py`), results |
| `web/dashboard/` | District map, four-block risk card, appliance selector, Emergency Dept view, offline Backtest & replay panel |
| `bot/` | Telegram bot: subscription by district, appliance and language (EN / RU / KZ) — [README](bot/README.md) |
| `web/` | Alert server (push PWA, `POST /api/alert`, 18:00 alerts) — [README](web/README.md); dashboard in `web/dashboard/`: district map, risk card, Emergency Dept view — [README](web/dashboard/README.md) |
| `notify/` | Shared alert core: risk source, alert rule, message templates, subscriptions, dispatch |
| `scripts/` | Reproducible boundary-data fetcher for the eight Almaty districts using OpenStreetMap/Nominatim |
| `model/data/` | District points, six-night evaluation cohort, broader registry and pinned ERA5 responses |
| `docs/` | [Data contract](docs/CONTRACT.md), [alerts architecture](docs/notifications/ARCHITECTURE.md) |

All components share one JSON contract per district and night ([full spec](docs/CONTRACT.md)):

The complete [forecast snapshot](model/forecast.json) contains real cards for eight districts and two nights. Selected fields from the Nauryzbay card for the evening of 5 December 2026 are shown below.

```json
{
  "district": "Nauryzbay",
  "lat": 43.193, "lon": 76.80,
  "device": "open_chamber",
  "night": "2026-12-05",
  "night_index": 13.7092647997,
  "level": "green",
  "window": [],
  "confidence": 0.0,
  "should_alert": false
}
```

## Run the model

Use Python 3.10 or newer. On systems without an IANA time zone database, including Windows, install `tzdata` with `python -m pip install tzdata`.

```powershell
.venv\Scripts\python -m pytest -q
.venv\Scripts\python -m model.weather
.venv\Scripts\python -m model.backtest
```

The first command runs all tests offline. The second refreshes two nights of forecast cards. The third reproduces the published pilot offline from the packaged ERA5 responses.

## Run the dashboard and alerts

See [Quick start](#quick-start-windows). Open http://localhost:8000 for the dashboard and http://localhost:8000/alerts for the push subscription page. Set `ALERT_SCHEDULE=off` to disable the evening alert scheduler during rehearsals. The language can be switched in the header or with `?lang=en`, `?lang=ru` or `?lang=kk`. District polygons are stored in `web/dashboard/data/`; refresh them with `powershell -File scripts/fetch_districts.ps1`. `web/dashboard/preview.html` is a generated standalone build; rebuild it with `powershell -File scripts/build_preview.ps1`.

The weather data comes from Open-Meteo, which is free and needs no API key. Every API response is cached, so the dashboard also works offline from the last forecast.

## Limitations

- The public incident registry is incomplete. Only six cases have reported overnight timing. More records alone do not establish predictive accuracy.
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
- Kazakhstan Emergency Ministry and regional Emergency Departments (gov.kz), Tengrinews, Zakon.kz, NUR.KZ, Kazinform, Sputnik Kazakhstan, Kazakhstan Today, Informburo, Astana TV, Lada.kz, Azh.kz, Total.kz, Baribar.kz, Egemen.kz: incident reports (every row of [`data/incidents.csv`](data/incidents.csv) links to its source)
- OpenStreetMap Nominatim: settlement coordinates for each incident (settlement centre, not the exact house); OpenStreetMap: district boundaries and map tiles

## References

- Case-crossover method: Maclure M. *The case-crossover design: a method for studying transient effects on the risk of acute events.* American Journal of Epidemiology, 1991. [doi:10.1093/oxfordjournals.aje.a115853](https://doi.org/10.1093/oxfordjournals.aje.a115853)
- Carbon monoxide health effects and prevention: [CDC CO poisoning](https://www.cdc.gov/co/), World Health Organization air-quality guidelines.
- Kazakhstan Emergency Ministry press releases: [gov.kz](https://www.gov.kz/memleket/entities/emer?lang=en).

## Analyst audit and offline evidence

See [the project audit](model/PROJECT_AUDIT.md) for verified components, role completion and remaining integration work. `data/incidents.csv` is preserved from Mansur commit `b3fddc2`; it is not automatically treated as 35 verified exposure nights. Run `python -m model.audit_incidents` for timing screening.

After rerunning the pilot, run `python -m model.export_dashboard` and `powershell -File scripts/build_preview.ps1` to refresh the bundled Backtest & replay panel. It includes all six case timelines, 21 controls, winter results and all twelve weight variations. Open the dashboard and follow **Backtest & replay**. The saved preview contains the same evidence without an API request.

The Nura dashboard reads the authoritative Python cards from `/api/risk`, including the night index, explanations and GFS agreement. Cached model cards retain their evening date and retrieval time. Browser estimates are explicitly labelled, and their ensemble agreement is withheld.
