# SafeDraft — Almaty CO risk dashboard

A dependency-free prototype that turns a live 48-hour Open-Meteo forecast into an explainable weather-related chimney-draft risk outlook for eight Almaty districts.

## Run

Opening `index.html` directly works in most browsers. For the most reliable live API access, serve the directory locally:

```powershell
npx --yes serve .
```

Then open the local URL printed in the terminal.

## What is included

- Live forecast for eight Almaty district reference points.
- Schematic district risk map with low/watch/high levels.
- Four-part risk card: what, when, confidence, and recommended action.
- 48-hour risk timeline and transparent factor contributions.
- Automatic demonstration fallback if the weather API is unavailable.
- Responsive layout for a laptop, tablet, or phone.

## Risk model

The prototype combines five transparent weather factors: weakened chimney draft, rapid thaw, temperature inversion, fog/high humidity, and strong gusts. It is an expert-weighted prototype and has not yet been calibrated against incident records. It does not measure carbon monoxide and does not replace a certified CO alarm.

Forecast data is supplied by [Open-Meteo](https://open-meteo.com/).
