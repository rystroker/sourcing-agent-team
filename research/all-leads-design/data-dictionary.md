# Master leads table: data dictionary

Generated 2026-12-18 from `data/master-leads/leads.csv`: **906 leads, 28 columns**, key `lead_id`. Blank = not on record / not run.

One lead = one site code + builder (3 Radar + Call List pairs folded: 909 on the Project Ledger → 906 here). History: `changes.csv` (append-only). Id registry: `ids.csv`.

| Col | Column | Filled | Source (short) |
|---|---|---|---|
| A | lead_id | 906 | The lead's own id, given once by `data/master-leads/ids.csv` and never reused or renumbered |
| B | source | 906 | Which input the lead came from |
| C | source_id | 906 | The source's own id for the lead |
| D | builder | 845 | Project Ledger, which takes Keenan's `builder` column |
| E | builder_id | 845 | Our builder registry id |
| F | project | 902 | Project Ledger, which takes Keenan's `project` name |
| G | site_code | 884 | Keenan's sheet, `site_code` |
| H | market | 906 | Keenan's sheet, `metro` |
| I | county | 683 | Keenan's sheet, `county` |
| J | address | 673 | The Address gate's finding in the gate run |
| K | address_note | 151 | The Address gate's flag on that address |
| L | lat | 465 | Keenan's sheet `lat` |
| M | lon | 465 | Keenan's sheet `lon` |
| N | lots | 763 | Keenan's sheet, `lots` |
| O | stage | 906 | Keenan's stage and plat date, mapped to 8 words |
| P | stage_on_source | 906 | The label exactly as the source carries it, kept for audit |
| Q | filed | 638 | Keenan's sheet |
| R | furthest_gate | 906 | Gate run |
| S | status | 906 | Project Ledger |
| T | held_reason | 656 | For a held lead |
| U | held_detail | 656 | The gate's own words for why |
| V | rep | 232 | Project Ledger allocation / HubSpot company owner |
| W | loan_check | 906 | The loan screen's result as one of 8 fixed values |
| X | loan_checked_on | 244 | The date the loan check ran |
| Y | loan_note | 796 | The loan check's full wording |
| Z | elementix | 404 | Elementix held research, newest run |
| AA | web | 267 | Web lookups |
| AB | hubspot_company_id | 453 | HubSpot company matched to the builder |

---

## A. lead_id
**Source:** The lead's own id, given once by `data/master-leads/ids.csv` and never reused or renumbered.

**Filled:** 906 of 906

**Example:** `L-000001`

## B. source
**Source:** Which input the lead came from (two when the same site + builder was on both).

**Filled:** 906 of 906

| Option | Leads |
|---|---|
| Radar | 381 |
| Projects & land | 267 |
| Call List | 223 |
| Radar + Call List | 35 |

## C. source_id
**Source:** The source's own id for the lead (the Project Ledger id): `pi:` Radar lead, `pl:` Projects & land row, `cl:` Call List row, `x…` hand-added. Two ids when two rows were folded into one lead.

**Filled:** 906 of 906

**Example:** `pi:1451101; cl:S-13117-00016|Almont Homes`

## D. builder
**Source:** Project Ledger, which takes Keenan's `builder` column.

**Filled:** 845 of 906 · blank 61

**Example:** `Almont Homes`

## E. builder_id
**Source:** Our builder registry id (one per builder, so two spellings join).

**Filled:** 845 of 906 · blank 61

**Example:** `B5b485a73`

## F. project
**Source:** Project Ledger, which takes Keenan's `project` name.

**Filled:** 902 of 906 · blank 4

**Example:** `Sierra Lake`

## G. site_code
**Source:** Keenan's sheet, `site_code`.

**Filled:** 884 of 906 · blank 22

**Example:** `S-13117-00016`

## H. market
**Source:** Keenan's sheet, `metro`.

**Filled:** 906 of 906

| Option | Leads |
|---|---|
| Houston | 309 |
| Raleigh | 269 |
| Charlotte | 239 |
| Atlanta | 47 |
| Austin | 42 |

## I. county
**Source:** Keenan's sheet, `county`.

**Filled:** 683 of 906 · blank 223

**Example:** `Forsyth`

## J. address
**Source:** The Address gate's finding in the gate run; else Keenan's sheet `address` for the site. Never geocoded.

**Filled:** 673 of 906 · blank 233

**Example:** `4095 MAYHILL CIR, Forsyth County, GA`

## K. address_note
**Source:** The Address gate's flag on that address.

**Filled:** 151 of 906 · blank 755

| Option | Leads |
|---|---|
| (blank) | 755 |
| coordinates only | 85 |
| no house number | 54 |
| address not at site | 12 |

## L. lat
**Source:** Keenan's sheet `lat`; else the gate's "coordinates only" pair.

**Filled:** 465 of 906 · blank 441

**Example:** `34.2700273`

## M. lon
**Source:** Keenan's sheet `lon`; else the gate's "coordinates only" pair.

**Filled:** 465 of 906 · blank 441

**Example:** `-84.113129`

