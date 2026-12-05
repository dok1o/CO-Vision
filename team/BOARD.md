# CO-Vision · Board

Updated **2026-12-05 20:05** by Architect (T02 merged) · Next sync **22:00** · Freeze **06:30 features / 08:30 code**
Only the Architect edits sections 1–3 and creates cards. Coders and the Reviewer edit only the `Status`, `Review` and `Handoff` lines of their card.

## 1. Score status (evidence the jury will see)

| Crit | Pts | Now | Missing evidence → card |
|---|---:|:---:|---|
| A MVP | 20 | 🟡 | `demo` serves map + card at `/` and push page at `/alerts`; `/api/risk` serves the real model (T02 ✅); offline cache ✅ (T06). Send alert payload is wrong (T05 CHANGES); channels not set up (T07); no red path on a calm night (T09) |
| B Solution | 15 | 🟡 | Physics factors shown, but frost and device are missing and the JS model diverges (T03, T04) |
| C Impact | 15 | ❌ | Numbers without sources in the repo (T13); slides (S1) |
| D Feasibility | 15 | 🟡 | Alert rule, server and an Emergency Dept view exist (T05 in REVIEW); phone delivery not yet proven (T07); rollout slide (S1) |
| E Technical | 10 | 🟡 | All branches integrated on `demo`, 101 tests pass (T01). Two model implementations remain (T03); no clean root README (T13) |
| F Pitch | 10 | ❌ | Slides and rehearsal not started (S1, S2) |
| G Q&A | 10 | 🟡 | 15 answers exist in the plan; add answers for weak backtest and GFS (S3) |
| H Understanding | 5 | 🟡 | Mechanism known; reverse-draft picture and East Kazakhstan source missing (S1) |

## 2. Decisions

- D1 · Product name in all jury-facing material is **CO-Vision** (the UI already uses it) · 12-05
- D2 · **Single source of truth is Python model v0** (`a23c514`). When the server is reachable, the dashboard reads `/api/risk`; its JS formula is an offline fallback that mirrors v0 exactly · avoids two divergent models · 12-05
- D3 · **Ensemble is the model's GFS, 31 members**. The dashboard stops showing ECMWF 51 · consistency with the backtest and the alert rule · 12-05
- D4 · Integration branch is `demo`. Area branches merge into it only after APPROVED; at 08:30 `main` is fast-forwarded to `demo` · 12-05
- D5 · Weights and thresholds never change. More incidents only re-run the test; a negative result is reported honestly · Reg. 11.2 and Q&A credibility · 12-05
- D6 · **Calm-night demo story**: live map green ("the system stays silent") → simulator preset shows how a thaw plus inversion turns red → Send alert → phone rings → Replay and Backtest for honesty · real nights are green and the pilot had 0 red nights · 12-05
- D7 · Dashboard served by FastAPI at `/`; push subscription page at `/alerts` · one origin, so no CORS and one ngrok URL · 12-05
- D8 · Push notification links and the installed PWA open `/alerts` (not `/`) · `/` is now the dashboard; `/alerts` shows the resident card for `?district=` · 12-05
- D9 · Elmir's pre-card commits for T04–T06 (aa3d7ea, 7a9a9cb, 49cc809) are already on `demo` via T01; they go to REVIEW against their cards instead of being redone · saves ~2.5 h · 12-05
- D10 · Hardware (CO sensor or LED) is CUT · no owner · 12-05. In Q&A, say: "A sensor is the last line of defence; our product is the first one, and it plugs into existing alarms."
- D11 · Defense format: **5 min slides + 2 min live demo + 3 min Q&A**. The demo is its own 2-min block; slides carry no demo slide; the backup video is ≤ 2 min; no 3-min variant is needed · organizers' channel · 12-05

## 3. Open questions for people

- Q1 · ANSWERED 19:40: Mansur owns the incident data (T12). He has news-sourced cases and a Python validator, both **uncommitted**.
- Q2 · ANSWERED 19:40: hardware CUT (D10).
- Q3 · ANSWERED 19:40: slot is 7 min (5 min presentation + 2 min live demo), then 3 min Q&A (D11).
- Q4 · Who owns the slides (S1)? Proposal: Mansur after T12, with one more person.

## 4. Cards

