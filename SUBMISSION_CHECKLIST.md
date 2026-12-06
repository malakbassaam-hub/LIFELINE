# LIFELINE V3 - Final Submission Checklist

Updated: 2026-12-06. Source checkpoint: `f68e140`. Owner-approved UI and engine are frozen.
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
| Permanent public deployment | **BLOCKED** | no GitHub remote/auth or Render session |

**The one browser failure:** the `>= 20 FPS` floor at 1920x1080 on software rendering, measured
**13.8 FPS** (Intel UHD/SwiftShader). Threshold and visuals were not weakened. Functional checks all pass.

## Owner actions (required for final submission)

### 1. Live Gemini (clip 12 + final live check)

Run in PowerShell from the project directory:

```powershell
Set-Location "C:\Users\user\LIFELINE\LIFELINE_V3"; .\scripts\run_gemini_live_test.ps1
```

- Masked `SecureString` input; the key is never echoed, logged or written to disk.
- Model: `gemini-3.5-flash-lite`; API version `v1beta`; header-only key.
- After it passes, clip 12 can be recorded against the live app (do not use the rules fallback).
- If the model is temporarily unavailable, the adapter lists models and retries; report the actual
  sanitized error rather than substituting a mock.

### 2. GitHub + Render (free, no billing)

No `gh` CLI, git remote, or Render session exists on this machine, so these steps need the owner:

```powershell
# after creating an empty GitHub repo in the browser:
Set-Location "C:\Users\user\LIFELINE\LIFELINE_V3"
git remote add origin https://github.com/<YOUR-ACCOUNT>/<YOUR-REPO>.git
git push -u origin master
```

Then on https://dashboard.render.com: New -> Blueprint/Web Service -> connect the repo.
`render.yaml` already defines: free plan, `HOST=0.0.0.0`, `PORT=8000`, `PYTHON_VERSION=3.12`,
`LIFELINE_EXTRACTOR=gemini`, `GEMINI_API_VERSION=v1beta`, `GEMINI_MODEL=gemini-3.5-flash-lite`,
and `GEMINI_API_KEY` with `sync: false`.
In Render, set `GEMINI_API_KEY` as a secret (never commit it). Deploy, then verify the public URL:
landing, all seven tabs, network selections, crisis step, replan, approval, live Gemini, visitor
session isolation, responsive widths, and a clean browser console.

Do **not** submit a temporary Cloudflare tunnel as the production deployment.

## Submission assets on disk

- `README.md` - overview, verified status, limitations.
- `docs/DEVPOST_FINAL.md` - Devpost description (no public URL claimed while deployment is blocked).
- `docs/ARCHITECTURE.md`, `docs/architecture.svg` - architecture.
- `reports/TEST_REPORT.md` - PASS/FAIL/BLOCKED evidence and the FPS finding.
- `reports/benchmark.md`, `reports/benchmark.json` - synthetic benchmark.
- `reports/screens/` and `reports/screens/run_final/` - genuine acceptance screenshots.
- `clips/FINAL/CLIP_INDEX.md`, `clips/FINAL/NARRATION_SCRIPT.md` - clip inventory and suggested
  English narration (no audio embedded).
- `clips/FINAL/*.mp4` - 19 silent 1080p30 clips. Clip 12 is intentionally absent until the key is used.
- Git: recordings are excluded via `.gitignore` (`clips/`); source, docs and tests are committed.

## Honest limitations

Synthetic city/data; greedy planner; one vehicle type; plan-based unit motion; no live feeds;
13.8 FPS on software rendering; in-process session store (single free instance); free hosts sleep
on idle. This is decision support, not a dispatch system and not a claim about real lives saved.

