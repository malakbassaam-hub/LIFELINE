# Prior art and competitors (limited research, 2 Dec 2026)

**Verified in this session (search results read):**
- Multi-agent plan repair is an established research area: Komenda, Novak, Pechoucek, "Decentralized Multi-agent Plan Repair in Dynamic Environments" (arXiv:1202.2773, AAMAS 2012). Their survey of the field notes repair often, but not always, beats replanning.
- Wu et al., "Agile Planning for Real-World Disaster Response" (IJCAI 2015): agent planner instructing responders, replanning after plan rejection (MMDP).
- White, Tate, Rovatsos, capability-aware *maintenance* of plans by BDI agents (IJAOSE 2017): anticipatory plan repair for emergency response using dependency knowledge.
- Assumption-based truth maintenance (ATMS) is cited in the planning literature (Drake executive, arXiv:1401.4606). Truth-maintenance ideas are decades old.
- GitHub `kishanandavarapu-alt/DisasterResponseManagement` (MIT, 8 commits, 0 stars): Gemini + FastAPI + Firestore pipeline that cross-verifies 5 conflicting reports. No dependency tracking or re-planning.

**Not verified** (general knowledge only; check before claiming anything): commercial crisis platforms (alerting, GIS common operating pictures, incident command suites) and other hackathon entries. Two other repos you listed were not inspected.

**Conclusion.** "Dependency-tracked plan validity with minimal repair" is *not a new scientific idea*. Do not say "first". What is a fair claim:
a working, inspectable product that combines (1) LLM extraction with grounded validation, (2) evidence provenance for every decision, (3) disputed-evidence handling that
plans conservatively and says what to verify, (4) minimal re-planning with a human-readable diff, and (5) an independent critic and tamper-evident ledger - in a demo that runs live.
Weak points versus competitors: single scenario, synthetic data, greedy planner, small AI surface (extraction only), no live data feeds.
