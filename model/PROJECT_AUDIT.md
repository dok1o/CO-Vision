# CO-Vision project and analyst audit

Date: 5 December 2026. Scope: modeler/analyst (role 2) and available project runtime.

## Branches inspected

- main: 53ee1a0, README only.
- demo: fefa8e0, integrated model, dashboard and notification server.
- elmir: cc6b95e, additional dashboard replay/backtest work, not all present in demo.
- feature/notifications: df322c8, notification implementation.
- mansur: b3fddc2, 35 incidents, 116 proposed controls, data/make_case_control.py.
- Nura: contains the shared demo plus expanded six-night pilot and the changes described here. Only Nura was published by this audit. The integrator must merge Nura into demo after review.

## Role 2: completion against the supplied plan (pages 10–11)

| Obligation | Evidence | Status |
|---|---|---|
| Hourly/night index, physics, six factors, appliance coefficients | model/index.py, unit tests | Complete; frozen formula unchanged |
| compute_night JSON, risk window, what/action | live API cards for all eight districts | Complete |
| Confidence from independently scored ensemble members | GFS 31, all 16 refreshed cards have 31 complete members | Complete |
| Alert decision: red and agreement at least 60% | alert_eligible and existing model tests | Complete |
| Freeze weights before backtest | a23c514; no tuning in this audit | Complete |
| Case-crossover, means and red fractions | 6 cases, 21 controls; published JSON reproduced exactly offline | Complete descriptive pilot |
| Winter red nights and coverage | 0/90 city nights, 0/720 district-nights; population incident coverage unknown | Counts complete; coverage unavailable |
| Save results for dashboard | Bundled validation-data.js from backtest_results.json and sensitivity.json | Complete |
| Sensitivity | All 12 weight perturbations, displayed in evidence panel | Complete |
| Conditional logistic regression | Six strata do not support the proposed six-factor fit | Not fitted; no odds ratios claimed |

## Changes made

- Integrated shared demo into Nura without altering model weights, thresholds or device factors.
- Dashboard now requests authoritative Python cards from /api/risk for all eight districts and the selected appliance. The map, score, hourly plot, explanation, contributions and red agreement use those cards.
- Saved model cards have their evening date and retrieval time displayed during offline use. Browser estimates remain explicitly labelled and do not claim ensemble agreement. Browser weather model changed to GFS 31. Device choice persists.
- Added local Backtest & replay evidence: six incident timelines, matched control scores, means, red counts, winter counts and twelve sensitivity rows. Sources and small-sample limitations are visible. The standalone preview embeds the same data.
- Fixed documentation saying 22 controls: the actual result is 21.
- Tightened report-time validation to end at 08:00, matching the defined model window; 08:50 is no longer accepted by the backtest importer.
- Preserved Mansur's three data files from b3fddc2, with a separate timing audit. No inferred exposure nights were silently promoted into the scored pilot.
- Refreshed all 16 forecast cards from the real API; retrieval timestamp is recorded in runtime_check.json.

## Mansur data check

The supplied structural validator passes: 35 incident rows and 116 generated control rows. This verifies table structure, not the truth of each exposure night.

There are 8 explicit timestamps: 7 in the model window, 1 outside (Astana, 08:50). The other 27 rows lack a timestamp; several notes assign the preceding night using a daytime discovery or publication date. Such assignments require source review. Six of the seven timestamp candidates overlap the existing pilot. Semey Stroitelny (3 March 2024, 06:10) is a candidate for a new case, pending source verification. Its source could not be retrieved by the web reader in this run, so it was not added as verified evidence.

Other differences requiring review: settlement coordinates differ from our coarse points; Taraz is classified open_chamber in Mansur's data and stove in the existing pilot. Do not combine these versions without recording the appliance interpretation. A stove burning natural gas and a gas appliance with an open chamber are not distinguishable from all report texts.

The original 35-row list and its 116 proposed controls remain unchanged. See mansur_audit.json for row-level timing decisions. Missing timestamps are a screening flag, not proof that the event happened in daytime.

## Runtime evidence

- 104 Python tests pass; one dependency deprecation warning.
- Frozen JS formula parity fixture passes.
- Six evidence replay renderers tested; 16 API-format Python cards render index, chart, explanations and contributions without NaN or undefined labels. Mock cards rejected by the authoritative UI adapter.
- Real weather run: 8 districts x 2 nights = 16 cards; every card has 31 complete members.
- Unpatched /api/risk calls return source=model for all eight districts using fresh API cache.
- HTTP 200: /, /alerts, /health, /sw.js, /validation-data.js, /validation.js.
- Missing alert configuration produces 503, rather than reporting a successful send.
- Offline backtest JSON and sensitivity JSON reproduce the published outputs exactly.
- Browser localhost preview was attempted but the browser service timed out. Visual appearance and mobile layout are not certified by these automated checks.

## Remaining team work

1. Integrator: review and merge Nura into demo. The shared demo and main were not updated by this audit.
2. Notification owner: configure Telegram/VAPID and perform an explicitly authorized real-device delivery test. This checkout has no .env; real delivery was not tested. Use RISK_SOURCE=model for real dispatch so a model failure cannot substitute demonstration data.
3. Researcher: verify the 27 inferred times, resolve coordinates/appliance disagreements, check the new Semey source, and issue an explicitly reviewed overnight cohort. A larger count alone does not establish accuracy.
4. Team: browser/mobile/offline visual run, calm-night simulation if desired, backup video, slides and rehearsal. No slides, backup video or hardware prototype are present in the inspected branch trees. The team board cuts hardware.
5. Analyst: no predictive success claim. The red threshold flagged 0/6 cases and 0/21 controls; mean scores 13.51 and 15.48. The sixth case was added after viewing the first five results, so this remains exploratory.

## Reproduction

```sh
python -m pip install -r requirements.txt
python -m pytest -q
python data/make_case_control.py --check
python -m model.audit_incidents
python -m model.backtest
python -m model.export_dashboard
powershell -File scripts/build_preview.ps1
uvicorn web.server:app --port 8000
```

Open / for the dashboard and Backtest & replay; /alerts for the subscription page. Unit and server tests use isolated stores and mocks. They do not prove physical message receipt or forecast accuracy.
