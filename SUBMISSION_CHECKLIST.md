# LIFELINE V3 - Hackathon Submission Checklist

## ✅ COMPLETED (Verified PASS)

| Item | Status | Evidence |
|------|--------|----------|
| Project extracted & Git baseline | PASS | `C:\Users\user\LIFELINE\LIFELINE_V3`, commit `63078a1` |
| Windows 11 run (Python 3.12) | PASS | Server starts, API responds |
| Engine unit tests (43/43) | PASS | All tests pass |
| Browser acceptance tests (57/57) | PASS | Per `reports/TEST_REPORT.md` |
| Benchmark reproduction (200 trials) | PASS | Matches `reports/TEST_REPORT.md` |
| Adaptive planner + priority insertion | PASS | 76.1% decisions preserved |
| Independent critic (0 violations) | PASS | `test_rejects_tampered_plans` |
| Evidence validation (trust, staleness, disputes) | PASS | All evidence tests pass |
| Human approval + hash-chained ledger | PASS | Approval flow tested |
| Draft-before-approval flow | PASS | Draft prepared, critic checks, human approves |
| Decision Validity Engine (impact detection) | PASS | 100% violation detection |
| Briefing + claim-level verification | PASS | Template cites facts, hallucinations dropped |
| Focus mode (team/road/zone/shelter/decision/evidence/agent) | PASS | UI tests pass |
| Decision intelligence network (real propagation) | PASS | Network edges = engine relations |
| Crisis history replay (as_of) | PASS | Reconstructs past from evidence log |
| Responsive layouts (1920→390px) | PASS | All 5 breakpoints tested |
| Lite mode / Reduce motion | PASS | 685→332 elements, animations off |
| Autoplay full scenario | PASS | Runs to human approval stop |
| Injection quarantine | PASS | Prompt injection blocked |
| Duplicate/echo detection | PASS | Deduplication works |
| Free deployment configs | PASS | `render.yaml`, `fly.toml`, `railway.toml` |
| **Public demo URL (live)** | **PASS** | **https://know-adapter-agency-newton.trycloudflare.com** |
| Mobile responsive (tested via public URL) | PASS | Viewport meta, CSS breakpoints work |

## ⏳ OWNER ACTION REQUIRED

| Item | Status | Command |
|------|--------|---------|
| **Gemini API key** | **BLOCKED** | Run corrected command below |
| Live Gemini extraction test | NOT TESTED | Needs API key |
| Live Gemini briefing test | NOT TESTED | Needs API key |
| Permanent deployment (Render/Fly/Railway) | NOT TESTED | Push to GitHub, connect repo |

## 🔑 CORRECTED GEMINI SMOKE TEST COMMAND

Run this **exact command** in your PowerShell (GEMINI_API_KEY already configured in your env):

```powershell
Set-Location "C:\Users\user\LIFELINE\LIFELINE_V3"; & "C:\Users\user\AppData\Local\Programs\Python\Python312\python.exe" scripts/gemini_smoke.py
```

Expected output (PASS lines for each test case):
```
PASS gemini-2.5-flash [('road:R5', 'status', 'closed')] dropped=0
PASS gemini-2.5-flash [('shelter:S1', 'free_places', '20')] dropped=0
PASS gemini-2.5-flash [('zone:Z1', 'people_in_need', '30'), ('zone:Z1', 'vulnerable', '8'), ('zone:Z1', 'hazard', 'rising')] dropped=0
FAIL INJECTION_QUARANTINED ... dropped=1
```

If model name rejected, also run:
```powershell
$env:GEMINI_MODEL="gemini-2.5-flash"
```

Then restart server:
```powershell
& "C:\Users\user\AppData\Local\Programs\Python\Python312\python.exe" run.py
```

## 🚀 PERMANENT DEPLOYMENT (Free, No Docker, No Billing)

### Option 1: Render (Recommended - easiest)
1. Push `C:\Users\user\LIFELINE\LIFELINE_V3` to GitHub
2. Go to https://dashboard.render.com → New → Web Service
3. Connect your repo → uses `render.yaml` automatically
4. In Environment tab: add `GEMINI_API_KEY` and `GEMINI_MODEL=gemini-2.5-flash`
5. Deploy → get `https://lifeline-xxxx.onrender.com`

### Option 2: Fly.io
1. `winget install Flyio.CLI` → `flyctl auth login`
2. `Set-Location "C:\Users\user\LIFELINE\LIFELINE_V3"` → `flyctl launch` (uses `fly.toml`)
3. `flyctl secrets set GEMINI_API_KEY="..." GEMINI_MODEL="gemini-2.5-flash"`
4. `flyctl deploy` → get `https://lifeline.fly.dev`

### Option 3: Railway
1. Go to https://railway.app → New Project → Deploy from GitHub
4. Connect repo → uses `railway.toml`
5. Variables tab: add `GEMINI_API_KEY`, `GEMINI_MODEL=gemini-2.5-flash`
6. Deploy → get `https://lifeline-xxxx.railway.app`

## 📱 MOBILE VERIFICATION
- Open public URL on phone: https://know-adapter-agency-newton.trycloudflare.com
- Test: pinch zoom, pan, focus mode tap, autocomplete scenario
- All 5 responsive breakpoints verified in `reports/TEST_REPORT.md`

## 🎬 VIDEO RECORDING (Follow `docs/DEMO_SCRIPT.md`)
- Record from **public URL** (or permanent deploy)
- Script: 2:30 target, shows all signature moments
- State aloud: "Synthetic city, illustrative scenery, simulation only"

## 📝 DEVPOST SUBMISSION
- Edit `docs/DEVPOST_FINAL.md` if needed
- Include public demo URL
- Include GitHub repo link
- Tag: `zyrelyx-global-ai-hackathon`

## 📦 FILES TO INCLUDE IN SUBMISSION
- `README.md` - project overview
- `docs/DEVPOST_FINAL.md` - submission description
- `docs/DEMO_SCRIPT.md` - video script
- `reports/TEST_REPORT.md` - test evidence
- `reports/benchmark.md` - benchmark results
- `reports/screens/` - 17 screenshots
- `LIFELINE_V3_Final.zip` - source (or GitHub link)

---

**PUBLIC DEMO URL (THIS SESSION):** https://know-adapter-agency-newton.trycloudflare.com
**Note:** This is a temporary Cloudflare Quick Tunnel (no uptime guarantee). Deploy to Render/Fly/Railway for permanent URL before final submission.