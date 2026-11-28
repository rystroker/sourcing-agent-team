# Zero effort by the current owner (HubSpot, read 2026-11-28, after this afternoon's moves)

Ryan, 2026-11-28: "first identify those who are 'covered' but have zero effort shown by the current owner".

## Bottom line

- **1,421 of the 2,958 companies that have an owner (48%) show zero effort by that owner**, at any time: no sent email, no call, no meeting and no note logged by the owner on the company. Ben 432 of 1,021, Mike 513 of 996, Christopher Hubler (left) 286 of 447, the 16 other owners 190 of 494.
- **725 of the 1,421 have no logged call, email or meeting from anyone** (the owner's cover is only the owner field); 696 have effort only by someone else. 1,028 of the 1,421 are tagged Homebuilder, 393 are not. Only 10 of the 1,421 have an open Builder Deal Pipeline deal: Ben 9 (6 of them moved to him today, so zero by construction; Stiles and Skanda in HOLD and WD Capital Group in New Submission were his before today), Gavin 1 (Encore Finance, Underwriting, moved to him today).
- **Today's moves explain only 12 of the 1,421** (16 companies changed owner today: 9 to Ben, 7 to Gavin; 12 show zero by construction, 4 already had effort by the new owner). The rest is the old book. 722 companies sit with 10 inactive HubSpot users (Hubler, Kyle Beyer, Jeremy King, Max Weaver and six others), and 388 of those 722 are zero-effort; Deeba Goyal (owner id 530798717, active) holds 34, all zero (25 tagged Not a Target, created 2026-11-06). That answers the "unmapped owner id 530798717" open item in CLAUDE.md: it is Deeba Goyal.

## Per owner

"Effort by owner" = any of: sent email (EMAIL, direction EMAIL), CALL, MEETING_EVENT, NOTE, with the activity's own owner equal to the company's current owner, at any date. Counts of companies, not activities. "Effort by someone else" for the zero rows = the company's `num_contacted_notes` is above 0 (any user's logged call, email or meeting; notes are not counted there).

| Owner (active?) | Owned | With effort by owner | **ZERO by owner** | of zero: nobody ever | of zero: others only | of zero: open deal | of zero: Homebuilder | of zero: not Homebuilder | of zero: owner changed today |
|---|---|---|---|---|---|---|---|---|---|
| Ben Conte (yes) | 1,021 | 589 | **432** | 190 | 242 | 9 | 338 | 94 | 6 |
| Michael Lipman (yes) | 996 | 483 | **513** | 238 | 275 | 0 | 405 | 108 | 0 |
| Christopher Hubler (left) | 447 | 161 | **286** | 160 | 126 | 0 | 246 | 40 | 0 |
| Kyle Beyer (inactive) | 132 | 59 | **73** | 61 | 12 | 0 | 12 | 61 | 0 |
| Jeremy King (inactive) | 90 | 78 | **12** | 8 | 4 | 0 | 1 | 11 | 0 |
| Ryan Stroker (yes) | 93 | 84 | **9** | 6 | 3 | 0 | 1 | 8 | 0 |
| Gavin O'Hara (yes) | 47 | 30 | **17** | 7 | 10 | 1 | 7 | 10 | 6 |
| Max Weaver (inactive) | 39 | 34 | **5** | 3 | 2 | 0 | 0 | 5 | 0 |
| Deeba Goyal (yes) | 34 | 0 | **34** | 24 | 10 | 0 | 9 | 25 | 0 |
| Trevor Barran (yes) | 22 | 2 | **20** | 11 | 9 | 0 | 5 | 15 | 0 |
| Justin Martina (yes) | 14 | 14 | **0** | 0 | 0 | 0 | 0 | 0 | 0 |
| Juliette Macura (inactive) | 7 | 0 | **7** | 5 | 2 | 0 | 0 | 7 | 0 |
| Kayla Doyle (yes) | 7 | 0 | **7** | 6 | 1 | 0 | 2 | 5 | 0 |
| Jason Savage (yes) | 2 | 1 | **1** | 1 | 0 | 0 | 0 | 1 | 0 |
| Audley Clarke (inactive) | 2 | 0 | **2** | 2 | 0 | 0 | 1 | 1 | 0 |
| Joseph Donovan (inactive) | 2 | 1 | **1** | 1 | 0 | 0 | 0 | 1 | 0 |
| Severin Carlson (inactive) | 1 | 1 | **0** | 0 | 0 | 0 | 0 | 0 | 0 |
| Michael MacNeil (inactive) | 1 | 0 | **1** | 1 | 0 | 0 | 1 | 0 | 0 |
| Manik Chopra (inactive) | 1 | 0 | **1** | 1 | 0 | 0 | 0 | 1 | 0 |
| **Total** | **2,958** | **1,537** | **1,421** | **725** | **696** | **10** | **1,028** | **393** | **12** |

Owner-changed-today set (16): to Ben 9 (Piedmont Residential, Brighton Communities, Ashton Gray Development, Newcastle Homes, JWB Real Estate Capital, Havenn Homes, The Beach Company, SouthVale, Farrell Properties; 3 already had effort by Ben, 6 are zero by construction); to Gavin 7 (Encore Finance, Premier Bank, Bank of America, Asteris Lending, CMG Financial, DLP Capital, Romano Capital; 1 had effort by Gavin, 6 zero by construction). They are flagged `owner_changed_today = y` in the CSV and counted separately above.

