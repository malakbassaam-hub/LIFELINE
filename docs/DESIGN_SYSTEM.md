# Design system and wireframe
Direction: premium crisis command centre on deep navy; one memorable moment - when evidence changes, affected routes on the map visibly break (red, dotted) while untouched routes stay teal.
Palette: Deep Navy #0B1725, Panel #142437, Teal #4DE4C1 (valid), Blue #60A5FA (info/water), Amber #F59E0B (needs verification), Red #EF4444 (invalid), Ice #F3F7FF, Muted #A9BACD.
Type: Schibsted Grotesk (fallback Segoe UI), tabular numerals for data, sentence case, no all-caps labels.
Status is never colour-only: every state has an icon and a word (✓ valid, ✕ invalid, ⏸ blocked until verified, ⟲ timing shifts, ◷ stale); roads use line styles (solid / dotted / dashed) plus ✕ and ? markers.
Accessibility: skip link, visible focus, keyboard-reachable zones, `aria-live` impact banner, reduced-motion respected, responsive down to phone width.
```
+--------------------------------------------------------------------------------------+
| LIFELINE  scenario            [clock] [plan status] [extraction mode]                |
| SYNTHETIC DATA banner                                                                |
+-------------+------------------------------------------+-----------------------------+
| Guided steps| KPIs: reports | disputed | free | teams |  | Tabs: Plan Deps Compare     |
| Feed        | Impact banner (what broke, re-plan btn)  |       Verify Agents Ledger  |
| Controls    | MAP: zones, roads, shelters, routes      | tab content                 |
|             | legend                                   | Approval + critic checks    |
+-------------+------------------------------------------+-----------------------------+
```
