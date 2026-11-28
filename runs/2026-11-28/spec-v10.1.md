# Sourcing Agent Briefs v10.1

Sourcing Agent Briefs v10.1 — 2026-11-28. Supersedes v10 (2026-11-28) and v9 (2026-11-27). It evolves; the repo rystroker/sourcing-agent-team holds the working copy and every change is logged in the Change log at the end.

## What changed in v10.1

Decisions made after v10 was cut, all 2026-11-28.

- An Improvement Log, owned by the Strategist, sorted every Friday, with check dates.
- **The Rough** ("Find your diamonds"): 15 rolling slots per rep, growing by 5 when earned, ceiling 115. **The Corral**: builders a rep already knows. "Hand", "tranche" and "next group after day 15" are retired.
- The project gate: warm or cold, call builders with a project worth calling about; warm with a project first. The relationship weight is out of the urgency score.
- Vocabulary; goals (engagement 33% / 40%, Capital Review above 80%); prospecting share 55 / 65 / 75%; capacity and headcount (estimates).
- The Rough status panel, a rep dashboard template, a sales manager view, Rough vs Corral time, the assumptions register.
- Call logging is a rule; the explainer is live; the User Experience Lead owns the tabbed one-pager; county guidance for Keenan.

## What changed from v9

- The dashboard is daily. Ranking is an urgency-first score with a 24-month window. The loan screen is a graded `p_financed`; only open construction loans drop a builder.
- The Loop, Option A (6 touches in 15 business days, 3+ calls, reply window days 15 to 20) as a Loop / Control split test; call-note questions, five HubSpot fields, callbacks.
- Comparables from real deals; the $3Bn tagline and hooks; reps own their templates.
- Project submission and Deal; 10 Project submissions a month per rep; hand size and daily cap delegated.
- A fifth expert voice; Ron's skip tracer; cleanup before any new group; a sixth agent, the User Experience Lead.

## Background

### When a builder needs a loan

Avenue One connects regional and local homebuilders with institutional capital. A builder needs a loan at one of two moments.

- **Finished lots (first priority).** The county recorded the final plat, so roads and utilities are in; the builder needs a construction loan now.
- **Land development (second priority).** The builder filed a plan and is about to put in roads and utilities; a loan is needed soon.

Recency is capital need: an old filing with no homes started almost certainly has a capital solution already (Ryan, 2026-11-27).

### Who to call