### T01 · Create the `demo` integration branch and one-origin serving · P0
- Status: DONE (f8a4ca0)
- Owner: Architect · Branch: demo · Est: 60 · Rubric: E, A
- Files: `web/server.py` (routes ~L152–165, mount ~L107), `web/README.md` (merge conflict), Elmir's dashboard files moved to `web/dashboard/`, `scripts/build_preview.ps1` (paths)
- Context: CONTEXT §3 and §4; decisions D4 and D7.
- Do:
  1. Branch `demo` from `main`, then merge `feature/notifications`, `origin/Nura` and `origin/elmir` with `--no-ff`.
  2. Run `git mv` on Elmir's `web/index.html`, `app.js`, `styles.css`, `data/`, `vendor/` and `preview.html` into `web/dashboard/`.
  3. In `server.py`, serve the push PWA at `/alerts`, mount `StaticFiles(web/dashboard, html=True)` at `/` **after** all API routes, and keep `/sw.js` at the root.
  4. Fix the paths in `build_preview.ps1`, then run the tests.
- Accept:
  - [ ] `pytest -q` passes.
  - [ ] `GET /` returns the dashboard with its map.
  - [ ] `GET /alerts` shows the subscribe page and its subscription works.
  - [ ] `GET /api/risk?district=Bostandyk&device=stove` returns JSON.
  - [ ] Branch pushed.
- Verify: `uvicorn web.server:app --port 8000`, then open `/`, `/alerts` and `/api/risk?...`.
- Review: —
- Handoff: demo = main + feature/notifications + Nura + elmir (49cc809). Dashboard moved to `web/dashboard/` (Elmir: run `git merge origin/demo` into `elmir` before any new commit). `/` = dashboard (StaticFiles mounted last), `/alerts` = push page, `/sw.js` and `/manifest.webmanifest` stay at the root; manifest `start_url`, the SW click fallback and `notify/dispatch.py` push links now point to `/alerts` (D8). Script paths fixed (`build_preview.ps1`, `check_model_parity.cjs`, `fetch_districts.ps1`); parity check OK. `pytest -q`: 101 passed. Smoke: `/` 200 (Leaflet map), `/alerts` 200, `/api/risk?district=Bostandyk&device=stove` 200 JSON but from the mock (T02), `POST /api/alert` without token → 401 (dry-run Send alert not run: no token in this session). Conflicts: root README model facts kept from Nura (GFS 31, D3), repo table and run section merged; `web/README.md` = alert server, Elmir's README moved to `web/dashboard/README.md`; `.gitignore` union. Follow-ups: root README still mentions Streamlit `app/` and the ECMWF dashboard text lives in `web/dashboard/README.md` → T13 and T03.

### T02 · Stop the silent fall back to the mock (`window: []`) · P0
- Status: DONE (merged into demo d16a58d; live check Medeu/stove → source=model, 19.9 green)
- Owner: Aisar (coder) · Branch: feature/notifications → demo · Est: 30 · Rubric: A, E
- Files: `notify/risk.py` (`validate` ~L21, `get_risk`), `tests/test_core.py`
- Context: CONTEXT §7.2. The model returns `window: []` when there is no red hour; `validate` raises; `get_risk` catches it and serves the mock.
- Do:
  1. In `validate`, normalise an empty `window` to `None` before checking. Do not touch `model/`.
  2. When the mock is served in `auto` mode, add `"source": "mock"` to the response; add `"source": "model"` otherwise.
  3. Add a test: a model card with `window: []` passes and keeps `source == "model"`.
- Accept:
  - [ ] New test passes.
  - [ ] With `RISK_SOURCE=auto` and network on, `/api/risk` returns `"source": "model"` for all 8 districts tonight.
- Verify: `python -m pytest -q`, then `curl "localhost:8000/api/risk?district=Medeu"`; the response contains `"source":"model"`.
- Review: R1 APPROVED → team/reviews/T02.md
- Handoff: df322c8 on origin/feature/notifications · changed: notify/risk.py, tests/test_core.py · verified: pytest 102 passed; get_risk(...,'stove').source == 'model' for all 8 districts (auto, live) · notes: `source` also set in mock mode

