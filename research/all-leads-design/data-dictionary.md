# Master leads table: data dictionary

Generated 2026-12-18 from `data/master-leads/leads.csv` (the same data as the Google Sheet "Master leads table 2026-12-18 (snapshot)"): **909 leads, 24 columns**, key `lead_id`. Blank = not on record / not run.

History: `data/master-leads/changes.csv` (append-only): `recorded_at, date, lead_id, field, old, new, by`.

| Sheet col | Column | Filled | Source (short) |
|---|---|---|---|
| A | lead_id | 909 | Project Ledger |
| B | builder | 848 | Project Ledger, which takes Keenan's `builder` column |
| C | builder_id | 848 | Our builder registry id |
| D | project | 905 | Project Ledger, which takes Keenan's `project` name |
| E | site_code | 887 | Keenan's sheet, `site_code` |
| F | market | 909 | Keenan's sheet, `metro` |
| G | county | 686 | Keenan's sheet, `county` |
| H | address | 676 | The Address gate's finding in the gate run |
| I | address_note | 151 | The Address gate's flag on that address |
| J | lat | 468 | Keenan's sheet `lat` for the site |
| K | lon | 468 | Keenan's sheet `lon` for the site |
| L | lots | 766 | Keenan's sheet, `lots` |
| M | stage | 909 | Keenan's sheet |
| N | stage_on_source | 909 | The label exactly as the source file carries it, kept for audit |
| O | filed | 641 | Keenan's sheet |
| P | furthest_gate | 909 | Gate run |
| Q | status | 909 | Project Ledger |
| R | status_group | 909 | Project Ledger |
| S | rep | 233 | Project Ledger allocation / HubSpot company owner |
| T | loan_check | 770 | Gate run, Not financed gate |
| U | elementix | 404 | Elementix held research |
| V | web | 268 | Web lookups |
| W | hubspot_company_id | 455 | HubSpot company matched to the builder |
| X | sources | 909 | Which input the row came from, kept for audit |

---

## A. lead_id
**Source:** Project Ledger (`data/events/funnel.csv`): the ledger's own id for the lead. `pi:` = Radar lead, `pl:` = Projects & land row, `cl:` = Call List row, `x…` = a lead added by hand.

**Filled:** 909 of 909

**Example:** `pi:1451101`

## B. builder
**Source:** Project Ledger, which takes Keenan's `builder` column.

**Filled:** 848 of 909 · blank 61

**Example:** `Almont Homes`

## C. builder_id
**Source:** Our builder registry id (one per builder, so two spellings join).

**Filled:** 848 of 909 · blank 61

**Example:** `B5b485a73`

## D. project
**Source:** Project Ledger, which takes Keenan's `project` name.

**Filled:** 905 of 909 · blank 4

**Example:** `Sierra Lake`

## E. site_code
**Source:** Keenan's sheet, `site_code`.

**Filled:** 887 of 909 · blank 22

**Example:** `S-13117-00016`

## F. market
**Source:** Keenan's sheet, `metro` (Radar lead tab or Projects & land tab).

**Filled:** 909 of 909

| Option | Leads |
|---|---|
| Houston | 309 |
| Raleigh | 269 |
| Charlotte | 239 |
| Atlanta | 50 |
| Austin | 42 |

## G. county
**Source:** Keenan's sheet, `county`.

**Filled:** 686 of 909 · blank 223

**Example:** `Forsyth`

## H. address
**Source:** The Address gate's finding in the gate run (`runs/<date>/gates.json`); else Keenan's sheet `address` for the site. Never geocoded.

**Filled:** 676 of 909 · blank 233

**Example:** `4095 MAYHILL CIR, Forsyth County, GA`

## I. address_note
**Source:** The Address gate's flag on that address.

**Filled:** 151 of 909 · blank 758

| Option | Leads |
|---|---|
| (blank) | 758 |
| coordinates only | 85 |
| no house number | 54 |
| address not at site | 12 |

## J. lat
**Source:** Keenan's sheet `lat` for the site; else the gate's "coordinates only" pair.

**Filled:** 468 of 909 · blank 441

**Example:** `34.2700273`

## K. lon
**Source:** Keenan's sheet `lon` for the site; else the gate's "coordinates only" pair.

**Filled:** 468 of 909 · blank 441

**Example:** `-84.113129`

## L. lots
**Source:** Keenan's sheet, `lots` (Call List: `units`); Keenan reads it from the plat or plan.

**Filled:** 766 of 909 · blank 143