## N. lots
**Source:** Keenan's sheet, `lots` (Call List: `units`).

**Filled:** 763 of 906 · blank 143

**Example:** `212`

## O. stage
**Source:** Keenan's stage and plat date, mapped to 8 words (`master_leads.stage_word`).

**Filled:** 906 of 906

| Option | Leads |
|---|---|
| Land | 22 |
| Plan filed | 224 |
| Plan approved | 127 |
| Plat in review | 39 |
| Plat recorded | 313 |
| Building | 131 |
| Stalled | 29 |
| Sold / built out | 21 |

## P. stage_on_source
**Source:** The label exactly as the source carries it, kept for audit.

**Filled:** 906 of 906

| Option | Leads |
|---|---|
| Project (subdivided) | 240 |
| plat recorded | 212 |
| Plan filed: land development loan coming | 180 |
| Plan approved: AD&C loan now | 127 |
| Plat recorded, in the window: construction loan now | 41 |
| Plat in review: construction loan next | 39 |
| Builder land (not subdivided) | 22 |
| Plat recorded, past the window | 17 |
| plan filed | 11 |
| Plat recorded (window not graded by Keenan) | 8 |
| Project (plan filed) | 5 |
| Plat recorded, window not open yet | 4 |

## Q. filed
**Source:** Keenan's sheet: the filing `date`, or `entered_stage_on`.

**Filled:** 638 of 906 · blank 268

**Example:** `2026-09-01`

## R. furthest_gate
**Source:** Gate run (`runs/<date>/gates.json`) as recorded in the Project Ledger: the last step reached and its result.

**Filled:** 906 of 906

| Option | Leads |
|---|---|
| Timely · held | 411 |
| Homebuilder · held | 128 |
| Rep before | 88 |
| Rep (Ben) | 80 |
| Rep (Mike) | 71 |
| Company named · held | 58 |
| Address · held | 31 |
| Project · held | 28 |
| Homebuilder · waiting | 6 |
| Pool | 2 |
| HubSpot · needed | 2 |
| Owns the land · waiting | 1 |

## S. status
**Source:** Project Ledger (`ledger_view.lead_status`): the one status.

**Filled:** 906 of 906

| Option | Leads |
|---|---|
| Held: 1 Timely | 411 |
| Held: 2 Homebuilder | 128 |
| With Ben now | 80 |
| With Mike now | 71 |
| Held: Company named | 58 |
| With a rep before (Ben) | 57 |
| Held: Address | 31 |
| Held: 3 Project | 28 |
| With a rep before (Mike) | 24 |
| Waiting on data | 7 |
| With a rep before (rep not on record) | 5 |
| With a rep before (rep has left) | 2 |
| In the Pool | 2 |
| Needs HubSpot | 2 |

## T. held_reason
**Source:** For a held lead: the reason code of the gate that holds it. Blank when not held.

**Filled:** 656 of 906 · blank 250

| Option | Leads |
|---|---|
| Not timely | 411 |
| (blank) | 250 |
| Homebuilder not confirmed | 128 |
| No company named | 58 |
| No location on record | 31 |
| Not a qualifying project | 28 |

## U. held_detail
**Source:** The gate's own words for why (from the gate run).

**Filled:** 656 of 906 · blank 250

**Example:** `not a development filing (Forsyth case type ARC)`

## V. rep
**Source:** Project Ledger allocation / HubSpot company owner.

**Filled:** 232 of 906 · blank 674

| Option | Leads |
|---|---|
| (blank) | 674 |
| Ben | 137 |
| Mike | 95 |

## W. loan_check
**Source:** The loan screen's result as one of 8 fixed values (Not financed gate; Elementix mortgages). D-032: never ranks, never an opener.

**Filled:** 906 of 906

| Option | Leads |
|---|---|
| Clear | 214 |
| Loan intel | 35 |
| Unclear | 29 |
| Loan in place | 2 |
| No address | 67 |
| No data | 14 |
| No mortgage records | 29 |
| Not run | 516 |

## X. loan_checked_on
**Source:** The date the loan check ran (`data/verify/facts.csv`, `runs/*/decisions-loan.csv`). Blank = not on record.

**Filled:** 244 of 906 · blank 662

**Example:** `2026-12-16`

## Y. loan_note
**Source:** The loan check's full wording.

**Filled:** 796 of 906 · blank 110

**Example:** `loan check CLEAR`

## Z. elementix
**Source:** Elementix held research, newest run.

**Filled:** 404 of 906 · blank 502

**Example:** `Elementix: not found (Entity-level only (no site). Props acquired since 2023: 0; owned now: 0; sold since 2023`

## AA. web
**Source:** Web lookups (`data/registry/web-lookups.csv`), newest per builder.

**Filled:** 267 of 906 · blank 639

**Example:** `Web (2026-12-17): site not confirmed; builder not confirmed`

## AB. hubspot_company_id
**Source:** HubSpot company matched to the builder (id only).

**Filled:** 453 of 906 · blank 453

**Example:** `31416043383`

