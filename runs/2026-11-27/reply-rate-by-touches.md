# Reply rate by number of touches a builder received

Run date 2026-11-27. HubSpot only. Window: 2025-05-01 to the run date. Reps: Ben Conte (404745642),
Michael Lipman (81820750), Christopher Hubler (488628763, departed). Computed by `scripts/scoreboard_touches.py` from the raw
pulls in `runs/<date>/scoreboard-raw/touches/` and `engagement/`; queries in `reference/scoreboard-queries.md` ("Reply rate by touches").

## Blocked / flagged

- No file failed its row-count check. Email files: the per-builder sum runs 1 to 9% above HubSpot's un-grouped count, as expected, because an email on two builders is counted once per builder.
- The request asked for "the reply rate if every builder received 4 touches" to be read from the 4+ bucket. That bucket holds only builders
  that had NOT replied after three touches, so its rate understates. Both figures are shown and labelled: the bucket's rate as asked, and the
  cumulative rate (chance of a reply by the 4th-or-later touch, chaining the observed rate at each touch).
- Buckets under 30 builders are marked "(small)" and should not be trusted on their own.
- This is what happened, not an experiment: reps chose which builders to follow up, and follow-ups were often months apart, not a 10-day cadence.

## Rep x bucket

n = the rep's touches (sent emails + logged outbound calls) before the builder's first reply or logged meeting; all touches if it never replied.

| Rep | Touches | Builders | Replied or met | Submitted | Capital Review | Median days, first touch to reply |
|---|---|---|---|---|---|---|
| Ben Conte | 1 | 135 | 43.7% (59) | 5.9% (8) | 3.0% (4) | 0 |
| Ben Conte | 2 | 92 | 12.0% (11) | 1.1% (1) | 0.0% (0) | 19 |
| Ben Conte | 3 | 56 | 14.3% (8) | 3.6% (2) | 1.8% (1) | 90.5 |
| Ben Conte | 4+ | 114 | 19.3% (22) | 4.4% (5) | 0.9% (1) | 60.5 |
| Michael Lipman | 1 | 251 | 19.1% (48) | 2.4% (6) | 0.8% (2) | 0.5 |
| Michael Lipman | 2 | 85 | 10.6% (9) | 3.5% (3) | 1.2% (1) | 103 |
| Michael Lipman | 3 | 25 (small) | 8.0% (2) | 0.0% (0) | 0.0% (0) | 253.5 |
| Michael Lipman | 4+ | 10 (small) | 20.0% (2) | 0.0% (0) | 0.0% (0) | 288.0 |
| Christopher Hubler | 1 | 75 | 46.7% (35) | 10.7% (8) | 6.7% (5) | 1 |
| Christopher Hubler | 2 | 26 (small) | 23.1% (6) | 3.8% (1) | 3.8% (1) | 84.0 |
| Christopher Hubler | 3 | 2 (small) | 0.0% (0) | 0.0% (0) | 0.0% (0) | none |
| Christopher Hubler | 4+ | 0 (small) | none (0) | none (0) | none (0) | none |
| All three (pooled) | 1 | 461 | 30.8% (142) | 4.8% (22) | 2.4% (11) | 0.0 |
| All three (pooled) | 2 | 203 | 12.8% (26) | 2.5% (5) | 1.0% (2) | 62.5 |
| All three (pooled) | 3 | 83 | 12.0% (10) | 2.4% (2) | 1.2% (1) | 104.0 |
| All three (pooled) | 4+ | 124 | 19.4% (24) | 4.0% (5) | 0.8% (1) | 63.5 |

## Reply rate at each touch (the fair way to read it)

Of the builders that received at least k touches with no reply yet, the share that replied at touch k.

| Rep | Touch 1 | Touch 2 | Touch 3 | Touch 4 or later | Blended (all builders) | Cumulative by 4th-or-later touch |
|---|---|---|---|---|---|---|
| Ben Conte | 14.9% (59 of 397) | 4.2% (11 of 262) | 4.7% (8 of 170) | 19.3% (22 of 114) | 25.2% (100 of 397) | 37.3% |
| Michael Lipman | 12.9% (48 of 371) | 7.5% (9 of 120) | 5.7% (2 of 35) | 20.0% (2 of 10) (small) | 16.4% (61 of 371) | 39.3% |
| Christopher Hubler | 34.0% (35 of 103) | 21.4% (6 of 28) (small) | 0.0% (0 of 2) (small) | none (0 of 0) (small) | 39.8% (41 of 103) | 48.1% |
| All three (pooled) | 16.3% (142 of 871) | 6.3% (26 of 410) | 4.8% (10 of 207) | 19.4% (24 of 124) | 23.2% (202 of 871) | 39.8% |

