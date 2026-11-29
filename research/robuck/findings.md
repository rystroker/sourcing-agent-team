# Robuck Homes: one builder or two? (2026-11-29)

**Answer: two builders, or more exactly, the Houston plan rows are not shown to belong to the Raleigh builder. Elementix has no Texas entity named Robuck Homes, and the public Robuck Homes is a Raleigh, NC builder with no Texas presence found.**
**Confidence: moderate (negative evidence). The Houston rows should not stay under Robuck Homes until Keenan names the filer.**

## Evidence

| Entity / source | State | Officers / people (names, titles only) | Address | Source |
|---|---|---|---|---|
| ROBUCK HOMES TRIANGLE LLC (id 5fd08567-1e24-5a97-bd3b-4a765b6f1cf8) | NC | Charles Bishop, managing member (SOS officer); signers on recorded docs: Jessica Head, Jim Caravello, Corey Lemoine (company roll-up lists him as Director of Finance/Controller), others | 6131 Falls of Neuse Rd Suite 200, Raleigh NC 27609 (SOS registered address); incorporated 2004-11-12; active | Elementix get_entity, get_entity_associated_people, get_company_entities |
| Robuck Homes (Elementix company roll-up, domain robuckhomes.com; id 87971ff4-ed1b-548f-bd66-af2ef1530463) | NC | Rolls up NC entities only (Robuck Homes Triangle LLC, Robuck Design Build LLC (dissolved), Waterstone Partners LLC, Venture Homes Coastal Carolina, Creekside Development Partners); first page of 5 | n/a | Elementix get_company_entities |
| Entity named "Robuck Homes" in TX | TX | none found | none | Elementix match_entity (status none for ROBUCK HOMES, TX); search "Robuck" with TX filter returns only Robuck Petroleum LLC, Robuck Plaza Investments LP, Robuck Ranch LLC, Robuck Properties LLC, Estate of Jennifer Robuck and individuals, none a homebuilder |
| NC entity cross-state check | TX | Triangle LLC has no other-state or foreign registration rows | n/a | Elementix get_entity_cross_state (empty) |
| Public web | NC | Family-owned Raleigh/Triangle and coastal NC builder, est. 1926; office 6131 Falls of Neuse Rd, Raleigh. A Houston-specific query found no Texas Robuck Homes | n/a | Houzz, Zillow, homes.com, newhomesource listings (search results, generic queries) |
| Midline (Harris/Galveston, TX) | TX | Master-planned community of about 2,800 homes by Brookfield Residential and CDC Houston per Community Impact; Robuck not mentioned | Baybrook area, Webster/League City | Community Impact article, Houston plat agendas (search results) |
| Sheet rows (data/sheet-2026-11-27/projects.csv) | TX | n/a | The 3 Houston rows carry no address, no lat/lon and no APN, only site codes P-48201-00253, -00259, -00202; builder_entity is the same string "Robuck Homes" as the builder column. Builders tab lists Robuck Homes with metro Raleigh only (Chatham, Durham, Johnston, Orange, Wake) | Keenan's sheet snapshot 2026-11-24 |

Note: the user's brief says the NC rows include Union (Indian Trail Holdings LLC) and Silvermist Investments LLC. Those two names were not separately searched in Elementix; they are on the sheet only. Indian Trail Holdings is an unverified link to Triangle LLC.

## What it means for the ranking

- Keep under Robuck Homes (NC, Raleigh metro; entity Robuck Homes Triangle LLC is confirmed as the Raleigh builder): the Chatham, Durham, Johnston and Wake rows under "Robuck Homes Triangle, Llc". Silvermist (Avalyn, Wake) and Indian Trail Holdings (Union land) are not confirmed; Avalyn is built out, so it does not affect ranking.
- Do not credit the three Houston plan rows (Gardenlight City Place Sec 2, Midline Sec 14, Midline Sec 9) to Robuck Homes. Evidence: no TX entity, no officer or address overlap, no Texas footprint on the public web, sheet builder_entity equals the builder label (looks like a name-based attach), and Midline is a Brookfield/CDC Houston community. Likely a wrong-builder attach on the sheet or a different filer (possibly a Midline builder or the master developer); not determined.
- Effect: #3 on the master ranking rests on Midline Sec 14. Without the Houston rows, Robuck Homes' only qualifying NC rows are land and stalled/sold-out subdivisions (Baylee Ridge Ph 1 and 2A stalled). Re-rank with the Houston rows removed or flagged "builder unverified" until Keenan confirms. Suggested ask to Keenan: who is the applicant or owner on plan numbers P-48201-00253, -00259 and -00202.

## Could not check

- The actual filer or owner of the three Harris plans: the sheet gives no address or coordinates for them, and Elementix and web searches did not surface a plat record for "Midline Sec 14" or "Gardenlight City Place Sec 2". Land deeds near the sites could not be pulled.
- Whether Robuck Homes (Raleigh) bought a Houston parcel under a differently named LLC. Not checked by officer name in TX (Charles Bishop, Corey Lemoine) beyond the empty cross-state result; a person-level TX property search is the next step.
- Silvermist Investments LLC and Indian Trail Holdings LLC link to Robuck were not verified in Elementix.
- The company roll-up entity list was read only to its first page (5 of more).
- robuckhomes.com itself was not fetched (search snippets only).