### T03 · Dashboard uses model v0 (`/api/risk`) with a mirrored JS fallback · P0
- Status: TODO (after T01)
- Owner: Elmir (coder) · Branch: elmir → demo · Est: 90 · Rubric: E, B, A
- Files: `web/dashboard/app.js` (`scoreHour` ~L108, `analyseForecast` ~L124, `summarizeEnsemble` ~L136, `loadForecasts` ~L317, `renderFactors` ~L291, `COPY` ~L12), `web/dashboard/index.html` (factor list, confidence block)
- Context: CONTEXT §5 (frozen spec); decisions D2 and D3.
- Do:
  1. In `loadForecasts`, fetch `/api/risk?district=<Key>&device=<device>` for the 8 districts. The card, map colours and city summary use `night_index`, `level` (green/yellow/red), `window`, `confidence`, `ensemble`, `contributions`, `what` and `action`. The hourly chart uses `hourly`.
  2. Fallback, used when `/api/risk` fails: make `scoreHour` match v0. Use weights 0.30/0.20/0.20/0.10/0.10/0.10, add **frost** (consecutive days with a minimum below −15 °C, ÷ 3), the device multiplier and flue temperature, a night window of 20:00–08:00, and red ≥ 60 inclusive. Switch the ensemble to the GFS 31 members. Label the fallback "Browser estimate".
  3. Confidence text: "{red} of {expected} weather scenarios reach red". Remove "ECMWF 51" from all 3 languages.
  4. The factor list shows 6 factors, including Frost, in EN, RU and KZ.
- Accept:
  - [ ] For all 8 districts, the number on the dashboard equals the `/api/risk` `night_index` (±0.5).
  - [ ] 6 factors are shown.
  - [ ] No "ECMWF" remains in the UI.
  - [ ] Fallback mode shows its label.
- Verify: open `/` and compare it to `/api/risk` for 3 districts; block `/api/risk` in DevTools, reload, and check the label appears.
- Review: —
- Handoff: —

### T04 · Appliance selector · P0
- Status: CHANGES
- Owner: Elmir (coder) · Branch: elmir → demo · Est: 40 · Rubric: B, A
- Files: `web/dashboard/app.js` (`state` ~L84, `loadForecasts`, `renderDetails` ~L262), `web/dashboard/index.html` (above the risk card), `web/dashboard/styles.css`
- Do:
  1. Add a 3-button segmented control: "Stove", "Gas heater (open chamber)", "Turbo boiler (closed chamber)", with RU and KZ labels.
  2. On change, re-fetch `/api/risk` with that device, re-render the map and card, and save the choice in `localStorage`.
  3. Under the control, show a one-line hint: "Closed-chamber boilers take air from outside — lower weather risk."
- Accept:
  - [ ] Switching to Turbo visibly lowers the index (×0.4).
  - [ ] The choice survives a reload.
  - [ ] The keyboard can reach the control.
- Verify: switch through all 3 options in Bostandyk; Turbo gives 40 % of the open-chamber value.
- Review: R1 CHANGES → team/reviews/T04.md
- Handoff: —

### T05 · Emergency Dept view + Send alert button · P0
- Status: REVIEW (R1 must-fix 1–4 done on demo by Architect session; phone delivery still pending T07)
- Owner: Elmir (coder) · Branch: elmir → demo · Est: 75 · Rubric: D, A
- Files: `web/dashboard/app.js` (new `renderEmergency`, `sendAlert`), `web/dashboard/index.html` (new tab or section "Emergency Dept view"), `web/dashboard/styles.css`
- Context: API in `docs/CONTRACT.md` › Alert API: `POST /api/alert`, header `X-Alert-Token`, body `{"district": "...", "force": true}`.
- Do:
  1. Add a table of the 8 districts sorted by `night_index`, descending, with columns: District · Index · Level · Red hours · Agreement · "Alert rule: YES/NO" (red and confidence ≥ 0.6).
  2. Each row gets a **Send alert** button that POSTs with `force:true`. The token comes from `localStorage`; if it is missing, a `prompt()` asks for it once.
  3. Show the result inline, e.g. "Sent: 2 Telegram, 1 push". On 401, show "Wrong alert token"; on 503, show "Alert server not configured".
- Accept:
  - [ ] Clicking the button for Medeu puts a Telegram message on the demo phone within 5 s.
  - [ ] No token appears anywhere in git.
  - [ ] Errors are readable.
- Verify: click Send alert while the server runs with `.env` set; `git grep -n ALERT_API_TOKEN` shows only server and config code.
- Review: R1 CHANGES → team/reviews/T05.md
- Handoff: Per-row Send alert posts {district, force:true}; server = same origin (field hidden); token prompted once, kept in sessionStorage. 401/503 mapped to readable text; success shows "N Telegram, M push". Red hours column added; label "Emergency operations". Browser-checked: payload, 401 path, counts. Not checked: real phone delivery (T07).

