# CO-Vision — Almaty CO risk dashboard

A no-build prototype that turns a live 48-hour Open-Meteo forecast into an explainable weather-related chimney-draft risk outlook for eight Almaty districts.

## Run

Opening `index.html` directly works in most browsers. For the most reliable live API access, serve the directory locally:

```powershell
npx --yes serve .
```

Then open the local URL printed in the terminal.

## What is included

- Live forecast for eight Almaty district reference points.
- Interactive Leaflet/OpenStreetMap map with the real administrative polygons of all eight Almaty districts.
- Green, yellow and red district fills driven by each district's 48-hour peak risk.
- Instant appliance switch for a stove, open-chamber gas appliance, or closed-chamber turbo appliance; the full map, chart, district scores, and ensemble distribution recalculate without another API request.
- Emergency Dept view ranks all eight districts for the local 20:00–08:00 night and exposes the alert rule: deterministic red risk plus at least 60% red ensemble scenarios.
- Configurable notification POST to `/api/alert` with `X-Alert-Token`; the manual demo button sends `{ district, force: true }` for the highest-risk district, matching `feature/notifications`. The server address is stored locally and the token only for the browser session, so credentials are never committed.
- Replay mode reconstructs three documented Kazakhstan CO incidents from the Open-Meteo ERA5 archive and links to each public incident source. It uses the same frozen formula and the archive inversion proxy used by the Python backtest.
- Backtest view reads the frozen Nura `model/backtest_results.json`, compares the five incident-night scores with 18 matched control nights, and shows every case with its controls and source.
- Four-part risk card: what, when, real ensemble probability, and recommended action.
- Three-way distribution across 51 ECMWF IFS scenarios: low, watch, and high.
- 48-hour risk timeline and transparent factor contributions.
- Automatic live refresh every 30 minutes, plus a manual refresh control and countdown.
- Complete English, Russian and Kazakh interface; the selected language is saved locally.
- The latest successful real forecast is cached locally. If the network fails, the dashboard shows that forecast with its saved time; synthetic demonstration data is used only when no real cache exists yet.
- Responsive layout for a laptop, tablet, or phone.

## Risk model

The prototype uses the same six-factor formula as `model/index.py`: weakened chimney draft (0.30), rapid thaw (0.20), temperature inversion (0.20), fog/high humidity (0.10), strong gusts (0.10), and consecutive severe-frost days (0.10). The frost factor is the number of consecutive completed days with a minimum below −15 °C, divided by three and clipped to one. The same index is evaluated independently for the control run and 50 perturbed ECMWF IFS 0.25° members. The dashboard reports the percentage of 51 scenarios whose 48-hour peak is low (0–34), watch (35–59), or high (60+), plus the combined watch-or-high probability.

Appliance coefficients also match the Python model: a stove uses 200 °C flue gas and a ×1.0 index multiplier, open-chamber gas uses 120 °C and ×1.0, and closed-chamber gas uses 120 °C and ×0.4.

Run the shared-formula regression fixture with:

```powershell
node scripts/check_model_parity.cjs
```

The ensemble probability measures weather-model uncertainty. It is not incident-forecast accuracy: the expert weights still need calibration and backtesting against real poisoning records. The dashboard does not measure carbon monoxide and does not replace a certified CO alarm.

Forecast data is supplied by [Open-Meteo](https://open-meteo.com/).

Map tiles and district boundary data are based on [OpenStreetMap](https://www.openstreetmap.org/copyright). The committed boundary files can be regenerated from the repository root with:

```powershell
powershell -File scripts/fetch_districts.ps1
```

For a single-file public preview, regenerate `preview.html` after changing the web source files:

```powershell
powershell -File scripts/build_preview.ps1
```
