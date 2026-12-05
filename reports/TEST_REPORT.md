# Test report V3 (generated in the build sandbox: Linux, Python 3.12, headless Chromium, no network)
Legend: PASS / FAIL / BLOCKED / NOT TESTED. Nothing is PASS unless it ran in this build.

## Engine and API tests - `python -m unittest discover -s tests -v` - 43 tests, 43 PASS
| Test | Result |
|---|---|
| TestCollector.test_duplicate_and_echo | PASS |
| TestCollector.test_extraction_values | PASS |
| TestCollector.test_injection_quarantined | PASS |
| TestCollector.test_missing_data_then_resolved | PASS |
| TestCollector.test_validate_rejects_ungrounded | PASS |
| TestCritic.test_rejects_tampered_plans | PASS |
| TestEvidence.test_dispute_and_corroboration | PASS |
| TestEvidence.test_highest_trust_tier_decides_headcount | PASS |
| TestEvidence.test_staleness | PASS |
| TestGemini.test_hallucinated_claim_dropped | PASS |
| TestGemini.test_invalid_json_repair_then_fallback | PASS |
| TestGemini.test_no_key | PASS |
| TestGemini.test_quota_and_auth | PASS |
| TestGemini.test_retry_on_429 | PASS |
| TestGemini.test_success | PASS |
| TestGemini.test_timeout_no_fallback_does_not_invent | PASS |
| TestHTTP.test_flow | PASS |
| TestHTTP.test_static | PASS |
| TestLedgerAndApproval.test_approval_flow | PASS |
| TestLedgerAndApproval.test_determinism | PASS |
| TestLedgerAndApproval.test_ledger_integrity | PASS |
| TestLedgerAndApproval.test_sessions_isolated_and_reset | PASS |
| TestLedgerAndApproval.test_stale_plan_cannot_be_approved | PASS |
| TestPlanning.test_impact_detection | PASS |
| TestPlanning.test_initial_plan_valid_and_within_limits | PASS |
| TestPlanning.test_minimal_replan | PASS |
| TestPlanning.test_needs_verification_reason | PASS |
| TestPlanning.test_no_valid_solution | PASS |
| TestAutonomyAndPriority.test_draft_prepared_checked_and_applied | PASS |
| TestAutonomyAndPriority.test_priority_insertion_reduces_high_priority_delay | PASS |
| TestAutonomyAndPriority.test_stale_draft_recomputed_after_new_evidence | PASS |
| TestBriefing.test_gemini_failures_fall_back_labelled | PASS |
| TestBriefing.test_hallucinated_sentences_dropped_and_fallback | PASS |
| TestBriefing.test_template_cites_real_facts_and_evidence | PASS |
| TestBriefing.test_valid_gemini_briefing_accepted | PASS |
| TestBriefing.test_validate_function | PASS |
| TestHTTPv2.test_endpoints | PASS |
| TestHistory.test_as_of_reconstructs_past_state | PASS |
| TestClaimVerification.test_briefing_uses_only_verified_facts | PASS |
| TestClaimVerification.test_fact_with_wrong_value_is_dropped | PASS |
| TestClaimVerification.test_status_word_flip_is_rejected | PASS |
| TestGeminiStatus.test_status_when_not_configured | PASS |
| TestGeminiStatus.test_unreachable_gemini_degrades_visibly_and_scenario_completes | PASS |

