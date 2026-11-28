# Stage timing: when the builder's loan records after each filing, and how often

Research for the GTM Strategist, 2026-11-27. Question from Ryan (ryan-principles.md, "Plan
sub-stages score differently, but the scores need research"): for a Houston or Charlotte
project, how soon after each county filing stage does the builder's loan get recorded, how
often does one get recorded at all, and which of the three plan sub-stages is least likely to
already be financed. Answer turned into proposed `stage_need` scores and `p_financed` priors
in `stage-scores-proposal.json`. Nothing in `rules/` was changed.

Every number below names its source and date. "Measured" means computed from named records;
"asserted" means stated in an artifact without data behind it. Mortgage data is used here for
one thing only: whether and when a project's loan exists.

## 1. The short answer

1. **The builder's loan does not record at the plat, the plan or the permit. It records on the
   day the builder takes title to the lot.** In Mecklenburg, 91% of purchase loans sit within
   14 days of the builder's lot deed; 56% of all builder loans sit at the deed against 4% by
   chance; only 2% of loans sit at the permit without also sitting at the deed (Loan timing
   correlation artifact, tested 2026-11-13 on 733 loans on the 35K sold-home rollup and 262 on
   the v4.1 lot file, Elementix loans through 2025-10-29). The construction loan on a lot the
   builder already owns records about 3 weeks before the permit (National Build-Site Data
   Model, 6 counties, 430k homes, field note 2026-11-18).
2. **So "how soon after the filing" depends on who owns the lots.** When a developer recorded
   the plat and a builder buys lots, the loan comes with the takedown deed: median 31.7 weeks
   after the plat (n 1,909, P25 6 weeks, P75 57 weeks; Filing intervals artifact on Parcel
   Journey Map v4.1), or 105 days where the 2024 plat party was not the lot buyer (31 of 103
   plats; Loan timing correlation). When the builder recorded its own plat (72 of 103 2024
   Mecklenburg plats), there is no takedown; the per-lot construction loan arrives with the
   first permits, a median 120 days after the plat at plat level (n 39 plats of 10 to 70 lots)
   or 196 days at lot level (n 625; Drive `Parcel_Journey_Map_Mecklenburg_All_Plats_v4.1.xlsx`,
   computed 2026-11-27, `drive-workbooks.md` E1 and E2).
3. **How often a loan records at all: a minority, and "no loan" is a floor.** Of 695 builder-
   or developer-held unsold single-family lots bought since 2024-01 in Mecklenburg, 427 (61%)
   have no loan anywhere, 161 are financed by the holder off the lot (blanket) and 81 on the
   lot; 65% of finished lots and 60% of paper lots carry no loan. 326 of the 427 unfinanced
   lots belong to 7 national builders; the small-holder remainder is 101 lots (Builder Timeline
   Map, 2026-11-13). Small and mid builders in subdivisions record their own loan on 18 to 19%
   of homes; in established neighbourhoods 43 to 45%; nationals 1 to 7% (National Build-Site,
   6 counties). Tract and A&D loans mostly carry no street address (563 of 694 unplaceable,
   Land Loan Placement Handoff 2026-11-04), so a clean site box never proves "unfinanced".
4. **Our own Houston and Charlotte sample agrees in shape.** Entity-level Elementix on 79
   measured projects (2026-11-27): 26 of 79 entities had a mortgage within 365 days after the
   filing, 51 had none after it at all, 25 had one in the year before. Site-tied (inside a
   ±0.012° box, coordinates only, so a floor) within a year among the rows checkable: plat 4 of
   8, plat with a few permits 2 of 7, building 2 of 5 (recounted from the rows and notes of
   `elementix-sample.csv`; the summary table in `elementix-sample.md` carries a note). Today's three-part screen, which
   also matches loans by street name, on the rows that would rank: plat 4 of 22
   site-tied (2 of 8 filed inside 24 months), plat with a few permits 3 of 14, building 5 of
   13, plan rows 0 of 6 (`runs/2026-11-27/decisions-loan.csv`).
5. **Least likely already financed among the three plan sub-stages: plans in review.** The
   A&D loan is decided during entitlement and records as a tract lien before the plat (25 of
   the 54 dated tract loans in Mecklenburg recorded before the plat, 29 after; Builder
   milestones financing tab, 2026-11-17). At plans-in-review the entitlement has not finished,
   so that loan is still ahead; at site-work-permitted the grading money is being spent, so
   the A&D loan, where one exists, is in place; at bonding the horizontal work is guaranteed
   and the plat is weeks away, so only the construction loan is still open. Sample: 0 of 4
   plan-review rows site-tied, 3 of 4 entities with no recorded mortgage after the filing at
   all; the one hit is a 79-loan-a-year entity, not tied to the site. Section 4 has the detail.

## 2. Evidence per stage

Stage keys are the six Ryan asked about. "Sheet" is Keenan's snapshot of 2026-11-24
(`sheet-population.md`); "screen" is today's three-part Elementix loan screen; "sample" is the
entity-level Elementix sample of 2026-11-27 (`elementix-sample.md`); "Meck" is the Mecklenburg
artifact evidence (`artifacts.md`); "Drive" is `drive-workbooks.md`.

| Stage | H+C rows on sheet (dated) | When the next loan records | Share with a recorded loan | Key sources |
|---|---|---|---|---|
| (1) plan filed, plans in review | 5 (5) | A&D loan, as a tract lien, during entitlement and before the plat; site plan review to approval median 143 days in Charlotte (asserted with "median", no n). Construction loan is roughly 12 to 18 months out (143 d review + site work steps + plat-to-permit 120 to 196 d). | sample: 1 of 4 entities any mortgage within 365 d (not site-tied), 3 of 4 none at all; screen: 0 of 4 site-tied, 2 unsure | Meck: Builder milestones tract loans 25 before plat / 29 after (n 54 dated); National Build-Site 143 d; sample; screen |
| (2) plan filed, site work permitted | 3 (3) | A&D money is being spent now; where a tract loan exists it is already recorded (before plat). Construction loan about 8 to 12 months out: site-work steps (asserted best guesses in Builder milestones: grade 6 wk, water/sewer 6 wk, storm/roads 8 wk, bond 2 wk, plat 1 wk) plus plat-to-permit 120 to 196 d. | sample: 1 of 3 entities within 365 d (same high-volume entity), 2 none; screen: not screened today | Meck as above; Parcel Journey v7 (milestone 4 "Site work begins" opens Paper lots); Drive E1/E2 |
| (3) plan filed, bonding / platting lots | 5 (5) | Plat records about 3 weeks after the bond (asserted steps "bond posted +2 wk, final plat filed +1 wk"; Charlotte records plats on a bond before streets are in, Parcel Journey v7). Then the construction loan: takedown median 31.7 wk after plat, or first permit 120 to 196 d after plat for builder-owned plats. | sample: 0 of 5 measurable (none of the 3 Houston builders has an Elementix entity: no recorded loans under those names in TX); screen: 2 unsure, 0 site-tied | Meck; sample; screen |
| (4) plat recorded, no homes started | 118 (29) | Takedown deed median 31.7 wk after plat (P25 6 wk, n 1,909) or 105 d where the plat party is not the buyer (n 31); builder-owned plat: loan ~3 wk before first permit, first permit median 120 d (plat level, n 39, 10-70 lots) / 196 d (lot level, n 625). Sample: median 71 d to first entity mortgage among the 10 of 28 with one. | screen: 4 of 22 site-tied (18%); 2 of 8 filed within 24 months (25%); sample: 8 of 28 entities within 365 d (29%), 4 of 8 site-checkable rows site-tied within a year, 18 of 28 none at all; Meck: 65% of builder-held finished lots no loan anywhere (n 245), 60% of paper lots (n 446) | Filing intervals; Loan timing correlation; Drive E1/E2; Builder Timeline Map; screen; sample |
| (5) plat recorded, a quarter or fewer started | 29 (29) | Per-lot construction loans record with each takedown or ~3 wk before each permit; the first permit is already behind this row. Sample: median 13 d after first permit among the 9 of 29 with one (the loan and the permit arrive together). | screen: 3 of 14 site-tied (21%), all per-lot loans recorded after the first permit; sample: 9 of 29 within 365 d (31%), 2 of 7 checkable rows site-tied within a year by coordinates (the screen's street-name match found 3 of 14), 20 none at all | screen; sample; Loan timing correlation (2% at permit); Builder Timeline Map |
| (6) building homes, more than a quarter started | 207 (207) | Money for started homes is placed ("permit: too late", Builder Call Window; 0 of 23 dated takedown permits had a loan within two weeks, Timeline Map). Sample: median 83 d after first permit among 7 of 15. | screen: 5 of 13 site-tied (38%); sample: 7 of 15 within 365 d (47%), 2 of 5 checkable rows site-tied within a year; Meck: 43-45% of established-neighbourhood homes carry the builder's own loan, 18-19% in subdivisions | screen; sample; National Build-Site; Builder Call Window |

Sample sizes are small for every plan stage (13 rows on the whole sheet for Houston and
Charlotte; 7 measurable). The Mecklenburg artifact evidence is large-n but Charlotte only; no
source has Houston loan-timing numbers. The Drive workbooks hold no builder loan at all (their
only mortgage column is the homebuyer's purchase loan at closing, 353 of 6,444 parcels, median
0 days from sale).

## 3. Intervals that set the clock (measured)

| Leg | Median | Spread | n | Source |
|---|---|---|---|---|
| Land deed to plat | 649 days | P25 396, P75 1,001 | 5,782 | Drive timeline mapping "Days: First Deed to Plat" |
| Land deed to plat | 94 weeks | | 20,657 | Builder Timeline Map (30K sold homes) |
| Site plan in review to approval (Charlotte) | 143 days | not given | not given | National Build-Site Data Model |
| Plat to takedown deed | 31.7 weeks | P25 6.1, P75 57.0, P90 160.5 | 1,909 | Filing intervals (v4.1) |
| Plat to first takedown, plat party not the buyer | 105 days | | 31 of 103 2024 plats | Loan timing correlation |
| Plat to builder purchase, plats under 3 years old | 4.2 months | -1.4 to 16.6 | 36 lots | Mecklenburg Builder Acquisitions |
| Plat to first permit, plat level, 10-70 lots | 120 days | P25 78, P75 357 | 39 plats | Drive Journey Map E2 |
| Plat to first permit, lot level, 10-70 lots | 196 days | P25 113, P75 346 | 625 lots | Drive Journey Map E1 |
| Plat to permit, all lots | 30.1 weeks | P25 17.3, P75 50.4 | 1,533 | Filing intervals |
| Plat to permit, builder-developed vs developer-delivered | 326 vs 138 days | | 30 vs 138 | Drive Journey Map E3 (provisional path column) |
| Takedown deed to permit | 53 weeks | P25 12.7, P75 179.7 | 943 | Filing intervals |
| Lot deed to permit, with vs without a loan at the deed | 83 vs 170 days | p < 0.0001 | 904 | Loan timing correlation |
| Builder's own construction loan to permit (established neighbourhoods) | ~3 weeks before the permit | | 6-county | National Build-Site |

Readings. A plat with no homes started has its loan event 3 to 7 months ahead, whichever path
it is on. A plan at bonding is a plat in about a month (asserted steps) and then the same 3 to
7 months. A plan at site work is a plat in roughly 5 to 7 months (asserted steps) plus 3 to 7.
A plan in review is a plat in roughly 10 to 12 months (143 d review plus site work) plus 3 to
7: the construction loan is more than a year out, but the A&D decision is being made now.

## 4. Which of the three plan sub-stages is least likely to already be financed

**Plans in review**, for three reasons with numbers:

1. **Order of events.** The A&D loan, when there is one, records as a large lien on the tract
   before the plat: 25 of the 54 dated Mecklenburg tract loans recorded before the plat, 6 in
   the 3 months after, 3 at 3-6 months, 9 at 6-12 months (Builder milestones, financing tab,
   367 lot loans + 78 tract loans, 2026-11-17). The Builder Call Window describes the A&D
   decision as made "during entitlement" (asserted). Plans in review is the start of
   entitlement; bonding is its end. So the share of projects whose A&D loan already exists
   rises from (1) to (3), and (3) is where the plat is about to create lot collateral.
2. **What is being spent.** At site-work-permitted a grading or land-development permit has
   issued and contractors are being paid (Parcel Journey v7 milestone 4); at bonding a surety
   bond covers the public improvements (Charlotte records plats on that bond). Both mean the
   horizontal money is committed. At plans in review nothing has been spent on the ground.
3. **Our sample, small as it is.** Plan-review rows: 0 of 4 site-tied on today's screen; 3 of 4
   Elementix entities have no mortgage recorded after the filing at all, and the one that does
   (a builder with 79 recorded loans in the year, +8 days, a $360,000 single-lot loan in another
   part of the county) is not tied to the site. Site-work rows: 0 site-tied, 2 of 3 entities
   with nothing after the filing, the third is the same high-volume builder. Bonding rows: 0 of
   5 measurable because none of the three Houston builders has an Elementix entity under its
   record name, which also means no recorded loan under that name in Texas.

The caveat that cuts the other way: a plan-in-review builder may already carry a land loan
(71% of builder-developers with a 2024 land deed borrowed within two weeks of it, 20 of 28,
Loan timing correlation). That is land money, not development money; it does not finance the
roads, so for the loan the project needs next, plans in review is still the least financed.

Urgency runs the other way: bonding needs the construction loan soonest (plat in weeks), site
work next, plans in review last. The proposal keeps those two ideas apart, as the framework
does: `stage_need` is urgency, `p_financed` is the chance the loan already exists.

## 5. Plat with a few permits: finished lots, not "building"

Ryan's reading (2026-11-27) that a recorded plat with only a few permits is probably finished
lots rather than Building homes is supported:

- Financing rates are indistinguishable from plats with none started: site-tied 3 of 14 vs 4
  of 22 (screen); any entity mortgage within a year 31% vs 29% (sample); and the loans found
  are single-lot construction loans recorded after the first permit, not a project loan.
- In Mecklenburg 65% of builder-held finished lots have no loan anywhere (n 245), and small or
  mid builders in subdivisions record their own loan on only 18 to 19% of homes, so three
  permits on a 24-lot plat say little about the other 21 lots.
- Velocity matters more than the permit count: a lot deed with a loan at it permits in 83 days
  against 170 without (n 904). A row with a few permits a year ago is slower than one with a
  few permits last month; the recency component already carries that.

## 6. Proposed scores (detail and evidence in `stage-scores-proposal.json`)

| Stage key | stage_need (now / placeholder / proposed) | p_financed prior (now / placeholder / proposed) | age_weight (proposed) | One-line why |
|---|---|---|---|---|
| plan_review | 0.7 / 0.5 / **0.5** | 0.10 / 0.08 / **0.05** | 0.25 | A&D decision being made now; construction loan 12-18 months out; least likely financed (section 4) |
| plan_sitework | 0.7 / 0.85 / **0.7** | 0.10 / 0.15 / **0.20** | 0.35 | horizontal money being spent, so the tract loan, if any, is already recorded and usually invisible (81% of tract loans unplaceable); construction loan 8-12 months out |
| plan_bonding | 0.7 / 1.0 / **0.9** | 0.10 / 0.12 / **0.15** | 0.40 | plat in about a month, then the plat clock (3-7 months); horizontal money committed; construction loan still open, same as a fresh plat |
| plat | 1.0 / 1.0 / **1.0** | 0.15 / 0.15 / **0.15** | 0.50 | our product; loan event 3-7 months after the plat; 18-25% site-tied, 29% entity-level within a year |
| plat_started | 0.4 (as building) / 0.9 / **0.8** | 0.35 / 0.25 / **0.25** | 0.45 | finished lots with a lender visible on some lots; financing rate equal to plat; remaining lots still need per-lot money as permits roll |
| building | 0.4 / 0.4 / **0.4** | 0.35 / 0.35 / **0.40** | 0.40 | money for started homes is placed (2% of loans at permit); 38% site-tied on today's screen, 47% entity-level within a year |

What the numbers mean. `stage_need` 1.0 is "the construction loan on finished lots is needed
within months"; 0.5 is "the A&D loan is the live conversation, the construction loan is more
than a year out". The prior is the chance the project's next loan already exists when the
entity is found and the site box is clean; the age weight is how much that chance rises over
730 days with no homes started (Ryan's recency principle; the Mecklenburg unfinanced share by
deed age, 51% at 0-6 months to 76% at 12-24 months, runs the other way but the artifact
attributes part of that to its 2025-10-29 loan-export cutoff, so it is not used).

## 7. What each source turned out to hold

- **Keenan's sheet (2026-11-24):** the population and the filing dates. Houston and Charlotte
  have 13 plan rows (5 review, 3 site work, 5 bonding), 118 plats with none started (29 dated),
  29 plats with a quarter or fewer started, 207 building. 89 undated plats cannot be timed.
- **Drive workbooks:** stage dates for Mecklenburg (12,441 lots on 390 plats, 6,589 closed
  sales, 30,111 sold homes) and the plat-to-permit intervals above. No builder loan in any
  workbook; the Journey Map calls builder loans "a separate workstream". The 64 MB mortgage
  PDF zip was not opened. Inventory and per-file verdicts in `drive-workbooks.md`.
- **Artifacts (187 listed, 31 read):** the loan-at-the-deed finding, the interval table, the
  unfinanced-lot counts, the stage vocabulary (Parcel Journey v7: Land, Paper lots, Finished
  lots; 14 milestones; "site work begins" opens Paper lots; plat recorded is milestone 5 inside
  it). Verdict per artifact in `artifacts.md` section 1; conflicts (plat-to-takedown medians
  from 105 days to 52 weeks depending on population; a glossary line calling permitted-unsold
  lots "the strongest financing leads", which the measured 2% at permit contradicts) in its
  section 5. Mecklenburg only.
- **Elementix sample (79 of 86 measured, 2026-11-27):** entity-level timing and rates per
  stage, site-tied where coordinates allowed. Not measured: Robuck Homes, City Choice Homes,
  Stoneworks (Houston; no entity under the record name, best candidates at 0.83 or lower) and
  Loomis Homes. 46 of 79 entities have no recorded mortgage in the window at all.

## 8. Caveats a Strategist should carry into the decision

- Plan-stage evidence is structural (Mecklenburg order of events) plus a 7-row sample. The
  proposal is a prior to be tested, not a measurement of Houston.
- Entity-level mortgages on multi-project builders are not site evidence (one builder had 341
  recorded loans in the year before a filing). Only in-bounds hits count as site-tied, and
  tract loans rarely have coordinates, so "clean" is a floor on financed. The sample's
  coordinate-box check found fewer site-tied loans than today's screen, which also matches by
  street name; the screen's rates are the ones to use for site-tied shares.
- The sheet's `entered_stage_on` is the first permit or sale for stages (5) and (6), so days
  from the plat are not available there.
- Three Houston plan builders have no Elementix entity: a Clean-up item (record name vs legal
  name), noted in `NOTES-for-build.md`.
- The 24-month recency window and the age weights rest on Ryan's principle, not on a measured
  survival curve; the one measured curve runs the other way and is confounded.
