# Warm builders with a project worth calling about: dry run

Run 2026-11-28 (Saturday). Child thread of the GTM Strategist. Read-only: nothing under `rules/` changed, no HubSpot, Google or Gmail writes, no one contacted, no new Elementix screens. HubSpot cleanup snapshot is 2026-11-28 12:10 ET; sheet snapshot is Keenan's 2026-11-27; Call List is `runs/2026-11-28/call-list.csv` (rules 2026-11-28.1).

## Bottom line

- **Under the Call List rules (A), 26 warm builders have a project worth calling about (68 projects); under the broad test (B), 35 builders (141 projects).** That is 26 of 605 warm Homebuilder companies (4%) and 26 of the 113 builders in the Call List window (23%). Three more warm builders sit outside the Homebuilder tag (Northway, City Choice, PresPro: company type "Other Not Target"), all with strict projects, so 29 and 38 if the tag is fixed. Top five: Robuck Homes, Garman Homes, Hopper Communities, Stoneworks, Newmark Homes.
- **The warm bucket is small because most warm builders are not on Keenan's sheet, not because they are cold.** Only 109 of 605 warm companies match a sheet builder (18.0%; 78 confirmed, 31 need a person to verify). The other 496 have no sheet match (164 in TX, NC, GA or SC); there is no filing signal for them, so they cannot be ranked by the urgency score. Warm also does not mean recently talked to: 81 of 605 replied or met in the last 90 days, and only 6 of the 26 strict builders did.
- **Allocation by previous owner is lopsided; even is balanced.** Of the 26 strict builders, Ben had 17, Mike 3, Chris 6 (Chris has no rep to go back to). Even: 13 and 13. At 10 per Rough, even gives each rep one full Rough of warm builders and 3 over; by previous owner Ben would need two and Mike would have 3 (7 spots free for the Rough).

## Numbers at a glance

| Piece | Number | Source, date, n |
|---|---|---|
| Homebuilder companies in the three books | 1,949 | `runs/2026-11-28/cleanup-ron-list.csv` (Ben 839, Mike 756, Chris 354) |
| Warm in the three books | 471 (409 returned "Warm: engaged before", 39 KEEP, 23 Disqualified but engaged before) | same file; rebuilt independently from `cleanup-pulls/` replies, meetings, deals and lifecycle: 471, 0 differences |
| Warm outside the three books (blank or other owner) | 187 (145 blank owner after DQ) | fresh HubSpot pulls 2026-11-28, `research/warm/raw/`: 176 companies with an incoming email, 72 with a meeting, 7 deals, 12 at lifecycle 4 or later, union 187 |
| Warm total before exclusions | 658 | |
| Excluded: Disqualified lifecycle | 53 (23 + 30) | HubSpot lifecycle 164524984 |
| Excluded: lead_quality Bad | 0 of the warm | 7 Bad-tagged Homebuilders in the three books (`companies_*.tsv`), none warm; 0 outside (fresh pull) |
| **Warm population used** | **605** (448 in the three books, 157 outside) | |
| Warm by lifecycle | Working 319, Known 110, Sales Ready 67, Pipeline 38, Engaged 31, Customer 27, Recycle 13 | `warm-population.csv`, n=605 |
| Open deal / HOLD deal flag | 10 open / 16 HOLD | Builder Deal Pipeline, closed = Funded - Closed, Lost/Dead; n=605 |
| Lost a deal before | 71 | same |
| Matched to a sheet builder | 109 of 605 (18.0%): 78 confirmed (12.9%), 31 verify | name rules of `rules/prioritization.json`, decisions in `decisions-hubspot.csv`; 0 conflicts with a decided "no match" |
| Strict (A) | 26 builders, 68 projects | `candidates.csv` status candidate, not stale; builder on `call-list.csv` |
| Broad (B) | 35 builders (31 confirmed match), 141 projects | `data/sheet-2026-11-27/projects.csv` |
| Sheet builders with a broad project, any HubSpot status | 246 | same; the 35 are 14% of them |

## 1. Who is warm

Ryan's definition (2026-11-28): a logged reply or meeting, OR any Builder Deal Pipeline deal, OR lifecycle 4 - Engaged or later, on a Homebuilder-tagged company, any owner. For the three books I used the cleanup pulls; for everyone else I ran one fresh read-only query per metric (`raw/README.md`). Disqualified lifecycle is excluded (53). Of the 605 left, 592 are warm on a reply or meeting, 9 on a deal alone, 4 on lifecycle alone (a deal or stage with no logged reply is a logging gap, per the cleanup plan). "Reply" is an incoming email on the company: HubSpot cannot tie it to a builder contact, so an auto-reply or a reply from a non-principal counts.

