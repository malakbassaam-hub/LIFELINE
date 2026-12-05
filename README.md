# LIFELINE V3 - Living Digital Twin
*When reality changes, so must the plan.* LIFELINE turns reports into evidence, builds a response plan where **every decision records the evidence it depends on**, detects which decisions break when conditions change, prepares a checked repair, and asks a person to approve. **Fictional city, synthetic data. It never dispatches anyone.**

## Run (Windows, nothing to install but Python 3.10+)
```powershell
python run.py          # open http://127.0.0.1:8000  - press "Watch it repair a plan"
```
Step-by-step with screenshots of the checks: `docs/WINDOWS_SETUP.md`. Tests: `python -m unittest discover -s tests` (43). Browser tests: `python tests/ui_check.py` (needs `pip install playwright` + `playwright install chromium`).

## What you see
- **Isometric digital twin**: river, bridges, buildings, trees, hospitals (illustrative scenery) plus engine data: roads, zones, shelters, team bases, routes. Roads close, reopen or become disputed live; flood zones follow the evidence; teams drive the planned routes.
- **Signature moment**: a report arrives -> pulses at the event -> the change travels along the real dependency network -> affected routes sever -> the planner drafts an alternative (violet) -> the independent critic checks it -> a person approves -> teams move on the new routes.
- **Focus mode**: click a team, road, zone, shelter, decision, evidence or agent; related things light up everywhere (map, network, feed, plan), the rest fades. Esc exits.
- **Controls**: zoom, pan, reset, fullscreen, play/pause, speed, crisis-history scrubber, Lite, Reduce motion, manual reports and condition changes.

## What is real
Engine (evidence, conflicts, staleness, priority, planner, Decision Validity Engine, priority insertion, critic, approval, hash-chained ledger, injection quarantine, benchmark): built and tested. Gemini extraction and briefing: built with validation and fallbacks; **live calls NOT TESTED**. Windows run, deployment: **NOT TESTED**. See `reports/TEST_REPORT.md`, `docs/REMAINING_WORK.md`.

## Layout
`lifeline/` engine + server | `web/` UI (city.js, map.js, focus.js, net.js, app.js) | `scenarios/` | `tests/` | `docs/` | `reports/` (results, screens, benchmark, performance) | `reference/` previous version (V2) kept untouched.
