# How builders should be given to reps: data, five expert views, recommendation

Run date 2026-11-27. Status: recommendation for Ryan. Nothing here is an approved rule, and nothing was changed in HubSpot.
Population: HubSpot companies tagged `company_sub_type = 'Homebuilder'` (4,310). "Engaged" = ever replied by email or had a logged
meeting. "Contacted" = HubSpot's `notes_last_contacted` is set. Queries are listed at the end.

## 1. What HubSpot shows

| | Ben Conte | Michael Lipman | Christopher Hubler (departed) | No owner |
|---|---|---|---|---|
| Builders owned | 839 | 756 | 354 | 2,317 |
| Never contacted by anyone | 169 (20%) | 199 (26%) | 139 (39%) | 1,236 (53%) |
| Contacted, never replied or met | 428 (51%) | 423 (56%) | 128 (36%) | not computed |
| Engaged at some point | 242 (29%) | 134 (18%) | 87 (25%) | 182 incl. other owners |
| Last contact more than 6 months ago | 366 | 285 | 152 | 1,066 |
| Contacted in the last 90 days | 70 (8%) | 52 (7%) | 20 (6%) | 4 |
| Replied at some point, but no contact in 90 days | 185 of 236 | 107 of 131 | not run | not run |
| 10+ logged contacts | 227 | 94 | 64 | 103 |
| 10+ logged contacts and never replied | 63 | 24 | not run | not run |
| Tier 1 prospects owned | 213 | 195 | 95 | 89 |
| Tier 1 contacted in the last 90 days | 21 | 21 | 8 | 0 |
| Tier 1 never contacted | 26 | 28 | 34 | 40 |
| Sitting at lifecycle Disqualified | 126 | 104 | 42 | 754 |
| Builders with at least one deal | 38 | 19 | 30 | 5 |
| Most builders emailed in one month | 131 | 105 | 64 | |
| Builders emailed per month, Aug to Oct 2026 | 21 | 21 | 17 | |

Reply rate by prospect tier, among contacted builders: Tier 1 32% (148 of 468), Tier 2 30% (67 of 220), Tier 3 24% (151 of 626),
no tier 21% (263 of 1,225).

What that means:
1. **Books are 6 to 40 times larger than a rep can work.** Ben owns 839 builders; his best month reached 131 and his recent months 21.
2. **Ownership is not coverage.** 8% of the three reps' 1,949 owned builders were contacted in the last 90 days. 507 have never been contacted.
3. **The best prospects are locked up and idle.** The three reps hold 503 of the 597 Tier 1 builders and touched 50 of them in 90 days.
4. **Warm builders are going cold.** About 80% of Ben's and Mike's builders that ever replied (292 of 367) have had no contact in 90 days.
5. **Effort is stuck on non-responders.** 87 builders across Ben and Mike have 10 or more logged contacts and no reply.
6. **Tier helps a little.** Tier 1 replies at 32% against 21 to 24% for Tier 3 and untiered, so tier alone should not decide who gets what.
7. **New hires would start with nothing.** 85% of Tier 1 is owned by two reps and one departed rep.

## 2. Five expert perspectives

| # | Who | What they say (paraphrased) | Source and how well verified |
|---|---|---|---|
| 1 | Tolithia Kornweibel, CRO, Gusto (with Jamie Edwards, GTM operations) | Replace territories and round robin with dynamic account assignment: each rep holds a small book (70 in their worked example) sized to what they produce; stalled accounts are pulled back automatically to a holding pool; do not over-assign. | SaaStr workshop write-up; page read. No outcome figures given. |
| 2 | Jason Lemkin, founder, SaaStr | Start with round robin, not territories. Put a time limit on every lead and reassign anything untouched to the newest rep. Route each rep the kinds of leads they convert best, and never give a rep more than they can process in a month. | Two SaaStr posts; pages read. His limits are for inbound leads (hours to two weeks). |
| 3 | Trish and Matt Bertuzzi, The Bridge Group | Size the load to capacity and plan for ramp. Their 2025 benchmark: new reps take 3.0 months to ramp and a leader runs 6.4 reps. Her book puts a ramped inbound rep at 200 to 300 leads a month. | 2025 Bridge Group report page read (351 companies). Book figure is from a community-added quote. An outbound figure of 100 to 200 accounts a month is attributed to her book by secondary sources only; not verified. |
| 4 | Dan Tyre, HubSpot | Run one contest at a time, aimed at one behaviour, with rules that fit in two sentences, standings updated daily or weekly on a live board, and prizes paid promptly. | HubSpot blog post, updated July 2025; page read. |
| 5 | Thomas Steenburgh (UVA Darden) and Michael Ahearne (University of Houston) | Reps fall into laggards, core performers and stars, and each needs a different incentive: multi-tier targets for the core, more frequent bonuses for laggards, no caps for stars. Teams with a "bench" of people ready to step in performed better. | Darden summary of their 2012 Harvard Business Review research; page read. The HBR article itself was not read. |