Recency of the last reply or meeting, n=605: 2026: 272, 2025: 219, 2024: 97, 2023: 4, not logged: 13. Last 90 days (since 2026-08-30): 81.

The 157 warm companies outside the three books are not on Ron's list: 145 have a blank owner already (never in a rep's book), the rest belong to Ryan (4), Gavin (4) or other owner ids. They are real warm relationships the cleanup does not tag "Warm".

Flags kept, nothing dropped: 10 with an open deal (Jackson Becker, Itani, New Peak, Stanley Martin, Flintrock, Executive Construction Homes, Piedmont Residential, Encore Finance, Newcastle Homes, Farrell Properties; none has a project on the strict list), 16 with a HOLD deal (one on the ranked list, Stoneworks), 74 whose name looks like a non-builder (lender, realty, capital, plc; keyword check only, Ron or Keenan confirms; none in A, one in B: Kinger Development & Investments).

## 2. Match to Keenan's sheet

Order of rules: (1) a decision already made in `decisions-hubspot.csv` (confidence 0.8 or more); (2) normalized name equals the sheet builder, using the suffix list in `rules/prioritization.json`; (3) name equals a project entity on the sheet; (4) same core words after generic words are stripped, unique on both sides (verify); (5) fuzzy 0.93 or more (verify). Rules 1 to 3 are "confirmed".

| Result | Companies | Share of 605 |
|---|---|---|
| Confirmed | 78 | 12.9% |
| Verify (core words or fuzzy) | 31 | 5.1% |
| No sheet match | 496 | 82.0% |
| of which in TX, NC, GA or SC | 164 | |
| of which the name looks like a non-builder | 73 | |

The sheet has 1,493 builders; 103 of them are matched to a warm company. Unmatched names for Ron and Keenan are in `warm-unmatched.csv` with the nearest sheet name and a closeness score (130 have a near name at 0.80 or more; most are different companies, a few look like the same one, for example Benjamin Stout Construction and Ben Stout Construction at 0.90). Most unmatched warm companies are outside Houston, Charlotte, Raleigh, Austin and Atlanta, where Keenan's sheet has no rows.

Three things a person should check:
- **Tag gap.** Northway Homes (6 Customer, Mike; a Funded - Closed deal and a HOLD deal), City Choice Homes (5 Pipeline, Chris) and PresPro Homes (5 Pipeline, Mike) are on the Call List, have builder deals, and are typed "Other Not Target", not Homebuilder, so a Homebuilder filter misses them (`warm-tag-gap.csv`). They would rank inside the strict list.
- **Verify matches that carry a project**: Stylecraft (HubSpot "StyleCraft Homes"), Spire Builders (HubSpot "Spire Homes"), Blue Heel Homes (HubSpot "Blue Heel Development"), Tradition Homes (HubSpot "Tradition Homes (NC)"). All four are B only.
- **Clarity Homes** is matched to the HubSpot company "Value Builders" (name equals a project entity); a second HubSpot company named Clarity Homes (30644139795, Working, Ben) is not warm by the rule. Two HubSpot companies for one builder; Ron to merge or confirm. Peachtree Residential has a second warm company (35658908757); the CSV lists it.

## 3. Projects worth calling about

| | A strict (Call List rules) | B broad |
|---|---|---|
| Definition | `candidates.csv` status candidate (stage fit, 10 to 70 lots, under half the lots permitted), filing within 24 months or undated (flagged "unverified stage"), builder still on `call-list.csv` after the loan and HubSpot checks | any project on the sheet not Sold out, Built out or Stalled, 10 or more lots, any date, any lot ceiling |
| Warm builders | **26** (all confirmed match) | **35** (31 confirmed, 4 verify) |
| Projects | 68 | 141 |
| Of the builders: lead filing dated / undated | 15 / 11 | 24 / 11 |
| Houston / Raleigh / Charlotte / Atlanta / Austin (lead) | 9 / 9 / 6 / 1 / 1 | 11 / 12 / 9 / 1 / 2 |
| Open / HOLD deal | 0 / 1 | 0 / 1 |

The 26 are 5 in the Call List's ranked 16, 10 in Next up and 11 in the undated section. Their leads: 13 plat recorded with no homes started, 3 plan filed, 10 building homes (under half permitted).

