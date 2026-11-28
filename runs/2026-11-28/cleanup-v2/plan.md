# Cleanup v2: relationships are owned only while a deal or project is identified

Run date 2026-11-28. Author: GTM Strategist. Status: **proposal; nothing has been changed in HubSpot.** New version; the v1 files in `runs/2026-11-28/` (`cleanup-plan.md`, `cleanup-ron-list.csv` and the rest) are unchanged.
Snapshot is the same as v1: **2026-11-28 12:10 ET**, same pulls (`cleanup-pulls/`), plus one read-only HubSpot query (open deals owned by Ben, Mike or Chris, with amount and company; 60 rows, 2026-11-28, used only for the 9 Chris deals below).
Regenerates with `python3 -I scripts/cleanup_v2.py --pulls runs/2026-11-28/cleanup-pulls --v1 runs/2026-11-28 --warm research/warm/warm-ranked.csv --out runs/2026-11-28/cleanup-v2`.

**Rule (Ryan, 2026-11-28):** "No relationships needs to be owned unless there is a specific deal or project identified. When and if a project is identified for a relationship that Chris used to have, we can tackle that one at a time." It replaces the 90-day connection keep rule. Reply and call history no longer keeps anyone.
- **KEEP** with Ben or Mike only if the company has an open or HOLD Builder Deal Pipeline deal (stage not Funded - Closed, not Lost/Dead: the v1 `OPEN_OR_HOLD_DEAL` definition, so Funded - Active counts) that the rep owns or that sits on the rep's company.
- **Project identified** is not a keep ground today: projects are attached at allocation, none is yet. The warm builders with a qualifying project are listed separately (section 4).
- **Chris's companies with an open/HOLD deal:** no change, "needs an owner (deal-specific)", Ryan decides one at a time (section 3).
- **Everything else: RETURN_TO_POOL**, blank owner. The previous owner and a pool status label live in OUR files only (`change-list.csv` columns `previous_owner`, `pool_status`). **The only HubSpot change is the company owner field**; no new property is created (v1's Pool status and Previous owner properties are dropped).

**Blocked / flagged**
- Only Ron writes to HubSpot (Ryan, 2026-11-28: on purpose, to avoid inverted changes). `ron-runbook.md` is the instruction set; the Strategist runs read-only checks afterwards (`checks.md`).
- Seen in the data: Funded - Active counts as open (Stanley Martin); Watermark's HOLD deal is owned by Daniele Colbertaldo (not a rep) but sits on Ben's company, so it keeps with Ben under "sits on that rep's company"; Encore Finance (Chris's company) carries Ben's open Underwriting deal.
- Two Mike companies that v1 kept are not builders (Google, Roofstock): they return with pool status "Not a builder" (flag `FIX_TAG_NOT_A_BUILDER`); v1's retag step is dropped. Four capital-firm names (DLP Capital, Material Capital Partners, Edgehill Real Estate Capital, Royster Commercial Real Estate) now return too.
- Not measured: Chris's two open deals on non-Homebuilder companies (The Beach Company, SouthVale) are outside the 1,949 and need no company change; deal owner is Ryan's call like the others.

## 1. Counts, v1 against v2 (Homebuilder companies owned, snapshot 2026-11-28 12:10 ET)

| Owner | Owns | v1 keep | v1 return | **v2 keep** | **v2 needs owner (deal-specific)** | **v2 return** |
|---|---|---|---|---|---|---|
| Ben Conte | 839 | 24 | 815 | **14** | 0 | **825** |
| Michael Lipman | 756 | 15 | 741 | **4** | 0 | **752** |
| Christopher Hubler | 354 | 0 | 354 | 0 | **7** | **347** |
| **Total** | 1,949 | 39 | 1,910 | **18** | **7** | **1,924** |

Pool status of the 1,924 returns (our files only): Returned 1,229, Warm: engaged before 421, Disqualified 272, Not a builder 2. By previous owner: Ben 825, Mike 752, Chris 347.
After applying: the pool of unowned Homebuilder companies is 2,317 + 1,924 = **4,241**. Engaged-stage companies by owner (all types) go from Ben 22, Mike 12, Chris 7 to Ben 7, Mike 6, Chris 4, so the Scoreboard's per-rep Engaged counts fall; flag it on the Scoreboard note.

## 2. Every builder that changes action (44; file `v1-v2-changes.csv`)

**Keep to return (29 = Ben 17, Mike 12): v1 kept them on a reply or call; v2 has no open/HOLD deal on them.**
- Ben (17): Beauxwright, Benjamin Stout Construction, Better Path Homes, Classica Homes, Dalamar Homes, DLP Capital, Estridge Homes, Harpeth Valley Homes, Jsj Builders, L&L Construction Group, LND Homes, Nova Casa, Riverway Homes, Royster Commercial Real Estate, Slate Building Group LLC, Third Lake Development, Value Build Homes.
- Mike (12): CastleRock Communities, Edgehill Real Estate Capital, Google, LGI HOMES, Material Capital Partners, Moda Homes, Onyx+East, Pacific Lifestyle Homes, Roofstock, Saussy Burbank, Spyre Homes, Tresidio Homes.

**Return to keep (8 = Ben 7, Mike 1): an open or HOLD deal.**
- Ben (7): Kristopher Homes, Oak and Willow Builders, Owais Developments, Skanda Developers, Stanley Martin, Stiles Development, Watermark. (Watermark: deal owner Daniele Colbertaldo; Stanley Martin: deal owner Chris, deal Funded - Active.)
- Mike (1): HDI (two HOLD deals).

**Return to needs-owner (7, all Chris's):** Ashton Gray Development, Brighton Communities, Encore Finance, Farrell Properties, Havenn Homes, Newcastle Homes, Piedmont Residential.

Kept in both versions (10): Ben 7 (Itani Development, Jackson Becker, Landmark 24, New Peak, Southern Impression, Stoneworks, Cotter Properties) and Mike 3 (Executive Construction Homes, Flintrock Builders, Sutton Capital). The Itani exception is no longer needed: its two Clear to Close deals keep it by the rule.

## 3. Needs an owner, deal-specific (Ryan decides one at a time; I assign nothing)

7 companies owned by Chris with an open or HOLD deal (`needs-owner-deal-specific.csv`). Until Ryan decides each, the owner stays Chris and the row is excluded from the Call List's owner views.

| Company | Company id | Open/HOLD deal | Stage | Deal owner today |
|---|---|---|---|---|
| Piedmont Residential | 17253890422 | PiedmontResidential_Borrowing Base_ATL | LOI Issued | Chris |
| Farrell Properties | 56586556180 | FarrellProperties_Aurora_BTV | Capital Review | Chris |
| Newcastle Homes | 26592600219 | Newcastle Homes_Borrowing Base_BHM | Document Gathering | Chris |
| Brighton Communities | 20622644258 | Brighton Communities_Pinnacle Phase 2_BOI | HOLD | Chris |
| Ashton Gray Development | 21136474181 | Ashton Gray_Ashton Bend_AUS | HOLD | Chris |
| Havenn Homes | 42043669030 | HavennHomes_LocustGrove_ATL | HOLD | Chris |
| Encore Finance | 18003574052 | JacksonBecker_GraniteHeights_AUS (on Jackson Becker, Ben's company) | Underwriting | Ben |

Encore Finance's name looks like a lender (flag `NAME_REVIEW_NOT_A_BUILDER`); its deal is already Ben's.

**Chris's 9 open deals** (deal owner = Chris, pipeline 791216433, stage not Funded - Closed / Lost/Dead; HubSpot read 2026-11-28; `chris-open-deals.csv`). Deal owner needs Ryan's call, one at a time; the v1 suggestion was Ben for all nine, not adopted here.

| Deal | Deal id | Stage (since) | Amount | Company (owner today) |
|---|---|---|---|---|
| PiedmontResidential_Borrowing Base_ATL | 65355070586 | LOI Issued (2026-10-26) | $375,000 | Piedmont Residential (Chris) |
| FarrellProperties_Aurora_BTV | 63027810440 | Capital Review (2026-09-29) | $500,000 | Farrell Properties (Chris) |
| Newcastle Homes_Borrowing Base_BHM | 64175470403 | Document Gathering (2026-11-09) | $500,000 | Newcastle Homes (Chris) |
| StanleyMartin_Darlington_ATL | 61646341020 | Funded - Active (2026-07-01) | $53,920 | Stanley Martin (Ben) |
| Brighton Communities_Pinnacle Phase 2_BOI | 43657404421 | HOLD (2026-07-01) | $79,664 | Brighton Communities (Chris) |
| BeachCompany_ParadiseIsland_CHS | 61640356409 | HOLD (2026-09-29) | $109,463 | The Beach Company, Land Developer (Chris) |
| Southvale_Canton Hwy_ATL | 64986266737 | HOLD (2026-10-07) | $100,000 | SouthVale, Land Developer (Chris) |
| Ashton Gray_Ashton Bend_AUS | 63436461750 | HOLD (2026-10-25) | $130,000 | Ashton Gray Development (Chris) |
| HavennHomes_LocustGrove_ATL | 61916995991 | HOLD (2026-08-04) | $13,293 | Havenn Homes (Chris) |

Total $1,861,340 across 9 deals; the three moving ones (LOI Issued, Capital Review, Document Gathering) are $1,375,000. Only the deal owner would change, never the stage.

## 4. Project identified, not yet allocated (for the Strategist and Ryan; no action in this cleanup)

26 builders on the warm list with a qualifying project (strict A: `research/warm/warm-ranked.csv`, definition "A strict + B broad"; `project-identified-not-allocated.csv`). Under v2 none is kept on project grounds; 25 return to the pool (Ben 16, Chris 6, Mike 3), tagged Warm: engaged before in our files, and 1 (Stoneworks, Ben) keeps for its open HOLD deal. They are the first candidates when an allocation is approved. Their lead projects, lots and metros are in the file; Chris's six (Robuck Homes rank 1, Sullivan Brothers, Signorelli Company, KM Homes, Broadstreet Homes, Chesapeake Homes) each need an owner decided one at a time when the project is allocated (Ryan's rule), and the pool is where they wait.

## 5. Files (all in `runs/2026-11-28/cleanup-v2/`)
`change-list.csv` (1,949 rows: action_v2, action_v1, previous_owner, pool_status, category, open deals, flags), `v1-v2-changes.csv` (44), `needs-owner-deal-specific.csv` (7), `chris-open-deals.csv` (9), `project-identified-not-allocated.csv` (26), `counts.md`, `expected.json`, `ron-runbook.md` (for Ron; test 5, batches, check after each, rollback), `checks.md`. The rollback file is v1's `cleanup-before-export.csv` (2,471 rows), unchanged.

## 6. Needs Ryan
1. Forward `ron-runbook.md` and the two CSVs to Ron, and tell Ben and Mike their lists are fixed as of 12:10 ET.
2. Deal owner for each of Chris's 9 deals, one at a time; and the 7 Chris companies above.
3. Confirm Funded - Active counts as an open deal (it keeps Stanley Martin with Ben) and that a deal owned by a non-rep (Watermark, Daniele) on a rep's company keeps.
