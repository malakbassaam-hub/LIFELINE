# LIFELINE V3 - Final Submission Checklist

Updated: 2026-12-06. App frozen at `f68e140`; docs/recording through `649abae`. Owner-approved UI and engine are frozen.
Statuses are PASS / FAIL / BLOCKED / NOT TESTED. Nothing below is claimed without a run.

## Verified in this build

| Item | Status | Evidence |
|---|---|---|
| Windows run (Python 3.12 + 3.14) | PASS | server starts; `/api/state` responds |
| Engine unit tests | **PASS 49/49** | `py -3 -m unittest discover -s tests` |
| Browser acceptance | **56/57 PASS** | `python tests/ui_check.py reports/screens/run_final` (see note) |
| Headed navigation E2E | PASS | 7 tabs, landing Start, autoplay, network, approval, replan, ledger; zero console/network errors |
| Seven tabs interactive | PASS | Overview, Live Map, Intelligence, Decision Network, Response Plans, AI Agents, Audit & History |
| Decision Validity Engine | PASS | 100% violation detection; affected decisions and reasons shown |
| Independent critic | PASS | 0 violations on every proposed/approved plan |
| Human approval + ledger | PASS | approval is human-only; hash chain verifies |
| Adaptive replan + compare | PASS | kept/removed/added, preserved untouched decisions |
| Crisis history replay | PASS | `as_of` rebuilds past state from the evidence log |
| Focus mode / network selection | PASS | related set illuminates; unrelated dims; Escape restores |
| Responsive layouts | PASS | 1920, 1366, 1024, 768, 390 widths; no horizontal overflow |
| Lite mode / reduce motion | PASS | fewer scene elements; animations off |
| Gemini-down degradation | PASS | scenario completes; pill: "Gemini unreachable (NETWORK): deterministic rules in use" |
| Benchmark reproduction | PASS | `reports/benchmark.md` (synthetic, seeded) |
| Silent video library | PASS (20/20) | `clips/FINAL/`; H.264 1920x1080 30 fps, no audio |
| Live Gemini clip + live re-verification | PASS (clip 12) | genuine `gemini-3.5-flash-lite` extraction, `Gemini live: 1 ok`; briefing panel in this take is template-labelled |
| Permanent public deployment | **IN PROGRESS** | public repo https://github.com/malakbassaam-hub/LIFELINE; Render free-plan deploy pending owner authorization |

**The one browser failure:** the `>= 20 FPS` floor at 1920x1080 on software rendering, measured
**13.8 FPS** (Intel UHD/SwiftShader). Threshold and visuals were not weakened. Functional checks all pass.

## Owner actions

### 1. Live Gemini - DONE

- Owner ran `scripts/record_gemini_clip.ps1` with masked input. Clip 12 shows
  `Extractor: gemini:gemini-3.5-flash-lite` and `Gemini live: 1 ok`.
- The overview briefing panel in that take remains `Template, no model`; claim live extraction only.
- Optional re-check: `.\scripts\run_gemini_live_test.ps1` (masked key, never printed or stored).

### 2. Render (free, no billing) - ONE OWNER STEP

GitHub is done: public repo https://github.com/malakbassaam-hub/LIFELINE (branch `master`).
Render authorization is the only remaining step. Sign in with GitHub, then open:

https://render.com/deploy?repo=https://github.com/malakbassaam-hub/LIFELINE

- Apply the Blueprint. `render.yaml` sets the free plan, `HOST=0.0.0.0`, `PORT=8000`,
  `PYTHON_VERSION=3.12`, `LIFELINE_EXTRACTOR=gemini`, `GEMINI_API_VERSION=v1beta`,
  `GEMINI_MODEL=gemini-3.5-flash-lite`, and `GEMINI_API_KEY` as a secret.
- When prompted, paste `GEMINI_API_KEY` into Render's secret field (never into chat or Git).
- Wait for the service to be Live, then send the service URL. The public app, all seven tabs,
  network selections, crisis/replan/approval, live Gemini, session isolation, responsive widths,
  and console will be verified before the submission docs are updated.

Do **not** use a temporary Cloudflare tunnel as production.

## Submission assets on disk

- `README.md` - overview, verified status, limitations.
- `docs/DEVPOST_FINAL.md` - Devpost description (public repo; Render URL added after deploy).
- `docs/ARCHITECTURE.md`, `docs/architecture.svg` - architecture.
- `reports/TEST_REPORT.md` - PASS/FAIL/BLOCKED evidence and the FPS finding.
- `reports/benchmark.md`, `reports/benchmark.json` - synthetic benchmark.
- `reports/screens/` and `reports/screens/run_final/` - genuine acceptance screenshots.
- `clips/FINAL/CLIP_INDEX.md`, `clips/FINAL/NARRATION_SCRIPT.md` - clip inventory and suggested
  English narration (no audio embedded).
- `clips/FINAL/*.mp4` - 20 silent 1080p30 clips, including the genuine live-Gemini extraction take.
- Git: recordings are excluded via `.gitignore` (`clips/`); source, docs and tests are committed.

## Honest limitations

Synthetic city/data; greedy planner; one vehicle type; plan-based unit motion; no live feeds;
13.8 FPS on software rendering; in-process session store (single free instance); free hosts sleep
on idle. This is decision support, not a dispatch system and not a claim about real lives saved.


