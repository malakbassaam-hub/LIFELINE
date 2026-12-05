# Devpost draft (edit after your own testing; delete anything you did not verify)
**Inspiration.** In a flood, a plan that was right at 18:00 can be wrong at 18:45, and nobody can tell which parts broke.
**What it does.** LIFELINE turns reports into evidence, builds a plan where every decision records the evidence it relies on, and when conditions change it identifies the decisions that broke, explains why, repairs only those, and asks a person to approve a side-by-side comparison. It marks disputed evidence, plans conservatively around it, and tells operators what to verify first.
**How we built it.** Python standard library engine (evidence resolver, priority rules, constrained planner, dependency-tracked Validity Engine, independent critic, hash-chained ledger) with a Gemini-powered collector whose output is validated against the report text; vanilla JS command-centre UI.
**Innovation (claim carefully).** Plan repair and truth maintenance are established ideas; our contribution is packaging them with LLM extraction guarded by grounding checks, evidence provenance per decision, disputed-evidence handling, tripwires and a verification queue, in a live demo.
**Agents.** A collector (Gemini, validated) reads reports; deterministic planner, validity engine and independent critic collaborate: when evidence breaks a plan the planner drafts a repair and the critic checks it before a person sees it; an evidence-grounded briefing writer explains the situation with every sentence tied to facts.
**Measured results.** See `reports/benchmark.md` (synthetic seeded trials; not real-world outcomes).
**Limits.** Synthetic data, greedy planner, no live feeds, not for real emergencies.
**Built with.** Python, Gemini API (optional), HTML/CSS/JS, Playwright (tests).
