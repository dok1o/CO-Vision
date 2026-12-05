# Weather handoff

Run from the repository root with Python 3.10 or later.

```sh
python -m pip install -r data/requirements.txt
python -m data.weather --offline --output weather.json
python -m data.weather --refresh --output weather.json
python -m model.weather
```

The first weather command replays the most recent complete snapshot. The bundled one was
retrieved on 5 December 2026 at 20:38–20:39 Almaty time and covers the nights of 5 and
6 December. The refresh command uses the current local date. Run it again on the morning
of 6 December for the latest forecast before the demo. The final command produces
`model/forecast.json` using the same weather inputs.

The command prints each source and its UTC retrieval time. The optional JSON output
contains all hourly values at `districts.<district>.<forecast|ensemble|history>.data.hourly`.
The control run uses unsuffixed names. GFS members 1 through 30 use `_member01`
through `_member30`. The forecast spans at least the next 48 hours and includes four
preceding UTC dates for 24-hour thaw and three completed local frost days. The ensemble
contains one preceding UTC date. The model uses shared deterministic weather before
local midnight and member-specific weather after midnight. The eight sample points in
`districts.csv` follow the model team's locations, including foothill points in
Bostandyk and Nauryzbay. Nearby districts can share a forecast grid cell.

API timestamps are Unix seconds in UTC. Use the named time zone to select local nights,
including historical changes to Kazakhstan's UTC offset. Temperature is in °C, wind
and gusts in m/s, relative humidity in percent and mean sea-level pressure in hPa.
The API also supplies WMO weather codes. Mean sea-level pressure is distinct from local
station pressure in the draft equation.

Raw responses are compressed and keyed by complete request URL under `.model-cache/`.
The checked-in `data/demo_cache/` seeds a fresh checkout. Live forecast and ensemble
entries expire after two hours. If a network request fails, the client can return an
exact-date entry marked `expired`. Model cards flag expired weather and suppress alerts.
On a different date, the weather command can replay the last complete bundle and prints
its original night. Explicit date requests keep their requested dates. Use
`--night YYYY-MM-DD --history-date YYYY-MM-DD` to select dates.

## ERA5 history

```python
from data.weather import get_history
payload = get_history(43.193, 76.800, "2023-01-23", offline=True)
hours = payload["data"]["hourly"]
```

```sh
python -m data.export_history --offline
python -m data.export_history --case-control data/case_control.csv
```

`history.parquet` contains 2,835 hourly records for the team's six eligible pilot cases
and 21 matched controls. Each group starts three local calendar days before the study
night and continues through 08:00 the next morning. Join on `case_id`, `kind`,
`night_start` and `time_utc`. Coordinates identify the sample point. Each row carries
the source URL and retrieval time. The archive returned zero usable values of
`temperature_850hPa` across this pilot. That column is nullable. The existing historical
model uses relative humidity above 95% and wind below 2 m/s as an inversion proxy.
The live model uses the forecast temperature at 850 hPa.

For new data, provide a CSV with `case_id,kind,lat,lon,night_start,timezone`.
`kind` is `case` or `control`. The date is the local evening when the night starts.
The exporter automatically picks up `data/case_control.csv`, then `data/incidents.csv`
in the model team's incident format, then the bundled pilot. Given incidents alone it
reuses the model's same-month, same-weekday controls and excludes known incident nights
at that point. All archive requests used for the pilot are included for offline rebuilds.

Weather data and API documentation from Open-Meteo under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
[Forecast](https://open-meteo.com/en/docs) · [GFS ensemble](https://open-meteo.com/en/docs/ensemble-api) ·
[ERA5 archive](https://open-meteo.com/en/docs/historical-weather-api).
