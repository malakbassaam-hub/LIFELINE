# LIFELINE V3 - Test Report

Date: 2026-12-06
Checkpoint: `f68e140` (owner-approved UI and engine)
Environment: Windows 11 laptop, ~8 GB RAM, Intel UHD graphics, Chromium software rendering
(Playwright 1.5x, Python 3.12 for browser tests; Python 3.14.7 for engine tests).

## Verdict

| Area | Result | Evidence |
|---|---|---|
| Engine unit tests | **PASS 49/49** | `py -3 -m unittest discover -s tests` (ResourceWarnings only) |
| Browser acceptance | **FAIL 1 of 57** (56 PASS) | `tests/ui_check.py`; only the FPS floor failed |
| Headed navigation E2E | **PASS** | `e2e_accept.py`; 7 tabs, autoplay, network, approval, replan, ledger |
| Benchmark reproduction | **PASS** | `reports/benchmark.md`, `reports/benchmark.json` |
| Live Gemini extraction | **PASS (owner-run)** | Clip 12 shows `Extractor: gemini:gemini-3.5-flash-lite` and `Gemini live: 1 ok`; the agent did not run the call |
| Gemini failure degradation | **PASS** | UI completes and shows "Gemini unreachable (NETWORK): deterministic rules in use" |
| Permanent deployment | **BLOCKED** | No GitHub remote / `gh` authentication / Render session available |

## Browser acceptance detail

Command: `python tests/ui_check.py reports/screens/run_final`

All functional checks PASS, including:
- Map data equals engine data (zones, roads, shelters, teams, routes, bridges).
- Units follow planned routes; movement and speed control work.
- Road closures/disputes carry non-colour markers; evidence pulses appear.
- Draft re-plan appears before approval; approval blocked while affected.
- Briefing cites evidence; focus mode (team, road, shelter, decision, evidence, agent) lights the
  related set and dims the rest; Escape restores.
- Network nodes/edges equal engine relations; propagation is computed from real dependencies.
- Re-plan preserves unaffected decisions, compare view is correct, approval is human-only.
- Crisis-history replay rebuilds the past from evidence.
- Zoom, pan, reset, fullscreen, Lite mode, reduce motion.
- Responsive layouts at 1920x1080, 1366x768, 1024x768, 768x1024, 390x844: no horizontal overflow.
- Autoplay runs the full real scenario and stops for human approval.
- Gemini unreachable: the app completes the scenario using the labelled rules fallback.
- No console or page errors in any session.

### The one failure (not hidden, not relaxed)

`playback stays interactive (>= 20 fps ... )`: measured **13.8 fps** at 1920x1080 with software
rendering. Heap 10 MB; 4,193 DOM nodes; 1,917 SVG scene elements; 1,295 static city elements.
The 20 fps threshold was **not** lowered and no visuals were removed to make it pass. This is an
environment limitation of the Intel UHD/SwiftShader test machine; headed runs on the owner's normal
GPU were visually smooth. See "Known limitations".

## Gemini

- Adapter tests: `tests/test_gemini_resolution.py` PASS (normalization, header-only key,
  404 -> ListModels -> retry).
- Endpoint/header contract verified: `POST .../v1beta/models/{model}:generateContent`,
  `x-goog-api-key` only. No key is stored in the repository or the environment.
- The owner ran the live call via the masked script; clip 12 is the evidence. The agent did not re-run it.
  The clip's briefing panel stays `Template, no model`, so claim live extraction, not a live briefing.

## Benchmark (synthetic; measured)

From `reports/benchmark.md`: 20 seeded flood trials, 1-3 random changes each; the independent critic
is the ground truth. Original plan invalid in 20/20 trials.

| Metric | Baseline | Full re-plan | LIFELINE |
|---|---:|---:|---:|
| Violating decisions left | 80 | 0 | 0 |
| People assigned to invalid missions | 718 | 0 | 0 |
| Invalid decisions detected | none | not reported | 100% (precision 100%) |
| Still-valid decisions preserved | 100% (invalid plan) | 35.2% | 67.6% (100% with priority insertion off) |
| Untouched decisions preserved | 100% | n/a | 100% |
| Median time | 0 ms | 1.58 ms | 6.37 ms (assess 0.42; p95 10.89) |

Priority insertion (100 seeded trials): triggered 73 times; tier-1 SLA overrun 12,837 min without vs
7,290 min with; 327 lower-priority missions rescheduled; all plans passed the critic; people served
unchanged. This is a planning simulation, not a rescue outcome.

## Known limitations

- 13.8 FPS at 1080p on software rendering; the UI remains interactive but below the 20 FPS target.
- Sessions are in-process memory; a free single-instance host is required (no multi-instance sharing).
- Free hosts sleep on idle; first request after sleep is slow.
- Synthetic city and data; greedy (non-optimal) planner; one vehicle type; no live feeds.
- 20 silent clips are present. Clip 12 contains a genuine live Gemini extraction (`gemini-3.5-flash-lite`, `Gemini live: 1 ok`); its overview briefing panel remains labelled `Template, no model` in that take, so do not claim a live briefing from this clip.


