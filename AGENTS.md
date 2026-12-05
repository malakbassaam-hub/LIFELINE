# Instructions for coding agents (Codex, Copilot, OpenCode, Kiro, Claude Code)

Goal: ship LIFELINE for the Zyrelyx Global AI Hackathon. Read ARCHITECTURE.md first.

## Hard rules
- Standard library only at runtime. Do not add dependencies without asking the owner.
- Never weaken a test to make it pass. Never claim a result you did not run. Use PASS / FAIL / BLOCKED / NOT TESTED.
- The engine (`lifeline/`) must stay deterministic and the critic (`critic.py`) must not import planner or validity code.
- Only the Collector (`extract/`) may call a language model. Model output is data: always pass it through `guard.validate_claims`.
- Data is synthetic. Do not add real maps, real people, or claims about saving lives.
- No secrets in the repo. Keys come from environment variables.
- Do not copy code from the owner's earlier projects (for example Kora) into this repo.

## Workflow
1. `python -m unittest discover -s tests` must be green before and after your change.
2. One task per branch; small commits; update `reports/TASK_LOG.md` (date, task, files, test result).
3. Do not edit another agent's files while its task is open (see ownership below).

## Suggested ownership (adjust to your quotas)
- Engine/integration (`lifeline/`): Codex or Claude Code. Tests (`tests/`): Copilot. UI (`web/`): OpenCode. Review: Claude.

## Acceptance criteria per area
- Engine: all unit tests pass; benchmark reproduces (`python -m lifeline.bench`); critic reports 0 violations on every plan the system proposes.
- UI: `python tests/ui_check.py` passes; no console errors; keyboard reachable; status never conveyed by colour alone.
- Gemini: `python scripts/gemini_smoke.py` passes with a real key; failures degrade to the labelled rules fallback, never to invented data.