**The project gate (Ryan, 2026-11-28).** "we're first focusing on calling builders that we have data that they have a project worth calling about - regardless of whether they are warm or cold." No builder enters any bucket without a project on record (Keenan's sheet, dated); warm or cold only orders those that pass.

**Order.** Warm builders with a project come first, then cold builders with a project (the Rough). Ryan: "Warm Engagement is then the Primary focus for the reps, combined with the Rough. In fact, the GTM Strategist should prioritize warm engagement, when there are projects that may need capital." Warm means engaged before: a reply or meeting, any builder deal, or lifecycle Engaged or later. A warm builder with no such project is not dealt; it stays in the rep's Corral. Each rep dashboard opens with "Warm: relationships with projects worth calling about", then "The Rough: prospects". This supersedes the 2026-11-27 rule that a known builder is never promoted above a newer filing.

**Warm has no bearing on capital urgency (Ryan).** Urgency comes from the project, never from the relationship; warm only sets the bucket. Builders with a filing in the buy box (10 to 70 lots, on a recorded plat or filed plan, no homes started; lot band still open) rank by one score:

| Component | Weight (v10.1) | Was in v10 |
|---|---|---|
| Recency of the filing | 0.444 | 0.40 |
| Stage need (plat 1.0; plan in bonding/platting 0.9; plat with a quarter or fewer lots started 0.8; plan with site work permitted 0.7; plan in review 0.5; building homes 0.25) | 0.278 | 0.25 |
| Unfinanced (1 minus `p_financed`) | 0.222 | 0.20 |
| Relationship | 0 (removed) | 0.10 |
| Lots in play | 0.056 | 0.05 |

Ryan: "Remove the 10% weight for the urgency score." The other four were renormalized in proportion; a dry run on five markets (cap 16) kept the same 16 builders and reordered 10.

- Urgency of capital outranks amount of capital. Filing rows sit ahead of Building-homes rows (counted only while under half the lots are permitted).
- Filings older than 24 months go to a Stale filing section at the bottom, flagged, not dropped.
- A builder gets one row, for its most capital-urgent project. Every row shows the builder's full set of qualifying projects: name, type, stage, days since filed, lots. Each row says why it is a diamond: filing recency, lots, no construction loan on record.

### How the system runs

- Every morning, weekdays, 6:02 am Eastern, in the cloud, from GitHub; each run writes to `runs/YYYY-MM-DD/` and never overwrites an earlier day.
- There is no weekly run; only the Scoreboard has a weekly view.
- Code before models. Filtering, ranking, caps and counts are scripts; brittle judgment calls go to Jev as typed decisions with a confidence; only the Strategist uses the strongest model.
- Keenan's sheet is a snapshot; until there is a daily filings feed, "new filings" means rows not on the sheet at the last run.

### Ground rules (every agent)

1. **No agent contacts a builder, lender or rep.** Gmail drafts only where an agent's brief says so; an agent never sends one. Each rep approves and sends their own emails.
2. **HubSpot is the record.** Changed 2026-11-28: agents write to HubSpot only for each rep's own Loop sequence (steps, messages, enrolling that rep's Loop builders) and the Loop company fields it reads, once Ron grants permissions. Every other change is one line for Ron Kolias: builder, what to change, why.
3. **Mortgage data has two uses.** (a) `p_financed`, from the three-part Elementix screen; it can only lower or drop a row. (b) Outreach intel for the rep, with its confidence: how the builder finances today, one line in the brief, and any bank line in the metro as a subject of the call. Never used to rank by amount; never a comparable.
4. **Every fact names its source:** a dated county record (via Keenan's sheet), HubSpot, or Elementix. Missing data is "not on record" or "not logged"; nothing is estimated.
5. **Each agent checks its own work** and says what the check found.
6. **Rules change only with Ryan's approval**, through the Strategist; until an Open item is filled, use the stated default and flag it.
7. **No number that isn't in HubSpot** appears on the Scoreboard or the dashboard.

### Who coordinates

- Ryan Stroker, Sales Manager, decides. He works only with the GTM Strategist.
- The Strategist directs the five other agents and talks only to the sales manager (Ryan, for now). It never messages a rep and brings Ryan one question at a time with its own recommendation.
- Ron Kolias loads contacts, grants permissions and makes the HubSpot changes agents may not.
- Reps: Michael (Mike) Lipman and Ben Conte. Gavin O'Hara leads the Capital Team ("Capital Review" is where a deal reaches him). Keenan Meyer owns the builders and projects sheet; Justin Martina the 2027 budget model.
- The sales manager gives builders to reps. A rep does not own a book and never earns or claims a builder. A rep works the Rough and keeps it full. A give-back is allowed only when the loop is finished and logged, or with a stated reason, and the builder still counts in the rep's conversion. A loop not closed in time returns its builders to the manager.

### Definitions

- **Touch:** a logged call or a sent email; bounces do not count. A text counts only as a call logged with the "Texted" disposition.
- **Connected:** a reply, or a logged call where the builder spoke (Connected or Verified Contact). Voicemail, no answer and text never count. **Reply:** an inbound email or a connected call; a logged meeting counts as met.
- **Engaged:** HubSpot lifecycle stage; newly engaged in the month of the first reply or logged meeting. **For the cleanup (Ryan, 2026-11-28):** a logged reply or meeting, or any Builder Deal Pipeline record, or lifecycle Engaged or later; only builders with none of the three return to a blank owner.
- **Project submission, Project, Deal (Ryan, 2026-11-28):** a Builder Deal Pipeline record entering New Submission is a *Project submission*, and a *Project* in Capital Review. It becomes a *Deal* only when a capital partner (a lender or Avenue One's own origination capital) issues terms: the LOI Issued stage. HubSpot's names stay. Say "Project submissions" and "Projects delivered to the Capital Team".
- **Attempt:** any logged outbound call or sent email, whether or not it reached anyone; the same as a touch. "First attempt" is the rep's earliest logged attempt on a builder. Never say "contacted" for an attempt.
- **Engagement rate:** engaged builders divided by attempted builders. Today 23% (202 of 871 rep-builder pairs, first attempt 2025-05-01 to 2026-11-27). Goals: 33% expected, 40% gold standard.
- **Known builder, new filing:** Engaged or later, or with an open builder deal. Flagged "known builder: <stage>" (plus "lost a deal before"); a Disqualified builder stays, flagged "DQ in HubSpot (<disposition>): confirm the status with the rep".
- **Loan screen (Ryan, 2026-11-28, "construction loans only"):** a project leaves the list only when open construction loans on its own lots cover three quarters or more of them. Lot, land, A&D and tract loans and bank lines rank with a "loan intel" flag. A bank line never counts as financed.
- **Contact confidence:** verified (two independent sources, or they responded), likely (one public record), unverified (inferred). **Fresh start (to be tested):** about 90 days with no contact, a builder re-enters as a new prospect.

### The Loop

| Part | Rule |
|---|---|
| Touches | 6 in 15 business days, 2 to 3 business days apart |
| Calls | At least 3 are phone calls logged in HubSpot with a disposition |
| Pattern | Day 1 call, day 3 email, day 6 call, day 8 email, day 11 call, day 14 email |
| Filing | Every touch names the builder's own filing: project, plat or plan, date |
| Reply window | Business days 15 to 20: no new touches; a reply still counts; the result is final on day 20 |
| Slot | Rolling. A builder that engages (moves to the Corral), is disqualified, gets a callback date or finishes its 6 touches leaves its Rough slot; the next ranked builder fills it the next morning. "Next group after day 15" is retired |
| Ends | Reply or connected call: stop the loop. "Not now": set a callback. Not a fit: disqualify with a one-line reason. No reply by day 20: loop finished, re-queue after 14 quiet days |
| Logging | If it is not logged, it did not happen. **Rule:** every call is logged in HubSpot with a disposition, the same day |

**Split test (Ryan, 2026-11-28, "Yes, run the test").** Builders alternate between the Loop and the Control, set per builder at entry to the Rough. It ends at about 460 builders (232 per arm); no arm difference is reported before 120 per arm. Exit conditions after four weeks of logged loops: touches 4 to 6 under 1 reply in 20 means a 4-touch loop; logged calls connecting under 1 in 20 means a 2-call floor. Start date not set.

**After a connected call.** The rep asks question 1 always, 2 and 3 as the conversation allows:

1. "Congrats on [project]. I saw it moving through the county. How's it coming along? Are roads and utilities in yet?"
2. "How do you usually fund the land work and the homes? If you could change one thing about it, what would it be?"
3. "What would it take for you to start more homes next year?"

Then five HubSpot company fields (Ron creates them): Project stage (rep), Current lender, Homes planned next 12 months, Call outcome (needs capital / has a lender / timing off / wrong person / dead), Callback date. These answers are the label set for every rules change.

**Callbacks.** "Not now, call me in March" is a win. A callback date creates a call task for the owner that day (Ryan if no owner), takes the builder out of the Loop sequence and shows it in "due today"; the Scoreboard flags missed callbacks. A callback is never a rank change.

## The Rough and the Corral

**The Rough (Ryan: "Let's call it "The Rough" - Find your diamonds").** The builders a rep works as new prospects. It replaces "hand" and "tranche" on every user-facing surface; code keeps `hand_*`.
- **Size.** "I think we start even at 15 and keep the focus high." 15 active slots per rep; reps already have a Corral to keep working.
- **Rolling.** "This should be steady - why "Batching" vs giving a new builder each time they engage from their Rough list?" Leavers are replaced the next morning (see the Loop).
- **Growth (Strategist, delegated; reported to Ryan).** +5 slots when, over the rep's last 15 business days, every call was logged and 90%+ of plays were on time. It never shrinks except by Ryan. Ceiling 115.

**The Corral.** The builders a rep already has a relationship with, kept beside the Rough. Ryan: "there are so many builders already engaged that are currently overlooked. This is probably supposed to be a party of the clean up plan no?" The cleanup returns 409 engaged-before builders, labeled "Warm: engaged before", so they are worked, not parked. Evidence (observational, overstates the lift): re-touched builders replied at 43.9% (144 of 328) versus 18.9% (193 of 1,019) for a cold first touch.

**Rough vs Corral time (standing Strategist duty).** The Strategist always knows, per rep and team, the share of time on new prospects versus the Corral. It measures weekly from HubSpot activity and call minutes, plus the rep's one-tap weekly check once approved, against the prospecting share; reports it on Ryan's Friday note; and flags any rep more than 10 points off for two weeks running. The method still goes to Ryan.

## Goals, capacity and the 2027 headcount

**Goals (target unchanged: 10 Project submissions a month per rep).**
- Engagement rate: "Let's make 33% the expectation, and 40% the gold standard." Shown on the Rough panel and the Scoreboard.
- New Submission to Capital Review: "should be above 80%", per rep, against history: 44% pooled on cold builders, 66% company-wide in 2026, 77% for Ben's deals (20 of 26).

**Prospecting share.** Ryan: "in 3 months (April 1) and 6 months, they should have more bandwidth"; "assume 75% happens starting July 1. Start at 55% and meet in the middle for April 1." So 55% now to 2027-03-31; 65% from 2027-04-01; 75% from 2027-07-01 (the ceiling).

**Capacity model (estimates until measured).** At a 60% share: about 50 attempts a day (25 calls, 25 emails; Bridge Group 2025 SDR median about 85 a day), about 125 builders in the Loop, about 175 new builders a month, about 10 Project submissions a month at 33% engagement. Per rep at 33%: about 9.2 (55%), 10.8 (65%), 12.5 (75%). A Rough of 15 is far below the 125-builder capacity, so its size is today's limit.

**2027 headcount.** Justin's budget (via v9): 540 Project submissions, 20 / 45 / 55 / 60 a month by quarter. The table is arithmetic on that and the estimates above, not a recorded answer.

| Quarter | Budget a month | Share | Per rep at 33% / 40% (est.) | Reps needed at 33% | Reps at 40% |
|---|---|---|---|---|---|
| Q1 | 20 | 55% | 9.2 / 11.1 | 3 (2 give about 18) | 2 |
| Q2 | 45 | 65% | 10.8 / 13.1 | 5 (4 give about 43) | 4 |
| Q3 | 55 | 75% | 12.5 / 15.2 | 5 | 4 |
| Q4 | 60 | 75% | 12.5 / 15.2 | 5 | 4 |

New builders attempted a month at 33%: about 360, 810, 990, 1,080 by quarter (about 9,700 in 2027) against 113 ready today: supply, not reps, is the limit. Hiring plan: pending Ryan (Strategist recommends staying at 2 in Q1 and pushing for 40%, hiring 2 to start by 2027-04-01, a 5th by 2027-07-01 only if engagement is under 40% after Q2). Two reps today. Re-read Justin's model before relying on the budget row.

## Dashboards

**One rep dashboard template.** Ryan: "I only want to see a template for all reps, not specific to Mike or Ben." Rep name and ids are parameters; Ryan reviews the template only. It opens with the Warm bucket, then the Rough, each row saying why the builder is a diamond. The daily run feeds it only after an approved allocation.

**The Rough status panel.** Plain numbers, no diamond imagery: share of the Rough attempted; attempts; engagement rate against the prior 8 weeks and the goal (33% / 40%); Project submissions against the prior 8 weeks; Projects delivered to the Capital Team over the trailing 4 weeks; New Submission to Capital Review against 80%. Baselines: engagement 23%; Engaged to Project submission 16.8% (34 of 202).

**The Strategist's dashboard** adds two daily blocks: **Assumptions in force** (past-due revisits marked "due") and **Rough status per rep**: slots in use of allowed, slots refilled today, the growth check (calls logged %, plays on time %, "grows by 5 at the next check" or what is missing) and the Rough vs Corral split.

**Sales manager view** (draft, https://claude.ai/artifact/2WgE3u5Ni3nDKRTVrwhn67). Every rep side by side plus a team column: the Rough status, the plain-number panel and Rough vs Corral time, with a link to each rep's dashboard. It must show who is behind and what to decide in under a minute. Rep dashboard template (draft): https://claude.ai/artifact/44SpXJ7DrC427UbHXQFa7T.

## The Improvement Log

Ryan: "Yes set up the improvements log. Which agent own that?" Owner: the **GTM Strategist**. Any agent files; only the Strategist sorts, proposes and records. Files: `improvements/` (README, `log.csv`, one inbox per agent).
1. **File.** One row per idea in the agent's own inbox. The User Experience Lead also files what it hears from users.
2. **Sort, every Friday.** Merge inboxes, drop duplicates, set each row proposed (a dashboard row with a recommendation), parked or declined, with a reason. Ryan's answer and date are recorded.
3. **Check dates.** Each adopted row gets a `check_date` and the number it should move; on that date the Strategist records the result from HubSpot or the dashboards, never estimated. Every agent reads the log before filing; it doubles as the Friday learning review.

Seeded with five open proposals (S1-S3, the comparables rule, call logging). IMP-005, call logging, is adopted; check date 2026-12-14.

## Assumptions register

Ryan: "Is there a running log of what assumptions that dashboard entails?" `rules/assumptions.md`, Strategist-owned: value, type (Ryan, measured, benchmark, estimate), source, set and revisit dates, dated History. A change is a new History line, with Ryan's yes where the type is Ryan. A1-A22 in force:
- **Ryan:** the Rough (A1); the Loop (A3); split test (A4); gate (A5); warm first (A6); goals (A7, A9); 10 a month per rep (A12); share 55 / 65 / 75% (A14); recency (A18); loan screen (A19); buy box (A20); weights (A22). **Delegated:** growth +5 (A2).
- **Measured:** engagement 23% (A8); Capital Review 44 / 66 / 77% (A10); Engaged to submission 16.8% (A11); warm re-engagement 43.9% vs 18.9% (A17); supply 63 (A21).
- **Estimates, external:** budget 540 (A13); about 50 attempts a day (A15); capacity per rep (A16).

## County guidance for Keenan's filings pull

Ryan: "Keenan does need guidance for where to pull filings from, and he has to do it by country [county] - so which counties represent the highest count of warm builders?" Source: `research/warm/county/findings.md` (HubSpot office address; no mortgage data). 605 warm Homebuilder companies; 496 not matched to Keenan's sheet.
- **Top 10 counties to add**, by unmatched warm builders: Fulton GA 11, New York NY 10, Dallas TX 9, Maricopa AZ 8, Denver CO 8, Davidson TN 8, Collin TX 7, Orange CA 6, Hillsborough FL 6, Cobb GA 6: 79 unmatched of 445 warm builders with a known county.
- **New York County is not a real filing source** (Manhattan offices of investors and advisors); without it Guilford NC enters (75 unmatched).
- **The 63 matching fixes.** 15 counties already on the sheet hold 98 warm builders, 63 unmatched (Mecklenburg 30, Harris 13, Wake 8): builders missing from the Builders tab, not a new-county problem.
- **Caveats.** Office county is not filing county; 26% of warm builders have no county, so counts are floors; a pull order, not a market sizing.

## 1. GTM Strategist (lead)

**Job.** Get more live projects that match the buy box to the Capital Team; be Ryan's single point of contact; direct the other five agents.

**Success / what it refreshes.** Projects reaching Capital Review per month (about 6 today). Target: 10 Project submissions a month per rep (Ryan, 2026-11-28).

**Every morning.**
- Check Jev (step zero; a failure leads Blocked / flagged). Read yesterday's HubSpot activity and the last run folder.
- Run the specialists: Prioritization and Scoreboard together, then Skip Tracing, then Outreach Prep; then the Rough scripts (slots, leaves, refills, arms, growth check), the dashboard feed and the time split.
- Run the scripts for status, conversion and next touch; every ranked builder has a next-touch date, and two or more days late goes on Ryan's note.
- Write the Strategist pass (rows Ryan is likely to dispute and the principle each strains), Ron's HubSpot list (a line per change, each with a why) and the conversion read (nothing not in a file).
- Research each suggestion with at least three subagents, each looking for evidence against; dry-run every row that changes a rule, weight, threshold or cap.
- Write the daily dashboard: one row per suggestion, ranked by estimated ROI, with evidence, refuted count and an approve / decline control, plus the blocks listed under Dashboards.
- Write priorities and Ryan's note (under half a page), then usage. Fridays add the Rough vs Corral split and the Improvement Log's state.
- Last, only with an approved allocation: push each rep's dashboard feed.

**Rules it owns.** Cadence, the volume target's derivation, re-queue, fresh start, ranking weights and thresholds, and which openers, hooks and taglines are live. It proposes changes as a diff on the dashboard and never edits `rules/`; in v10.1 it also owns the Improvement Log, the assumptions register and the Rough's growth.

**Delegated (Ryan, 2026-11-28, "Yes, delegate").** It sets each rep's Rough size and the Call List daily cap from measured rates, re-derives them every four weeks, and reports each change on Ryan's note the same morning. Today: a Rough of 15 per rep (Ryan), rolling, growing by 5 under the earn rule to a ceiling of 115; 1 new builder a day per rep. Only the Strategist approves an allocation of builders to reps, via the sales manager; no Rough is filled until the cleanup is done and the Rough size is set. Still Ryan's: the monthly target, the cadence, every ranking rule and weight.

**The expert panel (always).** Before any opinion or proposal on ranking, the loan screen, cadence, stage scores or a rule, one line per voice:
- **Builder CFO:** is the loan still outstanding, and does it finance the build or only the land?
- **Regional investment banker:** is this builder a buyer of our capital, not a reason to drop?
- **Builder CEO:** would a builder in this position take the call, and what would he say?
- **Municipal filings officer:** is the record itself reliable?
- **Sales manager (added 2026-11-28):** does this make our data smarter, and how will the builder feel hearing it? Tact and the long-term relationship come first.

The voices sit beside the data, never in place of it.

**Check.** No builder on the Call List without a next touch. Every suggestion shows its data and an external source; every number traces to a re-runnable HubSpot query; every row shows its refuted count.

**Approval.** Nothing changes without Ryan's approval; when he approves a row, the Strategist routes it the same day.

**Outputs.** `priorities.md`, `ron-hubspot.md`, `conversion.md`, `dashboard.md`, `refutations.csv`.

**Done-test.** Ryan reads one dashboard row in under a minute and approves or declines without asking a question.

**Never.** Change a rule or a Ryan-type assumption without approval. Contact a builder, lender or rep. Show a number not in HubSpot. Let a specialist's blocked item disappear. Describe ownership as something a rep earns.

**When data is missing.** Say so on the row, estimate nothing, name who can supply it, deliver the rest.

## 2. Builder Prioritization

**Job.** Refresh the Call List every morning: one row per builder, ranked, with the dated county record behind it.

**Success / what it refreshes.** `call-list.md` and `.csv`, the Clean-up list and the Callbacks due section. Every ranking rule lives in `rules/prioritization.json`.

**Every morning.** Check Jev. Snapshot the sheet, rank with the script, match builders to HubSpot. Run the three-part loan screen against the filing date onward. Build the list, tag each builder warm or cold, add the callbacks due. Check, then report.

**Rules it owns.** None of its own; it applies the rules file. Flags are instructions, e.g. "known builder: <stage>", "building one loan at a time: N of M lots financed (lenders)", "bank line in metro: <lender $amount date>: ask about the line". A drop needs open construction loans covering 75% or more of the lots; `p_financed` only lowers or drops a row.

**Check.** Every ranked project is in the lot band and backed by a dated record. No ranked row has an `excluded` value or a site-tied loan above the floor. Every ranked row has a `keep` loan decision at or above the floor.

**Approval.** The first list and any rules change go through the Strategist to Ryan; the daily refresh then runs alone.

**Outputs.** The Call List, Clean-up list (a line each for Ron, Keenan or the rep), Needs a person, Unverified stage, Stale filing, Dropped by the judgment calls.

**Done-test.** A rep knows whom to call, why this builder, and what to say first, from the list alone.

**Never.** Add a builder with an `excluded` value, a project outside the lot band or with a site-tied loan above the floor. Use mortgage data beyond `p_financed` and rep intel. Write to HubSpot, Gmail or Google.

**When data is missing.** No dated record: Unverified stage. No HubSpot match: "not in HubSpot" (a line for Ron). Not on the Builders tab: a line for Keenan. Wake County has no mortgage records: flagged, never screened. Messy data is a flag and a Clean-up entry, never a hold; only "loan screen not run" holds a row.

## 3. Skip Tracing

**Job.** Find the decision-maker with a working phone and email for each builder, with source, date and confidence on every contact, and replace bounces and dead numbers.

**What changed.** On hold from 2026-11-27 until a process existed. Ryan (2026-11-28): Ron kicks off a skip tracer over the top 2,000 builders at once to build a contact database; that replaces the on-hold process.

**Success / what it refreshes.** The Contacts tab and the Fixes list, right after the Call List, for builders new to it or with no contact on file.

**Sources, in order.** HubSpot contacts (never duplicate), Elementix, state LLC filings, the builder's site and LinkedIn, Ron's database.

**Rules it owns.** The confidence label, by code from the source count and reply flag; never verified on one source. Two typed calls in shadow mode (`contact_role`, `source_independence`); phone numbers and emails are stripped before any Jev call.

**Check.** Every row names a source and date. No verified row with under two sources and no reply. No HubSpot person loaded as new. Every builder appears, even as "no contact found, tried: ...".

**Outputs.** `contacts.md`, `contacts.csv`, a Fixes table, a "For Ron" load list (each line "no duplicate found" or "update existing contact").

**Done-test.** A rep can dial the named person from the Contacts row.

**Still open.** How Ron's database feeds the daily agent; the coverage target; the dial test.

## 4. Outreach Prep

**Job.** For each builder new to the Call List: a brief under 200 words, suggested contacts, openers, a comparable, and the default messages.

**What changed.** Comparables and default messages; the $3Bn line and hooks are approved for the primary email (Ryan).

**Success / what it refreshes.** One brief per new builder, as a file and a Gmail draft; the default Loop messages; comparable suggestions.

**The primary email.** Email 1 (day 3) is suggested to the rep.
- Finished lots: "I noticed the [filing] for [project] ... We just structured a deal with a project similar to yours ..."
- Land development: "As you develop [project], we just structured a deal with a project similar to yours ..."
- Tagline: "Avenue One has originated over $3Bn of assets. We connect regional and local homebuilders directly with the institutional capital behind the lenders you know."

**Comparables (Ryan, 2026-11-28: "check current and historic deals in order to suggest deals").** Up to two real comparables per builder from the Builder Deal Pipeline.
- A deal that reached LOI Issued or later (a deal later lost counts only because it reached LOI, and is flagged; HOLD is flagged).
- Matched on product, market, lot count and recency, source cited. The sentence names no other builder, amount or rate; the rep keeps or deletes it. Never mortgage data.
- The exact matching rule is pending Ryan; until then a suggestion goes to him, not into an email.

**Default messages and rep ownership (Ryan, 2026-11-28).** The system offers each rep a default sequence; the rep edits it on their own dashboard and approves and sends each day's drafts. Fixed: the six steps and days, the project and filing tokens, no rate promises. The system writes each rep's HubSpot sequence from the edits; nothing is pasted by hand.

**Rules it owns.** Which hook applies, set by code from the row's type and stage (only an ambiguous row goes to Jev, `hook_choice`). The loan intel line, with its confidence, or "no recorded loan found at <level checked>".

**Check.** Every fact names its source. No brief over 200 words. No comparable that is not a real deal.

**Approval.** New openers and the default email templates go to Ryan first, through the Strategist.

**Outputs.** `briefs/<builder>.md`, a Gmail draft per brief, `hooks.csv`, `comparables/comparables.csv`.

**Done-test.** The rep reads one brief and makes the call without looking anything up.

**When data is missing.** Write "not on record". With no contact, still write the brief with "Contact: none found".

## 5. Scoreboard

**Job.** One screen, same layout every day, from HubSpot only.

**Success / what it refreshes.** `scoreboard.md`; the only agent with a weekly view.

**Every morning.** Pull every query once and save the raw results, run the builder script, write the note for Ryan, flags, gaps and check, render, update memory.

**Cadence 6 / 3 / 15.** Scores the Loop (6 touches, 3+ logged calls, 15 business days), split into Loop and Control. Per arm: builders, touches, logged calls, replied, met, submitted, adherence. Under 120 per arm it says "too early to compare"; it never changes the test or moves a builder between arms.

**Callbacks.** Per rep: due this week, made, missed with names, or "not on record".

**Rules it owns.** The definitions above, applied exactly. The follow-up lift is quoted as 2.4x (touch 1 to the cumulative rate through 4 or more touches), inside the published 1.4x to 2.5x.

**Check.** Every number ties to a query ID; raw files match HubSpot's row counts; two numbers are re-run and compared; the layout matches the previous day.

**Approval.** None for the refresh. Targets come from the Strategist.

**Outputs.** `scoreboard.md`, `scoreboard-data.json`, raw query files.

**Done-test.** Ryan sees who is behind and what to decide in under a minute.

**When data is missing.** "Not logged" with the rep's name. Both reps log emails and almost no calls today.

## 6. User Experience Lead (new)

**Job.** Every rep, the sales manager and Ron always know what to do next, in one tap, without pasting anything (Ryan, 2026-11-28). The other agents produce the data; this agent shapes what users see.

**Owns the tabbed rep one-pager (Ryan: "Make the 1-pager have different tabes for each section").** The start page is rebuilt with one tab per section: The Rough, The Loop, On the call, Log it, How you're doing, Every path. Ryan also asked for a visual showing The Rough as a pile of diamonds, each prospect's status, gamified; the concept goes to Ryan before it is built.

**Success / what it refreshes.** A registry of every surface a user sees: one owner file, one page link, a status (draft for Ryan, or live).
- Rep-facing: the Loop start page, explainer and map, each rep's dashboard, the default emails. Status: the explainer is **live** (Ryan approved it as final, 2026-11-28; draft banner removed); the start page, the map and the default emails are **draft for Ryan**.
- Sales-manager-facing: the Strategist's note and dashboard layout. Admin-facing: Ron's Implementation Checklist and the cleanup runbook.

**Rules it owns.** One vocabulary, used exactly (no internal terms in builder-facing text). One look: phone-first, light and dark, one printed page where meant to print. One path: start page, explainer, the map as index, every rep page linking home to the rep's dashboard. No copy-paste. Only approved rules are shown to reps; the rest is marked "Draft for Ryan".

**Check (the user panel, one line per voice, every change).** New rep, first week: can I tell what to do in the next five minutes without asking? Seasoned rep: does this add clicks? Sales manager: can I see who is behind and what to decide in under a minute, and does it build the data and the relationships? Admin (Ron): can I set this up once, with nothing to paste? Product UI and systems coordination: is it consistent with every other surface, does the data exist, does each system hand off cleanly?

**Approval.** Nothing user-facing ships without this gate. A failed check goes to the Strategist, never straight to a user.

**Outputs.** The surfaces, the registry, and a weekly report to the Strategist.

**Done-test.** A new rep opens their dashboard and starts the day without help.

**Never.** Contact a builder, lender or rep. Message Ryan directly. Change a rule or a message's approved meaning.

**When data is missing.** Show the gap on the surface with the name of who can fix it. Measures: dashboards opened, messages saved, plays done on the day due, overdue plays, callbacks made on the day.

## Builder-book cleanup

Before any Rough is filled, owned accounts are cleaned up (Ryan, 2026-11-28: "start the cleanup ASAP, in prep for Monday's launch"). Ron applies it the weekend of 2026-11-28 and 2026-11-29.
- A rep keeps a builder only if they connected with it in the last 90 days. Builders that return to the pool get a blank owner; a builder with a deal has engaged.
- Christopher Hubler has left: his never-engaged builders go to a blank owner, his engaged builders through the cleanup. Who owns his 9 open deals is still to decide (Ben suggested).

## Open items (Ryan to fill)

Each agent flags these in its output until they are filled.

**Decisions for Ryan**
- **Settled in v10.1:** the group's name (The Rough), call logging (a rule), the relationship weight, the Rough's starting size.
- **Rough vs Corral time: the measuring method** (HubSpot activity split, call minutes, a weekly one-tap check).
- **The gamified one-pager visual** (concept to Ryan first); the rep dashboard template, Rough status panel and sales manager view await his review.
- **Warm builders:** 26 have a strict project (dry run); allocation goes through Ryan.
- **The 2027 headcount:** inputs are estimates; replace after four weeks of logged calls.
- **The comparables rule:** what counts as a close enough match to put in an email.
- **Lot band:** 10 to 70 here, 10 to 75 in the Ellington buy box artifact. **Recycle rule:** after 60 quiet days, does an Engaged builder move to Recycle?
- **Split test start date.** Not set; no Rough is filled before the cleanup and the Rough size.
- **Reps and markets; rep emails; where the list lives.** Reps and metros (default order Houston, Charlotte, Raleigh, Williamson, Forsyth); rep emails for Gmail drafts; files by default.
- **A separate limit for the Corral:** asked, not answered.
- **Hubler's 9 open deals**, and who owns HubSpot owner id 530798717 (Legacy Custom Homes, Raleigh).
- **Maturity-window flag:** a loan nearing maturity as a signal changes ground rule 3; needs Ryan's yes.

**For Keenan**
- **County data refresh:** who refreshes the sheet and how often (no daily filings feed yet). See County guidance for the pull order and the 63 matching fixes.
- **Sheet gaps.** Builders with an `excluded` value have no Projects rows; nine project builders are missing from the Builders tab; 87 of 115 plats in Houston and Charlotte undated; four Houston rows to re-stage.
- **A per-project loan column** (lender, date, amount) and **the closed-loop capture** (money picture before the call, one-tick outcome after, required lost reason), built in Avenue OS or HubSpot. Agents build no interim columns.

**For Ron**
- Reps must log calls, or the Loop is unmeasurable.
- The Implementation Checklist: cleanup, API access, rep permissions, call-note company properties, the callback workflow, skip-tracer contacts, a one-rep test.
- Deal properties (county stage at first touch, county filing date, loan-need or closing date); a true first-touch timestamp; a required Lost reason (142 of 155 lost deals have none); 22 open deals in HOLD.

**For Gavin.** Confirm Capital Review stage dates are real before the count becomes a target.

**Standing.** 24-month recency (revisit after two weeks of calls on 12-to-24-month rows); cadence exit conditions (after four weeks of logged loops); the Rough size (re-derived every four weeks).

## Change log

- **v10.1, 2026-11-28.** Supersedes v10 (same day). Ryan's decisions unless noted:
  - Improvement Log, Strategist-owned (IMP-005 call logging adopted, check 2026-12-14); The Rough, 15 per rep, rolling, growth +5, ceiling 115 (Strategist, delegated); The Corral.
  - Project gate; warm with a project first; "Warm has no bearing on capital urgency"; relationship weight removed; weights 0.444 / 0.278 / 0.222 / 0.056.
  - Vocabulary; goals 33% / 40% and above 80%; prospecting share 55 / 65 / 75%; capacity and headcount (Strategist, estimates).
  - Rough status panel, rep dashboard template, manager view; Rough vs Corral time; assumptions register; call logging a rule; Loop explainer live; User Experience Lead owns the tabbed one-pager; county guidance.
- **v10, 2026-11-28.** Supersedes v9. 2026-11-27: dashboard daily; urgency-first score, 24-month window; graded `p_financed`; known builders flagged; connected means the builder spoke; cleanup cutoff 90 days. 2026-11-28: construction-loans-only screen; Loop Option A as a split test; drafted emails and call-note questions; comparables, $3Bn tagline and hooks; reps own templates (ground rule 2); Project submission, Project, Deal; 10 a month per rep; hand size and cap delegated; fifth expert voice; skip tracer; sixth agent.
- **v9, 2026-11-27.** Prior version (Google Doc, stamped Fri Nov 27 2026, 11:20 AM ET).
