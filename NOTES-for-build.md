# Notes for the build session (from Builder Prioritization, 2026-11-28)

Appended by the five-market Call List run. Nothing in `rules/`, `lib/`, `schemas/`, `CLAUDE.md`, `README.md` or the other agent files was changed.

## Script behavior worth a fix (not changed; `scripts/build_call_list.py`)
1. **Cap gate runs on date order, the final rank on score.** `would_rank` (the "loan screen not run" gate) is decided while rows are in date order; the list is then re-sorted by score and cut to `cap`. At the rules' cap of 16 every ranked row is screened (checked), but a larger `--cap` can promote a row from Next up that was never screened (seen in `runs/2026-11-28/dryruns/cap-25/`: David Patterson Homes, "not loan-screened (tier 4)"). The check in the agent file ("no ranked row lacks a decision") needs a script-level assertion after the score sort.
2. **`match_hubspot.py` skips tier 4 unless `--all-tiers`.** The agent file does not say to pass it; without it Building-homes rows show "not checked" in HubSpot and miss the known-builder flag. Today's run used `--all-tiers` (118 builders). Suggest making it the default, or stating it in the agent file.
3. **`loan_screen_input.py` lists unsure rows every day** (the cache only keeps keep/drop at or above the floor), so yesterday's unsure rows (Robuck, Stoneworks, City Choice, Newmark) look "not screened" each morning. They are already in `decisions-loan.csv`. Suggest it skip keys that have a row at the current method in the previous day's `decisions-loan.csv`.
4. **New-since-yesterday has no column.** `prioritize.py` diffs only against an earlier sheet snapshot; with one snapshot nothing is flagged new. I added a `new_since_2026-11-27` column to `call-list.csv` and the Ranked / Next up tables by comparing against yesterday's Call List (post-processing in my scratchpad, not in a script). Worth moving into `build_call_list.py` (compare against the previous run's `call-list.csv`).
5. **Cap override undocumented.** Yesterday's list used `--cap 20`; the rules say 8 x 2 = 16 (`approved: false`). Today used 16. The Strategist's hand of 25 per loop is not in the rules file.
6. **HubSpot `drop` column survives adjudication.** When an agent flips a below-floor `match` to `no match`, `drop` and company fields must be blanked by hand (I did, in the adjudication). A script flag for "adjudicated" would avoid that.

## Data and process
- HubSpot exports for 2026-11-28 are copies of 11-27 after live count checks (see `data/hubspot/export-2026-11-28.md`). `hs_lastmodifieddate` is bulk-touched nightly (every company shows 06:0x on the run day), so it cannot serve as an incremental filter in `query_crm_data`; the Strategist's or Scoreboard's export recipe should not rely on it. A change filter would need `notes_last_contacted` or a lifecycle-date property.
- `company-status-2026-11-28.csv` carries the 11-27 rows (91) plus 27 read live; the 48 carried rows were not re-read.
- Owner id **530798717** (Legacy Custom Homes, Raleigh) is not in `rules/prioritization.json` `hubspot.owners` nor in CLAUDE.md People; the Call List shows the raw id until it is mapped.
- The Strategist's instruction to try the plat's grantor name as the Elementix entity (Robuck, Stoneworks, City Choice) cannot be followed: Keenan's sheet has no grantor field in `data/sheet-2026-11-27/`. Ask Keenan for the plat grantor name per site.
- Elementix: Harnett and Chatham mortgages often have no coordinates or address, so the bounds box misses them (a Chatham loan was found only through `get_address_transactions`); recorded amounts of $20M to $40M on one to three lots repeat across counties and are not loan sizes. Feeds `reference/decisions.md` and the P1 proposal in `runs/2026-11-28/dryruns/proposals.md`.
- Ron lines from this run (names to create in HubSpot are on the Call List flags): RiverWild has two company records in Clayton NC (Working, Ben; Recycle, no owner); "Legacy Custom Homes" has two records; Windstone Crossing Inc may be Windstone Construction (Troutman NC); Victory Builders of America matches none of three Victory Builders records.
- Keenan lines: `NEW HOME INC LLC` and `New Home Inc` are one builder under two spellings; Johnston County plats undated (20 of 25 project rows in the new markets); the Suwanee Preserve plat date vs a Feb 2026 lot loan on 17 of 21 lots.

