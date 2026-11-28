# Ron's HubSpot list, 2026-11-27

One line per change: builder, what to change, why. Agents cannot write to HubSpot; this list is the only way a change happens. No contacts today (Skip Tracing is on hold until Ron or Zak defines the process). Sources: today's Call List (`call-list.md`, Clean-up list and flags), the Scoreboard's cross-check flags (`scoreboard.md`, queries X1 to X7), `TASKS.md`, `reset-keep-list.md`, and the HubSpot field asks in `CLAUDE.md` Open items. Ids are HubSpot company ids.

## A. Companies to create (new names on today's Call List; owner = whoever Ryan deals the row to, see `priorities.md`)

| # | Builder | What | Why |
|---|---|---|---|
| 1 | McVaugh Custom Homes | Create company (Houston / Harris; sub-type Homebuilder; lifecycle 1 - Known) | Call List #2: plat Royal Oaks Landing recorded 2026-07-29, 10 lots; not in HubSpot |
| 2 | EHT OF TEXAS | Create company (Houston / Harris; Homebuilder; 1 - Known) | Call List #6: plat Bridgeland Creekland Village 2026-06-17, 12 lots; not in HubSpot |
| 3 | Sanders Custom Builder (entity Sanders Custom Builder Houston LLC) | Create company (Houston / Montgomery; Homebuilder; 1 - Known) | Call List #14: plat Kresston 2026-04-09, 12 lots; not in HubSpot |
| 4 | HOWARD STREET CONDOS LP | Create company (Houston / Brazoria; Homebuilder; 1 - Known) | Call List #19: plat Palm Point Sd 2025-12-15, 10 lots; not in HubSpot |
| 5 | 18 more "new name (create in HubSpot)" rows in Next up, Unverified stage and Stale filing | Create only when a row reaches the ranked list | `call-list.csv`, flag column "new name (create in HubSpot)" (22 in all); no call is planned on them yet |

## B. Matches to confirm (Jev match confidence below the 0.80 gate; Call List Clean-up list)

| # | Builder on the sheet | What | Why |
|---|---|---|---|
| 6 | Windstone Crossing Inc | Confirm whether HubSpot "Windstone Construction" is the same company; if not, create Windstone Crossing Inc (Charlotte / Iredell) | Call List #5; name overlap only (0.60); owner and history unknown until matched |
| 7 | CW-Audubon LLC | Confirm vs "AUDUBON COMMUNITIES"; if not the same, create (Houston / Brazoria) | Call List #17; 0.60 |
| 8 | CANNON VILLAGE TMT LP | Confirm vs "The Village" / "Village Homes"; if not the same, create (Charlotte) | Next up; 0.60 |
| 9 | Prespro Homes | Confirm vs "PresPro Custom Homes" (same core words, 0.70) | Next up; a known builder (6 - Customer under Michael Lipman) if it is the same company |
| 10 | Victory Builders of America | Confirm vs "Victory Builders LLC" (0.60) | Next up |

## C. Owner changes (Christopher Hubler has left; owner id 488628763; updated 2026-11-28 with Ryan's rule)

| # | Builder | What | Why |
|---|---|---|---|
| 11 | Robuck Homes (28686608824) | No owner change yet: reviewed in the cleanup of owned accounts (engaged builder of a departed rep) | Ryan, 2026-11-28: Christopher Hubler's engaged builders go through the cleanup; Call List #1, 4 - Engaged, Lost deal before |
| 12 | City Choice Homes (36267256757) | No owner change yet: reviewed in the cleanup (engaged builder of a departed rep) | Same rule; Call List #9, 5 - Pipeline, Lost deal before |
| 13 | Homes by Christopher (29213116252) | Owner 488628763 -> blank (no owner) | Ryan, 2026-11-28: Christopher Hubler's non-engaged builders go to blank; Call List #16, 1 - Known, no touch logged |
| 14 | Christopher Hubler's engaged builders: any with a logged reply or meeting, OR a Builder Deal Pipeline deal, OR lifecycle 4 - Engaged or later | No owner change yet: they go into the cleanup of owned accounts with everyone else's | Ryan, 2026-11-28: engaged builders go through the cleanup, and "It doesn't make sense that never-engaged builders have a deal"; 28 of his 39 deal builders have no logged reply, 6 with funded deals |
| 15 | Christopher Hubler's builders with none of the three (no logged reply or meeting, no builder deal, lifecycle below 4 - Engaged) | Owner 488628763 -> blank (no owner; not Ryan, not a rep). Pull the list with one query on those three conditions before changing anything | Ryan, 2026-11-28: "Hubler's non-engaged buiders go to blank"; a builder with a deal is never in this group. The local export shows 381 of 457 Hubler-owned companies (all types) with none of the three; the Homebuilder-tagged count needs the query |
| 16 | Deal StanleyMartin_Darlington_ATL (Funded - Active since 2026-07-01) | Deal owner 488628763 -> a named owner (Ryan to say who) | `TASKS.md`: deal owner has left; builder (Stanley Martin) owned by Ben |

## D. Lifecycle and status conflicts to resolve (from the Scoreboard cross-checks and Call List flags)