### T06 · Offline: cache the last real forecast · P0
- Status: DONE (49cc809, already on demo) · manual check before the stage: DevTools offline + reload
- Owner: Elmir (coder) · Branch: elmir → demo · Est: 40 · Rubric: A
- Files: `web/dashboard/app.js` (`loadForecasts` ~L317, `renderBanner` ~L301, `demoRows` ~L146)
- Do:
  1. After every successful load, save the payload and a timestamp to `localStorage` under `co-vision-cache-v1`.
  2. If loading fails, render the cache with the banner "Offline — showing forecast retrieved <time>".
  3. Use `demoRows` only when there is no cache, keeping the existing demo banner.
- Accept:
  - [ ] DevTools offline plus a reload shows the real cached numbers with the banner.
  - [ ] Clearing storage while offline shows the demo banner.
- Verify: Chrome DevTools › Network › Offline › reload.
- Review: R1 APPROVED → team/reviews/T06.md
- Handoff: —

### T07 · Alert channels ready for the stage · P0
- Status: TODO
- Owner: Aisar (coder and person) · Branch: feature/notifications · Est: 45 · Rubric: A
- Files: `.env` (local, never committed), `scripts/start-demo.ps1`, `bot/texts.py` (only if text is wrong)
- Do:
  1. Fill in `.env`: `TELEGRAM_BOT_TOKEN`, `ALERT_API_TOKEN`, VAPID keys (`python web/gen_vapid.py`).
  2. Run `start-demo.ps1`, which starts ngrok over HTTPS.
  3. Subscribe the demo phone to the Telegram bot and to `/alerts` push; also subscribe a laptop.
  4. Have a Kazakh speaker check the KZ texts.
- Accept:
  - [ ] One `force` alert reaches the phone through Telegram **and** the laptop through push.
- Verify: `curl -X POST <ngrok>/api/alert -H "X-Alert-Token: …" -d "{\"district\":\"Medeu\",\"force\":true}"`
- Review: —
- Handoff: —

### T08 · End-to-end run + backup video (02:00 gate) · P0
- Status: TODO (after T01–T07)
- Owner: Architect + Aisar · Est: 30 · Rubric: A, F
- Do:
  1. Walk the full demo path from D6 on the `demo` branch over ngrok, on a phone and a laptop.
  2. Screen-record 2 minutes into `demo-backup.mp4`. Keep the video local; do not commit it.
- Accept:
  - [ ] The path works twice in a row.
  - [ ] The video plays offline on both laptops.
- Review: —
- Handoff: —

### T09 · Scenario simulator ("What if…") · P1
- Status: TODO (after T06; same file)
- Owner: Elmir (coder) · Branch: elmir → demo · Est: 60 · Rubric: A, B
- Files: `web/dashboard/app.js` (new `applyScenario`, reuses the v0 fallback `scoreHour`), `index.html`, `styles.css`
- Context: D6. Real nights are green; the jury must see the red path. This is honest **only if it is clearly labelled**.
- Do:
  1. Add 3 presets that modify tonight's hourly weather for the selected district:
     - "Sudden thaw +9 °C in 24 h";
     - "Thaw + temperature inversion" (+9 °C, T850 = T2m + 5);
     - "Foggy calm night" (RH 97 %, wind 1 m/s).
  2. Recompute with the v0 JS formula and show the card in a hatched style, with a fixed banner "SIMULATION — not a forecast".
  3. Show "Alert rule: would send" when the simulated night is red.
  4. Add a Reset button.
- Accept:
  - [ ] "Thaw + inversion" reaches red for the stove in at least one district.
  - [ ] The banner stays visible the whole time a simulation is shown.
  - [ ] Reset restores the live data.
- Verify: click the preset, then Reset.
- Review: —
- Handoff: —

### T10 · Replay a documented incident night · P1
- Status: TODO
- Owner: Elmir or Nura (coder) · Branch: elmir → demo · Est: 45 · Rubric: E, H
- Files: `web/dashboard/app.js` (new `renderReplay`), `index.html`, `styles.css`. Data comes from `model/backtest_results.json` › `studies`; extract the fields with `python -c` rather than reading the file.
- Do:
  1. Add a dropdown of the 5 pilot cases (place · date).
  2. Show the night index, level and the ±7-night timeline (incident night highlighted), the place ("outside Almaty" when it is), and the source link.
  3. Label it "Historical replay · ERA5 archive · inversion proxied by humidity + calm wind".
- Accept:
  - [ ] All 5 cases render from JSON, with no hard-coded numbers.
  - [ ] Each source link opens.
- Verify: select each case.
- Review: —
- Handoff: —