Supporting: Lily Youn (former SDR director, GTMnow, Dec 2022) lists the reasons a rep should be allowed to hand a builder back
(bad data, no fit, no contact, "not now", not interested) and says to review those reasons weekly because they are coaching signals.

Checked and dropped: Mark Roberge's team-based contest rules are widely quoted, but I could only find them in second-hand summaries
of his book, so I have not attributed them. I found nothing verifiable for Mark Kosoglow or Kevin Dorsey.

## 3. Recommendation (revised 2026-11-27 after Ryan's correction)

Ryan's model: the sales manager gives builders to reps. A rep gets no new builders until they finish a loop of follow-ups
on the ones they have, and gets more as their conversion improves. My earlier "earned ownership" framing was wrong for this
team and is withdrawn. The analysis below was re-run on that model.

### How builders have actually been handed out

| | Ben Conte | Michael Lipman | Christopher Hubler |
|---|---|---|---|
| Handed over on one day, 2026-10-08 | 295 | 238 | 0 |
| Of the October hand-over, contacted since 1 Oct | 8 of 297 | 10 of 242 | |
| Of the October hand-over, never contacted by anyone | 108 | 47 | |
| Handed over in January 2026 | 171 | 241 | 142 |
| Of the January hand-over, contacted since 1 Jan | 67 | 59 | 12 |
| Builders emailed per month, Aug to Oct 2026 | 21 | 21 | 17 |

Based on the current owner's assignment date in HubSpot (`hubspot_owner_assigneddate`), so earlier hand-overs that were later
reassigned are not visible. The October hand-over was about a year of work at the reps' recent pace, given in one day.

### Where each rep's builders stand against a 4-touch loop

| | Ben Conte | Michael Lipman |
|---|---|---|
| Given, never contacted | 169 | 199 |
| Loop started, not finished (1 to 3 logged contacts, no reply) | 226 | 295 |
| Loop finished, no reply (4 to 9 logged contacts) | 145 | 107 |
| Over-worked, no reply (10+ logged contacts) | 63 | 24 |
| Replied or met | 242 | 134 |

"Logged contacts" is HubSpot's `num_contacted_notes` (any logged call, email or meeting, by anyone), so it is a proxy for
the rep's own touches. Under a strict gate, neither rep would be due new builders today: Ben has 395 not started or
unfinished and Mike 494.

### How long a loop needs to be

Of the builders that replied, measured from the rep's first logged outreach to the first reply or meeting:
Ben (95 builders): 49% the same day, 68% within 7 days, 71% within 14, 76% within 30, 86% within 90.
Mike (45 builders): 56% the same day, 76% within 7, 78% within 14 and within 30, 84% within 90.
A two-week loop catches about three quarters of the replies that ever come; weeks three and four add 0 to 5 points. About
15% arrive more than 90 days later, which is the case for re-dealing a builder later instead of leaving it parked.
Caveats: all companies, not only Homebuilder-tagged; the high same-day share may include conversations that began by
phone or elsewhere and were logged only once the builder answered.

### Conversion history, for the ladder

