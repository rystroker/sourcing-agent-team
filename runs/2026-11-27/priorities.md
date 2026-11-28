# Priorities, 2026-11-27 (GTM Strategist, first run)

Files this run: `priorities.md` (this), `conversion.md`, `ron-hubspot.md`, `dashboard.md`, `refutations.csv`, `usage.md`; dry runs under `dryruns/`. Skip Tracing did not run (on hold, Ryan 2026-11-27). Outreach Prep did not run (no contacts to write to; briefs wait on the Call List rows being dealt, see its section below).

## Strategist pass on today's Call List

Read against `.claude/agent-memory/gtm-strategist/ryan-principles.md`. Rows I expect Ryan to dispute, the entry each strains, and what I would change. The ranking itself follows the rules he approved; the disputes are about what sits behind the rank.

| # | Row | Likely dispute | Principle it strains | What I would change |
|---|---|---|---|---|
| 1 | **Robuck Homes #1, Stoneworks #3, City Choice Homes #9** rank with p_financed 0.50, which means "not screened": their record names have no Elementix entity, so the three-part loan screen never ran. | "Were you able to check the mortgage loan data? Are you confident in your answer?" | *A loan match is a confidence, not binary, and it is about THIS project* (2026-11-27): the screen is the method; a 0.50 is the absence of one. *Messy data is intel, not a hold* says rank them anyway, and they are, but 3 of the top 9 unscreened is the Northway situation again. | Not a rule change. Before the rep calls: Keenan or the rep supplies the legal entity name (Clean-up list), the screen re-runs. Builder Prioritization should try the plat's grantor name as the entity before giving up (tomorrow's instruction). |
| 2 | **Robuck Homes #1** is a departed rep's builder (owner 488628763), Engaged in Sept 2025 with a *Lost deal* disposition, last touched 2026-06-10, and it leads on a 53-day plan. | "Why is a builder we lost a deal with, that nobody owns, at #1?" | None: *The #1 signal is the filing date* and *Known builders: flagged, never dropped, never above a newer filing* both put it exactly here (recency 0.93, relationship 1.0). | Keep #1. Ryan names who takes Christopher Hubler's builders today (note, decision 3); the brief leads with "why did the last deal die" (flag "lost a deal before: ask why"). |
| 3 | **Windstone Crossing #5, Four Corners #7, Accent Homes #8** show stage "Building homes" above tier-1 plats (EHT of Texas #6, North State #11). | "I said finished lots first." | *Few-permit plats are finished lots; non-permitted plats first* (2026-11-27) is what puts them here: 0 of 23, 2 of 53 and 3 of 19 lots started, scored 0.8 as `plat_started`, and their plats are newer (50, 107, 123 days) than EHT's (163). The stage label is the problem, not the rank. | Presentation only: Builder Prioritization writes the stage as "plat recorded, 2 of 53 started" instead of "Building homes" for `plat_started` rows. |
| 4 | **Hopper Communities #4** leads with Mountain Park Village (130 days, 14 lots) while its Sam Newell plan is 58 days old and it has 9 projects and 150 lots in play. | "Why not lead with the newest filing, and why only #4 with that much in play?" | *The lead project is a function of capital urgency*: Mountain Park scores 0.503 on recency x 0.40 + stage need x 0.25 (plan site work, 0.7) against Sam Newell's 0.493 (plan in review, 0.5). *Urgency of capital outranks amount of capital* caps lots in play at 0.05. Both hold. | Nothing on the rank. The brief must name both plans and the four undated plats (HOOD RD, TILLEY MANOR, NORMAN PARK, Stonewater Bay); Keenan dates those plats (`undated-plats.md`). |
| 5 | **DSLD Homes #18 (plat 512 days old, Lost deal, p_financed 0.65) and First America Homes #20 (435 days, Disqualified)** take two of twenty slots. | "Something from 2025 has the lowest chance of NOT having a capital solution." | *Recency is capital need* strains, but *Disqualified builders stay on the list, flagged* and *Recency window stays at 24 months* both say keep them; the 12-month dry run swaps them for two HubSpot-unsure rows (`dashboard.md`, row C). | Keep, and treat these two as the first test of the window: their call outcomes decide the revisit (dashboard row C). |
| 6 | **The list is short, not wrong.** 20 ranked plus 14 next-up rows cover Houston and Charlotte inside 24 months; every next-up row is older than 17 months. At a hand of 25 per rep per loop, two metros last one loop. | "Is this all there is?" | None. *The #1 signal is the filing date* means the feed is the constraint: Keenan's sheet is a 24 Nov snapshot with no daily filings. | Run Raleigh, Austin and Atlanta tomorrow (market order in `rules/prioritization.json`); ask Keenan for the refresh cadence (Open item "County data refresh"). |
| 7 | **Owner column shows a raw id (488628763) on three rows** and blank on seven. | "Who is calling these?" | *The manager gives builders; a rep gets more only after finishing a loop* (2026-11-27): the Strategist deals them, within each rep's level. | Dealt below in Ryan's note, pending his yes: 10 rows each, today. |

