# Devpost description (edit; delete anything you did not verify yourselves)
**Tagline.** When reality changes, so must the plan.
**Inspiration.** In a flood a plan that was right at 18:00 can be wrong at 18:45, and nobody can see which parts broke or why.
**What it does.** LIFELINE reads reports (Gemini with validation, or deterministic rules), keeps every piece of evidence with its source and age, and builds a plan where each decision records the evidence it relies on and the conditions that would break it. When evidence changes it shows the change travelling through a live dependency network, marks the broken decisions, prepares a repair, has an independent critic check it, and waits for a human. Disputed information is planned around conservatively and ranked for verification. A living isometric digital twin shows roads, bridges, zones, shelters and teams moving on the plan.
**How we built it.** Python standard library (evidence resolver, declared priority rules, constrained planner with priority insertion, Decision Validity Engine, independent critic, hash-chained ledger), a Gemini collector and briefing writer whose output must pass code-level grounding checks, and a dependency-free SVG/JS front end.
**Agents.** Collector (LLM, guarded), Evidence Verifier, Planner, Validity Engine, Critic, Briefing writer. Planner drafts repairs autonomously; the critic gates them; a person approves.
**Challenges.** Keeping the AI useful but never authoritative: every claim is checked against evidence; the engine stays deterministic and testable.
**Measured results.** See reports/benchmark.md (synthetic, seeded; not real-world outcomes). 43 engine tests and 57 browser checks pass in our build environment.
**Live demo:** https://know-adapter-agency-newton.trycloudflare.com (temporary Cloudflare tunnel; permanent deploy on Render/Fly/Railway via repo)
**Limits (honest).** Synthetic data and city, greedy planner, one scenario, no live feeds, plan-based unit motion, not for real emergencies.
**Built with.** Python, Gemini API (optional), SVG/JavaScript, Playwright (tests).
