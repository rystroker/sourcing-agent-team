# Ron's HubSpot list, 2026-11-29

One line per change: builder, what to change, why. Nothing here was written to HubSpot by the agents today. This list is a file for Ryan to pass on; the agents do not message Ron. Per Ryan (2026-11-28) Ron's changes go as one dated weekly batch; items marked urgent block the first allocation.

## Blocked / flagged
- No contacts to load: Skip Tracing is on hold.
- Lines 1 and 2 block the first allocation.

| # | Builder / record | What to change | Why |
|---|---|---|---|
| 1 (urgent) | 1,284 companies in `runs/2026-11-28/hubspot-writes/hubspot-import-remaining-1284.csv` | Import by Record ID with "create a list", then bulk edit company owner to no owner | Ryan, 2026-11-28: zero-effort companies go to a blank owner; 110 were done through Ryan's access, these remain. Rollback: previous owner per row in `blank-owner-plan.csv`. Live count today, Homebuilder-tagged still owned: Ben 746, Michael 753, Hubler 346 |
| 2 (urgent) | Company properties `callback_date` (date) and `call_outcome` (dropdown) | Create on COMPANY, or name the properties to use | HubSpot rejected both as non-existent today (Scoreboard CB1, Call List); callbacks cannot be shown or counted without them |
| 3 | McVaugh Custom Homes | Create company (Houston / Harris; sub-type Homebuilder; lifecycle 1 - Known; no owner) | Call List #4: plat Royal Oaks Landing, 10 lots, filed 123 days ago; not in HubSpot |
| 4 | Windstone Crossing Inc | Confirm whether HubSpot "Windstone Construction" (Troutman NC, 2 - Sales Ready, Ben) is the same company; if not, create Windstone Crossing Inc (Charlotte / Iredell) | Call List #5; match below the 0.80 gate |
| 5 | Victory Builders of America | Confirm against the three "Victory Builders" records; none is placed in Union County | Call List, Next up; match unsure |
| 6 | Company id 60790990962 (no name) | Add the company name, or merge into the right record | Michael has 9 sent emails on it since 2026-11-09; it shows as unnamed on the Scoreboard |
| 7 | 5 of Michael's sent emails (4 on 2026-11-24, 1 on 2026-11-02) and 2 of Ben's (2026-11-18, 2026-11-23) | Associate each with its company | They count toward no builder's loop (Scoreboard cross-check) |
| 8 | Glenwood Homes, Broadtail Homes (Ben) | Confirm the lifecycle stage; both are 4 - Engaged with nothing logged | Scoreboard X6, carried from 2026-11-27 |
| 9 | Robuck Homes (28686608824) | No change yet: owner is Christopher Hubler (left); new owner waits on Keenan confirming the filer, then Ryan's decision | The HubSpot record is in Raleigh NC, the Call List project (#2) is in Houston; same company not confirmed (note, decision 2) |
| 10 | Deal properties: county stage at first touch, county filing date, loan-need date; a required Lost reason; a required HOLD reason | Create (carried from `CLAUDE.md` Open items and 2026-11-28) | 142 of 155 lost deals have no reason (2026-11-27 count); the closed loop needs the fields |

Carried, not repeated: the other "new name" and "match to confirm" rows from `runs/2026-11-27/ron-hubspot.md` (create only when a row reaches the ranked list).

## Check
Every line has a why. No line was applied. No contact data is on this list.
