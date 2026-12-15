# Ben's Monday Rough: refill under the phone rule (2026-11-29)

Rule: `rules/prioritization.json` `rough_entry_requires_phone` (Ryan, 2026-11-29: "no, they are not yet ready to be called"). A builder takes a Rough slot or a place in the day's calls only with a phone on record for a HubSpot contact who is not Disqualified.
Ranking and routing as `ben-monday-rerank.md` / `scripts/make_ben_monday_preview.py`: `dryruns/no-relationship-weight/call-list.csv`, sections ranked + next up, by `priority_score`; Ben-owned first, then unowned alternating (Ben on odd positions); warm, other owners, Disqualified, Recycle and lifecycle 4+ non-warm excluded.
HubSpot checked read-only 2026-11-29 (company by name and domain, contacts by company association, email domain and company field).

## Blocked / flagged

- **No replacement exists in the eligible pool.** Every Ben-owned builder is already in the Rough, and none of the four unowned builders left on Ben's odd positions (17, 19, 21, 23) has a HubSpot contact with a phone. The Rough on `ben-callsheet-v2.json` therefore holds **7 phone-ready builders, not 15**. It refills as Ron's skip trace lands phones (queue below). Re-alternating the unowned list over phone-ready builders only gives the same answer: the only phone-ready unowned builder is PRECISION, already Ben's.
- The rest of the call list cannot fill the gap under today's rules: "unverified stage" rows have no stage date, so the loan screen cannot run and the row is held; "stale filing" rows are outside the 24-month window. Even-position builders are Mike's slots, and none of them is phone-ready either (table below).
- **Ben Stout Construction is warm, not "no HubSpot company".** HubSpot company 29284564405 "Benjamin Stout Construction" (domain benstoutconstruction.com) is owned by Ben Conte, lifecycle 5 - Pipeline, two Builder Deal Pipeline deals (BenStout_EmilyGardens_RDU 2025-11-21 and BenStout_SusanTart_RDU 2026-06-25, both Lost/Dead), last reply or meeting 2026-09-16 (`research/warm/warm-population.csv`). Owner Ben Stout has a phone (HubSpot contact 260954786170). The call list missed the name match ("not in HubSpot"); `research/warm/warm-unmatched.csv` holds it at closeness 0.9. By Ryan's warm definition it belongs in Ben's **Warm** bucket with Margot Manor Sec 1 (12 lots, plat 2025-12-16, screened: construction loans cover 1 of 12, stays; `loan-status-d.csv`). It is left out of v2 (lifecycle 4+ rows never sit in the Rough); adding it to Warm is the Strategist's call.
- No loan screen was needed (no replacement), so `loan-status-e.csv`, `loan-status-input-e.csv` and `loan-screen-e.md` were not written.
- Rows kept in v2 that carry no loan screen result, unchanged from v1: ICG Homes and McKinley Homes (Wake, cannot be screened), RiverWILD and Peachtree Residential (no stage date). Flagged, not changed here.
- Two kept Rough rows have a weak phone: Spencer Lane Construction's only phone is a general company line (HubSpot contact 139937049881, not a named person); PRECISION's only phone is a Creative Manager (HubSpot contact 121707420526), not a decision maker.

## waiting_for_phone

Removed from Ben's Monday list (`ben-callsheet.json` v1) and kept out of `ben-callsheet-v2.json` until a phone lands. Each re-enters ranking when it does.