## Proposals for Ryan (all in `runs/2026-11-28/dryruns/proposals.md`)
P1 facility drops need an amount that fits the lots (Garman, McKee, Scott Lee); P2 an unsatisfied pre-filing loan on most lots counts as site-tied (Suwanee Preserve); P3 which cap (16 per rules, 20 yesterday, 25 or 50 as a hand).

## From the Strategist session (2026-11-28): hand size and daily cap delegated
Ryan: "Yes, delegate" (entry in ryan-principles.md): the Strategist sets each rep's hand size and the daily cap and reports changes on
the morning note; the monthly submissions target stays Ryan's.
- **rules/prioritization.json, daily_cap:** set by the Strategist under the delegation: 5 new builders a day for both reps (a hand of
  25 per rep per 10-business-day loop, 2.5 a day each). `new_builders_per_rep` is an integer, so suggest a team-level field (e.g.
  `"new_builders_per_day_team": 5`) or `new_builders_per_rep: 2.5` with rounding in build_call_list.py; `approved` -> "delegated to
  the Strategist 2026-11-28". CHANGELOG line: "set by the Strategist under Ryan's 2026-11-28 delegation"; dry run
  `runs/2026-11-27/dryruns/cap-5-team/` (15 of 20 move to Next up, none dropped); eval not labeled yet before and after.
- **CLAUDE.md, Open items, Volume target:** hand size and cap are now the Strategist's (delegated 2026-11-28); the open item is only
  the 10 submissions a month per rep target.

## From the Scoreboard session (2026-11-28): split test start date
Ryan set the cadence split test to start Sunday 2026-11-29 (the dashboard still says "start date not set"; Monday 2026-11-30 was the
proposal). Scheduled tasks now: `strategist-daily-run` (weekdays 06:02), `strategist-smoke-test` (one-off 2026-11-28 18:00, writes
`runs/schedule-check-2026-11-28.md`), `strategist-daily-run-sunday-start` (one-off 2026-11-29 06:00; it deals hands only if the deal is
approved). `cadence-arms.csv` rows dated 2026-11-28 are marked "proposed deal, pending Ryan"; if the Sunday run finds that still true it
will not deal and will say so first on Ryan's note.

## From the Scoreboard session (2026-11-28): allocation gate
Ryan: no hands dealt until (1) the owned-accounts cleanup is done and (2) the Strategist has determined the loop size; only the Strategist
approves an allocation, via the sales manager. The split test cannot start 2026-11-29. Changes: the Strategist's agent file ("Order of work",
"Only you approve an allocation"), `TASKS.md`, `ryan-principles.md`; the one-off task `strategist-daily-run-sunday-start` now runs the daily
cycle but deals nothing and writes a dashboard row on loop size. `cadence-arms.csv` rows dated 2026-11-28 should be treated as a draft that is
not allocated; the Scoreboard scores arms from that file only once a later run folder carries an approved one, so the 2026-11-28 file would be
scored if it is left in place: please mark it draft or remove it before the test starts. For CLAUDE.md: Definitions could say "Allocation: only
the GTM Strategist approves it, via the sales manager".

## From the Strategist session (2026-11-28): "Project submissions"; target approved
Ryan approved the target and renamed it: "change the term to "Project" submisions, as nothing becomes a formal "deal" until there is a
capital partner (lender or our own origination capital) who issues terms. Technically, HubSpot calls any new submission a "deal""
(entry in ryan-principles.md).
- **CLAUDE.md, Open items, Volume target:** approved 2026-11-28: 10 Project submissions a month per rep. Hand size and cap are the
  Strategist's (delegated the same day).