The 9 builders in B but not A, and why: Stylecraft (71 lots) and Contempo Builder (72 lots) are over the 70-lot band; Spire, Blue Heel, Tradition, Herzog and Triple A Homes have half or more of their lots permitted; Jones Homes USA has a filing older than 24 months; Kinger Development was removed from the Call List by the loan screen (a recorded loan on its site). If Ryan sets the band at 75 (the open item), Stylecraft and Contempo (71 and 72 lots) would clear the band; they would still need the loan screen.

Limits of B: the 811 "Land, not yet subdivided" rows on the sheet have no lot count, so "10 or more lots" excludes every land-only project; a builder whose only project is raw land cannot appear. Brookline (undated, 68 lots), RiverWILD, McKinley and others rank on undated rows; the plat date is not on record and the rep asks on the call.

Mortgage data (ground rule 3): the A leads carry the Call List's `p_financed` from the screens already run; the 9 B-only leads are not screened (p_financed 0.5, unfinanced 0.5) because this dry run makes no new Elementix calls. Kinger carries a recorded loan on its site.

## 4. Ranking

Same urgency score as `scripts/prioritize.py` / `build_call_list.py` (weights from `rules/prioritization.json`: recency 0.40, stage need 0.25, unfinanced 0.20, relationship 0.10, lots in play 0.05), with the relationship component set to 1.0 for every warm builder. The script reproduces the Call List score for all 26 strict builders (within 0.0015) when the Call List's own relationship value is used, which is the check that the formula is the same. Because Working is 0.6 and Sales Ready 0.6 on the Call List, most warm builders here score 0.04 higher than on the Call List; Engaged, Pipeline and Customer builders are unchanged. Order: strict builders by score, then B-only builders by score (so the filing-based, in-window projects come first). Full per-builder fields (HubSpot company id, previous owner, last reply or meeting, open or HOLD deal, lead project, every other project with type, stage, filing date and lots, one-line why) are in `warm-ranked.csv`; the tables below carry the main ones.

### A (strict)

