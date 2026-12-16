# Strategist's own notes (not Ryan's words; those live only in ryan-principles.md)

## Baseline, computed 2026-11-27 (first run; sources in runs/2026-11-27/)
- Capital Review: Nov 3 to date, Oct 9, Sep 6; 2026 to date 61 against 93 submissions (D1, D2).
- Reps, month to date: Michael 83 touches (all email), 16 replies, 5 new builders, 5 submissions, 2 Capital Review; Ben 100 touches, 72 replies, 24 new builders, 1 submission, 1 Capital Review.
- New builders a week, 8-week average: Michael 2.2, Ben 3.4. No call logged by Michael since 2026-09-21, by Ben since 2026-10-14.
- Cold-builder rates since 2025-05-01, pooled: reply 23.2% blended, 39.8% cumulative by touch 4+; submissions 16.8% of engaged (34 of 202); Capital Review 44.1% of submissions (15 of 34); 3.9 submissions per 100 cold builders today, 6.7 under cadence.
- Newly engaged (activity method), last 6 months: Ben 17 of 288 emailed, Michael 11 of 264.
- Call List: 20 ranked, 14 next up (all older than 17 months), 36 unverified, 29 stale; Houston and Charlotte only.

## Rules in force and approvals
- rules/prioritization.json v2026-11-27.8; every changelog version .1 to .8 implemented the same day. Eval: not labeled yet; Ryan will not label, rep call outcomes are the label set (Keenan builds the capture).

