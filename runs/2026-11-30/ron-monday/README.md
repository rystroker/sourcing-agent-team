# Ron's Monday list, 2026-11-30 (proposal; not sent, not approved)

For Ryan to approve in chat. Nothing here has gone to Ron. HubSpot was read only.

## Bottom line
- Four jobs, ordered by what puts more timely builders in front of reps soonest.
- First: a named decision maker (phone or email) for 23 timely builders. File: `contacts-needed.csv`.
- Four builders no longer wait for Ron: an email is on record (GFO Home, Risewell Homes, Partners in Building, Waterford Homes).

## The list
| # | Ron does | Time | Unlocks | Source |
|---|---|---|---|---|
| 1 | Load a named decision maker, phone or email, for 23 timely builders (18 need the company created first). Top five: McVaugh Custom Homes, Windstone Crossing, EHT of Texas, Homes by Dickerson, Suwanee Preserve. Also: say how he finds contacts, so skip tracing can come off hold | not on record | up to 23 more builders on rep lists; 36 are reachable today (32 by phone, 4 by email) | `contacts-needed.csv`; `runs/2026-11-29/master-ranking.csv`; HubSpot contacts, queried 2026-11-29 evening ET |
| 2 | Two small fixes: City Choice Homes (36267256757) company type to Homebuilder; merge PresPro Custom Homes (56006000259, 0 contacts) into PRESPRO Homes & Neighborhoods (21134433689). No owner change: no person allocates (Ryan, 2026-11-30; `rules/prioritization.json` `rough_fill`) | not on record | one PresPro record; City Choice counted as a builder. City Choice and Ravenna Homes reach a rep by the fill rule, not through Ron | HubSpot company records, queried 2026-11-29; `research/FINDINGS.md` W4 |
| 3 | Loop set-up: API access for sequences (key stored by Ryan as a secret, never in chat or a file), rep seats and connected inboxes, four Loop fields (Loop arm, Loop start date, Project name, Filing to mention), the two checks | not on record | the 6-touch Loop runs as a HubSpot sequence per rep; start date not set | Ron's Implementation Checklist; `runs/2026-11-28/loop-sequence-build-sheet.html` |
| 4 | Clear the owner on 1,284 companies; 191 type fixes | 1 to 2 hours for the owner clear (estimate, not measured); type fixes not on record | nothing for reps this week; a clean pool for the first allocation | `runs/2026-11-28/hubspot-writes/hubspot-import-remaining-1284.csv`, `blank-owner-remaining.csv` (rollback), `cleanup-v2/tag-fixes.csv` |

## What HubSpot showed (read only, 2026-11-29 evening ET)
- The 1,284 owner clear is not applied: Deeba Goyal still owns 34 companies (all 34 are in the file); Chris Hubler 447; unassigned 3,671.
- None of the five call-outcome fields or the four Loop fields exist.
- Homes By Christopher (29213116252) and Cates Building (30623722333): 0 contacts each.
- Email on record, no bounce on record: GFO Home (Principal), Risewell Homes (CEO, CFO, COO, VP Finance), Partners in Building (two CEOs, Controller), Waterford Homes (COO).
- Held, not Ron's: Blackburn Group (Disqualified in HubSpot), Accent Homes (company match in doubt).
- Ours, not Ron's: Ben Stout Construction is HubSpot 29284564405 "Benjamin Stout Construction"; the owner has a phone. The name match is fixed on our side.

## The existing page, "Ron's Implementation Checklist"
- Still current: the 1,284 owner clear, type fixes, HOLD reason field, API access, rep seats, the nine fields, the callback workflow, the two checks.
- Stale: "contacts for the top 2,000 builders" (now 23 timely builders first); "opener templates are not approved" (Email 1 approved 2026-11-28); the order (cleanup was first, now last).
- Missing: the 23-builder contact list, the PresPro merge, City Choice's type.

## Checked against
- `research/FINDINGS.md`: O8 (calls barely logged, so the fields are second), W2 (the returned pool has almost no filing signal, so the cleanup is last), W4 (City Choice and PresPro mistyped), H1 and H3 (the owner clear).
- Expert panel: sales manager ("every answer should land in a field we can count"); builder CEO and filings officer: no data on record about contact quality. No voice disagreed with the order.
- No page was built, so the User Experience Lead has not reviewed anything yet; it reviews the page before it is published.

## Removed 2026-11-30: the five call-outcome fields (Ryan)
- Ryan: "these don't need to be fields, they just need to be confirmed so that we can validate their data. keep that feedback in Hubspot doesn't seem to be appropriate as it's static intel."
- The lender comes from Elementix (recorded loans) and the stage from Keenan's sheet; the rep confirms or corrects them. Ron creates no fields for this.
- Where the rep's confirmation is kept is Keenan's decision as head of product (on his list, `research/keenan-asks-2026-11-29.md`). The checklist page's "five company properties" and callback workflow sections are now stale.
