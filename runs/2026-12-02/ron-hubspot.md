# Ron's HubSpot list, 2026-12-02

One line per change: builder, what to change, why. Nothing here was written to HubSpot by the agents in this run. This list is a file for Ryan to pass on; the agents do not message Ron. Ron's changes go as one dated weekly batch (Ryan, 2026-11-28); urgent items are marked.

## Blocked / flagged
- No contacts to load: Skip Tracing is on hold.
- No pull-backs today: no loop has passed its clock (the first 15-business-day clock ends 2026-12-21).
- Closed since yesterday: the five Rough builders missing from HubSpot now have a company and a contact, and the picked builders' owners were set through Ryan's access on 2026-12-01 (`runs/2026-12-01/hubspot-writes.csv`). Read live today: all 18 carried Rough builders have a company record.
- The owner-to-blank lines (11 to 30 yesterday) are replaced by line 5: Ryan, 2026-12-01, the master list goes blank on Friday 2026-12-04 by default, through Ryan's access.
- Source for lines 1 to 3, HubSpot, 2026-12-02: `SELECT hs_object_id, name, hubspot_owner_id, lifecyclestage, notes_last_contacted, hs_last_logged_call_date FROM COMPANY WHERE hs_object_id IN (the Rough company ids)`.

| # | Builder / record | What to change | Why |
|---|---|---|---|
| 1 (urgent) | Weaver Homes (Mike Lipman's Rough) | Three ids are in play: 56012774916 (weaverhomes.com, Michael Lipman, last contacted 2026-07-28), 61859839855 (weaver-homes.com, Michael Lipman, emailed 2026-12-01) and 57101861239 (the id in the Rough files; not returned by HubSpot today). Confirm which record is the builder and merge the duplicates | Mike's 2026-12-01 email sits on a record the Rough does not track, so the split test scores Weaver as untouched. Merges are Ron's |
| 2 (urgent) | Company properties `callback_date` (date), `call_outcome` (dropdown) and `cadence_arm` (Loop / Control) | Create on COMPANY, or name the properties to use | None exists (Scoreboard CB1): callbacks cannot be counted, and the split-test arm lives only in a file |
| 3 | Massengill Design-Build (30631757861; Mike Lipman's Rough) | Rename the company from "Robert Massengill" to Massengill Design-Build | Read live 2026-12-02: the owner is now Michael Lipman; the name still does not match the builder, so the Call List cannot match it |
| 4 | Concept 8 Llc (Ben Conte's Rough) | Confirm company 39089794103 "Concept Eight" (Ben Conte, 3 - Working) is the same builder | Call List match below the gate again today ("HubSpot match unsure") |
| 5 | The owner-to-blank master list (1,298 companies; `runs/2026-12-01/owner-to-blank-master.xlsx`) | No action for Ron unless Ryan asks: all go to no owner on Friday 2026-12-04 by default, through Ryan's access; an owner who objects replies to the group by Wednesday 2026-12-02 | Ryan, 2026-12-01: "The default is all of these builder go to Blank". Not applied by this run |
| 6 | Windstone Crossing Inc; Victory Builders of America; Upright Builders; Brandywine Homes; CW Audubon Two; Lob West | Confirm each HubSpot match (candidates in `decisions-hubspot.csv`) | Match below the gate; ranked with the flag |
| 7 | Ranked or next-up builders flagged "new name (create in HubSpot)" | No action: agents create the company and contact when one enters a Rough (Ryan, 2026-12-01) | Listed so Ron knows new records will appear; list in `call-list.md`, Clean-up |
| 8 | Company id 60790990962 (no name) | Add the company name, or merge into the right record | Michael's sent emails sit on it (carried from 2026-11-29) |
| 9 | Glenwood Homes, Broadtail Homes (Ben) | Confirm the lifecycle stage; both are 4 - Engaged with nothing logged | Scoreboard X6, carried |
| 10 | Deal properties: county stage at first touch, county filing date, loan-need date; a required Lost reason; a required reason when a deal is parked | Create (carried from `CLAUDE.md` Open items) | The closed loop needs the fields |