| # | Builder | HubSpot id | Previous owner | Last reply/meeting | Deal flag | Lead project: type, stage, filed, lots | Other projects | Score |
|---|---|---|---|---|---|---|---|---|
| 1 | Robuck Homes | 28686608824 | Chris (left) | 2026-06-09 | lost before | Gardenlight City Place Sec 2: plan filed, lots planned or platted, 2026-10-05, 51 lots | 2 | 0.845 |
| 2 | GARMAN HOMES LLC | 19100250774 | Ben Conte | 2025-02-13 | - | Tupelo Junction South Ph3: subdivided, lots planned or platted, 2026-07-21, 30 lots | 4 | 0.822 |
| 3 | Hopper Communities | 20360293642 | Ben Conte | 2025-08-12 | - | Mountain Park Village: plan filed, lots planned or platted, 2026-07-20, 14 lots | 12 | 0.801 |
| 4 | Stoneworks | 21468796524 | Ben Conte | 2026-11-16 | HOLD | Walthall Manors: plan filed, lots planned or platted, 2026-07-25, 12 lots | 1 | 0.761 |
| 5 | Newmark Homes | 31380946806 | Michael Lipman | 2025-07-17 | - | Sienna: subdivided, building homes, 2026-05-20, 30 lots | 7 | 0.684 |
| 6 | McKee Homes | 19100356782 | Ben Conte | 2025-06-09 | - | The Walk @ East Village Ph 4A,4B,4C: subdivided, building homes, 2026-03-30, 20 lots | 5 | 0.675 |
| 7 | JSJ Builders | 29214346911 | Ben Conte | 2026-09-17 | - | Anderson Creek , Anderson Creek Club: subdivided, building homes, 2026-09-24, 14 lots | 7 | 0.648 |
| 8 | ICG Homes, LLC | 31195592889 | Ben Conte | 2025-09-23 | - | Summerlin Estates: subdivided, building homes, 2026-07-24, 10 lots | 5 | 0.595 |
| 9 | DSLD Homes | 18925512234 | Ben Conte | 2026-05-06 | lost before | Aldeana: subdivided, lots planned or platted, 2025-07-03, 36 lots | 0 | 0.552 |
| 10 | Caruso Homes | 21136298077 | Ben Conte | 2026-09-08 | - | Jones Crossing: subdivided, building homes, 2025-06-16, 17 lots | 6 | 0.515 |
| 11 | Brookline Homes | 22273101139 | Ben Conte | 2025-09-30 | - | Aberfoyle Village: subdivided, lots planned or platted, undated, 68 lots | 11 | 0.498 |
| 12 | Copper Builders | 22288524114 | Ben Conte | 2026-07-02 | lost before | The Grove At Gordon St/Ph01-04: subdivided, building homes, 2025-05-05, 46 lots | 1 | 0.488 |
| 13 | RiverWILD | 31952098156 | Ben Conte | 2025-06-11 | - | Longleaf Village: subdivided, lots planned or platted, undated, 34 lots | 6 | 0.474 |
| 14 | McKinley Homes | 60369826655 | Ben Conte | 2026-07-07 | - | Wilmington Courtyard: subdivided, lots planned or platted, undated, 67 lots | 0 | 0.473 |
| 15 | Sullivan Brothers Family of Companies | 31380595820 | Chris (left) | 2025-08-26 | - | Fulshear Lakes Hillside: subdivided, lots planned or platted, undated, 62 lots | 4 | 0.471 |
| 16 | Classica Homes | 56025948970 | Ben Conte | 2026-09-14 | - | Granary Oaks: subdivided, lots planned or platted, undated, 48 lots | 3 | 0.466 |
| 17 | Signorelli Company | 60369826890 | Chris (left) | 2024-09-06 | - | Granger Pines: subdivided, lots planned or platted, undated, 25 lots | 2 | 0.462 |
| 18 | Baker Residential | 60502219407 | Michael Lipman | 2026-02-27 | - | Parc At Bradley Farm: subdivided, lots planned or platted, undated, 25 lots | 0 | 0.459 |
| 19 | Peachtree Residential | 36239636764 | Ben Conte | 2025-07-14 | - | South Shores: subdivided, lots planned or platted, undated, 17 lots | 3 | 0.458 |
| 20 | KM Homes | 29263974914 | Chris (left) | 2026-09-10 | lost before | Glory Meadows: subdivided, lots planned or platted, undated, 17 lots | 0 | 0.456 |
| 21 | Sitterle Homes | 31375001207 | Michael Lipman | 2025-08-26 | lost before | Cottages At Parmer Ranch Condo: subdivided, building homes, 2025-03-13, 56 lots | 4 | 0.456 |
| 22 | Broadstreet Homes | 22164230312 | Chris (left) | 2024-07-31 | - | Abbington: subdivided, lots planned or platted, undated, 10 lots | 0 | 0.454 |
| 23 | Chesapeake Homes | 39090536746 | Chris (left) | 2025-08-04 | - | Highgate Ph 5: subdivided, lots planned or platted, undated, 12 lots | 3 | 0.454 |
| 24 | Riverway Homes | 36311530405 | Ben Conte | 2026-11-23 | - | Thornton Oaks: subdivided, building homes, 2025-02-21, 24 lots | 9 | 0.408 |
| 25 | MTY Builders | 19797255012 | Ben Conte | 2025-07-07 | - | Scranton Estates: subdivided, building homes, 2025-04-22, 29 lots | 2 | 0.325 |
| 26 | Clarity Homes | 36614341250 | Ben Conte | 2025-08-20 | - | Audubon Creekside North: subdivided, building homes, 2025-02-28, 32 lots | 5 | 0.255 |

### B-only (broad, not on the Call List)

| # | Builder | HubSpot id | Previous owner | Last reply/meeting | Deal flag | Lead project: type, stage, filed, lots | Other projects | Score |
|---|---|---|---|---|---|---|---|---|
| 27 | Stylecraft (verify match) | 31375307865 | Michael Lipman | 2025-07-31 | - | Rancho San Gabriel: subdivided, lots planned or platted, 2025-12-11, 71 lots | 0 | 0.681 |
| 28 | Contempo Builder | 35446959882 | Ben Conte | 2025-10-24 | - | Palmi: subdivided, lots planned or platted, 2025-09-10, 72 lots | 2 | 0.63 |
| 29 | Kinger Development Group (Kinger Homes) | 20360324871 | Ben Conte | 2024-12-05 | - | WILLIAMSON WOODS: subdivided, building homes, 2025-11-24, 35 lots | 2 | 0.608 |
| 30 | Spire Builders (verify match) | 37090002728 | (blank owner) | 2025-11-05 | - | Fairway Crossing: subdivided, building homes, 2026-04-27, 25 lots | 0 | 0.555 |
| 31 | Blue Heel Homes (verify match) | 21136290917 | Ben Conte | 2026-10-27 | lost before | CITY PARK TOWNHOMES: subdivided, building homes, 2025-08-14, 10 lots | 0 | 0.406 |
| 32 | Tradition Homes (verify match) | 22825193261 | Ben Conte | 2024-10-07 | - | Rockdell: subdivided, building homes, 2025-03-18, 11 lots | 0 | 0.326 |
| 33 | Jones Homes Usa | 29145542545 | Michael Lipman | 2025-07-10 | - | Heritage At Marvin: subdivided, building homes, 2024-11-02, 58 lots | 0 | 0.282 |
| 34 | Herzog Homes | 53705296220 | Chris (left) | 2026-04-03 | - | Oak Forest: subdivided, building homes, 2017-12-12, 18 lots | 0 | 0.269 |
| 35 | TRIPLE A HOMES INC | 25182864790 | Ben Conte | 2025-03-19 | - | Cotton Farms: subdivided, building homes, 2023-07-20, 14 lots | 0 | 0.267 |