I did not find a row that contradicts an entry. The one thing in the principles file that the rules may not match: Ryan said "bring those names to the top" about messy-data rows (entry *Messy data is intel, not a hold*); the rule ranks them in normal order with a flag. Rows 1, 3 and 9 today are those names; they rank high on their own score, so nothing hinges on it today, but the entry's note stands.

## Blocked / flagged, overdue and next touch (from `scripts/strategist_status.py`)

### Blocked / flagged, every agent

- Jev doctor: ok=True, model jev-1.14.0, checked 2026-11-27T18:59:31; modes: hubspot_match live, loan_screen live, contact_role shadow, source_independence shadow, hook_choice shadow, refute shadow.
- Builder Prioritization (call-list.md): 5 line(s)
  - Daily cap 20 ranked rows used (8 per rep x 2 reps + cap override); volume target not yet approved by Ryan.
  - Cadence (4 touches in 10 business days) not approved: next-touch dates are shown as last touch only.
  - Tier 2 (re-queued / touch due) is empty: the Strategist has passed no list yet.
  - No previous snapshot: nothing can be flagged new; the first diff is possible after the next pull.
  - Eval against Ryan's labels: agreement: not labeled yet (40 rows in evals/call-list-labels.csv, 0 labeled; rep feedback rows: 0).
- Scoreboard (scoreboard.md): 9 line(s)
  - Ryan: first run of the Scoreboard. Every number below comes from HubSpot with its query in `reference/scoreboard-queries.md`. No target is approved, so nothing is scored; the three biggest logging gaps are:
  - Calls are not in HubSpot. Michael has no outbound call logged since 2026-09-21 and 0 in the 8 weeks to date; Ben has 2 (week of 10-12), last on 2026-10-14. Against that, Michael logged 83 sent emails and Ben 100 this month. So 25 of Michael's and 28 of Ben's builders touched since 11-16 have zero lo
  - The sourcing-status properties are stale. `sourcing_pipeline_outreach_attempted_date` is set on 250 of Michael's and 354 of Ben's companies, but Michael's latest date is 2026-08-06 and Ben's 2026-11-04, while both emailed new builders every week since. 8 of Michael's and 2 of Ben's flagged companies
  - The Engaged list is not a clean builder list. 22 of the 34 Engaged builders the two reps own (Michael 9 of 12, Ben 13 of 22) have no Engaged date, 23 have no outreach date (Michael 9, Ben 14), Ben has 2 Engaged builders with nothing logged (Glenwood Homes, Broadtail Homes), and the list includes Goo
  - Not measurable as `CLAUDE.md` words it: texts (HubSpot has no text object; none carry the Texted call disposition); "reply from the builder's contact" (incoming email cannot be tied to a builder contact, so replies are incoming emails on sourcing-flagged companies, which may miss new builders); "met
  - Also worth a look: two of the three deals dated into Capital Review this month are dated 2026-11-01 and are now Lost/Dead and HOLD; Capital Review has 0 entries in January, February and May.
  - One decision for you: approve the recommended targets (8 new builders a day per rep; 4 touches in 10 business days with at least 2 calls) so the screen can score against them? The 8-week average is 2.2 new builders a week for Michael and 3.4 for Ben.
  - Data gaps found by the pull (generated):