### T11 · Backtest and sensitivity panel · P1
- Status: TODO
- Owner: Nura (coder) · Branch: Nura → demo · Est: 45 · Rubric: E, G
- Files: `web/dashboard/app.js` (new `renderBacktest`, after T10 is merged), `index.html`
- Do:
  1. Show: incident nights 5 vs control nights 18; mean index 13.8 vs 15.1; red 0/5 vs 0/18; winter 2025/26 Almaty 0/720 district-nights; ±20 % weights → no change.
  2. Add the limitations line: "Small news-based sample; calibration on Emergency Dept alarm logs is our pilot request."
- Accept:
  - [ ] Values are read from `backtest_results.json` and `sensitivity.json`.
  - [ ] The limitation text is visible without scrolling the panel.
- Review: —
- Handoff: —

### T12 · Incident database ≥ 30 nights · P1
- Status: TODO
- Owner: Mansur (researcher) · Branch: mansur → demo · Est: 150 · Rubric: E, G
- Files: `model/data/incidents.csv`, `scripts/validate_incidents.py` (his validator; new file)
- Context: the handoff format is in `model/README.md` › "researcher handoff". Mansur does **not** compute weather; Nura's backtest links each case to the weather.
- Do:
  1. **Within 20 min:** `git checkout mansur && git merge origin/demo`, then commit what already exists (raw cases + validator) as `T12: raw incident list (WIP)` and push. Unpushed work does not exist for the team.
  2. Convert to the CSV columns `id,place,lat,lon,night_start,device,report_time_local,timezone,injured,deaths,source`.
     - `night_start` is the **evening date**; a report after midnight belongs to the previous evening.
     - `device` must be one of `stove`, `open_chamber` or `closed_chamber`. If unknown, drop the row.
  3. Truth check for **every** row:
     - the link opens and comes from a primary source (gov.kz / МЧС / ДЧС) or a major outlet (Tengrinews, Zakon.kz, NUR.KZ, Kazinform);
     - the date and place match the text;
     - it is not a car, a fire, an intentional case or a duplicate of another news item about the same event;
     - the report gives a time or "at night", not a date only.
  4. The validator checks the columns, the device keys, coordinates inside Kazakhstan, duplicates (place + night) and URL format, and prints the excluded rows with reasons.
- Accept:
  - [ ] 30 or more valid rows (if fewer by 23:30: commit what is valid and say n honestly).
  - [ ] `python scripts/validate_incidents.py model/data/incidents.csv` exits with 0 errors.
  - [ ] Every row has a working source.
  - [ ] Then Nura runs `python -m model.backtest --incidents model/data/incidents.csv` **without** changing weights (D5).
- Verify: the validator output, plus 5 random links opened by the Reviewer.
- Review: —
- Handoff: —

### T13 · Root README in English + source list · P1
- Status: TODO
- Owner: Architect (writes) + Mansur (links) · Branch: demo · Est: 45 · Rubric: E, C (Reg. 5.7)
- Files: `README.md`
- Do: write these sections: What · Demo (how to run, 3 commands) · Architecture (CONTEXT §4) · Model v0 and the alert rule · Evidence and limitations (CONTEXT §8) · Data and licences (Open-Meteo, OSM, Leaflet, ERA5, GFS) · References for every number in CONTEXT §9.
- Accept:
  - [ ] Every number in the slides has a reference here.
  - [ ] A fresh clone runs by following the README.
- Review: —
- Handoff: —

### P2 backlog (only if P0 and P1 are DONE before 02:00)
- T14 · Rebuild `preview.html` after the UI cards (`scripts/build_preview.ps1`).
- T15 · "For a relative" subscription on `/alerts` (use the parents' address instead of geolocation).
- T16 · Mobile check at 375 px and a Lighthouse pass on `/`.

### Non-code track (people; the Architect tracks status only)
- S1 · 8 English slides for 5 min (no demo slide, D11), with sources under the numbers and a reverse-draft diagram · owner: see Q4 · due 01:00
- S1b · 2-min live demo script (D6 path, second by second) + the person who drives it · Aisar · due 01:00
- S2 · Rehearse twice with a timer: 5:00 slides + 2:00 demo, hard stop at 7:00 · all · 07:00–08:00
- S3 · Q&A drill of 15 answers, plus "the backtest never fired" and "why GFS"; assign an owner to each · all · 08:00–08:30
- S4 · Pre-departure checklist (plan, final page): PDFs on 2 laptops and a USB stick, phone charged, notifications on, at least 2 people going
