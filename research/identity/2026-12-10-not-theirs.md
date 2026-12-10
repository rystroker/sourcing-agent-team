# Not-theirs check, 2026-12-10 (Ben Conte, rep meeting)

Research only. Sheet = data/sheet-2026-12-10/projects.csv (newest). Elementix and HubSpot read-only, queried 2026-12-10.
Limit: Elementix returned no parcel owner for any of the three sites, so no verdict rests on a county owner record.
runs/2026-12-10/parcel-owners.csv holds no row for these leads (gate 3 not run on them).

## 1. JR Homes x Chateau Estates

| fact | value | source |
|---|---|---|
| site_code | NL-86AA4C1A (plan filed, "plans in review") | sheet-2026-12-10/projects.csv |
| builder text | "JR HOMES OF NORTH CAROLINA LLC (owner is the builder)" (builder_entity) | projects.csv; tab "just new project leads" |
| county / address / lat-lon | Union, NC (Charlotte metro); address "Chateau Estates" (a name, no street number); no APN, no lat/lon | projects.csv |
| lots / date | 14 lots; entered 2026-10-05 = "first appeared on the county map (layer record created); filing date not published"; first_filed "2020 (county file 20201193)"; stage Sketch plan Review | new-leads tab, signal_date_basis, first_filed |
| builder_land_date | 2025-11-21 ("on builder land already listed as unplatted") | new-leads tab |
| Keenan's basis for builder | "Owner is the builder (321 deeds, 141 mortgages); members John Ray and James Ray", confidence "confirmed" | new-leads tab builder_basis |
| Elementix entity | JR HOMES OF NORTH CAROLINA LLC, id 66301b34-eb17-5419-836c-6e5741490c3f, 141 mortgages, 322 deeds, latest deed 2026-11-23, SOS Current Active, registered agent William R Homes LLC (Charlotte) | Elementix get_entity, 2026-12-10 |
| parcel owner of the site | NOT VERIFIED: no street address, Elementix address search for "Chateau Estates" (NC) returned only unrelated streets; deeds to this entity since 2025-10/11 near the Rocky River/Watkins Rd land (34.998,-80.605) returned none | Elementix search / get_entity_deeds, 2026-12-10 |
| other JR Homes rows near the site | ROCKY RIVER UNPLATTED, Union, 0 WATKINS RD, APN 09345033, builder_entity JR HOMES OF NORTH & CAROLINA LLC, land entered 2025-11-22; S-37179-00063 Rocky River Unplatted, 3221 WATKINS RD, 4 lots, builder_entity William R Homes | projects.csv |
| HubSpot company the app uses | 31650454351 = "JR Homes of Alabama LLC", domain jrhomes.net, state GA, owner Ben (404745642), SQL. A JR Homes of North Carolina company is NOT in HubSpot (search "JR Homes": only this and "Jr Miller Homes Llc") | HubSpot search_crm_objects, 2026-12-10 |
| internal cache | decisions-hubspot.csv says NL-86AA4C1A|JR Homes = "no match"; the 31650454351 id comes from rules/rough-seed.json line 238 (P-37119-00120 McKee Road, Mecklenburg) | runs/2026-12-10/decisions-hubspot.csv; rules/rough-seed.json |

