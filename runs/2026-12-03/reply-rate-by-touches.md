# Reply rate by number of touches a builder received

Run date 2026-12-03. HubSpot only. Window: 2025-05-01 to the run date. Reps: Ben Conte (404745642),
Michael Lipman (81820750), Christopher Hubler (488628763, departed). Computed by `scripts/scoreboard_touches.py` from the raw
pulls in `runs/<date>/scoreboard-raw/touches/` and `engagement/`; queries in `reference/scoreboard-queries.md` ("Reply rate by touches").

## Blocked / flagged

- DS.tsv missing
- DC.tsv missing
- Ben Conte: no touch files
- Michael Lipman: no touch files
- Christopher Hubler: no touch files
- The request asked for "the reply rate if every builder received 4 touches" to be read from the 4+ bucket. That bucket holds only builders
  that had NOT replied after three touches, so its rate understates. Both figures are shown and labelled: the bucket's rate as asked, and the
  cumulative rate (chance of a reply by the 4th-or-later touch, chaining the observed rate at each touch).
- Buckets under 30 builders are marked "(small)" and should not be trusted on their own.
- This is what happened, not an experiment: reps chose which builders to follow up, and follow-ups were often months apart, not a 10-day cadence.

## Rep x bucket

n = the rep's touches (sent emails + logged outbound calls) before the builder's first reply or logged meeting; all touches if it never replied.

| Rep | Touches | Builders | Replied or met | Submitted | Capital Review | Median days, first touch to reply |
|---|---|---|---|---|---|---|
| Ben Conte | 1 | 0 (small) | none (0) | none (0) | none (0) | none |
| Ben Conte | 2 | 0 (small) | none (0) | none (0) | none (0) | none |
| Ben Conte | 3 | 0 (small) | none (0) | none (0) | none (0) | none |
| Ben Conte | 4+ | 0 (small) | none (0) | none (0) | none (0) | none |
| Michael Lipman | 1 | 0 (small) | none (0) | none (0) | none (0) | none |
| Michael Lipman | 2 | 0 (small) | none (0) | none (0) | none (0) | none |
| Michael Lipman | 3 | 0 (small) | none (0) | none (0) | none (0) | none |
| Michael Lipman | 4+ | 0 (small) | none (0) | none (0) | none (0) | none |
| Christopher Hubler | 1 | 0 (small) | none (0) | none (0) | none (0) | none |
| Christopher Hubler | 2 | 0 (small) | none (0) | none (0) | none (0) | none |
| Christopher Hubler | 3 | 0 (small) | none (0) | none (0) | none (0) | none |
| Christopher Hubler | 4+ | 0 (small) | none (0) | none (0) | none (0) | none |
| All three (pooled) | 1 | 0 (small) | none (0) | none (0) | none (0) | none |
| All three (pooled) | 2 | 0 (small) | none (0) | none (0) | none (0) | none |
| All three (pooled) | 3 | 0 (small) | none (0) | none (0) | none (0) | none |
| All three (pooled) | 4+ | 0 (small) | none (0) | none (0) | none (0) | none |

## Reply rate at each touch (the fair way to read it)

Of the builders that received at least k touches with no reply yet, the share that replied at touch k.

| Rep | Touch 1 | Touch 2 | Touch 3 | Touch 4 or later | Blended (all builders) | Cumulative by 4th-or-later touch |
|---|---|---|---|---|---|---|
| Ben Conte | none (0 of 0) (small) | none (0 of 0) (small) | none (0 of 0) (small) | none (0 of 0) (small) | none (0 of 0) | none |
| Michael Lipman | none (0 of 0) (small) | none (0 of 0) (small) | none (0 of 0) (small) | none (0 of 0) (small) | none (0 of 0) | none |
| Christopher Hubler | none (0 of 0) (small) | none (0 of 0) (small) | none (0 of 0) (small) | none (0 of 0) (small) | none (0 of 0) | none |
| All three (pooled) | none (0 of 0) (small) | none (0 of 0) (small) | none (0 of 0) (small) | none (0 of 0) (small) | none (0 of 0) | none |

## Follow-up

| Rep | Builders that did not reply to the first touch | Got a second touch | Never followed up | Same, builders first touched since 2026-08-29 |
|---|---|---|---|---|
| Ben Conte | 0 | none | 0 | no builders |
| Michael Lipman | 0 | none | 0 | no builders |
| Christopher Hubler | 0 | none | 0 | no builders |
| All three (pooled) | 0 | none | 0 | no builders |

The last-90-day groups are small and recent builders have had less time to be followed up.

## Derived numbers

| Rep | Reply rate if every builder got 4 touches: 4+ bucket, as asked | Same, cumulative method | Lift over blended (cumulative; bucket) | Submissions per engaged builder | Capital Review per submission | Builders a month for 10 submissions (cumulative; blended) | Builders a month for 10 Capital Review (cumulative) |
|---|---|---|---|---|---|---|---|
| Ben Conte | none on 0 builders (small) | none | none; none | none (0 of 0) | none (0 of 0) | none; none | none |
| Michael Lipman | none on 0 builders (small) | none | none; none | none (0 of 0) | none (0 of 0) | none; none | none |
| Christopher Hubler | none on 0 builders (small) | none | none; none | none (0 of 0) | none (0 of 0) | none; none | none |
| All three (pooled) | none on 0 builders (small) | none | none; none | none (0 of 0) | none (0 of 0) | none; none | none |

## Who is in and who is out

| Rep | Builders touched | Left out: had replied or met before May 2025 | Left out: replied or met before this rep's first touch | Measured |
|---|---|---|---|---|
| Ben Conte | 0 | 0 | 0 | 0 |
| Michael Lipman | 0 | 0 | 0 | 0 |
| Christopher Hubler | 0 | 0 | 0 | 0 |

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

