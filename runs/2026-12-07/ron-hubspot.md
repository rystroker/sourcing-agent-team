# Ron's HubSpot list, 2026-12-07

One line per change: builder, what to change, why. Nothing here was written to HubSpot by the agents in this run. Ron works the list Fridays 3 pm ET (Ryan, 2026-12-04); every item carries a status. The agents do not message Ron.

## Blocked / flagged
- No contacts to load: Skip Tracing is on hold.
- No pull-backs today: no loop has passed its clock (the first 15-business-day clock ends 2026-12-21).
- Every item was checked read-only in HubSpot today (2026-12-07, about 6:15 am ET) before it was listed. Line 2 (a required HOLD reason) cannot be checked through the connector.
- Dropped as already true: the owner-to-blank master list (1,298 companies). 40 of 40 companies sampled from the list read Unassigned today (query: `SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE hs_object_id IN (<40 sampled ids>) GROUP BY hubspot_owner_id`). JR Homes (31650454351) reads 4 - Engaged: done.

| # | Builder / record | What to change | Why | Status |
|---|---|---|---|---|
| 1 (urgent) | Weaver Homes (Mike Lipman's Rough) | Merge the two records 56012774916 and 61859839855 (both named Weaver Homes, both owned by Michael Lipman, both 3 - Working), and say which id survives | The Rough tracks 57101861239, which HubSpot does not return (again today, board pull). Michael's 2026-12-01 email sits on 61859839855, so the Loop reads Weaver as untouched | To do (since 2026-12-02) |
| 2 (urgent) | Builder Deal Pipeline, HOLD stage | Make a reason required before a deal can move to HOLD | Ryan, 2026-12-04: a deal cannot go to HOLD without a reason. NovaCasa_BellaBrooke_RDU (68837055927) still reads HOLD today with no reason on record | To do (since 2026-12-04) |
| 3 (urgent) | Company properties: callback date (date), call outcome (dropdown), cadence arm (Loop / Control) | Create on COMPANY, or name the properties to use. "Latest Call Outcome" (`latest_call_outcome`) exists; say if that is the one to use for call outcome | No callback or arm property exists (property search today; Scoreboard CB1 returns an error): callbacks cannot be counted and the split-test arm lives only in a file | To do (carried) |
| 4 | Massengill Design-Build (30631757861; Mike Lipman's Rough) | Fix the name: "Massengill Deisgn and Build" to "Massengill Design-Build" | The typo keeps the Call List from matching the record (name read today) | To do (since 2026-12-04) |
| 5 | TruForge Homes (Ben Conte's Rough) | No action for Ron: the agents create the company and its contact, with Ben as owner, after a duplicate check, in an attended session with Ryan's yes. Listed so Ron knows a new record will appear | In Ben's Rough since 2026-12-03; no HubSpot company matched, so no touch on it can be read | To do (agents, attended) |
| 6 | Concept 8 Llc (Ben Conte's Rough) | Confirm company 39089794103 "Concept Eight" is the same builder | Call List match below the gate again today; Ben's two emails of 2026-12-03 sit on that record | To do (carried) |
| 7 | Windstone Crossing Inc; Victory Builders of America; Upright Builders; Brandywine Homes; CW Audubon Two; Lob West | Confirm each HubSpot match (candidates in `decisions-hubspot.csv`) | Match below the gate; ranked with the flag | To do (carried) |
| 8 | Company id 60790990962 (no name) | Add the company name, or merge into the right record | Michael's sent emails sit on it (Scoreboard, carried from 2026-11-29) | To do (carried) |
| 9 | Deal properties: county stage at first touch, county filing date, loan-need date; a required Lost reason | Create (`CLAUDE.md` Open items) | The closed loop needs the fields | To do (carried) |
| 10 | Christopher Hubler's companies | No change yet: 161 companies still read Christopher Hubler as owner today. Listed for Ryan to decide which go blank and which go through cleanup | Hubler has left; query: `SELECT hubspot_owner_id, COUNT(*) FROM COMPANY GROUP BY hubspot_owner_id` (2026-12-07: Unassigned 4,965, Ben Conte 593, Michael Lipman 483, Christopher Hubler 161) | Waiting on Ryan |