Of Ben's, Mike's and Hubler's zero-effort companies, by lifecycle: Ben 124 Known, 117 Sales Ready, 84 Working, 92 Disqualified, 7 Engaged, 7 Pipeline, 1 Recycle; Mike 139 Known, 196 Sales Ready, 77 Working, 91 Disqualified, 6 Pipeline, 1 Engaged, 1 Customer, 2 Recycle; Hubler 69 Known, 142 Sales Ready, 34 Working, 38 Disqualified, 2 Pipeline, 1 Recycle.

## Surprising or worth a decision

- Ben's 3 pre-today open-deal companies with zero logged effort by him: Stiles Development (HOLD), Skanda Developers (HOLD), WD Capital Group (New Submission). These sit in the HOLD and no-connection lists too.
- 31 companies count as "with effort" only because of a note (Ben 20, Mike 4, Hubler 6, Gavin 1); strictest reading (email, call or meeting) would add them to the zero set.
- Deeba Goyal (active) owns 34 companies, all zero effort, mostly Not a Target, created 2026-11-06: looks like an import or enrichment owner, not coverage.
- Kyle Beyer's 73 zero-effort companies include 27 consecutively created companies (ids 43834258353 to 43865700392, mostly builder and contractor names) with no logged activity from anyone.

## Method and limits (read before relying on the numbers)

- Pulled with `mcp__HubSpot__query_crm_data`, one query per activity type per owner: `SELECT COMPANY.hs_object_id, COUNT(*) FROM <EMAIL|CALL|MEETING_EVENT|NOTE> WHERE [hs_email_direction = 'EMAIL' AND] hubspot_owner_id = '<owner>' AND COMPANY.hubspot_owner_id = '<owner>' GROUP BY COMPANY.hs_object_id`. Ben, Mike, Hubler, Kyle, Ryan, Jeremy, Gavin, Max, Deeba individually; the 10 owners with 14 or fewer companies in one combined query (owner IN list on both sides, only rows where activity owner = company owner kept). Ben's email pull needed two pages (500 + 33, paged by `COMPANY.hs_object_id >`). Every query's text and footer is in the header of its file in `raw/`.
- Recounts: each raw file's row count equals the connector's own footer total (Ben email 533, call 283, meeting 106, note 128; Mike 475/14/65/17; Hubler 155/12/59/14; Kyle 59/6/33/0; Ryan 82/7/48/1; Jeremy 77/4/50/27; Gavin 29/0/7/5; Max 34/1/23/2; Deeba 0). Owner totals match `SELECT hubspot_owner_id, COUNT(*) FROM COMPANY GROUP BY hubspot_owner_id` (Ben 1,021, Mike 996, Hubler 447, Kyle 132, Ryan 93, Jeremy 90, Gavin 47, Max 39, Deeba 34, Trevor 22, Justin 14 and the rest) after applying the 16 moves to the earlier roster files (`runs/2026-11-28/cleanup-pulls/companies_*.tsv`: Ben 1,015 - 2 + 8 + 0 = 1,021, Mike 999 - 3, Hubler 457 - 2 - 8). No effort id fell outside its owner's roster (0 strays in 19 owners).
- Raw files are compact: company id plus latest date (Ben) or company id only (everyone else); the count column was dropped. Dates were pulled for Ben only, so "date of the owner's most recent effort" is on record only for Ben's rows in `raw/ben_*.txt`; for zero-effort rows it does not apply.
- Emails: direction EMAIL is not filtered to status SENT in the pull (Ben's set had SENT 3,224, BOUNCED 52, FAILED 11, none 3); a company whose only own emails bounced counts as "effort" here. Calls are any direction and any disposition. Meetings include scheduled ones (outcome is blank everywhere).
- "Effort only by someone else" and "nobody" use the company property `num_contacted_notes` (calls, emails and meetings by any user; not notes). Who the other person was is not extracted per company (the CSV says "not extracted per company"); a follow-up query per type grouped by activity owner would give it. Companies shared across owners (Ryan, Gavin, Jeremy and Kyle show activity on each other's companies) are counted as others.
- Open deal = a Builder Deal Pipeline deal not in Funded - Closed or Lost/Dead (so HOLD and Funded - Active count as open; HOLD is flagged in the CSV stage). One company-level query, `raw/open_deals.txt`.
- CSV columns for the 190 zero-effort companies of the 16 small owners: name (lower-cased by the aggregate API), Homebuilder flag and "others" flag are present; full sub-type label, lifecycle, created date, owner-assigned date and last-effort date are "not pulled" (row-level pulls of 490 companies were too large). For Ben, Mike and Hubler those fields come from the 2026-11-28 cleanup roster pulls, taken before today's moves; for the 9 companies moved to Ben the assigned date is set to 2026-11-28 and the other fields are as pulled before the move.
- No writes to HubSpot, no contact with anyone.

## Files

- `/home/user/sourcing-agent-team/research/zero-effort/findings.md` (this file)
- `/home/user/sourcing-agent-team/research/zero-effort/zero-effort.csv` (1,421 rows: company_id, name, owner, owner_id, company_sub_type, lifecycle, open_deal, effort_by_owner, effort_by_anyone_else, last_effort_by_anyone, last_effort_by_whom, created_date, owner_assigned_date, owner_changed_today)
- `/home/user/sourcing-agent-team/research/zero-effort/raw/` (query text and footer in each file header)
