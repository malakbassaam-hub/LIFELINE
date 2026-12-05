# Architecture
Diagram: `docs/architecture.svg` (open in a browser).

```
 reports ──► Collector ──► EvidenceStore ──► World view ──► Priority ──► Planner ──► Plan (decisions + Dep snapshots)
 (text)     guard→dedupe→   (append-only     (single place    rules      constrained     │
            extract→validate  evidence)       for all rules)             greedy          ▼
                                                                  Validity Engine ◄── new evidence
                                                                  (affected? why?)         │
                                      Independent Critic ◄── plan   Replanner (keep valid, retime, plan only uncovered demand)
                                                │                                          │
                                         Human approval ◄──────── Plan diff ◄──────────────┘
                              every step ──► hash-chained Ledger + agent Trace
```
Stdlib-only Python; HTTP server + vanilla JS UI. One isolated in-memory session per browser (header `X-Session`).

## Where the AI is, and where it is not
Only the **Collector** may use a language model (Gemini) to read free text. Its output is *data*: every claim must name a known entity,
use an allowed attribute, carry a number that appears in its quote, and the quote must occur in the report (`extract/guard.py`).
Everything that decides anything - evidence resolution, priority, planning, validity, critic, approval - is deterministic and tested.
Offline, a rules extractor does the same job (labelled "simulation" in the UI). If Gemini fails the report is either re-read by the
rules extractor (labelled `rules (fallback after CODE)`) or marked `extraction_failed`; nothing is invented.

## Declared rules (shown to users, covered by tests)
- Trust ranks: official 4 > field team / facility / operator 3 > citizen 2 > unverified / registry 1.
- Per source only the latest observation counts; observations expire (road 90, shelter 120, team 90, head-count 60, hazard 45 min).
- Road/shelter/team conflicts: newest wins unless a higher-ranked source (or an equal one within 20 min) disagrees -> **disputed**.
  Disputed = planned conservatively (road closed, team unavailable, minimum capacity) and queued for verification.
- Head-counts/hazard: the highest-trust tier present decides (an unverified "40" never overrides a citizen's "14").
- Tiers: P1 water rising + vulnerable; P2 either; P3 otherwise. Ties: more vulnerable, more people, earlier report.

## Decision Validity Engine
Each decision stores `Dep` snapshots (subject, attribute, value, status, evidence ids) for its zone head-count, every road on its route,
its shelter's free places and its team. `assess()`:
1. compares snapshots with the current world; only decisions with a changed dependency are re-checked;
2. classifies: `invalid` (confirmed constraint broken), `blocked_unverified` (relies on disputed evidence), `retime`, `stale_risk`, `still_valid`, `unchanged`;
3. propagates through shared resources: shelter capacity (keep missions in priority order while they fit), team sequence, zone demand;
4. reports what changed, which decisions it hit, and the evidence ids.
`replan()` keeps every surviving decision (re-timing or re-routing where its team sequence shifted), then plans only the uncovered demand.
Each decision also lists **tripwires**: the exact conditions under which it stops being valid.

## Limits (be honest in the pitch)
Greedy planner (not optimal; OR-Tools can replace `make_plan` later); no preemption of already-planned missions by a new higher-priority case;
one vehicle type; times are minutes after dispatch, not wall-clock; head-count "need" is the reported figure, not ground truth.

## v2 additions
- **Draft re-plan** (`pipeline._make_draft`): whenever new evidence breaks the plan, the planner prepares a repair on copies, the critic reviews it, and it waits for a person. Accepting applies exactly that draft if no evidence changed since (otherwise it is recomputed).
- **Priority insertion** (`replan.replan`): if a new case outranks work that is only queued, lower-priority missions are released and re-planned behind it, but only if tier-1/2 SLA overrun falls by at least 15 minutes. Released missions are listed as "rescheduled for higher priority".
- **Crisis history** (`Session.as_of`): the evidence log is filtered to time t and resolved again, so past roads, shelters, head-counts and the plan version in force are reconstructed from data, not stored pictures.
- **Situation briefing** (`briefing.py`): facts are built from engine state with evidence ids; sentences must cite fact ids and may only contain numbers/identifiers present in those facts. Failures fall back to the template with the reason shown.

## V3 additions
- **Digital twin** (`web/city.js`, `web/map.js`): a fixed-seed procedural isometric city. Roads, zones, shelters, depots, routes and team positions are drawn from engine data (same coordinates, same node paths); bridges are roads that cross the river polyline; buildings, trees and the two hospitals are illustrative scenery and labelled as such. Static scenery is built once; only roads, routes, pins and units update. Lite mode skips shadows, trees and details.
- **Focus mode** (`web/focus.js`): one selection (team, road, zone, shelter, decision, evidence, report, agent) computes a related set from engine data; map, network, feed and plan cards fade or light up from that same set.
- **Decision intelligence network** (`web/net.js`): report -> evidence -> decision -> team/zone/shelter, built from the plan's dependency snapshots; changed evidence lights its real edges.
- **Claim-level briefing verification** (`briefing.verify_facts`, `validate`): a fact survives only if its cited evidence exists and states the claimed value; a sentence survives only if its numbers, identifiers and status words appear in the facts it cites.
- **Gemini status**: the UI shows live / degraded / not configured from real call counts.