| v1 order | Bucket | Builder | Lead project | Score | Reason (checked 2026-11-29) |
|---|---|---|---|---|---|
| 18 | Rough | McVaugh Custom Homes | Royal Oaks Landing | 0.801 | No HubSpot company (no company or contact by name or email domain): no phone on record |
| 19 | Rough | EHT OF TEXAS | Bridgeland Creekland Village | 0.773 | No HubSpot company: no phone on record |
| 21 | Rough | Risewell Homes | Bluffview | 0.654 | HubSpot company 31357608234 (Ben's): 9 contacts (CEO, CFO, COO, VP Finance, 4 directors, customer care), none with a phone or mobile |
| 22 | Rough | Suwanee Preserve | Suwanee Preserves | 0.631 | No HubSpot company: no phone on record |
| 24 | Rough | David Patterson Homes | Creekside Overlook | 0.604 | No HubSpot company. "Patterson Homes" (20621857707, pattersonhomes.com, Utah phone) and "PATTERSON COMPANY LLC" (19238178627, Tennessee) are other companies |
| 25 | Rough | Ben Stout Construction | Margot Manor Sec 1 | 0.564 | Has a phone; removed because it is warm (lifecycle 5 - Pipeline, Ben's), not a Rough builder. See Blocked / flagged. Not a skip-trace job |
| 26 | Rough | BUILD RALEIGH, LLC | DSLC- POWELL COTTAGE COURT | 0.493 | No HubSpot company: no phone on record (also Wake: loan screen not run) |
| 28 | Rough | HCH SANTA FE LLC | The Enclave At Spring Branch | 0.462 | No HubSpot company: no phone on record |
| 13 | Warm | Classica Homes | (warm list) | 0.407 | HubSpot company 56025948970 (Ben's): 3 contacts (Founder, President & CEO, CFO), none with a phone or mobile |

## Candidates walked (next ranked, Ben's routing)

Unowned list positions as in the preview script (Ben odd, Mike even). Positions 1 to 15 odd were v1's picks.

| Unowned pos | Score | Builder | Lead project | HubSpot match (2026-11-29) | Phone-ready contact | Outcome |
|---|---|---|---|---|---|---|
| 17 (Ben) | 0.416 | LEGACY CUSTOM HOMES INC | Grant Avenue Townhomes (Wake) | Call list matched 56006155853 "Legacy Custom Homes" (legacyhomesoc.com, 0 contacts). Better match by Raleigh phone: 60776787811 "Legacy Custom Homes" (legacycustomhomes.com, [phone:8525495ac80f4762]), owned by Deeba Goyal, 3 contacts (Owner, Selections Coordinator, Field Manager), none with a phone | no | Passed over: no contact phone; the likely company has another owner (Deeba Goyal); Wake, loan screen not run |
| 19 (Ben) | 0.374 | Psalms Fine Homes | Monet Estates | none found | no | Passed over: no HubSpot company |
| 21 (Ben) | 0.349 | GRAND TRADITION LLC | Rockdell (Wake) | none. "Grand Traditions" (20622621325, grandtradition.com, 760 area code, Disqualified) is a different company | no | Passed over: no HubSpot company; Wake, loan screen not run |
| 23 (Ben) | 0.309 | United Family Homes | Bethelview Manor | none found | no | Passed over: no HubSpot company |
| 2 (Mike) | 0.788 | Windstone Crossing Inc | Windstone At Weathers Creek | Possible match 28698614529 "Windstone Construction" (windstoneestates.com, [phone:df3e2ef7812b34f3]), **owned by Ben**, 0 contacts | no | If the match holds it is Ben-owned and would enter first: top of Ron's queue |
| 4 (Mike) | 0.681 | HOMES BY DICKERSON INC | Parkland Dr | 56009678410 "Homes by Dickerson" (0 contacts); duplicate 17254208291 "DICKERSON HOMES LLC" is Disqualified, owner Christopher Hubler, 9 contacts with phones | no (only on the Disqualified record) | Mike's slot; Disqualified duplicate to resolve |
| 6 (Mike) | 0.626 | Sanders Custom Builder | Kresston | none found | no | Mike's slot |
| 8 (Mike) | 0.575 | CW-Audubon LLC | Creekhaven | none confirmed ("AUDUBON COMMUNITIES", "AUDUBON" are Disqualified; "Audubon Woods Dev." 0 contacts) | no | Mike's slot |
| 10 (Mike) | 0.528 | HOWARD STREET CONDOS LP | Palm Point Sd | none found | no | Mike's slot |
| 12 (Mike) | 0.491 | CANNON VILLAGE TMT LP | Cannon Village | none found | no | Mike's slot |
| 14 (Mike) | 0.472 | Scott Lee Homes | Big Pine 2 | 56015122979 (0 contacts) | no | Mike's slot |
| 16 (Mike) | 0.436 | LILIUM HOMES INC | Royale | none found | no | Mike's slot |
| 18 (Mike) | 0.411 | Exeter Building Company | Maple Ridge Cove | none ("EQT Exeter" is a different company) | no | Mike's slot |
| 20 (Mike) | 0.369 | Prespro Homes | Map Of The L.J. Kluttz Farm | 56006000259 (0 contacts); duplicate 21134433689 "PRESPRO Homes & Neighborhoods" owned by Michael Lipman, 5 - Pipeline | no on the matched record | Mike's slot; other owner |
| 22 (Mike) | 0.345 | Giddens Homes | Scofield Farms | none (one contact "GIDDENS ALBERT L", an individual, no phone) | no | Mike's slot |
| 24 (Mike) | 0.256 | Victory Builders of America | Rural Buford / State Line | three "Victory Builders" records, owned by Michael Lipman (two) and Christopher Hubler | not checked per record | Mike's slot; other owners |

End of the eligible pool (ranked + next up has 24 unowned and 7 Ben-owned non-warm builders).

## Ron's skip-trace queue for Ben (ranked by priority_score)

A phone on a named principal moves the builder into Ben's Rough the next morning.

1. Windstone Crossing Inc (0.788): confirm the match to HubSpot 28698614529 Windstone Construction (Ben's), then a principal's phone
2. McVaugh Custom Homes (0.801), 3. EHT OF TEXAS (0.773), 4. Risewell Homes (0.654; HubSpot contacts exist, phones missing), 5. Suwanee Preserve (0.631), 6. David Patterson Homes (0.604), 7. BUILD RALEIGH, LLC (0.493), 8. HCH SANTA FE LLC (0.462), 9. LEGACY CUSTOM HOMES INC (0.416; owner question first), 10. Classica Homes (0.407, Warm; HubSpot contacts exist, phones missing), 11. Psalms Fine Homes (0.374), 12. GRAND TRADITION LLC (0.349), 13. United Family Homes (0.309)

(Windstone leads because a confirmed Ben-owned builder enters ahead of routing; the rest are by score.)

## Check

- `ben-callsheet-v2.json`: 23 rows (16 Warm, 7 Rough), down from 32; the 9 builders above removed, order renumbered 1 to 23, every other field as v1. Callbacks kept: Riverway Homes (order 14) and MTY Builders (order 15).
- Every v2 row has at least one contact with a phone and no Disqualified flag (script check over the `contacts` field).
- Removed list verified live: Risewell (9 contacts) and Classica (3 contacts) have no phone or mobile on any contact; the six no-company builders have no HubSpot company or contact by name, email domain or company field.
- Spot check against HubSpot 2026-11-29 (no replacements to check, so kept Rough rows): Four Corners (contact 34634, +17047132602), Pacesetter (144904292897, President, [phone:e7f1672ace9a3e8f]), Grand living (47156754358, Owner/Principal, [phone:52fbc8b341ea74a1]), Spencer Lane (139937049881, [phone:8c24e72d307f7607]), PRECISION (121707420526, [phone:f5a8dd2a30032598]): all match v2, none Disqualified.
