# Jury rubric → evidence checklist

Official criteria (Reg. 7.2). The Reviewer checks each task only against the sections its card names. The Architect tracks the totals in `BOARD.md › Score status`.

## A. MVP / Prototype — 20 pts (2nd tie-breaker)

Jury wants: a thing that works live, not a mock-up.
- [ ] The dashboard loads a **live** forecast for 8 districts in under 5 s, with no console errors.
- [ ] The map and the risk card use the **same** numbers as `/api/risk` (frozen model v0).
- [ ] Each card answers the 4 case questions: What, When, How reliable, What to do.
- [ ] Clicking **Send alert** puts a message on a phone on stage within 5 s (Telegram, plus push on a second device).
- [ ] A calm night still makes a good demo: the labelled simulator or Replay reaches red, then the alert fires.
- [ ] Offline: the dashboard shows the cached real forecast with its retrieval time. Synthetic data appears only if no cache exists, and is labelled.
- [ ] A 2-minute backup video is recorded.

Reviewer asks: "Could this break on stage? What happens without Wi-Fi?"

## B. Solution & Innovation — 15 pts (3rd tie-breaker)

Jury wants: a new idea, not a copy.
- [ ] The weather → chimney-draft physics → CO risk chain is visible in the UI: factor contributions, including frost.
- [ ] The appliance selector (stove, open-chamber gas, closed-chamber turbo) changes the index visibly.
- [ ] Ensemble agreement is shown as "N of 31 scenarios", not a made-up percentage.
- [ ] There is a clear difference from a weather app: a specific action plus a time window.

## C. Impact & Value — 15 pts (5th tie-breaker)

- [ ] Three headline numbers, each with its source (see `CONTEXT.md §9`).
- [ ] Explains who benefits and how many: private houses, vulnerable people, ДЧС.
- [ ] Shows a real path to people without smartphones: SMS 112 and Cell Broadcast, "for a relative" mode.

## D. Feasibility & Scalability — 15 pts (4th tie-breaker)

- [ ] Running cost is near zero: open data, one small server. Say it and show it in the README.
- [ ] Rollout in 3 steps: pilot with ДЧС Almaty → calibrate on alarm logs → all of Kazakhstan (only coordinates change).
- [ ] The Emergency Dept view (districts sorted by risk, plus Send alert) proves the B2G customer.
- [ ] Alert-fatigue guard: red and ≥ 60 % agreement; the UI shows "Alert: YES/NO".

## E. Technical / Product Execution — 10 pts

- [ ] One source of truth for the model; no duplicated, divergent formulas.
- [ ] Tests pass (`python -m pytest -q`); the frozen weights are verifiable in git history (`a23c514`).
- [ ] The README in English covers run steps, architecture, model, limitations and a source list.
- [ ] Backtest and sensitivity results are shown honestly, with the limitations stated.
- [ ] Secrets are not in the repo; code stays clean, with no dead debug code.

## F. Pitch & Presentation — 10 pts

- [ ] 8 slides in English for 5:00, plus a 2:00 live demo; hard stop at 7:00. Rehearsed twice with a timer.
- [ ] Hook (raised hands) → silent killer → hidden cause: weather → why Almaty → how it works → **live demo** → backtest → reaching people → rollout and ask.
- [ ] At most 15 words per slide, big numbers, a source under every number, no victim photos or names.

## G. Q&A / Defense — 10 pts (1st tie-breaker)

- [ ] Each of the 15 prepared answers has an owner; answer in one sentence, then a number, in 30 s or less.
- [ ] Add answers for: "Your index never fired in the backtest — so what is it worth?" and "Why GFS and not ECMWF?"
- [ ] Every member can explain the 4-question card and the alert rule.

## H. Understanding of the Problem — 5 pts

- [ ] A one-picture explanation of reverse draft (thaw or inversion → weak or reversed stack effect).
- [ ] The East Kazakhstan case: clean chimney, cause was a sudden thaw (with a source).

## Generic gates (the Reviewer applies these to every code task)

| # | Gate | How to check cheaply |
|---|---|---|
| G1 | Acceptance items all met | Run the card's `Verify` command |
| G2 | Frozen model untouched | `git diff a23c514 -- model/index.py` shows no change to `WEIGHTS`, `DEVICES`, `RED` or `ALERT_AGREEMENT` |
| G3 | Contract respected | Fields and types match `docs/CONTRACT.md`; `window` is `null` or 2 items |
| G4 | English UI by default | `Grep` the new UI strings; RU and KZ keys exist for every new EN key |
| G5 | No secrets | `git diff … \| grep -iE "token\|secret\|vapid\|bot[0-9]+:"` finds nothing real |
| G6 | Demo safety | Failure paths show a labelled state, never a silent fake or a blank screen |
| G7 | Tests | `python -m pytest -q` passes; new logic has at least one test where practical |
| G8 | Scope | The diff touches only the files in the card |
