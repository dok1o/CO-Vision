# CO-Vision · Agent operating manual (AIH 2026)

Goal: win AIH 2026. Code freeze **2026-12-06 08:30 Almaty**; in-person defense the same day.
Three agent roles build the project: **Architect**, **Coder** and **Reviewer**. All of them share state through files, not through chat.

## 1. Read order (token budget, mandatory)

Everyone reads this file first. After it, each role reads only its own files:

| Role | Reads | Never reads |
|---|---|---|
| Architect | `.claude/agents/architect.md`, `team/CONTEXT.md`, `team/BOARD.md`, `team/RUBRIC.md` | Feature code in full; it reads diffs and `--stat` |
| Coder | `.claude/agents/coder.md`, **its own card** in `team/BOARD.md`, the files listed in that card | Other cards, `team/reviews/*` except its own task's file |
| Reviewer | `.claude/agents/reviewer.md`, the task card, the `team/RUBRIC.md` sections the card names, the diff | Unchanged files, the whole repo |

`team/CONTEXT.md` is the distilled source of truth. Do not open the PDFs or the planning docs. If a fact is missing, ask the Architect; do not research it.

## 2. Roles

| Role | Owns | May edit | Must not | Model |
|---|---|---|---|---|
| Architect | Plan, priorities, task cards, integration branch `demo`, cut decisions | `team/*`, `AGENTS.md`, merges and conflict resolution | Write feature code; change the frozen model | opus |
| Coder | One task at a time | Files listed in its card; its card's `Status` and `Handoff` lines | Touch files outside the card; widen scope; push to `main` or `demo` | sonnet |
| Reviewer | Quality gate and jury simulation | `team/reviews/*`; the card's `Status` and `Review` lines | Edit code; block on taste; write more than 5 must-fix items | sonnet |

## 3. Workflow loop

```
Architect: card TODO ─▶ Coder: DOING ─▶ REVIEW ─▶ Reviewer ─┬─▶ APPROVED ─▶ Architect merges to demo ─▶ DONE
                                ▲                           │
                                └────────── CHANGES ◀───────┘   (3 rounds max, then BLOCKED → Architect decides)
```

States: `TODO · DOING · REVIEW · CHANGES · APPROVED · DONE · BLOCKED · CUT`.
**Only the Architect's machine has a board.** Teammates never commit `team/BOARD.md`. Each one reports through commits: the subject is `Txx: …` and the body holds a `Handoff:` line. The Architect copies that into the board on every sync.
Run coders in parallel only when their cards list **disjoint files**.

## 4. Hard rules (each one costs points or disqualifies)

1. **The jury sees only English** (Regulations 1.5, 5.6, 6.3): UI default language, README, slides and alert texts. RU and KZ are extras.
2. **Cite every third-party number or material** (Reg. 5.7). Plagiarism means disqualification (Reg. 11.2).
3. **Model v0 is frozen** at commit `a23c514` (branch `Nura`): weights, thresholds, device factors and the alert rule. Never tune them toward an answer. New data only re-runs the test.
4. **Never commit secrets**: `.env`, `ALERT_API_TOKEN`, `TELEGRAM_BOT_TOKEN`, VAPID keys. The dashboard asks for the alert token at runtime and keeps it in `localStorage`.
5. **The demo must work offline and on a calm night**: use the cache and the labelled simulator, never silent fake data.
6. **No new features after 06:30.** Code freezes at 08:30. Only the Architect writes to `demo` and `main`.
7. **Tests must pass before every push**: `python -m pytest -q`.

## 5. Token economy (mandatory for every agent)

- **State lives in files.** Keep a session to one task, then end it (`/clear`). Never re-explain the history in chat.
- **Search, then read a slice.** Run `Grep -n` first, then `Read` with `offset` and `limit`. Read a whole file only if it is under 150 lines.
- **Read diffs, not files.** Run `git diff --stat A..B` first, then `git diff A..B -- <file>`.
- **Trim command output**: `| tail -n 30`, `pytest -q`, `git log --oneline -5`. Never paste full logs.
- **Write short outputs.** A Handoff is ≤ 5 lines, a review ≤ 25 lines, a jury report ≤ 40 lines, a reply to a human ≤ 8 lines. Never restate code; point to `path:line`.
- **Batch tool calls**: send independent reads and commands in one message.
- **Do not reopen a decision** already in `team/BOARD.md › Decisions`.
- **Check the browser through text first.** Use `get_page_text` and console errors. Take at most one screenshot, at the end of a UI task.
- **Keep the board small.** The Architect moves DONE cards to `team/DONE.md` (one line each) so `BOARD.md` stays under ~250 lines.

**Never open these** (generated, vendored or huge): `web/dashboard/vendor/**`, `web/dashboard/preview.html`, `web/dashboard/data/*.geojson`, `web/dashboard/data/almaty-districts.js`, `model/forecast.json`, `model/backtest_results.json` (extract keys with `python -c`), `model/sensitivity.json`, `model/data/*.zip`, `.venv/**`, `**/__pycache__/**`, `.model-cache/**`.

## 6. Commands

```powershell
python -m venv .venv; .venv\Scripts\pip install -r requirements.txt   # once
python -m pytest -q                                                    # all tests (notify + model)
.venv\Scripts\python -m uvicorn web.server:app --port 8000             # alert server + API
python -m http.server 8090 --directory web                             # static dashboard only
python -m model.weather                                                # refresh model/forecast.json
python -m model.backtest                                               # re-run backtest (offline pilot)
powershell -File scripts/build_preview.ps1                             # rebuild web/dashboard/preview.html
powershell -File scripts/start-demo.ps1                                # server + ngrok HTTPS for phones
```

## 7. Running the roles

**Claude Code.** The subagents live in `.claude/agents/`.
- To update the plan: «architect: синхронизируй доску». The main session can also act as the Architect itself.
- To run a task: «запусти coder на T05», then «запусти reviewer на T05».
- For a jury score: «reviewer: режим JURY».

**Other tools (Codex, Cursor and others):** open `.claude/agents/<role>.md` and follow it as your instructions.

**People.** Aisar runs the Architect. Each teammate runs a Coder session on their own area branch. The Reviewer runs as a subagent.

Files are written in English: it is the jury language, and Cyrillic costs about twice the tokens. Agents answer people in **Russian, briefly**.