## Browser acceptance tests - `python tests/ui_check.py` - 57 PASS of 57
Real server, real engine, headless Chromium. Includes: map/engine coordinate match, route match, units on planned routes at 7 times, road state changes,
evidence pulses, draft before approval, no auto-approval, focus mode (team, road, zone, shelter, decision, evidence, agent) with fading and map/network/feed sync,
network edges equal engine relations, change propagation along real edges, history replay, zoom/pan/reset/fullscreen, Lite, Reduce motion, speed control, autoplay,
responsive layouts (1920, 1366, 1024, 768, 390), Gemini-unreachable run (connection refused, real failure path), console errors.
| Check | Result | Detail |
|---|---|---|
| page loads, disclaimer visible, no intro with ?nointro | PASS |  |
| map zones match engine ids and coordinates | PASS |  |
| map has every engine road, shelter and team unit | PASS |  |
| drawn routes equal engine decision routes | PASS |  |
| bridges derived from river crossings are drawn | PASS |  |
| team units stay on their planned routes at 7 sample times | PASS | worst offset 0.000 map units |
| units actually move over time | PASS |  |
| simulation speed control changes playback rate | PASS | 1x -> 9.0, 4x -> 36.0 sim-min in 1s |
| road states change on the map (R5 closed, R16 disputed, others open) | PASS |  |
| closed/disputed roads carry non-colour markers (✕ and ?) | PASS |  |
| evidence pulses appear at changed locations | PASS |  |
| invalid decisions change status on the map | PASS |  |
| draft re-plan appears before approval, plan not applied | PASS |  |
| approval blocked while plan is affected | PASS |  |
| situation briefing cites evidence | PASS |  |
| nothing is dimmed before focus | PASS |  |
| focus on a team: ctx panel, team + its missions bright | PASS |  |
| focus on a team: unrelated routes, zones and city fade | PASS |  |
| focus syncs to network: related nodes bright, others dim | PASS |  |
| exit focus button restores everything | PASS |  |
| focus on a closed road: status, evidence and dependent decisions | PASS |  |
| focus on a road shows draft alternatives | PASS |  |
| clicking another element switches focus (nothing blocks interaction) | PASS |  |
| focus on a shelter: capacity and missions | PASS |  |
| Escape exits focus | PASS |  |
| focus on a decision from the plan list | PASS |  |
| focus on an evidence item | PASS |  |
| focus on an agent highlights what it touched | PASS |  |
| network nodes/edges equal engine relations | PASS | [12, 27, 7, 12, 131] |
| change propagates along real relations (hot edges = changed evidence -> affected decisions -> resources) | PASS | 32 hot edges, 8 evidence->decision pairs |
| network expands to full view | PASS |  |
| Escape closes network view | PASS |  |
| re-plan applied only after explicit action, approval still pending | PASS |  |
| compare view shows kept, removed (with reasons), added and priority-insertion trade-off | PASS |  |
| after human approval teams start moving on the new plan | PASS |  |
| units follow the NEW plan's routes | PASS |  |
| historical replay rebuilds the past (T+40: R5 open, plan P1) | PASS |  |
| back to live restores the present | PASS |  |
| zoom (wheel and button) narrows the view | PASS |  |
| drag pans the map | PASS |  |
| reset view restores the full city | PASS |  |
| fullscreen map | PASS |  |
| Lite mode removes shadows, trees and details | PASS | 685 -> 332 scene elements |
| Reduce motion disables animation | PASS |  |
| playback stays interactive (>= 20 fps, heap < 150 MB, software-rendered) | PASS | {'fps_during_playback_1920x1080_software_render': 48.6, 'js_heap_mb': 10, 'dom_nodes': 200 |
| layout at 1920x1080: no horizontal overflow, map visible | PASS | map 1100x732 |
| layout at 1366x768: no horizontal overflow, map visible | PASS | map 546x538 |
| layout at 1024x768: no horizontal overflow, map visible | PASS | map 686x538 |
| layout at 768x1024: no horizontal overflow, map visible | PASS | map 742x612 |
| layout at 390x844: no horizontal overflow, map visible | PASS | map 364x504 |
| reset returns to the empty city | PASS |  |
| first visit shows the 15-second intro | PASS |  |
| autoplay runs the whole real scenario and stops for human approval | PASS |  |
| autoplay approval of P1 is labelled as simulated in the ledger | PASS |  |
| prefers-reduced-motion is honoured at load | PASS |  |
| Gemini failure: app completes the scenario and says so | PASS | ng approval ◆ Gemini unreachable (NETWORK): deterministic rules in use |
| no console or page errors in any session | PASS |  |

Screenshots: `reports/screens/` (real captures from this run).

## Not tested / blocked (do these yourselves)
| Item | Status | Why |
|---|---|---|
| Live Gemini extraction and live Gemini briefing | NOT TESTED | No network in the sandbox. Mock-transport tests and a real connection-refused run cover the failure paths. Run `python scripts/gemini_smoke.py`, then press *Write with Gemini* |
| Windows 11 run | NOT TESTED | Built on Linux; portable stdlib code only. Follow docs/WINDOWS_SETUP.md |
| Deployed version | NOT TESTED | Not deployed |
| Real GPU performance on an 8 GB Windows laptop | NOT TESTED | Numbers below are software-rendered |
| Firefox, Safari, real phone, screen-reader audit | NOT TESTED | Chromium only |

# Benchmark (measured)

Command: `python -m lifeline.bench --trials 200 --seed 2026`. Synthetic flood trials on the Ardenmere graph, 1-3 random changes per trial
(road closure, shelter cut, team breakdown, bigger head-count, disputed road). Ground truth = independent critic. 186 of 200 trials
made the original plan invalid. **This shows the mechanism works on synthetic data; it is not evidence about real disasters.**

| Metric | Baseline (no tracking) | Full re-plan (no tracking) | LIFELINE |
|---|---:|---:|---:|
| Violating decisions left in the plan | 706 | 0 (0 violations) | 0 (0 violations) |
| People assigned to invalid missions | 6261 | 0 | 0 |
| Invalid decisions detected | none (0%) | not reported | 100.0% of violation instances; precision 100.0% |
| Still-valid decisions preserved | 100% (but plan is invalid) | 54.0% | 76.1% (99.5% with priority insertion off) |
| Untouched decisions preserved | 100% | n/a | 100.0% |
| People served after repair | n/a | 18665 | 18665 |
| Median time (ms) | 0 | 0.74 | 2.78 (assess 0.2; p95 4.93) |
| Unserved cases reported with a reason | none | yes | in 53 trials |
| "No route" claims independently re-checked | n/a | n/a | 42 checked, 0 wrong |

### Priority insertion (new tier-1 case arrives while lower-priority work is queued)
100 synthetic trials (seed 7): insertion triggered in 73; total tier-1 SLA overrun 12837 min without vs **7290 min with**; 327 lower-priority missions rescheduled; every plan passed the critic: True; people served unchanged: True.

Limits: the planner is a greedy heuristic (not optimal); full re-plan keeps decisions only by chance of identical output; "served people" is a planning
figure, not a rescue outcome; ground truth shares the evidence resolver with LIFELINE (the critic does not share planner or validity code).
