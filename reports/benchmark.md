# Benchmark (measured)

Command: `python -m lifeline.bench --trials 20 --seed 2026`. Synthetic flood trials on the Ardenmere graph, 1-3 random changes per trial
(road closure, shelter cut, team breakdown, bigger head-count, disputed road). Ground truth = independent critic. 20 of 20 trials
made the original plan invalid. **This shows the mechanism works on synthetic data; it is not evidence about real disasters.**

| Metric | Baseline (no tracking) | Full re-plan (no tracking) | LIFELINE |
|---|---:|---:|---:|
| Violating decisions left in the plan | 80 | 0 (0 violations) | 0 (0 violations) |
| People assigned to invalid missions | 718 | 0 | 0 |
| Invalid decisions detected | none (0%) | not reported | 100.0% of violation instances; precision 100.0% |
| Still-valid decisions preserved | 100% (but plan is invalid) | 35.2% | 67.6% (100.0% with priority insertion off) |
| Untouched decisions preserved | 100% | n/a | 100.0% |
| People served after repair | n/a | 1958 | 1958 |
| Median time (ms) | 0 | 1.58 | 6.37 (assess 0.42; p95 10.89) |
| Unserved cases reported with a reason | none | yes | in 7 trials |
| "No route" claims independently re-checked | n/a | n/a | 5 checked, 0 wrong |

### Priority insertion (new tier-1 case arrives while lower-priority work is queued)
100 synthetic trials (seed 7): insertion triggered in 73; total tier-1 SLA overrun 12837 min without vs **7290 min with**; 327 lower-priority missions rescheduled; every plan passed the critic: True; people served unchanged: True.

Limits: the planner is a greedy heuristic (not optimal); full re-plan keeps decisions only by chance of identical output; "served people" is a planning
figure, not a rescue outcome; ground truth shares the evidence resolver with LIFELINE (the critic does not share planner or validity code).
