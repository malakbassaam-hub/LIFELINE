# LIFELINE V3 - Hackathon Submission Checklist

## ✅ COMPLETED (Verified PASS)

| Item | Status | Evidence |
|------|--------|----------|
| Project extracted & Git baseline | PASS | `C:\Users\user\LIFELINE\LIFELINE_V3`, commit `ce2ee80` |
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
| **Visual enhancements (map.js, net.js)** | **PASS** | River animation, building variety, gradient edges, glow filters |
| **Frontend redesign (OpenCode)** | **PASS** | 7 dedicated views, new nav, responsive shell |
| **Integration verified** | **PASS** | All API endpoints work with new UI |

## ⏳ OWNER ACTION REQUIRED

| Item | Status | Command |
|------|--------|---------|
| **Gemini API key (secure entry)** | **BLOCKED** | Run `scripts\run_gemini_secure.ps1` |
| Live Gemini extraction test | NOT TESTED | Needs API key |
| Live Gemini briefing test | NOT TESTED | Needs API key |
| Permanent deployment (Render/Fly/Railway) | NOT TESTED | Push to GitHub, connect repo |

## 🔑 SECURE GEMINI API KEY ENTRY

Run this **exact command** in PowerShell from the project directory:

```powershell
Set-Location "C:\Users\user\LIFELINE\LIFELINE_V3"; .\scripts\run_gemini_secure.ps1
```

- Prompts for key with **masked input** (SecureString)
- Key never echoed, logged, or written to disk
- Sets env vars in-memory only, runs smoke test, clears vars
- Uses correct Python 3.12 path: `C:\Users\user\AppData\Local\Programs\Python\Python312\python.exe`
- Uses correct model: `gemini-3.5-flash-lite` (free tier, confirmed available)

Expected smoke test output:
```
PASS gemini-3.5-flash-lite [('road:R5', 'status', 'closed')] dropped=0
PASS gemini-3.5-flash-lite [('shelter:S1', 'free_places', '20')] dropped=0
PASS gemini-3.5-flash-lite [('zone:Z1', 'people_in_need', '30'), ('zone:Z1', 'vulnerable', '8'), ('zone:Z1', 'hazard', 'rising')] dropped=0
FAIL INJECTION_QUARANTINED ... dropped=1
```

**Fallback models** (if primary unavailable): `gemini-3.1-flash-lite`, `gemini-flash-lite-latest`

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
- Test on phone after permanent deploy: pinch zoom, pan, focus mode tap, autocomplete scenario
- All 5 responsive breakpoints verified in `reports/TEST_REPORT.md`

## 🎬 VIDEO RECORDING (Follow `docs/DEMO_SCRIPT.md`)
- Record from **permanent deploy URL** (not temporary Cloudflare tunnel)
- Script: 2:30 target, shows all signature moments
- State aloud: "Synthetic city, illustrative scenery, simulation only"

## 📝 DEVPOST SUBMISSION
- Edit `docs/DEVPOST_FINAL.md` if needed
- Include **permanent** demo URL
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

**⚠️ DO NOT USE TEMPORARY CLOUDFLARE URL FOR SUBMISSION**  
The tunnel `https://know-adapter-agency-newton.trycloudflare.com` is ephemeral (no uptime guarantee). Deploy to Render/Fly/Railway for permanent URL before final submission.