- Skip Tracing: no output this run (contacts.md missing) (on hold by Ryan's decision 2026-11-27).
- Outreach Prep: no output this run (briefs/README.md missing).

### What moved since the previous run

First run (2026-11-27): there is no earlier `runs/` folder, so today's numbers are the baseline. The first delta is possible tomorrow.
Baseline (scoreboard-data.json): Capital Review this month 3 (last month 9); submissions this month 6 (last month 8); Michael Lipman month to date: 83 touches, 16 replies, 5 new builders, 5 submissions; Ben Conte month to date: 100 touches, 72 replies, 24 new builders, 1 submissions.
Call List baseline: 20 ranked, 14 next up, 36 unverified stage, 29 stale.

### Overdue (Scoreboard cadence table; recommended cadence, not approved)

Window 2026-11-16 to 2026-11-27; Michael Lipman: 25 builders touched, 0 meet 4 touches + 2 calls, 25 with no logged call; Ben Conte: 28 builders touched, 0 meet 4 touches + 2 calls, 28 with no logged call.
Two or more days late: **none** by the Scoreboard's test (no builder's 10-business-day window has closed yet; the earliest closes 2026-12-02).
Due now (touches short, inside the window): 40 builders (Ben Conte: 22; Michael Lipman: 18). Names in scoreboard.md, Cadence.

### Next touch for every ranked builder (recommended cadence 4 in 10 business days, 2 calls; not approved)

| # | Builder | Rep today | Last logged touch | Touch due | Note |
|---|---|---|---|---|---|
| 1 | Robuck Homes | 488628763 | 2026-06-10 | today (touch 1 of a new loop) | last touch 2026-06-10, 170 days ago; quiet > 14 days, re-queued |
| 2 | McVaugh Custom Homes | unassigned | none | today (touch 1 of 4) | no touch logged |
| 3 | Stoneworks | Ben Conte | 2026-11-16 | today (touch 2 of 4; window closes 2026-11-30) | inside a 10-day window |
| 4 | Hopper Communities | Ben Conte | 2026-05-08 | today (touch 1 of a new loop) | last touch 2026-05-08, 203 days ago; quiet > 14 days, re-queued |
| 5 | Windstone Crossing Inc | unassigned | none | today (touch 1 of 4) | no touch logged |
| 6 | EHT OF TEXAS | unassigned | none | today (touch 1 of 4) | no touch logged |
| 7 | Four Corners of Charlotte | Ben Conte | 2025-07-29 | today (touch 1 of a new loop) | last touch 2025-07-29, 486 days ago; quiet > 14 days, re-queued |
| 8 | Accent Homes | Michael Lipman | 2026-07-14 | today (touch 1 of a new loop) | last touch 2026-07-14, 136 days ago; quiet > 14 days, re-queued |
| 9 | City Choice Homes | 488628763 | 2026-11-24 | today (touch 2 of 4; window closes 2026-12-08) | inside a 10-day window |
| 10 | Newmark Homes | Michael Lipman | 2026-06-22 | today (touch 1 of a new loop) | last touch 2026-06-22, 158 days ago; quiet > 14 days, re-queued |
| 11 | North State Development (with Madison Simmons Homes & Communities) | Michael Lipman | 2026-07-13 | today (touch 1 of a new loop) | last touch 2026-07-13, 137 days ago; quiet > 14 days, re-queued |
| 12 | J. Patrick Homes | Michael Lipman | 2026-03-30 | today (touch 1 of a new loop) | last touch 2026-03-30, 242 days ago; quiet > 14 days, re-queued |
| 13 | Gracepoint Homes | Ben Conte | 2026-04-01 | today (touch 1 of a new loop) | last touch 2026-04-01, 240 days ago; quiet > 14 days, re-queued |
| 14 | Sanders Custom Builder | unassigned | none | today (touch 1 of 4) | no touch logged |
| 15 | Partners in Building | Michael Lipman | 2025-09-17 | today (touch 1 of a new loop) | last touch 2025-09-17, 436 days ago; quiet > 14 days, re-queued |
| 16 | Homes by Christopher | 488628763 | none | today (touch 1 of 4) | no touch logged |
| 17 | CW-Audubon LLC | unassigned | none | today (touch 1 of 4) | no touch logged |
| 18 | DSLD Homes | Ben Conte | 2026-10-28 | today (touch 1 of a new loop) | last touch 2026-10-28, 30 days ago; quiet > 14 days, re-queued |
| 19 | HOWARD STREET CONDOS LP | unassigned | none | today (touch 1 of 4) | no touch logged |
| 20 | First America Homes | Ben Conte | 2026-04-02 | today (touch 1 of a new loop) | last touch 2026-04-02, 239 days ago; quiet > 14 days, re-queued |


