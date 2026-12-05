# LIFELINE demo script — seven-view build (2:30)

Target: **2:30**, English voiceover, 1920×1080, 30 or 60 fps.
Record only the running app. Say aloud: synthetic data, fictional city, decision support only.

## Before recording

1. Serve the repo locally: `python -m http.server 8123 --directory web` (or the project's existing server).
2. Use a fresh browser profile, or clear `localStorage` so the landing page appears:
   `localStorage.removeItem("lifeline-intro")`.
3. Open `http://127.0.0.1:8123/` and click **Reset** in the guided-stepper bar.
4. Confirm the header reads **Plan validated, awaiting approval** or **No plan yet**, not an approved session.
5. Do a silent run once. The scenario is deterministic, so the second run matches.

## Shot list and narration

Read only the **Narration** column. Times assume the click lands on the first frame shown.

| Time | Screen and action | Narration |
|---|---|---|
| 0:00–0:10 | Landing page. Do not click. Hold on the headline, the app image and the two buttons. | A good emergency plan can become a bad plan the moment reality changes. LIFELINE is a crisis command center that treats a plan as a living decision, not a document. |
| 0:10–0:24 | Click **Explore LIFELINE**. On Overview, point to the KPI row, the city picture, then **Command status**. Rest on **Human approval pending** and **Next action**. | This is Ardenmere, a fictional city under flood. Reports, teams, shelters and roads are live engine state, not a mock dashboard. Nothing is dispatched. Every plan waits for a person. |
| 0:24–0:36 | Click **Run step 1**. The plan appears on Response Plans. Point at the unserved cases and the evidence chips on a decision. | Ten field reports arrive. The engine grounds each claim, drops duplicates, quarantines an injection, and builds Plan P1 from verified evidence only. |
| 0:36–0:50 | Open **Intelligence**. Point at the feed filters, the quarantined report and **Verify next**. | Intelligence is where trust is earned. The feed marks duplicates, echo reports and disputes. The verification queue is ordered by how many people each answer unlocks. |
| 0:50–1:04 | Open **Live Map**. Click one team to enter focus mode. Show the faded context panel, then press **Escape**. | On the live map, selecting a team enters focus mode. Everything unrelated fades, and the panel shows that team's mission, route and the evidence behind it. |
| 1:04–1:20 | From Live Map, click **Run step 2**. Hold while amber links travel the dependency graph and routes sever. The banner turns red: **Plan needs re-planning**. | Then a bridge closes. Amber links travel the real dependency graph. Routes sever, decisions become invalid, and the plan is flagged unsafe before anyone is harmed by it. |
| 1:20–1:34 | Open **Decision Network**. Point along one chain, click a node to open the **Decision intelligence network** modal, then press **Escape**. | The Decision Network makes the chain explicit. Reports feed evidence, evidence feeds decisions, decisions use teams, zones and shelters. Every link is inspectable. |
| 1:34–1:50 | Click **Run step 4**, then **Run step 5**. Open **Response Plans** and the **Compare** tab. Point at kept, removed and added, then the critic chip. | LIFELINE repairs only what broke. Plan P2 keeps five decisions, removes seven and adds twelve, while preserving every untouched decision. The independent critic passes it. |
| 1:50–2:06 | In the approval panel, check **I have read the warnings**. Show that **Approve plan** was disabled before the check. Click **Approve plan**. The view switches to Live Map and playback starts. | This is the line LIFELINE will not cross. Approval is disabled until the operator acknowledges the critic's warnings. When a person approves, the decision is written to the ledger, and only then do teams move. |
| 2:06–2:20 | Open **Audit & History**. Point at **Chain intact**. Click **Verify chain**, then switch to **Crisis history** and drag the time slider back to about T+40. | Audit and history make the system contestable. The ledger is hash-chained, so any altered entry breaks it. Crisis history replays the city at an earlier time, read-only. |
| 2:20–2:30 | Open **AI Agents**. Point at **Rules fallback** and **Collector only**. Pause, then end on the synthetic-data banner. | Only the collector may call a language model. Every other step is deterministic code, and failures fall back visibly. Synthetic data, fictional city, decision support only. A person decides. |

## Optional 60-second cut

Keep 0:00–0:10, 1:04–1:20, 1:34–1:50 and 1:50–2:06. Drop the view tour. The story still lands:
change arrives, the plan is repaired, a human approves.

## Claims that are safe to make

- Deterministic engine, independent critic, hash-chained ledger, replay from the evidence log.
- 43 engine tests, 57 browser checks, reproducible benchmark.
- Plan P2 preserves 3/3 untouched decisions; the comparison states 5 kept, 7 removed, 12 added.
- Zero console errors, zero failed responses in the final browser audit; no horizontal overflow at 1920, 1440, 1366, 1280 and 390 px.

## Do not claim

- Live Gemini was verified in this recording. The badge shows **Rules fallback** unless a real key is set.
- Real maps, real people, real dispatch, or lives saved.
- Firefox, Safari, physical mobile or screen-reader certification.
- A public deployment. This demo runs locally.

## If the autoplay path is preferred

Click **Watch the Demo** instead of **Explore LIFELINE**. Autoplay resets the scenario, builds Plan P1, simulates an operator approval, then runs through the bridge closure, the network propagation, the re-plan and the comparison. It ends on Response Plans with Plan P2 waiting for a real human approval. Take over there: acknowledge the warnings, approve P2, then tour Audit and AI Agents. Do not narrate the simulated P1 approval as a real human decision.
