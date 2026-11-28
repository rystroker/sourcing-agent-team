# Christopher Hubler's builders: blank list and cleanup list, 2026-11-28

Rule (Ryan, 2026-11-28, `ryan-principles.md`): his non-engaged builders go to a blank owner; his engaged builders go through the
cleanup. "Engaged" = a logged incoming email or meeting, OR a Builder Deal Pipeline deal, OR lifecycle 4 - Engaged or later.
Population: HubSpot companies owned by 488628763 and tagged `company_sub_type = 'Homebuilder'`. Nothing was changed in HubSpot.

| Group | Companies | File |
|---|---|---|
| All Hubler-owned, Homebuilder-tagged | 354 | `hubler-blank-raw/companies.csv` |
| Engaged by at least one signal: to the cleanup | 89 | `hubler-engaged-to-cleanup.csv` (column `engaged_by` says which) |
| None of the three: owner to blank | 265 | `hubler-blank-list.csv` |

The 265, by lifecycle: 2 - Sales Ready 135, 1 - Known 58, Disqualified 38, 3 - Working 34. 139 of them were never contacted by anyone.
None has a deal in any pipeline (`num_associated_deals` is 0 on all 265).

Signals: 86 companies with an incoming email, 54 with a logged meeting, 30 with a builder deal, 25 at lifecycle Engaged, Pipeline or
Customer; every id from the three activity queries is inside the 354.

## Queries (HubSpot, run 2026-11-28; ids saved in `hubler-blank-raw/`)

- Companies: `SELECT hs_object_id, name, lifecyclestage, num_associated_deals, notes_last_contacted FROM COMPANY WHERE hubspot_owner_id = '488628763' AND company_sub_type = 'Homebuilder' LIMIT 500` (354 rows; matches the lifecycle breakdown 65 + 145 + 71 + 4 + 12 + 9 + 6 + 42).
- Replies: `SELECT COMPANY.hs_object_id, COUNT(*) FROM EMAIL WHERE hs_email_direction = 'INCOMING_EMAIL' AND COMPANY.hubspot_owner_id = '488628763' AND COMPANY.company_sub_type = 'Homebuilder' GROUP BY COMPANY.hs_object_id` (86 of 86). Check that the direction filter applied: the same query without it returns 177 companies, and a direction breakdown shows 2,882 incoming and 2,609 outgoing emails.
- Meetings: `SELECT COMPANY.hs_object_id, COUNT(*) FROM MEETING_EVENT WHERE COMPANY.hubspot_owner_id = '488628763' AND COMPANY.company_sub_type = 'Homebuilder' GROUP BY COMPANY.hs_object_id` (54 of 54).
- Builder deals: `SELECT COMPANY.hs_object_id, COUNT(*) FROM DEAL WHERE pipeline = '791216433' AND COMPANY.hubspot_owner_id = '488628763' AND COMPANY.company_sub_type = 'Homebuilder' GROUP BY COMPANY.hs_object_id` (30 of 30).

Not covered: companies Hubler owns that are not tagged Homebuilder (the local export of 2026-11-27 had 457 Hubler-owned companies of
all types). They are outside this rule until Ryan says otherwise.