Full detail, all 35 rows: `warm-ranked.csv` (columns `other_projects`, `why_worth_a_call`, `p_financed_basis`, `why_not_on_call_list`).

Sources for every table cell: lead project and filing date, Keenan's sheet 2026-11-27 (county record); lifecycle, owner, last reply or meeting and deals, HubSpot 2026-11-28; p_financed, `call-list.csv` 2026-11-28.

## 5. Split between reps

"Previous owner" is the owner at the 12:10 ET snapshot. Chris has left and Ryan's rule gives no rep his builders. The even split alternates by rank (1 to Ben, 2 and 3 to Mike, 4 to Ben, and so on) so both reps get the same quality.

| Warm builders | Ben | Mike | Chris (no rep) | Blank / other | Total |
|---|---|---|---|---|---|
| A by previous owner | 17 | 3 | 6 | 0 | 26 |
| A even split | 13 | 13 | - | - | 26 |
| A by previous owner, Chris's split evenly on top | 20 | 6 | - | - | 26 |
| B by previous owner | 22 | 5 | 7 | 1 | 35 |
| B even split | 17 | 18 | - | - | 35 |
| B by previous owner, Chris's and blank split evenly on top | 26 | 9 | - | - | 35 |

At 10 per Rough, Roughs of warm builders per rep (rounded up):

| | A by previous owner | A even | B by previous owner | B even |
|---|---|---|---|---|
| Ben | 2 (17) | 2 (13) | 3 (22) | 2 (17) |
| Mike | 1 (3) | 2 (13) | 1 (5) | 2 (18) |
| Chris's builders | 1 (6), no rep | - | 1 (7), no rep | - |

Reading: warm alone fills the first Rough for each rep only on the even split (13 each, strict). By previous owner Mike gets 3 and would fill the other 7 from the prospect Rough. Rules today set a hand of 15 per rep per loop (`rules/prioritization.json` `daily_cap.hand_per_rep_per_loop`); 13 strict warm builders per rep fit inside one hand of 15. Allocation is the Strategist's to approve via Ryan; none is made here.

## Caveats

- **The count is capped by the sheet, not by relationship.** Sheet coverage (five metros) decides who has a filing. 496 warm companies have no sheet match; if Keenan's sheet grows or the matches are confirmed, the count rises.
- **Match rate.** 78 confirmed; 31 verify. A person should confirm the 4 verify matches that carry a project and the tag-gap three before dealing.
- **Reply is an incoming email on the company**, not a verified principal; 13 warm builders have no reply or meeting date logged and are warm on a deal or lifecycle only.
- **Chris's 85 live warm builders have no rep.** Of the 26 strict builders, 6 were his (Robuck at #1 included). They return to a blank owner Sunday.
- **Rule 3 in practice:** p_financed uses the screens already run; none added. B-only scores assume 0.5 and are probably high for Spire, Blue Heel, Tradition, Herzog and Triple A, whose lots are mostly permitted (capital likely placed).
- **Open item:** the lot band (70 or 75) decides whether Stylecraft and Contempo move from B to A.
- **Raw pulls** outside the three books were copied from the connector's inline results (it did not save a file); counts match the connector totals (176, 72, 7, 12 rows).
- **Not run:** no wider "Homebuilder tag" audit, so warm companies typed otherwise and not on the Call List are not counted beyond the 3 found by name match to the sheet.

## Files

- `research/warm/warm_dryrun.py` (reruns everything: `python3 -I research/warm/warm_dryrun.py`)
- `research/warm/warm-ranked.csv` (35 rows), `warm-population.csv` (658 rows, DQ and match flags), `warm-unmatched.csv` (496), `warm-tag-gap.csv` (3), `warm-summary.json`, `tables.md`, `run-output.txt`
- `research/warm/raw/` (fresh HubSpot pulls and README)