## Approved 2026-11-28: the cadence runs as a split test (dashboard rows B and B2)

Ryan: "Yes, run the test" (`ryan-principles.md`). Standing instructions until the test ends at about 460 builders (232 per arm):
- **The rule.** Within each hand dealt, odd positions get the loop (4 touches in 10 business days, 2 to 4 days apart, at least 2 logged calls, re-queue after 14 quiet days); even positions are the control (what the rep would have done, every touch logged). Exit condition on calls: logged calls connect below 1 in 20. Start date not set; Monday 2026-11-30 proposed.
- **Today's arms:** `cadence-arms-draft.csv` (draft, never allocated; renamed 2026-11-28 so the Scoreboard does not score it) (10 loop, 10 control, 5 and 5 per rep), built on the proposed deal in Ryan's note; if Ryan changes the deal, the same rule re-assigns them.
- **Builder Prioritization, added 2026-11-28 (loan screen under Ryan's construction-loans-only choice).** Read every loan near a project with the four checks in `runs/2026-11-28/dryruns/confidence-framework.md` (who, where by named lots not the map box, still open = no satisfaction found, what kind), and look back to the tract's acquisition date, not only forward from the filing (expert-panel audit #1). Only open construction loans covering 75% or more of the lots drop a row; lot and land loans and bank lines carry a flag the rep can use. The rules/ change and its CHANGELOG line are yours and the build session's.

**Scoreboard.** Score the cadence table per arm (builders, touches, logged calls, replies, meetings, submissions) from `cadence-arms-draft.csv` until Ron's `cadence_arm` property exists. Do not report a difference between arms until each has 120 builders.
- **Outreach Prep.** Every dealt builder gets a brief. Loop-arm briefs carry the four-touch schedule with dates; control briefs carry no schedule.
- **Builder Prioritization.** No ranking change. The 14-day re-queue applies to loop-arm builders only.
- **Strategist.** Assign arms on every deal; check twice a week that control builders are not getting the loop by habit, which would merge the arms (row B2, what would change my mind).

## Set by the Strategist 2026-11-28, under Ryan's delegation (reported, not asked)

- **Hand size:** 25 cold builders per rep per 10-business-day loop, the start level for every rep and new hire; dealt 2 or 3 a day (2.5 on average). Next review: four weeks after the loop starts, from the measured submissions per 100 builders.
- **Daily cap on the Call List:** 5 new builders a day for both reps (was 20; `rules/prioritization.json` still says 8 per rep, unapproved, until the build session writes the new value). Dry run: 15 of today's 20 move to Next up and are dealt on later days, none dropped.
- **No hand is dealt yet** (Ryan, 2026-11-28, `TASKS.md`): the cleanup of owned accounts comes first, then the loop size, then an allocation the Strategist approves via Ryan. The 20-row deal in Ryan's note and `cadence-arms-draft.csv` are a plan for that first allocation, not live.
- **Target approved 2026-11-28:** 10 Project submissions a month per rep. "Deal" now means terms issued by a capital partner, which is the LOI Issued stage in HubSpot (Ryan, 2026-11-28); HubSpot's deal object keeps its name.
- **Christopher Hubler's builders (decided 2026-11-28):** non-engaged to blank; engaged into the cleanup.
- **Still Ryan's:** the reset date.

## Ryan's morning note

**What moved.** First run, so today is the baseline: 3 Projects to Capital Review this month (9 last month), 6 submissions (8 last month); Michael 83 touches, 16 replies, 5 new builders, 5 submissions month to date; Ben 100 touches, 72 replies, 24 new builders, 1 submission (`scoreboard-data.json`, queries D1 to D4, E1, E2, B1 to B5). Newly engaged by the activity method: Ben 3, Michael 1 this month; team 5 in October was 0 (`scoreboard-engagement.md`). Call List: 20 ranked, 14 next up, 36 unverified, 29 stale, Houston and Charlotte only.

**Overdue.** Nobody is two or more days late by the Scoreboard's test: the first 10-business-day window closes 2026-12-02. 40 builders touched once since 11-16 are due a second touch now (Michael 18, Ben 22; names in `scoreboard.md`). The real overdue item is calls: none logged by Michael since 2026-09-21, none by Ben since 2026-10-14, 0 of 53 builders touched this fortnight have a logged call.

**Decisions, in the order to take them** (one per message; the first is the one for today):

1. **Approve the cadence as the loop: 4 touches in 10 business days, at least 2 logged calls, re-queue after 14 quiet days; effective Monday 2026-11-30, calls logged from that day.** *Update 2026-11-28:* approved provisionally, then (after the follow-up validation) approved to run as a split test inside each hand, row B2 (`ryan-principles.md`); the start date is still his to set. **Next decision: 2 (volume).** *Recommendation:* yes. *Evidence:* a builder that does not reply at touch 1 has a 28% chance of replying by touch 4 if the follow-ups happen; 44% of such builders never got a second touch (319 of 729), and in the last 90 days 24 of 28; a two-week loop catches about three quarters of replies that ever come (`reply-rate-by-touches.md`, `builder-assignment-strategy.md`). Without a loop definition the gate in your reset plan ("no new hand until the loop is finished") has nothing to measure, and without logged calls the 90-day keep rule credits no call. Dashboard rows B and E. *Changes my mind:* after four weeks, touches 3 and 4 producing fewer than 1 reply in 20.
2. **Volume: state the target as 10 Project submissions a month per rep** (*update 2026-11-28:* the hand-size half is delegated and set at 25 per loop, 2.5 a day; only the target remains for Ryan). *Recommendation:* yes, with eyes open: on measured rates a hand of 25 gives about 3.5 submissions a month per rep under cadence, and 10 needs about 150 builders a month (7 a day), or the 2 to 3x pull-through you expect (measured lift from follow-ups is 1.7x). Dashboard row A has the table. *Changes my mind:* submissions per 100 above 12 after four weeks (then 4 a day reaches 10).
3. **Christopher Hubler's builders and the reset date.** *Decided 2026-11-28 (Ryan):* his non-engaged builders go to a blank owner; his engaged builders go through the cleanup of owned accounts. My recommendation (Ben takes them) is withdrawn. Ron's list lines 11 to 15 are updated. Still open: the reset date, and his builders with a deal that never engaged.
4. **Recency window: keep 24 months and approve the revisit trigger** (two weeks of calls on the 12-to-24-month rows, then again when Keenan dates the undated plats). *Recommendation:* yes; today it costs 2 of 20 slots (DSLD, First America). Dashboard row C.

**Today's deal (pending your yes on 3; within the recommended start level of 25).** Ben: Robuck Homes, Stoneworks, Hopper Communities, Four Corners of Charlotte, City Choice Homes, Gracepoint Homes, Homes by Christopher, DSLD Homes, First America Homes, McVaugh Custom Homes (10). Michael: Accent Homes, Newmark Homes, North State Development, J. Patrick Homes, Partners in Building, EHT of Texas, Windstone Crossing, Sanders Custom Builder, CW-Audubon, Howard Street Condos (10). Owned rows stay with their owner; the six unowned and three departed-owner rows are split to balance at 10 each. Every row is touch 1 today except Stoneworks and City Choice (touch 2; table above).

**Flagged, not decided today.** Capital Review stage dates (two of November's three are dated the 1st and are now Lost/Dead and HOLD: for Gavin); the 11 open deals with no connection in 90 days (`TASKS.md`); the 77% Capital-Review-per-submission figure is not in any run file, so the dashboard uses 44% pooled and 66% company-wide; Jev's `refute` kind marks thin supporting sources as refuted (shadow, nothing held; 10 rows seeded for labels).

## What each specialist does differently tomorrow

**Builder Prioritization.** (1) Run all five metros (Houston, Charlotte, Raleigh, Austin, Atlanta): the two-metro list is 20 plus 14 and runs out in one loop. (2) For a record name with no Elementix entity (Robuck, Stoneworks, City Choice), try the plat's grantor or owner name as the entity before writing "entity not found"; put the name tried in the Clean-up line. (3) Write the stage of `plat_started` rows as "plat recorded, N of M started", not "Building homes". (4) Tier 2 (re-queued) list from the Strategist: the 40 once-touched builders from the Scoreboard's cadence table are the re-queue candidates once the cadence is approved; until then the list stays empty. (5) Cap: 5 new builders a day for both reps, set 2026-11-28 by the Strategist under Ryan's delegation (hand of 25 per rep per loop, 2.5 a day each). No hand is dealt until the cleanup is done; the cap applies from the first allocation. Pass `--cap 5` to `build_call_list.py` until `rules/prioritization.json` carries it.

**Scoreboard.** (1) Add the activity-method "newly engaged" column to the per-rep table (it is in `scoreboard-engagement.md`, not on the screen). (2) Once row B is approved, score the cadence table against it (today it reads "recommended, not approved"). (3) Show, per rep, builders held under the 90-day connected test (Ben 24, Michael 15) as the baseline for the reset. (4) Keep "not logged" for calls and texts; do not fill them.

**Skip Tracing.** On hold (Ryan, 2026-11-27). Nothing runs until Ron or Zak writes the process into `CLAUDE.md`. Ryan asked Ron on 11/24 and 11/26; the ask is on his note as flagged, not as a decision.

**Outreach Prep.** (1) Briefs for the 20 ranked rows wait on the deal (note, decision 3) so each brief names its rep; once dealt, one brief per builder with the three call goals at the end (`evals/rep-feedback-questions.md`). (2) Four rows need the bank-line question as the subject (Newmark, Gracepoint, Partners in Building and, in next up, Northway and HCH Santa Fe): "ask about the line" (rules v2026-11-27.7). (3) Three rows need the "lost a deal before: ask why" opener (Robuck, City Choice, DSLD) and one the DQ check (First America). (4) No "$3Bn" line or comparable until Ryan approves openers.

**Strategist (self).** Tomorrow's run reads this folder as the previous run: the delta table in `strategist_status.py --section moved` turns on. Carry dashboard rows A to E forward until Ryan decides each; add a row only on new data.
