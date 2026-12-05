# Windows 11 setup, step by step
1. **Python**: install Python 3.10 or newer from python.org. In the installer tick *Add python.exe to PATH*. Check: open PowerShell and run `python --version`.
2. **Unzip** LIFELINE_V3_Final.zip, open the folder, click the address bar, type `powershell`, press Enter.
3. **Run**: `python run.py` -> open http://127.0.0.1:8000. (If port 8000 is busy: `$env:PORT=8010; python run.py`.)
4. **Self-check**: `python -m unittest discover -s tests` should end with `OK`. Press *Autoplay the whole story* and watch it finish; the pill at the top says `Gemini not configured: deterministic rules (simulation)`.
5. **Gemini (live)**: create a key in Google AI Studio, then in the same PowerShell window:
   `$env:GEMINI_API_KEY="YOUR_KEY"; $env:LIFELINE_EXTRACTOR="gemini"; python scripts/gemini_smoke.py` -> expect PASS lines. If the model name is rejected set `$env:GEMINI_MODEL="<a model your key can use>"`.
   Then `python run.py`: the pill shows `Gemini live: N ok`. If Gemini fails the pill says so and the rules fallback keeps working. Press *Write with Gemini* in the briefing card.
6. **Slow computer?** Press **Lite** and **Reduce motion** on the map.
7. **Optional browser tests**: `pip install playwright` then `playwright install chromium` then `python tests/ui_check.py`.
8. **Deploy**: docs/DEPLOYMENT_PLAN.md (Dockerfile included). Never commit your key.
