# Ron's HubSpot list, 2026-12-09

For the Friday 2026-12-11 batch, 3 pm ET: one line per change (builder, what, why, status). Items 1 to 14 are on the GTM app's HubSpot Implementation card already (`runs/2026-12-08/ron-todo.md`); 15 is new today. No agent wrote to HubSpot. Items marked "checked" were read-only in HubSpot on 2026-12-09 about 06:50 ET.

## Blocked / flagged
- Items 2, 3, 4, 6, 7, 12, 13 and 14 cannot be checked through the connector (settings, properties, sequences). Item 3 is still true by today's Scoreboard queries (the properties error as absent).
- Pull-backs: none. No Loop has passed its clock; the earliest ends 2026-12-14.
- No contacts to load: Skip Tracing is on hold.

| # | Builder / record | What to change | Why | Status |
|---|---|---|---|---|
| 1 | Weaver Homes (Mike): 57101861239, 56012774916, 61859839855 | Say which record is Mike's Fayetteville builder; merge or rename the other. URGENT | The Rough tracks 57101861239, which HubSpot no longer returns (checked); Mike's work is on 61859839855, so Weaver's Loop reads "not started". Merges can't be undone: check first | To do (checked) |
| 2 | Builder Deal Pipeline | Make a reason required before a deal moves to HOLD. URGENT | NovaCasa_BellaBrooke_RDU (68837055927, Ben), December's only Project, reads HOLD with no reason visible (checked; last modified 2026-12-08). Rollback: make it optional | To do |
| 3 | Company properties | Create callback date, call outcome, cadence arm (or name existing ones). URGENT | Callbacks and the split-test arm can't be measured; the properties are absent (Scoreboard, 2026-12-09) | To do |
| 4 | Companies setting | Turn on auto-create and associate companies with contacts; run it on existing contacts | Emails count toward a Loop only when the contact is linked to the company | To do |
| 5 | Scott Communities (31385767760) | Link contact [email:scottcommunities.com:861cc7c9a4ed3d5b] | Ben's live thread shows no company; the company exists, owner Ben (checked) | To do (checked) |
| 6 | Email and call logging | Make "Associated company" required on hand-logged emails and calls, if HubSpot allows | Unlinked activity never reaches the Loop status | To do |
| 7 | CEO mailbox | A mailbox or property that tells the Day 3 CEO reply apart from a rep email | Ascot Homes' Day 3 reply reads 4 business days late; HubSpot can't credit Ryan's send | To do |
| 8 | Massengill Design-Build (30631757861) | Rename "Massengill Deisgn and Build" to "Massengill Design-Build" | Still misspelled (checked); the typo breaks the match | To do (checked) |
| 9 | Company 60790990962 (echsc.com, owner Mike) | Add the name, or merge it into the right record | Still no name (checked); Mike's sent emails sit on it | To do (checked) |
| 10 | Concept 8 (39089794103 "Concept Eight") | Confirm it is Ben's builder | Builder Prioritization matched it by hand today; 29863267955 is a different company, no action | To do |
| 11 | Windstone Crossing Inc, Victory Builders of America, Brandywine Homes, CW Audubon Two, Lob West, Arthur Rutenberg franchise | Confirm the HubSpot match for each | Unsure matches (`decisions-hubspot.csv`); Upright Builders dropped today (no match) | To do |
| 12 | Deal properties | County stage at first touch, filing date, loan-need date; a required Lost reason | The closed loop needs them; 142 of 155 lost deals have no reason | To do |
| 13 | Loop sequence | The Loop as a HubSpot Sequence per rep (6 efforts in 10 business days) and the agents' write permissions | Ryan, 2026-12-08 | To do |
| 14 | Call notes | A call-note template, and a reminder that reps log every call | Mike has 1 logged call this month vs 55 emails | To do |
| 15 | Impression Homes, Level Up Contracting (Ben); Kinger Homes, Raleigh Custom Homes, SSC, South Creek Construction, TL Hardin Group (Mike) | Find or create each company after a duplicate check; link the rep's contacts | Rough builders with no HubSpot company id (`pull_history.py`, 2026-12-09), so their touches can't count. Impression and Raleigh Custom read Disqualified with no owner (2026-12-07): review first. Rollback: delete the new record | New |
