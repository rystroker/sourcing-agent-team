# Strategic dashboard, 2026-11-27 (first run)

One row per suggested change, ranked by estimated return. Every HubSpot number names its file and query; every row has at least one external source for and one against, found by two Haiku research subagents; the refutation column is Jev's shadow-mode vote from `refutations.csv` (nothing is held in shadow). A row that changes a ranking rule or target carries a dry run from `scripts/strategist_dryrun.py` (files under `dryruns/`). Nothing below is in force until Ryan ticks Approve. Ryan's note in `priorities.md` orders these by what to decide first, which is not the same as the return order here, because rows A and D assume row B.

Reading guide: "cold builders" are Homebuilder-tagged companies that had never replied or met before the rep's first touch (`reply-rate-by-touches.md`); measured rates on them are 3.9 submissions and 1.7 Capital Review per 100 touched today, 6.7 and 2.9 under a completed 4-touch cadence (cumulative method). Builders already in a relationship are not in those rates and produce many of the deals.

A note on the refutation column: Jev's `refute` question defaults to "refuted" for a finding that is off-topic or weak, so a supporting source that is thin (a vendor blog with no conversion number) also counts as refuted. Today 8 of 10 findings came back refuted, including the four supporting ones. The kind is in shadow, today's ten decisions are seeded into `evals/refute-labels.csv`, and the column is shown as the script wrote it.

## Rows

### A. Volume and Project-submission targets, re-derived from the measured rates   `[x] Approve  [ ] Decline`