- **CLAUDE.md, Definitions:** add "Project submission: a Builder Deal Pipeline record entering New Submission" and "Deal: a project
  after a capital partner (a lender or Avenue One's own origination capital) issues terms". Which HubSpot stage marks terms issued is
  Ryan's to confirm; LOI Issued (`1158225589`) looks like the match. HubSpot's object and stage names stay unchanged.
- **Scoreboard and every agent's prose:** "Deals delivered to the Capital Team" -> "Projects delivered to the Capital Team";
  "submissions" -> "Project submissions"; the Strategist's own files are already renamed.
- **ryan-principles.md conflict to settle:** the entry "No hands dealt yet" (recorded 2026-11-28 by another session) says the hand
  sizes "stay recommended, not approved" and loop size is "a dashboard row for Ryan". Earlier the same day Ryan delegated hand size and
  the daily cap to the Strategist ("Yes, delegate"). The Strategist reads both as: it sets the loop size (25) and approves allocations,
  via Ryan; nothing is allocated before the cleanup. Please align that entry's "Became" line, or ask Ryan which stands.

## From the Strategist session (2026-11-28): "deal" starts at LOI Issued
Ryan: "LOI Issued" (entry in ryan-principles.md). For CLAUDE.md Definitions: "Deal: a Builder Deal Pipeline record that has entered
LOI Issued (`1158225589`), where a capital partner has issued terms. Before that it is a Project (Project submission at New Submission,
Project in Capital Review)." This settles the open stage question in the previous note. The Scoreboard may want an LOI Issued count
(`hs_v2_date_entered_1158225589`) as its first true "deals" line.

## From the Strategist session (2026-11-28): Christopher Hubler's builders
Ryan: "Hubler's non-engaged buiders go to blank.  His engaged Builders need to be part of the clean up process" (entry in
ryan-principles.md). For TASKS.md (the reset item says "His 87 engaged builders and 30 builders with deals need a named new rep, not
the pool" and "name who takes Chris's engaged builders"): replace with "his never-engaged builders go to a blank owner; his engaged
builders are reviewed in the cleanup". Open, not covered by his words: his never-engaged builders that have a deal, and the
StanleyMartin_Darlington_ATL deal owner. Ron's list lines 11 to 15 are updated; the cleanup-plan session was told directly.

## From the Strategist session (2026-11-28): a builder with a deal has engaged
Ryan: "It doesn't make sense that never-engaged builders have a deal" (entry in ryan-principles.md). For the cleanup and TASKS.md:
engaged = a logged reply or meeting, OR any Builder Deal Pipeline deal, OR lifecycle 4 - Engaged or later; only builders with none of
the three go to a blank owner. Finding behind it: 28 of Christopher Hubler's 39 deal builders have no reply or meeting logged in the
Homebuilder-tagged activity pulls (6 with funded deals). Part of that may be companies not tagged Homebuilder, which those pulls skip;
the rest is unlogged contact. The Scoreboard's newly-engaged count is unchanged (first reply or meeting).

## Ryan's decisions, 2026-11-28 (after the five-market run)
1. **Loan screen, option 1 (Ryan: "yes", to "Construction loans only").** Only open per-house construction loans (and construction bundles) covering 75%+ of the lots take a builder off the list. Lot loans, land loans and bank lines rank with a flag. Applied to today's Call List through `runs/2026-11-28/decisions-loan.csv` (GFO, Garman, McKee, Scott Lee now keep). **Still to write into the files others own:** `rules/prioritization.json` (loan_screen: define which loan kinds count; `per_lot_loans` and the facility drop), `.claude/agents/builder-prioritization.md` step 4 (classify each loan A who / B where / C still open / D kind; "project-facility" no longer drops), `reference/decisions.md`, `rules/CHANGELOG.md` with the dry-run effect (`runs/2026-11-28/dryruns/confidence-framework.md`), and a loan_screen label file. The four checks: A who (builder or sister LLC, lender type), B where (names this project's lots, not the map box), C still open (no satisfaction on record; Elementix has no status field), D kind (construction / lot or land / bank line).
2. **Expert panel always considered by the GTM Strategist (Ryan, verbatim: "make sure the GTM Strategist is always considering the expert panel").** Panel definition: `.claude/agent-memory/builder-prioritization/expert-panel.md` (CFO, banker, CEO, filings officer). The Strategist's agent file needs the standing step; sent to the strategist-build session.
3. The generic flag label: "bank line in metro: ...: ask about the line" is reused for GFO, Garman and Scott Lee loan intel. A generic "loan intel:" label in `build_call_list.py` would be accurate.

## From the Strategist session (2026-11-28): correction, and the Hubler blank list
- **Correction:** my note above ("28 of Christopher Hubler's 39 deal builders have no logged reply, 6 funded") was wrong: it came from
  the 2026-11-27 local export checked against partial reply files. Live HubSpot: 2 of 30 (UNIQUE PROPERTIES LLC, Holliman Capital).
  The rule it prompted stands. Corrected in ryan-principles.md (agent's evidence line only), the dashboard and my notes.
- **Blank list:** queried live 2026-11-28: of 354 Hubler-owned Homebuilder-tagged companies, 89 engaged (to the cleanup), 265 to blank.
  Files: runs/2026-11-28/hubler-blank-list.{md,csv}, hubler-engaged-to-cleanup.csv, hubler-blank-raw/. The cleanup plan
  (runs/2026-11-28/cleanup-plan.md, section 3) reached the same 89 / 265 from its own queries. The cleanup-plan session is archived,
  so this note is the hand-over.

## From the expert-panel session (2026-11-28): addressed to the GTM Strategist
Audit: `runs/2026-11-28/expert-panel-audit.md` (raw reviews in `runs/2026-11-28/panel/`). Four simulated seats (homebuilder CFO,
regional investment banker, builder CEO, county/state filings administrator), each its own Sonnet subagent, over the six places the
system uses public data. Nothing in `rules/`, `CLAUDE.md` or any agent file was changed; the proposals are yours to take to Ryan's
dashboard. The top three: (1) read the loan instrument, not the amount (replaces P1's per-lot reading and P2's drop; flag, not drop);
(2) show, don't strip, the 20 "large, little project debt" builders; (3) add a builder-vs-lot-buyer `role` and a sell-down flag.
Two of the panel's claims were checked and not adopted (Texas unincorporated counties do show permits in the sheet; the clerk's statutes
are from memory and marked "verify"). The recency shadow (`scripts/panel_recency_shadow.py`) moves nobody in or out of the top 16.

**Suggested wording for `.claude/agents/gtm-strategist.md` (a new subsection, "Panel review of public-data proposals"):**

> **Panel review of public-data proposals.** Before any proposal that changes how a rule reads public data reaches Ryan's dashboard,
> run the four-seat panel on it. Public data means: county stage records (plats, plans, permits, deeds), recorded mortgages and
> Elementix fields, builder identity and roll-ups (builder_entity, HubSpot name matching, the Builders-tab exclusions), skip-trace
> sources, and recency or stage timing. Always run it for: a new drop or exclusion rule, a new use of any Elementix field, a change to
> roll-up or matching, a new skip-trace source, and anything that would make a builder invisible. Skip it, and say so on the dashboard
> row, for: cap, cadence or weights between components that carry no public data; wording or flag text; restoring a rule Ryan already
> approved verbatim; a data fix Keenan or Ron already own; a repeat of a reviewed proposal with unchanged inputs within 14 days.
> How: write one brief (the proposal, its dry run, the defining files, the matching entries in ryan-principles.md); spawn four
> subagents on Sonnet in parallel, one per seat (homebuilder CFO, regional investment banker who finances builders, builder CEO,
> county/state filings administrator, each simulated and each told to challenge and not to agree, one place only, about 350 words,
> read-only, no connector calls); merge with Haiku or a script into three lines per proposal: objections by seat, where two or more
> agree, and any conflict with ryan-principles.md or rep call outcomes. The dashboard row gets one extra line: "Panel: N of 4 agree;
> objections: ...; conflicts: ...; skipped because: ..." The panel never applies a change and never outranks Ryan's principles or
> logged rep outcomes: where they conflict, the principle or outcome wins and the row says so. The seats are simulated perspectives, not
> real people, and the clerk's statutes are from memory: say "verify" on any legal claim a rule would depend on. A panel objection
> with no data to settle it is a flag, not a block. Log tokens for each review in `usage.md` (estimate to replace after the first
> three: 100 to 160k tokens for a single-place review, about 550k for a whole-system pass).

**Also for the dashboard (one decision at a time, in this order):** (1) the loan-instrument change that replaces P1 and P2 (Suwanee
Preserve would otherwise drop on P2; three of four seats say it should not); (2) the exclusion band, which needs Keenan to restore the
20 builders' project rows and Ryan's yes on "no exceptions".

## From the Strategist session (2026-11-28): expert-panel audit taken in
The suggested "Panel review of public-data proposals" wording is now in .claude/agents/gtm-strategist.md (inside "The expert panel"), condensed. Audit #1 is treated as settled by Ryan's construction-loans-only choice and routed to Builder Prioritization in priorities.md; #2 and #3 sit on the dashboard as waiting on data (Keenan restoring the 20 builders' rows; an Elementix deed sample of 20 Houston rows). No new decision for Ryan from the audit today.