Verdict: UNKNOWN (confidence 0.55 that the project is JR Homes NC's). Keenan's tab says owner-builder from deeds; I could not confirm the parcel owner. Note SOS registered agent is William R Homes LLC, and the sheet lists several JR Homes rows under "William R Homes", so the plat could be a William R Homes affiliate (same shop) rather than a different builder. Correct project if wrong: none identified; JR Homes' Mecklenburg plans (Chestnut Hill P-37119-00115, 5 lots; McKee Road P-37119-00120, 6 lots) are in the 5-9 band.
HubSpot id: WRONG for the NC builder (Alabama/GA company). Ron item OI-02 stands.
Line: keep (pending a Union parcel-owner pull on the Watkins Rd APN 09345033); HubSpot 31650454351 is wrong.

## 2. Concept 8 x listed project

| fact | value | source |
|---|---|---|
| lead project on call list (rank 29) | DSLC - 1017 TRAILWOOD SUBDIVISION, site_code P-37183-30015, plan filed, Wake County, 7 lots, entered 2026-10-08 ("Plans in review"), 2.5 acres | runs/2026-12-10/call-list.csv; sheet projects.csv |
| builder text | "Concept 8 Llc" (builder and builder_entity identical) | projects.csv |
| address / lat-lon | none (blank) | projects.csv |
| other plan rows | P-37183-30022 DSLC - BRUCE CIRCLE (2026-11-02), P-37183-40027 DSLC - 2425 Argyle Drive (2026-11-11), lots blank | projects.csv |
| Elementix entity | CONCEPT 8 LLC (NC) exact, id 2247a3e2-4c8e-51f5-8359-490ae9b8fb5b | Elementix match_entity, 2026-12-10 |
| parcel owner / plan filer | NOT AVAILABLE: plan rows carry no address or APN, so nothing to match; no owner record read | projects.csv |
| HubSpot company | 39089794103 "Concept Eight", concepteight.com, Apex NC, owner Ben, SQL; name rule's other candidate Concept Builders Inc was rejected | HubSpot search 2026-12-10; data/decisions-cache.json line 713 |

Verdict: UNKNOWN (0.5). Company match looks right (same name, Apex NC, Concept 8 has 30 Wake/Durham rows on the sheet). The plan project is unverifiable; "DSLC" plans are small (7 lots, 2.5 ac) and Ben may know the site is a land seller's. If wrong, the builder's dated alternatives are Wake plats: Proximity Pointe S-37183-30036 (12 lots, 2026-11-13, Stalled) and Mitchell Mill Townhomes S-37183-60034 (14 lots, 2026-08-20, Stalled), both with addresses.
HubSpot id: looks RIGHT.
Line: keep, flag "plan owner unverified"; if Ben names the owner, exclude Concept 8 x P-37183-30015.

## 3. Riverway Homes x Estates at Knoll Street replat no 1

| fact | value | source |
|---|---|---|
| site_code | NL-7ADDD948 (lead pi:10020720), plat recorded 2026-10-01, 17 lots, Harris County | sheet projects.csv; new-leads tab |
| address | 8902 EVE WILLOW DR, HOUSTON, TX 77080; no lat/lon | projects.csv |
| dates | plan filed 2026-09-17; plat review 2026-09-21; plat recorded 2026-10-01; case 2026-1567 | new-leads tab (Houston Plat Tracker final plats) |
| Keenan's basis | builder "Riverway Homes", confidence "confirmed": "Our data: parcel owner on other plan; parcel owner on plat; parcel owner on plat review" | new-leads tab builder_basis |
| Elementix | address matched exact (id ad5bfeba-375f-598d-a6ac-66133be4799c); ownership history EMPTY, so no owner on record | Elementix match_address, get_address_ownership, 2026-12-10 |
| builder entity pattern | Riverway's sheet rows are held in many entities (Riverway Builders LLC, Cityside Homes, REH Home Developer Inc, Rampart Holding LLC, Terra Prima Ltd, HME West LLC): a developer/affiliate owns, Riverway builds | projects.csv |
| HubSpot company | 36311530405 "Riverway Homes", riverwayhomes.com, Houston TX, owner Ben, SQL | HubSpot search 2026-12-10 |
| Ben | marked project "not theirs" in the app Quick check 2026-12-10 | Ben, per caller (no app record read) |

Verdict: UNKNOWN (0.5); the only record for "theirs" is Keenan's parcel-owner basis, and Ben's rep knowledge is the only contrary evidence. Correct project: none on the sheet is a verified substitute; Riverway's in-window rows are Hardy Views S-48201-01636 (6 lots, plat 2022) and Shiloh Reserve S-48201-01243 (14 lots, Stalled).
HubSpot id: RIGHT (Riverway Homes).
Line: exclude Riverway Homes x NL-7ADDD948 (rep says not theirs; a rep's Quick check "not theirs" is the stronger evidence here; no county record contradicts it).

## Summary

- JR Homes x NL-86AA4C1A: keep (UNKNOWN); HubSpot 31650454351 WRONG (Alabama/GA company).
- Concept 8 x P-37183-30015: keep with flag (UNKNOWN); HubSpot 39089794103 right.
- Riverway Homes x NL-7ADDD948: exclude per Ben (UNKNOWN on records); HubSpot 36311530405 right.
- Next: run gate 3 (Union parcel 09345033 / Harris 8902 Eve Willow; Wake plans have no address) when Keenan adds addresses.