**Status 2026-11-28: the hand-size half is delegated to the Strategist** (Ryan: "Yes, delegate"; `ryan-principles.md`, "The Strategist sets hand size and the daily cap"). Set under that delegation: a hand of 25 cold builders per rep per 10-business-day loop, dealt 2 or 3 a day (2.5 on average); the Call List cap is 5 new builders a day for both reps; it applies from the first allocation after the cleanup. Re-derived every four weeks from the measured rates and reported on the note. **Target approved 2026-11-28:** 10 Project submissions a month per rep (Ryan: "yes, but change the term to "Project" submisions"; `ryan-principles.md`). A Project submission is a HubSpot Builder Deal Pipeline record entering New Submission; "deal" is kept for a project once a capital partner (a lender or Avenue One's own origination capital) issues terms, which in HubSpot is the LOI Issued stage (Ryan, 2026-11-28). On measured rates a hand of 25 gives about 3.5 Project submissions a month per rep under the cadence, so the target is a stretch until hand sizes rise or the rate does. **No hand is dealt yet:** the cleanup of owned accounts comes first, then the loop size, then an allocation the Strategist approves via Ryan (`TASKS.md`, Ryan 2026-11-28).

**What changes.** The target is stated as **10 Project submissions a month per rep** (Justin's budget, `CLAUDE.md`), not as a number of builders, and the daily builder number is derived from it. First month: each rep works a hand of 25 cold builders per 10-business-day loop (2.5 new builders a day, about 52 a month), not 4 to 6 a day. The Strategist re-derives the number after four weeks of logged cadence.

**Estimated gain, and how.** Submissions per month per rep = cold builders worked per month x submissions per 100 cold builders. Today's rate 3.9 per 100 (34 submissions from 871 cold builders, three reps pooled since 2025-05-01; `reply-rate-by-touches.json`, pooled.all); under a completed cadence 6.7 per 100 (cumulative reply 39.8% x 16.8% submissions per engaged). Reps today work about 10 (Michael) and 15 (Ben) new builders a month (8-week average 2.2 and 3.4 a week, `scoreboard-data.json` weeks). So:

| Cold builders a month per rep | per day (21 business days) | Submissions at today's 3.9 | Submissions at cadence 6.7 | Capital Review at cadence (44.1% of submissions, 15 of 34) |
|---|---|---|---|---|
| 13 (today's pace) | 0.6 | 0.5 | 0.9 | 0.4 |
| 52 (hand of 25 per loop) | 2.5 | 2.0 | 3.5 | 1.5 |
| 84 (Ryan's 4 a day) | 4.0 | 3.3 | 5.6 | 2.5 |
| 150 (what 10 submissions needs) | 7.1 | 5.9 | 10.0 | 4.4 |
| 257 (10 submissions at today's rate) | 12.2 | 10.0 | 17.2 | 7.6 |

Gain of the hand of 25 over today's pace: about +2.6 submissions a month per rep under cadence (3.5 minus 0.9), +5 a month for two reps. The budget's 10 a month per rep needs 150 cold builders a month per rep (7 a day) at the cadence rate, or the 2 to 3x pull-through Ryan expects (which would be 12 to 18 per 100; the measured follow-up lift from touch 1 to the cumulative rate through 4 or more touches is 2.4x pooled, inside the published 1.4x to 2.5x, `outreach-benchmark-check.md`; the history cannot prove it, see row B2). Per rep: Ben 168 builders a month for 10 submissions at cadence, Michael 172, pooled 150 (`reply-rate-by-touches.md`, Derived numbers).

**Capital Review share of submissions.** The 77% figure quoted for Ben's history is not in any file in `runs/2026-11-27/`, so it is not used. What the files hold: 44.1% pooled on cold builders (15 of 34), Ben 37.5% (6 of 16), company-wide 2026 to date 61 Capital Review entries against 93 submissions (65.6%, different deals; `scoreboard-data.json` headline, queries D1, D2). Capital Review per rep per month at 10 submissions is therefore 4 to 7, not 10; a target of 10 Capital Review a month per rep needs 339 cold builders a month pooled (447 Ben, 516 Michael).

**Evidence.** HubSpot: above. For: Apollo insights citing MarketBetter 2026 SDR benchmarks, accounts worked per month SMB 100-200, mid-market 50-100, enterprise 20-40 (https://www.apollo.io/insights/how-do-revops-teams-set-outbound-activity-benchmarks-for-sdr-quota-planning); 52 to 150 a month sits in the mid-market to SMB band. Against: Prospeo SDR metrics page, 75-125 active accounts per rep and 300+ "too thin", unsourced (https://prospeo.io/s/sdr-metrics); a hand of 25 at a time is well under that ceiling, 150 a month is not. **Refuted (shadow): 1 of 2, status "shadow: would be mixed"** (`refutations.csv`, A).

**Dry run.** The cap changes the Call List, not the ranking. At 6 builders a day per rep (cap 12): 8 rows leave the ranked list for Next up (Gracepoint Homes #13 through First America Homes #20). At 4 a day (cap 8): 12 leave (City Choice Homes #9 through #20). At a hand of 25 per 10-day loop the pace is 2.5 new builders a day per rep, so the cap is 5 a day for both reps (corrected 2026-11-28; this line first said 5 a day per rep). At cap 5: 15 of today's 20 leave the ranked list for Next up and are dealt on later days, none dropped (`dryruns/cap-5-team/`). Eval agreement before and after: not labeled yet (40 rows in `evals/call-list-labels.csv`, 0 labeled; rep feedback rows: 0). Files: `dryruns/cap-6-per-rep/`, `dryruns/cap-4-per-rep/`.

**What would change my mind.** Four weeks of logged cadence with submissions per 100 above 12 (then 4 a day reaches the budget) or below 5 (then the hand size, not the rate, is the lever and the budget needs more reps, which is the plan).

### D. Builder-book reset on the 90-day connected rule, with the manager dealing hands   `[ ] Approve  [ ] Decline`

**What changes.** On a date Ryan sets, a rep keeps a Homebuilder-tagged company only if the builder replied or the rep logged a spoken call (Connected or Verified Contact) in the last 90 days; everything else returns to the manager, who deals hands of 25 from the top of the Call List. Christopher Hubler's builders (updated 2026-11-28, Ryan): those that never engaged go to a blank owner; his engaged builders go through the cleanup with everyone else's, not to a named rep. Ryan locked the rule on 2026-11-27 (`ryan-principles.md`, "Reset first", "The reset cutoff is 90 days"); what this row asks for is the date, the named rep and the pool owner.

**Estimated gain, and how.** Two effects, both from `builder-assignment-strategy.md` (HubSpot, `company_sub_type = 'Homebuilder'`, queries at its end). (1) Coverage: the three reps hold 503 of the 597 Tier 1 builders and touched 50 of them in 90 days; 507 of their 1,949 builders were never contacted. The reset makes about 1,900 builders dealable from the ranked list. (2) Quality of what is dealt: Tier 1 replies at 31.6% (148 of 468 contacted) against 21.5% untiered (263 of 1,225); a hand of 25 dealt from the ranked list instead of worked at random yields about +2.5 replies per hand (25 x (0.316 - 0.215)) and +0.4 submissions per hand (x 16.8%), about +0.9 submissions a month per rep at two hands a month. On today's Call List: 13 of the 20 ranked builders have an owner; under the rule only Stoneworks stays with its rep (reply 2026-11-16, `reset-keep-list.md`), the other 12 return to the manager and are dealt back from the list.

**Numbers.** Ben keeps 24 of 839 (23 on a reply in 90 days plus Itani by exception), Michael 15 of 756 (two of them Google and Roofstock, not builders), Christopher Hubler's 354 all return; about 1,900 owner changes (`reset-keep-list.md`, `TASKS.md`). Calls add nobody to Ben's list and one (Flintrock) to Michael's, because calls are not logged (row E).

**Evidence.** HubSpot: above. For: Apollo.io insights on SDR territory and account assignment: reassign accounts with zero activity in 60+ days, flag reps 20% off capacity, 50-80 Tier 1 accounts per SDR (https://www.apollo.io/insights/how-do-mid-market-sdr-teams-structure-outbound-territory-and-account-assignments). Against: Journal of Marketing (DOI 10.1509/jm.15.0358) as summarized by the AMA, customer annual sales fell 13% to 17% in the year after a rep transition (https://ama.org/2019/08/08/avoiding-revenue-losses-when-sales-reps-leave); that cuts against moving builders that have a live relationship, which is why the 90-day connected test keeps them. **Refuted (shadow): 1 of 2, "shadow: would be mixed"** (`refutations.csv`, D).

**Dry run.** Not a ranking rule; the owner column moves, the ranks do not. Eval: not labeled yet.

**What would change my mind.** If the builders a rep connected with in the last 6 months but not 90 days (Ben 50 minus 23, Michael 35 minus 15) turn into deals at a visibly higher rate than dealt builders in the first two loops, the cutoff should be 6 months, not 90 days.

### B. Cadence: 4 touches in 10 business days, at least 2 logged calls; stop and re-queue after 14 quiet days   `[x] Approve  [ ] Decline`

**Status: approved provisionally 2026-11-28, pending the Scoreboard session's follow-up validation** (Ryan, 2026-11-28, `ryan-principles.md` "Cadence approved for now, pending the follow-up validation": "this is approved for now, but maybe adjusted after I get that information back"). Recorded in `CLAUDE.md` Definitions with its exit conditions by the build session. Start date not set; Monday 2026-11-30 stands as the Strategist's proposal. When the validation reports, the Strategist compares it with the evidence below and, if it argues for a change, adds a revised row with its own dry run; this row is not edited.

**What changes.** The loop definition. Each builder dealt gets 4 touches inside 10 business days, at least 2 of them phone calls logged in HubSpot, each tied to the builder's own filing; then the builder is closed (replied, disqualified with a reason, or loop finished) and re-queued after 14 quiet days. This is also the gate in row D ("no new hand until the loop is finished and logged").

**Estimated gain, and how.** Reply rate at each touch, pooled cold builders (`reply-rate-by-touches.md`, "Reply rate at each touch"): 16.3% at touch 1 (142 of 871), 6.3% at touch 2 (26 of 410), 4.8% at touch 3 (10 of 207), 19.4% at touch 4 or later (24 of 124). A builder that did not reply at touch 1 has a 28.1% chance of replying by touch 4 if the three follow-ups happen (1 - 0.937 x 0.952 x 0.806). 319 of the 729 builders that did not reply to the first touch never got a second one (44%; Ben 22%, Michael 63%; in the last 90 days 24 of 28). Had those 319 been followed up: about 90 more replies, 15 more submissions (x 16.8%) and 6.6 more Capital Review (x 44.1%) over the 19 months measured, about 0.8 submissions a month for the team. Forward, at today's pace of about 24 new builders a month across both reps, the cadence lifts replies from 23.2% to 39.8%: +4 replies, +0.7 submissions, +0.3 Capital Review a month. The gain scales with row A: at 52 builders a month per rep it is +1.5 submissions a month per rep.

**What the history cannot say.** Median days from first touch to reply are 0 to 1 at touch 1 and 60 to 290 for later touches, so past follow-ups were months apart, not a 10-day loop; whether a tight loop beats a loose one is untested. Time to reply from the rep's first outreach (`builder-assignment-strategy.md`): a two-week loop catches about three quarters of the replies that ever come (Ben 71% within 14 days, Michael 78%). The "at least 2 calls" part is unmeasured: no call has been logged since 2026-10-14.

**Evidence.** HubSpot: above. For: Yesware, sales cadence from 33 million emails, campaigns average 7.56 touches over 2 to 4 weeks, call at touch 3 got 18% response vs email 16% (https://www.yesware.com/blog/sales-cadence/); supports mixing calls in, and suggests 4 touches is at the short end. Against: Belkins 2026 follow-up study, per-step email reply rate falls after step 1 (0.59% to 0.28% to 0.34%), email only (https://belkins.io/blog/sales-follow-up-statistics); consistent with our own touch-2 and touch-3 rates, and a reason the loop stops at 4. **Refuted (shadow): 2 of 2, "shadow: would be held"** (`refutations.csv`, B; both findings read as "4 is too few", which is the Yesware point, and as "later touches reply less", which our data already shows; neither says do not follow up).

**Dry run.** The cadence sets next-touch dates, not ranks. Under it every one of the 20 ranked builders is due today: 18 start a loop (no touch, or last touch 30 to 486 days ago, past the 14-day quiet rule) and 2 are inside a window (Stoneworks touch 2 of 4, window closes 2026-11-30; City Choice Homes touch 2 of 4, closes 2026-12-08). Table in `priorities.md`. Eval: not labeled yet.

**What would change my mind.** After four weeks of logged loops, if touches 3 and 4 together produce fewer than 1 reply in 20 (5%), cut the loop to 3 touches; if logged calls connect below 1 in 10, drop the "2 calls" floor to 1.

### B2. Run the approved cadence as a split test inside each hand; move the call exit condition to 1 in 20   `[x] Approve  [ ] Decline`

**Status: approved 2026-11-28** (Ryan: "Yes, run the test"; `ryan-principles.md`, "Run the cadence as a split test inside each hand"). Routed the same day: arm assignment for today's list in `cadence-arms-draft.csv` (draft, never allocated; renamed 2026-11-28 so the Scoreboard does not score it), standing instructions in `priorities.md`, the `cadence_arm` property on Ron's list, wording for `CLAUDE.md` in `NOTES-for-build.md`. Start date still not set (Monday 2026-11-30 proposed). The test is read once both arms have logged touches; nothing is scored before then.

Added 2026-11-28 after the follow-up validation Ryan asked for (`outreach-benchmark-check.md`). Row B stays as approved; this row revises how it is run. One decision: run the loop as a test or as a plain rule.

**Recommendation: approve.** Three changes to how row B runs. (1) **Split test.** Within every hand dealt, the odd-ranked builders get the full loop (4 touches in 10 business days, spaced 2 to 4 days apart, at least 2 logged calls); the even-ranked builders are the control and get what the rep would have done anyway, logged the same way. (2) **Spacing** is written into the loop: 2 to 4 days between touches, because our historical follow-ups arrived a median 60 to 100 days after the first touch and vendors that state a spacing say 2 to 4 days; 4 touches in 10 business days already implies it. (3) **Exit condition on calls.** Row B says drop the 2-call floor if logged calls connect below 1 in 10; Gong's average connect rate is 5.4% (top quartile 13.3%), so an average rep's two calls reach someone about 1 time in 10 (1 minus 0.946 squared = 10.5%) and the condition would fire on normal performance. Move it to 1 in 20 (below Gong's average, 1 in 18.5). The test ends at about 460 builders (232 per arm) or when the Scoreboard shows the arms apart; then the loop becomes a plain rule, is shortened, or is dropped.

**Why a test and not just the rule.** The history cannot prove the lift: reps chose whom to follow up, so builders that got touch 4 are not comparable to those that got touch 1 (survivorship); only 14.2% of measured builders ever got 4 touches (Ben 28.7%, Michael 2.7%, Christopher 0%). The published follow-up lift is 1.4x to 2.5x and ours is 2.4x from touch 1 to the cumulative rate through 4 or more touches, inside that range, which supports the loop but does not settle it. The "1.72x over blended" in row B is a different ratio and must not be quoted against vendor figures.

**Estimated cost of the control half, and how.** Replies forgone = control builders x (loop reply rate minus the rep's usual rate) = control builders x (39.8% cumulative minus 23.2% blended, `reply-rate-by-touches.json`, pooled). Per hand of 25: 12.5 control builders x 16.6 points = 2.1 replies, 0.35 submissions (x 16.8%), 0.15 Capital Review (x 44.1%). Over the whole test, 230 control builders: 38 replies, 6.4 submissions, 2.8 Capital Review forgone, if the loop lift is real; zero if it is not, which is the point of the test. Time to 460 builders: 4.4 months with two reps at a hand of 25 per loop (104 a month), about 6 weeks with six reps; 19 months at today's pace of 24 new builders a month, so the test needs row A's hand size or the new hires.

**Evidence.** HubSpot: `reply-rate-by-touches.md` (touch 1 16.3%, cumulative 39.8%, 4-touch coverage 14.2%, median follow-up delay 60 to 100 days). External, all read in `outreach-benchmark-check.md`: for, Smartlead (850M emails, 2026) step rates 1.18%, 0.73%, 0.56%, 0.49%; Woodpecker (1,020 companies, 2025) 1.0%, 0.9%, 0.6%, 0.5%; Belkins (7.5M emails, 2025) step 1 0.59%, step 3 0.30%, step 4 0.34%, and step 3 driving 35.6% of email-sourced meetings; total lift 1.4x (Woodpecker) to 2.5x (Smartlead); spacing 2 to 4 days (Instantly, Woodpecker); RAIN (489 sellers) top performers need 5 touches to a meeting, average 8; power: 232 builders per arm for 35% vs 23%. Against: Gong (300M calls) average connect 5.4%, top quartile 13.3%, 19 calls per conversation for the average rep; the control half forgoes the replies above; at today's pace the test takes about 19 months. **Refuted (shadow): 1 of 2, "shadow: would be mixed"** (`refutations.csv`, B2: the supporting finding came back supported at p=0.81, the Gong finding refuted at p=0.74).

**Dry run on today's list** (ranks unchanged; the arms are assigned by alternating rank inside each rep's hand of 10 from Ryan's note). Ben, loop: Robuck Homes, Stoneworks, Four Corners of Charlotte, Gracepoint Homes, DSLD Homes; control: McVaugh Custom Homes, Hopper Communities, City Choice Homes, Homes by Christopher, First America Homes. Michael, loop: Windstone Crossing, Accent Homes, North State Development, Sanders Custom Builder, CW-Audubon; control: EHT of Texas, Newmark Homes, J. Patrick Homes, Partners in Building, Howard Street Condos. Expected replies from today's 20 at the measured rates: 10 loop builders x 39.8% = 4.0, 10 control x 23.2% = 2.3; the control costs about 1.7 replies on this list if the lift is real. Eval before and after: not labeled yet (40 rows, 0 labeled; rep feedback rows: 0). The Scoreboard needs an arm field per builder (loop / control) to score the test; without it the test cannot be read (wording need in `NOTES-for-build.md`).

**What would change my mind.** If after 120 builders per arm the loop arm's reply rate is not above the control's at all, stop the test early and drop to 3 touches; if the control arm's reps follow up on their own at the loop's spacing, the arms have merged and the test should end as "rule adopted".

### E. Call logging: every call logged in HubSpot with a disposition, from the next business day   `[ ] Approve  [ ] Decline`

**What changes.** A rule for the reps, not a rule file: every call made is logged on the company with a disposition (Connected, Verified Contact, Left voicemail, No answer, Texted). Ron loads a call-note template with the after-call fields (Ron's list, line 31). Unlogged calls do not count toward the cadence or the 90-day keep rule (Ryan, 2026-11-27: "now they must in order to keep these clients").

**Estimated gain, and how.** No deal gain is claimed; this row makes rows B and D measurable. The measurable cost of not doing it (`scoreboard.md`, Cadence and Activity logged; `scoreboard-data.json` cadence_summary): Michael has no outbound call logged since 2026-09-21 and Ben since 2026-10-14; 83 and 100 emails logged this month against 0 calls; of the 53 builders touched since 2026-11-16, 53 have no logged call, so 0 can meet "at least 2 calls"; on the reset keep lists, calls add 0 builders for Ben and 1 for Michael. The call reply rate reads "not logged" in `conversion.md` and will until this changes.

**Evidence.** HubSpot: above. For: Forrester Consulting for Gong (2025), 62% of 213 sales leaders report at least one CRM data challenge (stale, distorted, limited data) (https://www.gong.io/press/revenue-intelligence-drives-better-business-results-finds-new-research-study); vendor-commissioned, weak. Against: Salesforce State of Sales 2023, reps spend about 28% of the week selling, the rest on deal management and data entry (https://www.salesforce.com/news/stories/sales-research-2023/); logging must cost under a minute a call or it will not happen. **Refuted (shadow): 2 of 2, "shadow: would be held"** (`refutations.csv`, E; the supporting source is thin, which the question treats as refuted).

**Added 2026-11-28, corrected the same day.** A first check from a stale local export said 28 of Christopher Hubler's 39 deal builders had no logged reply; the live query shows 2 of 30 (`runs/2026-11-28/hubler-blank-list.md`). That finding does not support this row and is withdrawn.

**Dry run.** Not a ranking rule. Eval: not labeled yet.

**What would change my mind.** If after two weeks the reps log calls but the Connected disposition is under 5% of them, the problem is contact data, not logging, and Skip Tracing (on hold) becomes the row.

### C. Recency window: keep 24 months; fix the revisit trigger   `[ ] Approve  [ ] Decline`

**What changes.** Nothing in `rules/prioritization.json` today (`recency.max_months` stays 24; Ryan agreed 2026-11-27, "Recency window stays at 24 months"). This row fixes the trigger as a rule: after the first two weeks of logged calls on 12-to-24-month rows, and again when Keenan dates the 36 undated plats, the Strategist re-runs the 12-month dry run and proposes shortening if those calls found the capital already placed (outcome "had a lender" on more than half of them).

**Estimated gain, and how.** Zero today; the row caps a cost. On today's list 2 of the 20 ranked rows are 12 to 24 months old (DSLD Homes 512 days, First America Homes 435 days), with average p_financed 0.65 against 0.46 for the 18 rows under 12 months (`call-list.csv`, p_financed by days since filed). If both are financed, the cost is 2 of 20 call slots, about 8 touches under the cadence.

**Evidence.** HubSpot has no filing dates, so the evidence is the sheet and the research: 32% of 10-70-lot Mecklenburg plats get a first permit within 6 months, 10% in months 6 to 12, none of 37 after month 18 (`research/stage-timing/findings-v2.md`, section 4; rules v2026-11-27.8). For: Clark County WA final plat page, recording is the gate to construction and takes months (https://clark.wa.gov/community-development/final-plat-review-and-recording); weak, no loan timing. Against: HousingWire 2025, some land under builder control will not start until 2028 or 2029 (https://www.housingwire.com/articles/residential-land-terms-timing/); argues some filings stay unfinanced for years, which is why the window flags rather than drops. **Refuted (shadow): 2 of 2, "shadow: would be held"** (`refutations.csv`, C).

**Dry run** (`scripts/strategist_dryrun.py`, files in `dryruns/recency-12/` and `dryruns/recency-36/`). At 12 months: DSLD Homes (#18) and First America Homes (#20) move to Stale filing; CANNON VILLAGE TMT LP and Prespro Homes come in at #19 and #20 (both HubSpot match unsure); HOWARD STREET CONDOS LP moves #19 to #18; Next up empties (0) and Stale grows to 43. At 36 months: no ranked row moves; Next up grows from 14 to 22. Eval before and after: not labeled yet (40 rows, 0 labeled; rep feedback rows: 0).

**What would change my mind.** The trigger itself: more than half of the 12-to-24-month rows called report "had a lender".

## From the expert-panel audit (2026-11-28; `runs/2026-11-28/expert-panel-audit.md`)

Sixteen proposals from four simulated voices, ranked by the audit. None becomes a row here until it has a dry run on real data; the panel proposes what to measure, it does not decide.

- **Audit #1, read the loan instrument, not the amount; look back to the tract; a pre-plat or line loan is a flag, not a drop.** Already settled by Ryan's choice of construction loans only (2026-11-28, relayed; `confidence-framework.md`), under which lot and land loans and bank lines are flags. What remains is how Builder Prioritization reads each loan: the four checks (who, where, still open, what kind) and a look-back to the tract's acquisition date. That is implementation, routed in `priorities.md`; no decision for Ryan.
- **Audit #2, show, don't strip, the 20 "large, little project debt" builders** (1,035 to 4,845 lots, 19 of 20 active in 2025-26). Waiting on data: Keenan must restore their project rows before a dry run can show who would rank. Becomes a row when he does.
- **Audit #3, add a role (owner-developer vs lot buyer) and a sell-down flag; clock lot buyers from their first lot deed.** Waiting on data: about 2.5 Elementix deed calls per ranked plat row; first test on 20 Houston rows. Becomes a row once that sample is read.
- **Audit #14, maturity flag from A&D loans.** Needs Ryan's yes as a third use of mortgage data (ground rule 3); not raised until the closed-loop outcomes give it evidence.
- The rest (#4 to #13, #15, #16) stay in the audit file; the Strategist raises one only when its data exists.

## Rows carried, not re-argued

- **Hand size by level** (25 to start, 40 at 8%, 60 at 12%, 80 at 16% conversion over three loops) and **the automatic clock** (about 15 business days): recommended in `.claude/agents/gtm-strategist.md`, not approved; they wait on row B so a "loop" exists to measure. No dry run possible until the first real loop closes.
- **Markets beyond Houston and Charlotte**: today's list has 20 ranked and 14 next-up rows in two metros, all 14 next-up older than 17 months; at a hand of 25 per rep per loop the two metros run out in one loop. Raleigh, Austin and Atlanta are in `market_order` and on Keenan's sheet; Builder Prioritization should run all five tomorrow (`priorities.md`). Not a rule change, so no row.

## Ranking context, approvals and the closed loop (from `scripts/strategist_status.py`)

### Ranking logic in force (rules/prioritization.json 2026-11-27.8)

`rules/priority-framework.md` in two lines: a builder needs outside capital at two county filings, the plan (A&D money soon) and the plat (construction loan now, our product), so recency and stage need carry 0.65 of one urgency-first score (recency 0.40, stage_need 0.25, unfinanced 0.20, relationship 0.10, lots in play 0.05). `p_financed` is the graded chance the lead project already has its loan, from the three-part Elementix screen; only a site-tied loan at or above 0.85 drops a row, and every other doubt is a flag plus a Clean-up line.

**stage_need** (how soon the loan is needed; 1.0 = finished lots, construction loan now)

| Stage key | Score | Evidence |
|---|---|---|
| plan_review | 0.5 | least likely financed, loan 12-18 months out |
| plan_sitework | 0.7 | A&D money already placed, construction loan 8-12 months out |
| plan_bonding | 0.9 | plat follows the bond by about 3 weeks |
| plat | 1.0 | loan 3-7 months after the plat; our product |
| plat_started | 0.8 | financed at the same rate as untouched plats (21% vs 18%), a lender visible on some lots |
| building | 0.25 | Ryan: started homes don't likely flag capital needed (research had 0.4) |
| plan | 0.7 | generic plan score when the sub-stage is not on the sheet |

Source line: Researched 2026-11-27 (research/stage-timing/findings.md; Mecklenburg records 390 plats, 31 artifacts, 79-project Elementix sample): plat 1.0 (loan 3-7 months after the plat, our product); plan_bonding 0.9 (plat follows the bond by ~3 weeks); plat_started 0.8 (financed at the same rate as untouched plats, 21% vs 18%, but a lender is visible on some lots); plan_sitework 0.7 (A&D money already placed, construction loan 8-12 months out); plan_review 0.5 (least likely financed, loan 12-18 months out); building 0.25 (Ryan: started homes don't likely flag capital needed; research had 0.4). These are

**p_financed priors** (probability the lead project already has its loan, before the age term and the screen evidence)

| Stage key | Prior | Age weight (added over the horizon) | Horizon days |
|---|---|---|---|
| plan | 0.1 | +0.3 | 730 |
| plat | 0.15 | +0.5 | 365 |
| building | 0.4 | +0.4 | 365 |
| plat_started | 0.25 | +0.45 | 365 |
| plan_review | 0.05 | +0.25 | 730 |
| plan_sitework | 0.2 | +0.35 | 730 |
| plan_bonding | 0.15 | +0.4 | 730 |

Other terms: site-tied loan 0.95 (drop at 0.85); not screened / entity not found 0.5; no site check 0.35; unsure evidence 0.6; ceiling without a site tie 0.85; per-lot loans 0.3 + 0.5 x share of lots financed; bank facility: no floor (flag only).
Evidence lines: A plan-filed project has not started the work that needs capital, so it starts low and ages slowly. A recorded plat means horizontal is paid for and the construction loan is next; those are typically recorded within months, so age counts faster. A Building-homes project already has permits, so it starts high. Without a site-level check, nothing above 0.85 can be claimed either way; a drop needs a  Age horizon: Ryan 2026-11-27 (in the stage-research session): permit hazard on 72 Mecklenburg plats of 10-70 lots: 32% get a first permit within 6 months, 10% in months 6-12, 0 of 37 after month 18, so a plat's financing age-curve is a year, not two; plan stages keep 730 days (the construction loan is further out).

Recency window: 24 months on tiers [1, 3, 4]; older filings go to the bottom flagged "stale filing" (Ryan 2026-11-27: stays until outreach on 12-to-24-month rows says otherwise).

### Status of earlier approvals (rules/CHANGELOG.md vs rules/prioritization.json version 2026-11-27.8)

| Rules version | What | Approved | Implemented | Numbers moved since |
|---|---|---|---|---|
| 2026-11-27.1 | v2026-11-27.1 seeded from the spec in `.claude/agents/builder-prioritization.md` (lot band 10–70; tier 1 plat recorded / no homes started, newest first; tier 2  | seeded (spec) (2026-11-27) | yes, in rules 2026-11-27.8 | not measurable yet: first run 2026-11-27, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | `rules/decisions.json` v2026-11-27.2 created: every Jev kind's gate and mode now live here (the Python fallback mirrors it) | yes (2026-11-27) | yes, in rules 2026-11-27.8 | not measurable yet: first run 2026-11-27, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.2 | v2026-11-27.2, approved by Ryan | yes (2026-11-27) | yes, in rules 2026-11-27.8 | not measurable yet: first run 2026-11-27, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.3 | v2026-11-27.3, approved by Ryan (decision 2 of the stage-logic pass) | yes (2026-11-27) | yes, in rules 2026-11-27.8 | not measurable yet: first run 2026-11-27, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.4 | v2026-11-27.4, approved by Ryan (decision 3: "Keep as intel") | yes (2026-11-27) | yes, in rules 2026-11-27.8 | not measurable yet: first run 2026-11-27, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.5 | v2026-11-27.5, approved by Ryan (decision 5: "Yes, implement") | yes (2026-11-27) | yes, in rules 2026-11-27.8 | not measurable yet: first run 2026-11-27, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.6 | v2026-11-27.6, approved by Ryan (decision 7: "yes adopt") | yes (2026-11-27) | yes, in rules 2026-11-27.8 | not measurable yet: first run 2026-11-27, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.7 | v2026-11-27.7, approved by Ryan (decision 8) | yes (2026-11-27) | yes, in rules 2026-11-27.8 | not measurable yet: first run 2026-11-27, no earlier run to compare; rep feedback rows: 0 |
| 2026-11-27.8 | v2026-11-27.8 | yes (relayed) (2026-11-27) | yes, in rules 2026-11-27.8 | not measurable yet: first run 2026-11-27, no earlier run to compare; rep feedback rows: 0 |

### Closed loop (standing section; locked by Ryan 2026-11-27)

The capture is Keenan's to build, in Avenue OS or HubSpot (`research/stage-timing/build-plan.md`): before the call the money picture, after the call one outcome tick (needed capital / had a lender / timing off / wrong person / dead) plus stage at first touch, filing date and a required lost reason. Agents build no interim columns.

| Measure | Value | Source |
|---|---|---|
| Rows called this week, per rep | not available | Keenan's after-call fields, not shipped |
| Rows with an outcome, per rep (closed-loop rate) | not available | same |
| Days from call to outcome, per rep | not available | same |
| Outcomes by stage (needed capital / had a lender / timing off / wrong person / dead) | not available | same |
| Rep feedback rows in evals/rep-feedback.csv (field shape only) | 0 | evals/rep-feedback.csv |
| Score proposals learned from calls | none yet: no outcome has been captured | this section, once fields ship |


## Check

Six rows (A to E plus B2, added 2026-11-28), each with: what changes, estimated gain or cost with its arithmetic, HubSpot numbers with file and query, one external source for and one against (links for A to E; B2's sources are the ones read in `outreach-benchmark-check.md`), the refuted count from refutations.csv (shadow: no row held), a dry run where the row changes a ranking rule, target or the handling of today's list (A: caps 12 and 8; C: 12 and 36 months; B2: arm assignment on today's 20 rows; B, D, E: not ranking rules) with the eval before and after (not labeled yet), and the Approve / Decline control. Row B is approved provisionally (2026-11-28) and was not edited after that; B2 revises how it runs and was approved 2026-11-28. No number is estimated: the 77% figure was not found in a file and is not used. Every refuted value matches refutations.csv (A 1 of 2, B 2 of 2, B2 1 of 2, C 2 of 2, D 1 of 2, E 2 of 2); no row was held by an unchecked finding or by a shadow decision.