## Follow-up

| Rep | Builders that did not reply to the first touch | Got a second touch | Never followed up | Same, builders first touched since 2026-08-29 |
|---|---|---|---|---|
| Ben Conte | 338 | 77.5% | 76 | 26.7% got a second touch (4 of 15) |
| Michael Lipman | 323 | 37.2% | 203 | 0.0% got a second touch (0 of 13) |
| Christopher Hubler | 68 | 41.2% | 40 | no builders |
| All three (pooled) | 729 | 56.2% | 319 | 14.3% got a second touch (4 of 28) |

The last-90-day groups are small and recent builders have had less time to be followed up.

## Derived numbers

| Rep | Reply rate if every builder got 4 touches: 4+ bucket, as asked | Same, cumulative method | Lift over blended (cumulative; bucket) | Submissions per engaged builder | Capital Review per submission | Builders a month for 10 submissions (cumulative; blended) | Builders a month for 10 Capital Review (cumulative) |
|---|---|---|---|---|---|---|---|
| Ben Conte | 19.3% on 114 builders | 37.3% | 1.48x; 0.77x | 16.0% (16 of 100) | 37.5% (6 of 16) | 168; 248 | 447 |
| Michael Lipman | 20.0% on 10 builders (small) | 39.3% | 2.4x; 1.22x | 14.8% (9 of 61) | 33.3% (3 of 9) | 172; 412 | 516 |
| Christopher Hubler | none on 0 builders (small) | 48.1% | 1.21x; none | 22.0% (9 of 41) | 66.7% (6 of 9) | 95; 114 | 142 |
| All three (pooled) | 19.4% on 124 builders | 39.8% | 1.72x; 0.84x | 16.8% (34 of 202) | 44.1% (15 of 34) | 150; 257 | 339 |

**Wording note (added 2026-11-28 at the Strategist's request):** do not quote the "1.72x over blended" ratio against vendor figures. It compares the chained rate with the observed overall rate, which is not what vendors measure. Quote the follow-up lift as **2.4x** (touch 1 at 16.3% to the cumulative rate of 39.8% through 4 or more touches), which sits inside the published 1.4x to 2.5x (`outreach-benchmark-check.md`). Through three touches the lift is 1.55x.

## Who is in and who is out

| Rep | Builders touched | Left out: had replied or met before May 2025 | Left out: replied or met before this rep's first touch | Measured |
|---|---|---|---|---|
| Ben Conte | 527 | 90 | 40 | 397 |
| Michael Lipman | 463 | 60 | 32 | 371 |
| Christopher Hubler | 208 | 73 | 32 | 103 |

So every number above is about builders that had never engaged when the rep first touched them. Builders already in a relationship
are left out, and they are where many deals come from, which is why submissions per 100 builders here are lower than a count over all builders.

## Method and limits

- Population: Homebuilder-tagged companies (`company_sub_type`) the rep sent an email to (status Sent) or logged an outbound call on.
- A touch is one logged email or call. Two logged the same day count as two; some calls and emails appear to be logged twice.
- Touches on the reply day are not counted unless the first touch was that same day (then n = 1), so n can be one low for some builders.
- Reply or meeting = the builder's first-ever incoming email or logged meeting with anyone; meeting outcome is blank in HubSpot, so a meeting is "logged", not "held".
- Submitted / Capital Review = the company has a Builder Deal Pipeline deal that entered that stage on or after the rep's first touch, any deal owner.
- Pooled rows count rep-builder pairs; a builder touched by two reps appears once per rep.
- Calls are barely logged after 2025, so later touches are almost all emails. Only touches by the named rep are counted; an earlier touch by another rep is not.
- Not verified: individual company ids in the raw pulls were hand-copied by Haiku subagents; every file's row count matches HubSpot's, and two builders
  (one of Ben's, one of Mike's) were re-checked touch by touch in HubSpot and matched (8 touches then a reply after 40 days; 5 touches then a reply after 308 days).