| # | Builder | What | Why |
|---|---|---|---|
| 17 | Glenwood Homes, Broadtail Homes (Ben Conte) | Confirm with Ben; if nothing was ever logged, move lifecycle from 4 - Engaged to 3 - Working or Recycle | Scoreboard X6: Engaged with no call, email or meeting on the company |
| 18 | Google (19109070614), Roofstock (9127659191) | Remove the Homebuilder sub-type; set company type to vendor; take them off 4 - Engaged | Not builders; they sit on Michael's Engaged list and his reset keep list (`reset-keep-list.md`) |
| 19 | BBE Law, Asteris Lending, BUILDI (Michael Lipman) | Set company type (law firm / lender / vendor) and take them off 4 - Engaged | Scoreboard X7: non-builders at Engaged inflate the Engaged count (76) |
| 20 | 8 of Michael's and 2 of Ben's companies with an outreach-attempted date and no activity logged | Pull the 10 with query X1 (`reference/scoreboard-queries.md`); clear the date or log the touch that set it | Scoreboard X1: the status property says contacted, HubSpot activity says never |
| 21 | 22 of the 34 Engaged builders the reps own with a blank `engaged_date` (Michael 9, Ben 13) | Backfill `engaged_date` from `hs_v2_date_entered_salesqualifiedlead`, or retire the custom field | Scoreboard X5; agents use the system date, the custom field misleads anyone reading HubSpot directly |
| 22 | `sourcing_pipeline_outreach_attempted_date` (set on 250 of Michael's and 354 of Ben's companies; latest 2026-08-06 and 2026-11-04) | Stop setting it by hand; a workflow stamps the first logged outbound touch instead | Scoreboard X2, X3: stale since August for Michael while he emailed weekly; the Call List's "outreach attempted" is wrong for those builders |
| 23 | First America Homes (31375308352; Disqualified, "Not a target / disqualified") | No change until Ben confirms; if Ben says call, lifecycle -> 3 - Working | Call List #20 ranks it on a 50-lot plat (Granger Pines, 2025-09-18); Ryan 2026-11-27: leave in, rep confirms the DQ |
| 24 | Robuck Homes, City Choice Homes, DSLD Homes (lifecycle Engaged / Pipeline with disposition "Lost deal") | No change; the rep asks why the deal was lost and Ron records the Lost reason on the old deal if blank | Call List flag "lost a deal before: ask why"; 142 of 155 lost deals have no Lost reason |

## E. Open deals (Ryan decides, Ron re-stages or closes; `TASKS.md`)

| # | Deal | What | Why |
|---|---|---|---|
| 25 | The 11 open deals with no connection in 90 days (8 on HOLD: Oak&Willow, Owais, KristopherHomes, Watermark, Stiles, Skanda, HDI x2; Itani x2 at Clear to Close; StanleyMartin funded) | For each, as Ryan decides: close with a required Lost reason, or re-stage and log who is in contact | Ryan 2026-11-27: "each of these deals need to determined or closed"; treated as not live meanwhile |
| 26 | Stoneworks_718Curtin_HOU (HOLD; Stoneworks is Call List #3 and on Ben's keep list) | Ryan to decide live or closed before the rep calls on the new Walthall Manors plan | A rep calling a Customer about a new filing while an old deal sits on HOLD needs to know which it is |
| 27 | The 22 open deals sitting in HOLD across the pipeline | Review with the deal owners; close the dead ones with a Lost reason | `CLAUDE.md` Open items (for Ron); HOLD counts as open in every pipeline metric |

## F. Field and process asks (recorded in `CLAUDE.md` Open items; no new asks today)

| # | What | Why |
|---|---|---|
| 28 | Three deal properties: county stage at first touch, county filing date, loan-need or closing date | The stage-to-submission timing cannot be measured without them; they are also the closed-loop fields Keenan will fill (`research/stage-timing/build-plan.md`) |
| 29 | A true first-touch timestamp on COMPANY (first logged call or email), replacing the hand-set outreach-attempted date | Line 22 above; the Scoreboard's "new builder" count rebuilds it from activity every day |
| 30 | A required Lost reason on the Builder Deal Pipeline | 142 of 155 lost deals have none; the closed loop needs it |
| 31 | A call-note template with the rep's outcome fields (reached: yes / voicemail / wrong person / bad number; outcome: needed capital / had a lender / timing off / wrong person / dead), ready for the day Ryan mandates call logging | Dashboard row E; no rep has logged a call since 2026-10-14, and the cadence's "at least 2 calls" and the 90-day "connected" rule are unmeasurable without logged calls |
| 32 | A bulk method for about 1,900 owner changes (import, workflow or list action) before Ryan sets the reset date | `TASKS.md`: Ben keeps 24 of 839, Michael 15 of 756, all 354 of Christopher Hubler's return (`reset-keep-list.md`) |
| 33 | Company property `cadence_arm` (loop / control), set by Ron when a hand is dealt, from the Strategist's `cadence-arms.csv` | Approved 2026-11-28 (dashboard row B2): the cadence runs as a split test and the Scoreboard must score it per arm; added 2026-11-28 |

## Not for Ron (routed elsewhere)

- Legal entity names for Robuck Homes, Stoneworks and City Choice Homes (no Elementix entity under the record name): Keenan from the plat, or the rep on the call. Northway Homes, Newmark Homes and HCH Santa Fe loan-screen "unsure" lines: Keenan (parcel APN) or the rep. Listed in `priorities.md` under Builder Prioritization and Outreach Prep.
- Itani Development stays with Ben Conte until its two Clear to Close deals close (Ryan, 2026-11-27): no change.

## Check

Every line names a builder or a field, a change and a why; 33 lines (line 33 added 2026-11-28), none without a why. No contact details appear (Skip Tracing on hold). Owner ids and lifecycle values match `reference/hubspot.md`. Lines 11 to 16 and 25 to 27 wait on a decision from Ryan named on today's note; Ron should not act on them before it.
