# LIFELINE V3 - Living Digital Twin
*When reality changes, so must the plan.* LIFELINE turns reports into evidence, builds a response plan where **every decision records the evidence it depends on**, detects which decisions break when conditions change, prepares a checked repair, and asks a person to approve. **Fictional city, synthetic data. It never dispatches anyone.**

## Run (Windows, nothing to install but Python 3.10+)
```powershell
python run.py          # open http://127.0.0.1:8000  - press "Watch it repair a plan"
```
Step-by-step with screenshots of the checks: `docs/WINDOWS_SETUP.md`. Tests: `python -m unittest discover -s tests` (49/49 PASS). Browser tests: `python tests/ui_check.py` (needs `pip install playwright` + `playwright install chromium`; 56/57 PASS - the only failure is the 20 FPS floor on software rendering, measured 13.8 FPS).

## What you see
- **Isometric digital twin**: river, bridges, buildings, trees, hospitals (illustrative scenery) plus engine data: roads, zones, shelters, team bases, routes. Roads close, reopen or become disputed live; flood zones follow the evidence; teams drive the planned routes.
- **Signature moment**: a report arrives -> pulses at the event -> the change travels along the real dependency network -> affected routes sever -> the planner drafts an alternative (violet) -> the independent critic checks it -> a person approves -> teams move on the new routes.
- **Focus mode**: click a team, road, zone, shelter, decision, evidence or agent; related things light up everywhere (map, network, feed, plan), the rest fades. Esc exits.
- **Controls**: zoom, pan, reset, fullscreen, play/pause, speed, crisis-history scrubber, Lite, Reduce motion, manual reports and condition changes.

## What is real
Engine (evidence, conflicts, staleness, priority, planner, Decision Validity Engine, priority insertion, critic, approval, hash-chained ledger, injection quarantine, benchmark): built and tested (49/49). Gemini extraction and briefing: built with validation and fallbacks; clip 12 records a genuine live extraction with `gemini-3.5-flash-lite` (the briefing panel stays template-labelled in that take). Windows run: PASS. Source is public at https://github.com/malakbassaam-hub/LIFELINE; permanent Render deployment is pending owner authorization. See `reports/TEST_REPORT.md`.

## Video clips
Silent 1920x1080 / 30 fps recordings of real interactions are in `clips/FINAL/` (H.264 MP4, no audio; raw WebM in `clips/FINAL/raw/`). See `CLIP_INDEX.md` and `NARRATION_SCRIPT.md` there. All 20 clips are present, including the live-Gemini extraction clip.

## Optional live Gemini check
Run `.\scripts\run_gemini_live_test.ps1` in PowerShell. It asks for the API key with masked input, runs a real `generateContent` request plus validated extraction and briefing checks, verifies injection quarantine and starts a short-lived local app process to confirm its health endpoint sees the same Gemini model configuration. The key stays in process environment variables and is never printed. This check is not a substitute for configuring `GEMINI_API_KEY` as a secret in the deployment environment. Gemini 3.5 Flash-Lite has free-tier input/output token pricing; quotas and project eligibility still apply. The test only reports success after real responses pass validation.

## Deploy (free Render)

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/malakbassaam-hub/LIFELINE)

The repo is public and `render.yaml` defines the free plan. Set `GEMINI_API_KEY` as a secret when
prompted; no billing is required. GitHub: https://github.com/malakbassaam-hub/LIFELINE

## Layout
`lifeline/` engine + server | `web/` UI (city.js, map.js, focus.js, net.js, app.js) | `scenarios/` | `tests/` | `docs/` | `reports/` (results, screens, benchmark, performance) | `reference/` previous version (V2) kept untouched.