**Example:** `212`

## M. stage
**Source:** Keenan's sheet: the Radar lead's `window`, or Projects & land `stage` + `plat_recorded_on`; mapped to 8 words by `master_leads.stage_word`.

**Filled:** 909 of 909

| Option | Leads |
|---|---|
| Land | 22 |
| Plan filed | 227 |
| Plan approved | 127 |
| Plat in review | 39 |
| Plat recorded | 313 |
| Building | 131 |
| Stalled | 29 |
| Sold / built out | 21 |

## N. stage_on_source
**Source:** The label exactly as the source file carries it, kept for audit.

**Filled:** 909 of 909

| Option | Leads |
|---|---|
| Project (subdivided) | 240 |
| plat recorded | 212 |
| Plan filed: land development loan coming | 183 |
| Plan approved: AD&C loan now | 127 |
| Plat recorded, in the window: construction loan now | 41 |
| Plat in review: construction loan next | 39 |
| Builder land (not subdivided) | 22 |
| Plat recorded, past the window | 17 |
| plan filed | 11 |
| Plat recorded (window not graded by Keenan) | 8 |
| Project (plan filed) | 5 |
| Plat recorded, window not open yet | 4 |

## O. filed
**Source:** Keenan's sheet: the Radar lead's filing `date`, or Projects & land `entered_stage_on`.

**Filled:** 641 of 909 · blank 268

**Example:** `2026-09-01`

## P. furthest_gate
**Source:** Gate run (`runs/<date>/gates.json`) as recorded in the Project Ledger; rep groups from the ledger's allocation.

**Filled:** 909 of 909

| Option | Leads |
|---|---|
| Timely · held | 413 |
| Homebuilder · held | 128 |
| Rep before | 89 |
| Rep (Ben) | 80 |
| Rep (Mike) | 71 |
| Company named · held | 58 |
| Address · held | 31 |
| Project · held | 28 |
| Homebuilder · waiting | 6 |
| Pool | 2 |
| HubSpot · needed | 2 |
| Owns the land · waiting | 1 |

## Q. status
**Source:** Project Ledger (`ledger_view.lead_status`).

**Filled:** 909 of 909

| Option | Leads |
|---|---|
| Held: 1 Timely | 413 |
| Held: 2 Homebuilder | 128 |
| With Ben now | 80 |
| With Mike now | 71 |
| Held: Company named | 58 |
| With a rep before (Ben) | 58 |
| Held: Address | 31 |
| Held: 3 Project | 28 |
| With a rep before (Mike) | 24 |
| Waiting on data | 7 |
| With a rep before (rep not on record) | 5 |
| With a rep before (rep has left) | 2 |
| In the Pool | 2 |
| Needs HubSpot | 2 |

## R. status_group
**Source:** Project Ledger: the group the status belongs to.

**Filled:** 909 of 909

| Option | Leads |
|---|---|
| held | 658 |
| with a rep now | 151 |
| with a rep before | 89 |
| waiting | 7 |
| pool | 2 |
| needs | 2 |

## S. rep
**Source:** Project Ledger allocation / HubSpot company owner.

**Filled:** 233 of 909 · blank 676

| Option | Leads |
|---|---|
| (blank) | 676 |
| Ben | 138 |
| Mike | 95 |

## T. loan_check
**Source:** Gate run, Not financed gate: the loan screen's result (Elementix mortgages). D-032: never ranks, never an opener.

**Filled:** 770 of 909 · blank 139

**Example:** `loan check CLEAR`

## U. elementix
**Source:** Elementix held research (`runs/*/dryruns/held-research/elementix-*-results.csv`), newest run.

**Filled:** 404 of 909 · blank 505

**Example:** `Elementix: not found (Entity-level only (no site). Props acquired since 2023: 0; owned now: 0; sold since 2023`

## V. web
**Source:** Web lookups (`data/registry/web-lookups.csv`), newest per builder.

**Filled:** 268 of 909 · blank 641

**Example:** `Web (2026-12-17): site not confirmed; builder not confirmed`

## W. hubspot_company_id
**Source:** HubSpot company matched to the builder (id only; contacts stay in HubSpot).

**Filled:** 455 of 909 · blank 454

**Example:** `31416043383`

## X. sources
**Source:** Which input the row came from, kept for audit.

**Filled:** 909 of 909

| Option | Leads |
|---|---|
| Radar | 381 |
| Projects & land | 267 |
| Call List | 223 |
| Radar + Call List | 38 |

