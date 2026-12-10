# Ron's HubSpot list, 2026-12-10

For the Friday 2026-12-11 batch, 3 pm ET: one line per change (builder, what, why, status). Items 1 to 14 carry over from 2026-12-09. Item 15 is rewritten and 16 is new. No agent wrote to HubSpot. Items marked "checked" were read-only in HubSpot on 2026-12-10, about 05:55 ET (COMPANY query on ids 30631757861, 60790990962, 31385767760, 44952823968, 57101861239, 56012774916, 61859839855; DEAL 68837055927).

## Blocked / flagged
- Items 2, 3, 4, 6, 7, 12, 13 and 14 can't be checked through the connector (settings, properties, sequences). Item 3 still holds: today's Scoreboard queries return the properties as absent.
- Pull-backs: none. No Loop has passed its 10-business-day clock. The earliest are Ascot Homes, Caruso Homes and RiverWILD (Mike; Day 1 on 2026-12-01), whose clocks end 2026-12-14.
- No contacts to load: Skip Tracing is on hold.

| # | Builder / record | What to change | Why | Status |
|---|---|---|---|---|
| 1 | Weaver Homes (Mike): 56012774916 (Mars, Pennsylvania, weaverhomes.com) and 61859839855 (Fayetteville NC, weaver-homes.com) | Confirm 61859839855 is Mike's builder. Rename or untag the Pennsylvania record. URGENT | Mike's Rough slot now tracks the Pennsylvania record (checked). Mike's 2026-12-09 call and emails sit on 61859839855, so Weaver's Loop still reads "not started". 57101861239 no longer returns. Merges can't be undone, so check first | To do (checked) |
| 2 | Builder Deal Pipeline | Make a reason required before a deal moves to HOLD. URGENT | NovaCasa_BellaBrooke_RDU (68837055927, Ben) still reads HOLD with no reason (checked; last modified 2026-12-09 20:04 UTC). Rollback: make the field optional | To do |
| 3 | Company properties | Create callback date, call outcome and cadence arm, or name existing ones. URGENT | Callbacks and the split-test arm can't be measured; the properties are absent (Scoreboard, 2026-12-10) | To do |
| 4 | Companies setting | Turn on auto-create and associate companies with contacts; run it on existing contacts | An email counts toward a Loop only when its contact is linked to the company | To do |
| 5 | Scott Communities (31385767760) | Link contact ammon@scottcommunities.com | Ben's live thread shows no company. The company exists, owner Ben (checked) | To do (checked) |
| 6 | Email and call logging | Make "Associated company" required on hand-logged emails and calls, if HubSpot allows | Unlinked activity never reaches the Loop status. Mike's 2026-12-09 call on Ascot Homes has no direction, so it doesn't count | To do |
| 7 | CEO mailbox | A mailbox or property that tells the Day 3 CEO reply apart from a rep email | 8 Day 3 CEO replies read overdue today (Ascot, Caruso, RiverWILD 5 bd; NEW HOME INC 4 bd; Triple A 2 bd; Build Raleigh, America Intownhomes, TruForge 1 bd) | To do |
| 8 | Massengill Design-Build (30631757861) | Rename "Massengill Deisgn and Build" to "Massengill Design-Build" | Still misspelled (checked). The typo breaks the match | To do (checked) |
| 9 | Company 60790990962 (echsc.com, owner Mike) | Add the name, or merge it into the right record | Still has no name (checked). Mike's sent emails sit on it | To do (checked) |
| 10 | Concept 8 (Ben's Rough tracks 29863267955; Ben's emails sit on 39089794103 "Concept Eight") | Confirm which record is Ben's builder | The slot and the activity point at different records | To do |
| 11 | Impression Homes, Skyline Home Builders, Brandywine Homes Inc, CW Audubon Two LLC, Victory Builders of America | Confirm the HubSpot match for each | Still unsure after Jev and a review (`decisions-hubspot.csv`, 2026-12-10) | To do |
| 12 | Deal properties | County stage at first touch, filing date, loan-need date; a required Lost reason | The closed loop needs them. 142 of 155 lost deals have no reason | To do |
| 13 | Loop sequence | The Loop as a HubSpot Sequence per rep (7 touches in 10 business days) and the agents' write permissions | Ryan, 2026-12-08 | To do |
| 14 | Call notes | A call-note template, and a reminder that reps log every call | Mike has 3 logged calls this month vs 58 emails (Scoreboard C1/E1, 2026-12-10) | To do |
| 15 | Impression Homes (Ben): 44952823968 | Find or create the NC builder's company after a duplicate check, and point Ben's work at it | Ben's Rough slot tracks 44952823968, which is Impression Homes of Fort Worth, TX (checked), not the NC builder on Keenan's sheet. The other six Rough builders from 2026-12-09's item 15 now carry a company id | To do (checked) |
| 16 | TNGCommunities_CeresChattahoochee_ATL | Confirm the stage history | Entered Capital Review on 2026-12-09 and already reads Lost/Dead (Scoreboard D3). If real, add a Lost reason | New |
| 17 | Record creator settings (companies and contacts) | Make the owner optional on create. URGENT | Ryan, 2026-12-10 ("c"): every contact we pay Elementix for goes into HubSpot, owner blank until Ryan releases the builder; the release then sets the rep. Exeter Building Company was refused ("hubspot_owner_id is required by this portal's record creator settings"); 6 more companies wait (Skyline, Speight Built, CLEAR Construction, SHAIL, LAMCO, MX4). Contacts created without an owner default to Ryan (2 today: JR Homes, Scott Lee). Rollback: make the owner required again | To do |
| 18 | JR Homes (31650454351, "JR Homes of Alabama LLC") | Confirm this is the NC builder JR Homes, or name the right record; move contact 269267259247 if wrong | The board and Rough use 31650454351; the contact added today (Elementix, NC) may belong to JR Homes of North Carolina | To do |
| 19 | Raleigh Custom Homes (17254262139) | Associate existing contact 31527 with the company | Same person as the paid contact; not linked to the company (checked 2026-12-10) | To do (checked) |
| 20 | Arthur Rutenberg Homes franchise (56005535671) | Is contact 91894833997 (no email, no company) the same person as the paid contact? If so, associate it | Possible duplicate stopped the write | To do |
