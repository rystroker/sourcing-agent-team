# Elementix entity resolution v2 (2026-11-27)

Read-only. Source for every line: Elementix (search / match_entity / get_company_entities / get_entity_*), plus 3 web searches.

## Summary
| Builder | Result | Entity | Loans since 2024 |
|---|---|---|---|
| Robuck Homes | unresolved | no TX entity | n/a |
| City Choice Homes | probable (not name-verified): CEDAR PARK HOMES LP | id 75358802-26d8-535a-ba13-88a7aca4a409 | 0 (count, dateStart 2024-01-01) |
| Stoneworks | unresolved (name match exists, zero activity) | STONEWORKS BUILDING GROUP LLC c6bfe9f9-7720-5ce7-9539-a626904996ee | not run (0 mortgages, 0 deeds on profile) |
| Loomis Homes Inc | unresolved | Elementix "Loomis Homes" roll-up is Minnesota only | n/a |

## 1. Robuck Homes: unresolved
- search entity TX "Robuck Homes": only ROBUST HOMES LLC (0.833; distinctive word differs, rejected again).
- search "Robuck" (all types, TX): company record "Robuck Homes" (robuckhomes.com, id 87971ff4-ed1b-548f-bd66-af2ef1530463). Its roll-up entities (get_company_entities, first page of 5) are all North Carolina (ROBUCK HOMES TRIANGLE LLC NC, ROBUCK DESIGN BUILD LLC NC dissolved, WATERSTONE PARTNERS LLC NC, etc.). No Texas entity. Other TX hits are Robuck Petroleum, Plaza Investments, Ranch, Properties and individuals: unrelated.
- Web: no "Robuck Homes Houston LLC"; only Robuck Homes, Inc. (NC SOS). Conclusion: the sheet's Houston plan rows probably belong to a different Texas borrowing entity or the NC builder with a new, unregistered-in-Elementix TX LLC. Needs Keenan's plat/owner name for Midline / Gardenlight City Place.

## 2. City Choice Homes: probable via Cedar Park Homes LP
- match_entity "CITY CHOICE HOMES LLC" TX: none. Search entity: CHOICE HOMES INC, TEXAS/FIRST/SMART CHOICE HOMES etc. all different names; rejected.
- CEDAR PARK HOMES LP (exact match, TX): 0 mortgages since 2024.
- Principals (associated people): MIMI SPERBER (a6fe630c-...), MIMI WASSERBERG (5da3a414-...), JONATHAN WASSERBERG (cbaa6ad6-...), MIMI WISENBERG (347cced6-..., likely a spelling variant). Names look like variants of the same signers; Mimi Wasserberg is on the most entities.
- Co-occurring entities (min 1 shared principal) include CITY CHOICE GROUP LLC (c3ed6376-be76-5399-adb8-93d11698b90d; 0 mortgages, 2 deeds), plus project LPs named for City Choice communities: WILLOWBEND POINT LP (1 mortgage, $11.7M), HEIGHTS COLONIAL LP (1 mortgage $3.2M), PALISADES PARTNERS LP (2 mortgages, 26 current ownerships), PARK AT YALE LP, MANSFIELD STREET LLC (2), ALICE PARK LLC (4), TULANE PARK LP (18 mortgages, $36.8M), BEALL STREET ACRES LP (10, $33.0M), EXECUTIVE FOUNTAIN LP, SW TELEGRAPH * LLCs, SW1 INVESTMENTS LLC. Web results name Willowbend Point, Mansfield Park, Palisades Park, Colonial Heights as City Choice Homes communities, which supports the link (web did not name Cedar Park Homes LP).
- Implication: City Choice finances through single-project LPs, so the loan screen should screen project-site entities (and this cluster by shared principals), not one builder entity. Only page 1 of co-occurring entities was read (15 rows, a next cursor exists).
- Not verified: no Harris County check was made on Cedar Park Homes LP itself.

## 3. Stoneworks: unresolved
- STONEWORKS CUSTOM HOMES LLC (0.714, 3 mortgages, 11 deeds): rejected; web shows the Houston builder trades as "Stoneworks" / "Stoneworks Building Group" (6343 Skyline Dr, Houston 77057).
- STONEWORKS BUILDING GROUP LLC (exact name, TX, c6bfe9f9-...): zero mortgages, deeds, ownerships in Elementix, so it has no Harris County activity to confirm. Reject as an accepted match; usable only as a name match. Walthall Manors may sit under a project LLC.

## 4. Loomis Homes Inc: unresolved
- Entity search TX: LOOMIS INVESTMENTS LLC, LOOMIS CENTER LLC, LOOMIS HOLDINGS 2 LLC etc.; none a homebuilder. Elementix company "Loomis Homes" (loomis-homes.com) rolls up Minnesota entities only (LOOMIS HOMES LLC MN, principal Scott Loomis). Not the Montgomery County Walden (2002) builder. No further calls spent.

## Maturity field: documented
Doc ref: `operation:list-entity-mortgages` (also get_entity_mortgages tool). Mortgage row fields: `maturityDate` (string|null, YYYY-MM-DD), `loanTermMonths` (integer|null), plus `recordingDate`, `closingDate` (only when within 365 days before recording), `loanStatus` (satisfied/superseded/foreclosed/null while open), `satisfactionDate`. Filters: `maturityStart`, `maturityEnd`, `loanTermMin`, `loanTermMax`, `loanStatus`. Sort keys include `maturityDate` and `loanTerm`. Whether it is populated for Texas construction loans was not tested.

## Calls made
Elementix: 17 (search 7 incl. 1 company-filter; match_entity 3; get_company_entities 2; get_entity_co_occurring_entities 1; get_entity_associated_people 1; get_entity_mortgages count 1; search_api_documentation 1; get_api_documentation 1). Web searches: 3 (Robuck, City Choice, Stoneworks).
