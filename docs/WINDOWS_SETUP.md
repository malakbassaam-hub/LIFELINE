# Windows 11 setup, step by step
1. **Python**: install Python 3.10+ from python.org. Tick *Add python.exe to PATH*. Verify: `& "C:\Users\user\AppData\Local\Programs\Python\Python312\python.exe" --version`
2. **Unzip** LIFELINE_V3_Final.zip → `C:\Users\user\LIFELINE\LIFELINE_V3`. Open folder, address bar → `powershell` → Enter.
3. **Run**: `& "C:\Users\user\AppData\Local\Programs\Python\Python312\python.exe" run.py` → open http://127.0.0.1:8000
4. **Self-check**: `& "C:\Users\user\AppData\Local\Programs\Python\Python312\python.exe" -m unittest discover -s tests` → `OK`
5. **Gemini (live)**: Create key at https://aistudio.google.com. In same PowerShell:
   `$env:GEMINI_API_KEY="YOUR_KEY"; $env:LIFELINE_EXTRACTOR="gemini"; & "C:\Users\user\AppData\Local\Programs\Python\Python312\python.exe" scripts/gemini_smoke.py`
   Expect PASS lines. If model rejected: `$env:GEMINI_MODEL="gemini-3.5-flash-lite"` (or your key's model).
   Then `& "C:\Users\user\AppData\Local\Programs\Python\Python312\python.exe" run.py` → pill shows `Gemini live: N ok`.
6. **Slow computer?** Press **Lite** and **Reduce motion** on the map.
7. **Optional browser tests**: `pip install playwright` → `playwright install chromium` → `& "C:\Users\user\AppData\Local\Programs\Python\Python312\python.exe" tests/ui_check.py`
8. **Deploy free (no Docker, no billing)**:
   - **Render**: Push to GitHub → New Web Service → connect repo → uses `render.yaml` → set `GEMINI_API_KEY` in dashboard
   - **Fly.io**: `flyctl launch` (uses `fly.toml`) → `flyctl secrets set GEMINI_API_KEY=...` → `flyctl deploy`
   - **Railway**: Connect GitHub repo → uses `railway.toml` → set `GEMINI_API_KEY` in dashboard
   - **Quick demo URL (temporary)**: `cloudflared.exe tunnel --url http://127.0.0.1:8000` → gives `https://*.trycloudflare.com`
9. **Public demo URL (this session)**: https://know-adapter-agency-newton.trycloudflare.com (temporary, no uptime guarantee)