## Dashboard rows and status (2026-11-27)
- A volume and deal targets: hand size and daily cap **delegated to the Strategist 2026-11-28** ("Yes, delegate"); set at 25 per rep per loop (2.5 a day), cap 5 a day for both reps; dry run dryruns/cap-5-team. Target **approved 2026-11-28: 10 Project submissions a month per rep** ("deal" = terms issued by a capital partner; a Project submission = HubSpot record entering New Submission). No hand dealt until the cleanup is done (Ryan, 2026-11-28). Correction logged: row A first said the cap was 5 a day per rep; it is 5 for both.
- B cadence 4 in 10, 2 logged calls, re-queue after 14 quiet days: **approved provisionally 2026-11-28** (Ryan, relayed by the build session; entry in ryan-principles.md), pending the Scoreboard session's follow-up validation. Start date not set (2026-11-30 proposed). Carry forward with that status; a change from the validation becomes a new row with a dry run, never an edit to this one.
- B2 (added 2026-11-28 from outreach-benchmark-check.md): run the loop as a split test inside each hand (odd ranks loop, even ranks control), spacing 2 to 4 days, call exit condition 1 in 20 not 1 in 10 (Gong average connect 5.4%); cost of the control half 2.1 replies per hand of 25; test ends at about 460 builders. **Approved 2026-11-28** ("Yes, run the test"); arms for today in runs/2026-11-27/cadence-arms-draft.csv; start date not set. Never quote the 1.72x-over-blended lift against vendor figures; the comparable ratio is 2.4x (touch 1 to cumulative through 4+), inside the published 1.4x to 2.5x.
- C recency window 24 months, revisit trigger: proposed (keep), undecided.
- D book reset on the 90-day connected rule (rule locked by Ryan; date, Christopher Hubler's successor and pool owner open): proposed, undecided.
- E call logging from the next business day: proposed, undecided.
- Carried, not argued: hand sizes by level, the automatic clock, markets beyond Houston and Charlotte.

## Open questions put to Ryan, and answers
- 2026-11-27: who takes Christopher Hubler's 87 Engaged and 30 deal builders; the reset date; approve the cadence; volume as a hand of 25; recency revisit trigger. Cadence answered 2026-11-28 (approved for now, then approved as a split test, B2); the rest open, Ryan takes them one at a time (A, C, D, E).

## Things to remember about the tooling
- Jev `refute` defaults to "refuted" for thin supporting sources (8 of 10 findings refuted on 2026-11-27, including the four FOR findings). Shadow mode; 10 rows seeded in evals/refute-labels.csv.
- The 77% Capital Review per submission figure quoted in the build brief is in no file; do not use it.
- strategist_dryrun.py copies decisions-hubspot.csv and decisions-loan.csv into runs/<date>/dryruns/<label>/ and runs prioritize + build_call_list with --no-cache-update.

- Vocabulary (Ryan, 2026-11-28): say "Project submission" for a HubSpot record entering New Submission and "Projects to Capital Review"; say "deal" only after a capital partner issues terms, which is HubSpot stage LOI Issued (1158225589; Ryan, 2026-11-28). HubSpot object and stage names stay as they are.
- Conflict to raise with Ryan: the 2026-11-28 entry "No hands dealt yet" (recorded by another session) says hand sizes stay "recommended, not approved" and loop size is a dashboard row for Ryan; his earlier same-day "Yes, delegate" made hand size the Strategist's to set and report. Treated as: the Strategist sets the loop size (25) and approves allocations, reporting to Ryan; nothing is allocated before the cleanup.
- 2026-11-28, Ryan: Christopher Hubler's non-engaged builders -> blank owner; his engaged builders -> the cleanup of owned accounts (not a named rep). My "Ben takes them" recommendation withdrawn. Open: his never-engaged builders that have a deal; the StanleyMartin deal owner; the reset date.
- 2026-11-28, Ryan: a builder with a deal has engaged. For the cleanup, engaged = logged reply or meeting OR any builder deal OR lifecycle Engaged+. Correction: the 28-of-39 figure was a stale-export artifact; live query shows 2 of 30 deal builders with no logged reply. Do not use local exports for counts that go to Ryan without a live check.
- 2026-11-28 query: of Hubler's 354 Homebuilder-tagged companies, 89 engaged (to the cleanup), 265 to blank (runs/2026-11-28/hubler-blank-list.md). Non-Homebuilder Hubler companies not covered.
- 2026-11-28 expert-panel audit: #1 (loan instrument) settled by Ryan's construction-only choice, routed to Builder Prioritization; #2 (20 large builders) waits on Keenan restoring rows; #3 (role / sell-down) waits on an Elementix deed sample of 20 Houston rows; #14 (maturity flag) needs Ryan as a rule-3 change. Full panel review is now in the agent file.
- 2026-11-28 correction: I told Ryan "only ~9 of the 63 ranked builders are warm, because the old rule never moved them up". Wrong on two counts: it is 8 of 63 (3 ranked, 5 Next up; 1 more in Unverified stage, runs/2026-11-28/call-list.csv flag "known builder"), and the old rule did not keep warm builders off the list (it ranked them by the same score and only barred promotion). The low count reflects how few warm builders have a qualifying, matched project. Never state a cause without checking it.

## 2026-11-29 · Warm is not the same as a lending conversation
Reading the last replies of Ben's 17 Warm builders (HubSpot, read-only): only 15 had a real reply; 2 were auto-replies (Classica, Peachtree). Of the 15, six (Garman, McKee, RiverWILD, MTY, McKinley, DSLD) had talked only about Avenue One buying homes, BTR sales or equity, not lending. The warm definition (reply/meeting, any deal, lifecycle Engaged+) counts them; the call sheet must say what was discussed so the rep opens correctly. Candidate improvement for the log: an auto-reply must not mark a builder warm (needs the reply text, so it is a feed check, not a HubSpot field).

## 2026-11-29 · I presented a known finding as new, and the panel never saw it
Ryan asked why the expert panel missed that a builder loan records when the builder takes title to the lot. It was not missed by research: `research/stage-timing/findings.md` (2026-11-27) opens with exactly that, tested on 733 loans. I did not read our own research before running the panel today, the finding was never written into `expert-panel.md`, and the stage rule kept only a compressed number ("loan 3-7 months after the plat") without its cause (who owns the lots). I also overstated the gap: the same research says 72 of 103 2024 Mecklenburg plats were recorded by the builder itself, where the plat date is the right clock; the takedown date matters for the 31 of 103 recorded by a developer.
## 2026-11-29 (Sunday unattended run)
- Dashboard row F added: loop size 15 per rep rolling (Ryan's 2026-11-28 number), awaiting Ryan's tick; 15 slots = 21 new builders a month per rep = 1.4 Project submissions at 6.7 per 100; 107 slots needed for 10; +5 growth takes about 13 months (IMP-009). Split test about 11 months at 21 a month x 2 reps.
- Cleanup not finished: Homebuilder-tagged owned Ben 746, Michael 753, Hubler 346 (live 2026-11-29); Ron's 1,284 clears pending. Open question: does that file cover the whole cleanup-v2 return list (1,924)?
- Robuck Homes: HubSpot record is Raleigh NC, Call List project is Houston; same company not confirmed. Do not call it warm until Keenan confirms the filer.
- strategist_dryrun.py defaults to Houston,Charlotte; pass all five markets or Austin and Raleigh rows read "not on list".

## 2026-11-30 (Monday unattended cloud run)
- No allocation by the run: no rules/rough-approved.json. Reps hold launch call sheets (Ben 20, Mike 9; Loop day 1 = 2026-11-30); allocation meeting 10:00 the same day, picks to be pasted by Ryan. Launch-sheet builders and their day-1 check: runs/2026-11-30/launch-loop-touches.csv. From 2026-12-02 an unlogged day-1 call is two days late and goes on the Scoreboard flags with the rep's name.
- Cleanup unchanged: Homebuilder-tagged owned Ben 746, Michael 753, Hubler 346. 20 owner-blank lines (Ben 13, Mike 7) on Ron's list from the nine-quiet-months rule.
- Open question put to Ryan: which order the reps follow, the call-window trial (board) or the approved urgency score (Call List). My recommendation: the window order while the trial runs, read 2026-12-29.
- Scoreboard specialist hit its 40-turn limit after render; brief it to write the note and check before extra queries. rules/assumptions.md A20 still says 10 to 70 lots (needs a History line in an attended session).
- Gmail create_draft works in the cloud run (one draft, no recipient).

## 2026-12-01 (Tuesday unattended cloud run)
- The first Rough is Ryan's 19 picks (Ben 9, Mike 10; cadence-arms.csv in runs/2026-12-01, assigned 2026-11-30 16:07 ET). I count Loop day 1 as 2026-12-01; day 3 email 12-03; first clock ends 2026-12-21. No touch logged on any Rough builder at 06:15 ET on 12-01. From the 2026-12-03 run an unlogged day-1 call is two days late: Scoreboard flag with the rep's name.
- No rough-approved.json anywhere, so rough.py fills nothing and rep dashboards are not fed. Asked Ryan (dashboard row G) for the standing approval of the rolling refill; open slots Ben 6, Mike 5.
- Five Rough builders are not in HubSpot (JR Homes, Designer Construction, Rock Service Station, Durham Building Co, Build Raleigh). Weaver Homes matched to 56012774916 by the Call List although cadence-arms.csv says not in HubSpot; Massengill's record 30631757861 is named "Robert Massengill" (owner Hubler). On Ron's list.
- Caruso Homes / Copia Pines reads as a Beazer community (Outreach Prep web lookup): asked Ryan whether to hold as builder unverified.
- strategist_status.py --section overdue crashes when the Scoreboard has no cadence rows (1st of the month): run the sections one at a time.
- Cap retired: ranked list 5 -> 57. Builder Prioritization reused the 11-30 HubSpot exports; ask for a live re-export.

## 2026-12-16 (Wednesday unattended cloud run; no Agent tool in the session)
- Ran Builder Prioritization as scripts myself; every scripted HubSpot pull ran through pull_queue (30 queries, harvest reads a subagent's own transcript fine). The Scoreboard's hand-saved pulls did not run, so nothing published; both apps are built in runs/2026-12-16/launch/.
- Order that works without subagents: app-db reads -> pull_queue (company-match, lead-hubspot, rough-activity, scoreboard-deals) -> new_leads --emit -> lead_triage -> verify_queue --verdicts -> lead_triage -> load_approved -> leads -> prioritize -> match_hubspot -> build_call_list -> master_ranking -> rough.py -> pull_queue (history, board, my-projects) -> window_rank.py --date D --out D --today D -> refresh_today.py.
- load_approved.py "kept" rule reads the same day's radar-loaded.json: on a fresh folder copy yesterday's in first (filed in the improvements inbox). decisions-loan.csv key column is `key`, not the first column.
- Baseline today (scoreboard-deals pull): December 5 Project submissions (Ben 2, Mike 3), 4 entered Capital Review; 2026 cohort 97 submitted, 51 reached Capital Review (53%); Ben 24 of 41 (59%).
- Rough: Mike 16 of 25, Ben 15 of 25, 0 refill suggestions; the Pool is empty behind the HubSpot gate (D-035) and web-presence holds. Supply into the Rough is now the constraint alongside late Loop calls.
- Open with Ryan: run the HubSpot creates; pull back Ascot, Caruso, RiverWILD (Mike) and NEW HOME INC (Ben); Kinger owner (company Ben, deal Mike); Robuck owner blank (engaged with Ben Dec 15).
