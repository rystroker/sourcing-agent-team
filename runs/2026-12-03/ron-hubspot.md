# Ron's HubSpot list, 2026-12-03

One line per change: builder, what to change, why. Nothing here was written to HubSpot by the agents in this run. This list is a file for Ryan to pass on; the agents do not message Ron. Ron's changes go as one dated weekly batch (Ryan, 2026-11-28); urgent items are marked.

## Blocked / flagged
- No contacts to load: Skip Tracing is on hold.
- No pull-backs today: no loop has passed its clock (the first 15-business-day clock ends 2026-12-21).
- Three builders that entered a Rough today from Keenan's new-leads tab have no HubSpot company (line 3). This unattended run writes nothing to HubSpot; until the records exist, touches on them cannot be measured.
- The owner-to-blank master list goes blank tomorrow, Friday 2026-12-04, by default, through Ryan's access (line 6). Not applied by this run.
- Source for lines 1, 2 and 4, HubSpot, 2026-12-03: the Scoreboard's ARM pulls on the Rough company ids since 2026-11-30 (`scoreboard-raw/ARM-E.tsv`, `ARM-C.tsv`; query text in each file's first line) and the history pull (`raw/history/calls-new.tsv`, `emails-new.tsv`).

| # | Builder / record | What to change | Why |
|---|---|---|---|
| 1 (urgent) | Weaver Homes (Mike Lipman's Rough) | Three ids are in play: 56012774916 (no touch), 61859839855 (Michael's 2026-12-01 email) and 57101861239 (the id in the Rough files; HubSpot does not return it). Confirm which record is the builder and merge the duplicates | The Rough tracks an id HubSpot does not return, so the split test scores Weaver as untouched (carried from 2026-12-02) |
| 2 (urgent) | Company properties `callback_date` (date), `call_outcome` (dropdown) and `cadence_arm` (Loop / Control) | Create on COMPANY, or name the properties to use | None exists (Scoreboard CB1): callbacks cannot be counted, and the split-test arm lives only in a file (carried) |
| 3 (urgent) | TruForge Homes (Ben Conte's Rough); Level Up Contracting, DIO Custom Homes (Mike Lipman's Rough) | No action for Ron: the agents create the company and its contact, with the rep as owner, after a duplicate check, in an attended session (Ryan, 2026-12-01). Listed so Ron knows three new records will appear | Entered a Rough today from Keenan's "just new project leads" tab (Ryan, 2026-12-02: go live); no HubSpot company matched (`call-list.md`, "new name"); contacts are on the tab (`new-leads-contacts.csv`) |
| 4 | JR Homes (31650454351; Ben Conte) | Confirm the lifecycle stage reads 4 - Engaged and the Engaged date is set | Ben logged a connected call on 2026-12-02 (ARM-C, disposition Connected); the builder left the Rough for the Corral today. Scoreboard X7: a "JR Homes of Alabama" record is Engaged with no outreach-attempted date; confirm it is the same builder, and merge if it is |
| 5 | Sangster Investments (39089855536), Better Path Homes (39089794081), Olympia & Wright Homes (20564796596) | Owner: these entered a Rough today (all three to Ben Conte). An owner change on an existing company needs Ryan's yes and goes through his access; not applied | Ryan, 2026-12-01: an existing company's owner changes only with his yes. Better Path reads 6 - Customer, owner Ben Conte, on the 2026-11-30 export; Sangster reads 1 - Known with no owner |
| 6 | The owner-to-blank master list (1,298 companies; `runs/2026-12-01/owner-to-blank-master.xlsx`) | No action for Ron unless Ryan asks: all go to no owner on Friday 2026-12-04 by default, through Ryan's access | Ryan, 2026-12-01: "The default is all of these builder go to Blank". Not applied by this run |
| 7 | Massengill Design-Build (30631757861; Mike Lipman's Rough) | Rename the company from "Robert Massengill" to Massengill Design-Build | The name does not match the builder, so the Call List cannot match it (carried; today's Call List still reads "not in HubSpot") |
| 8 | Concept 8 Llc (Ben Conte's Rough) | Confirm company 39089794103 "Concept Eight" is the same builder | Call List match below the gate again today ("HubSpot match unsure") |
| 9 | Windstone Crossing Inc; Victory Builders of America; Upright Builders; Brandywine Homes; CW Audubon Two; Lob West | Confirm each HubSpot match (candidates in `decisions-hubspot.csv`) | Match below the gate; ranked with the flag |
| 10 | Company id 60790990962 (no name) | Add the company name, or merge into the right record | Michael's sent emails sit on it (Scoreboard, Activity logged; carried from 2026-11-29) |
| 11 | Glenwood Homes, Broadtail Homes (Ben) | Confirm the lifecycle stage; both are 4 - Engaged with nothing logged | Scoreboard X6, carried |
| 12 | Deal properties: county stage at first touch, county filing date, loan-need date; a required Lost reason; a required reason when a deal is parked | Create (carried from `CLAUDE.md` Open items) | The closed loop needs the fields |
