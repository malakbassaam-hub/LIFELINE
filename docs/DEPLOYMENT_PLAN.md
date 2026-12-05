# Deployment plan (NOT TESTED; free-tier limits NOT VERIFIED)
The app is one stdlib process serving API + UI, sessions in memory, no database: it needs **one always-on instance** (several instances would not share sessions).
1. Local first: `python run.py`.
2. Container: `docker build -t lifeline . && docker run -p 8000:8000 lifeline`.
3. Free hosts to evaluate during Gate Zero (check current limits and whether a card is required): Hugging Face Spaces (Docker), Render, Google Cloud Run, Fly.io. Prefer one that does not sleep during judging (8-12 Dec) or warn judges about a cold start in the README.
4. Set `HOST=0.0.0.0`, `PORT` from the host, secrets as host environment variables. Keep `LIFELINE_EXTRACTOR=rules` as the safe default; enable Gemini only after `scripts/gemini_smoke.py` passes.
5. After deploy: run `tests/ui_check.py` against the public URL (edit the base URL), test on a phone, test with two browsers (session isolation).