Newly engaged builders divided by unique builders emailed, by quarter (sum of monthly counts, so repeat contacts with
already-engaged builders are in the denominator and the true rate on new builders is higher):
Ben: Q3 2025 9.2%, Q4 2025 14.8%, Q1 2026 10.2%, Q2 2026 7.7%, Q3 2026 4.3%.
Mike: Q3 2025 5.4%, Q4 2025 7.4%, Q1 2026 7.8%, Q2 2026 7.7%, Q3 2026 4.1%.
Chris: Q3 2025 13.1%, Q4 2025 7.8%, Q1 2026 6.5%, Q2 2026 5.4%, Q3 2026 5.7%.

### Decided by Ryan on 2026-11-27

- The manager deals; a completed loop is the gate; more builders as conversion improves.
- A limit on how many builders a rep works at once; reps give builders back to get more.
- Reset first: a rep keeps a builder only if they connected with it in the last 90 days; the rest return to the manager. Ben keeps 23 of 839, Mike 15 of 756; all 354 of Chris's return. Names in `reset-keep-list.md`; the reset date is on Ryan's to-do list (`TASKS.md`).
- "Last connected" means the builder's last reply, or the rep's last logged call where they spoke. An outgoing email, a
  voicemail and a no-answer call do not count. On that test (rep's own, Homebuilder-tagged): connected in the last 90 days,
  Ben 23 of 839 and Mike 15 of 756; in the last 6 months, Ben 50 and Mike 35.
- A give-back is allowed only with a finished, logged loop or a stated reason, and still counts in the rep's conversion.
- An automatic clock returns builders when a loop is not closed in time (length to be set).
Still open: one limit or separate limits for prospecting and engaged; the loop definition; the clock length; the hand sizes.

### Proposed design (items not listed above are not approved)

1. **The manager deals a hand; the rep works a loop.** A loop is the recommended cadence: 4 touches in 10 business days,
   at least 2 of them calls, each tied to the builder's own filing.
2. **The gate.** No new hand until every builder in the current one is closed: replied or met, disqualified with a reason,
   or all 4 touches logged in HubSpot. If it is not logged it did not happen, which also fixes the call-logging gap.
3. **What happens to a builder when the loop closes.** Replied or met: the rep keeps working it and it does not count
   against the next hand. No reply: it goes back to the manager's pool and can be dealt again after about 90 days, to the
   same or another rep. Disqualified: out, with the reason recorded.
4. **Hand size is the level, and conversion moves it.** Conversion = builders in the hand that replied or met by loop close,
   over the rep's last three loops. Provisional levels: 25 builders (start, and every new hire), 40 at 8%, 60 at 12%, 80 at 16%.
   That is 10, 16, 24 and 32 touches a day. On history Mike sits at level 1 to 2 and Ben at 2 to 3. Thresholds should be
   reset after two real loops, because history cannot give a clean per-hand rate.
5. **Reset before the new hires start.** Pull back everything not in an active loop: the never-contacted (Ben 169, Mike 199),
   the finished-no-reply and over-worked (Ben 208, Mike 131), and all of Chris's non-engaged builders. From the unfinished
   loops (Ben 226, Mike 295), each rep keeps the best 25 as a first hand and the rest return to the pool.
6. **Who deals, and by what.** The Call List already ranks builders by priority; the manager deals each hand from the top
   of it. Tier alone is a weak guide (32% reply for Tier 1 against 21 to 24% for Tier 3 and untiered).
7. **Scoreboard.** Per rep: level, loops closed on time, conversion over the last three loops, newly engaged builders, and
   builders waiting on a logged touch. One team contest at a time on one behaviour.

How the five experts map onto this: Gusto (hand size matched to what the rep produces; automatic pull-back), Lemkin (never
give a rep more than they can process; reassign what is untouched), Bridge Group (about 3 months to ramp, about 6 reps per
leader, so six reps need this running before the first start date), Tyre (one contest, one behaviour, daily standings),
Steenburgh and Ahearne (several target levels, no cap at the top, a bench ready to take returned builders).

Rough capacity, not a forecast, assuming "3x" means two active reps becoming six: at level 1, six reps work about 150
builders per loop, roughly 325 a month. At 8% that is about 26 newly engaged a month; at Ben's level (60 a loop, 12%)
it would be about 90. The team record is 50 (July 2025).

Not verified or not known: whether calls are made but not logged; how many reps "3x" means; a clean per-hand conversion
rate (needs the first real loops); whether the Homebuilder tag (4,310) should be replaced by the cleaned list (3,455).

## Queries (HubSpot connector, all on `company_sub_type = 'Homebuilder'`)

- Owned: `SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE company_sub_type = 'Homebuilder' GROUP BY hubspot_owner_id`
- Never contacted: add `AND notes_last_contacted IS NULL`. Stale: `AND notes_last_contacted < '2026-05-27'`. Last 90 days: `AND notes_last_contacted >= '2026-08-27'`.
- 10+ contacts: `AND num_contacted_notes >= 10`. Deals: `AND num_associated_deals >= 1`. Tier: group by `hubspot_owner_id, builder_prospect_tier`. Stage: group by `hubspot_owner_id, lifecyclestage`.
- Replied (count is the footer "Showing 1 of M"): `SELECT COMPANY.hs_object_id, COUNT(*) FROM EMAIL WHERE hs_email_direction = 'INCOMING_EMAIL' AND COMPANY.company_sub_type = 'Homebuilder' AND COMPANY.hubspot_owner_id = '{REP}' GROUP BY COMPANY.hs_object_id LIMIT 1`; add `AND COMPANY.notes_last_contacted < '2026-08-27'` for replied-but-cold, `AND COMPANY.num_contacted_notes >= 10` for heavy effort, `AND COMPANY.builder_prospect_tier = 'TIER1'` for tier.
- Hand-outs: `SELECT DATE_TRUNC(hubspot_owner_assigneddate, 'MONTH'), hubspot_owner_id, COUNT(*) FROM COMPANY WHERE company_sub_type = 'Homebuilder' AND hubspot_owner_id IN (...) GROUP BY ...` (use 'DAY' to find single-day batches); follow-through: add `AND hubspot_owner_assigneddate >= '2026-10-01' AND hubspot_owner_assigneddate < '2026-11-01' AND notes_last_contacted >= '2026-10-01'`.
- Loop status: `SELECT num_contacted_notes, hubspot_owner_id, COUNT(*) FROM COMPANY ... GROUP BY num_contacted_notes, hubspot_owner_id`; replied within a bucket: the Replied query with `AND COMPANY.num_contacted_notes >= 1 AND COMPANY.num_contacted_notes <= 3` (or 4 to 9).
- Time to reply: first outreach per company from `scoreboard-raw/B*_<rep>.tsv`, first reply from `scoreboard-engagement.json`.
- Last connected: replies = the Replied query with `AND hubspot_owner_id = '{REP}' AND hs_timestamp >= '{CUTOFF}'` (footer count); calls = `SELECT COMPANY.hs_object_id, hs_call_disposition, COUNT(*) FROM CALL WHERE hubspot_owner_id = '{REP}' AND COMPANY.hubspot_owner_id = '{REP}' AND COMPANY.company_sub_type = 'Homebuilder' AND hs_timestamp >= '{CUTOFF}' GROUP BY COMPANY.hs_object_id, hs_call_disposition`; remove the overlap by running the replies query with `COMPANY.hs_object_id IN (<call ids>)`.
- `associations.DEAL IS NOT NULL` is ignored in aggregate queries (it returned every company); use `num_associated_deals`.

## Sources

- https://www.saastr.com/high-velocity-techniques-to-maximize-sales-with-gusto/
- https://www.saastr.com/5-super-basic-tips-to-assigning-leads-to-your-first-sales-reps
- https://www.saastr.com/whats-the-most-efficient-way-to-allocate-inbound-leads
- https://www.bridgegroupinc.com/research/2025-sdr-models-metrics-report-the-bridge-group
- https://www.goodreads.com/quotes/8204986-one-inbound-sdr-can-typically-handle-about-two-hundred-to
- https://blog.hubspot.com/sales/run-effective-sales-contest
- https://news.darden.virginia.edu/2012/07/18/1-size-does-not-fit-all-when-motivating-sales-force/
- https://gtmnow.com/dynamic-book-management/
