# Conversion read, 2026-11-30

Touch -> reply -> Engaged -> submitted -> Capital Review, per rep. HubSpot only; every number names the file and query it came from (query SQL in `reference/scoreboard-queries.md`, raw results in `runs/<date>/scoreboard-raw/`). A rate is shown only when the denominator is 10 or more.

## Blocked / flagged

- Calls are not logged (Michael: none since 2026-09-21; Ben: 2 in the trailing 8 weeks, last 2026-10-14; scoreboard-data.json `last_call_logged`), so every touch below is an email and the call channel reads "not logged".
- Opener, timing of day and builder stage at touch are not in HubSpot: those cuts read "not logged" until Keenan's closed-loop fields ship (research/stage-timing/build-plan.md).
- Replies are incoming emails on sourcing-flagged companies plus connected calls and logged meetings (queries E2, C2, M1); the flag is stale (latest outreach-attempted date Michael 2026-08-06, Ben 2026-11-04; X3), so replies on newer builders can be missed.
- "Engaged" below is the lifecycle-stage entry (G2d) for the Scoreboard rows and the activity method (first-ever reply or meeting; scoreboard-engagement.json) for the monthly table; Ryan's rule (2026-11-27) is the activity method.
- reply-rate-by-touches.json is absent: the by-touches table is not shown; re-run once the Scoreboard session writes it.

## Funnel per rep

| Rep | Period | Touches (emails sent + calls) | Replies | Reply rate | Engaged entered | Submissions | Capital Review | CR per submission |
|---|---|---|---|---|---|---|---|---|
| Michael Lipman | trailing 8 full weeks from 2026-10-05 | 204 (204 emails, 0 calls; E1, C1) | 58 (E2, C2, M1) | 28.4% (58 of 204) per touch | 7 (G2) | 7 (D5) | 4 (D6) | 4 of 7 (under 10, no rate) |
| Michael Lipman | month to date | 83 (83 emails, 0 calls) | 16 | 19.3% (16 of 83) per touch | 6 (G2d) | 5 (D4) | 2 (D3) | 2 of 5 (under 10, no rate) |
| Ben Conte | trailing 8 full weeks from 2026-10-05 | 220 (218 emails, 2 calls; E1, C1) | 162 (E2, C2, M1) | 73.6% (162 of 220) per touch | 9 (G2) | 6 (D5) | 6 (D6) | 6 of 6 (under 10, no rate) |
| Ben Conte | month to date | 100 (100 emails, 0 calls) | 72 | 72.0% (72 of 100) per touch | 8 (G2d) | 1 (D4) | 1 (D3) | 1 of 1 (under 10, no rate) |

Reply per touch is replies in the period over touches in the period (not per builder; a builder gets several touches). Capital Review per submission in a period compares deals that entered each stage in that period, not the same deals.

## Newly engaged builders per month (activity method; Ryan's rule 2026-11-27)

Source: scoreboard-engagement.json (`scripts/scoreboard_engagement.py`; queries RW, MW, RP, MP, EM). Newly engaged = first-ever incoming email or logged meeting, credited to the owner of that first activity.

| Rep | 2026-06 | 2026-07 | 2026-08 | 2026-09 | 2026-10 | 2026-11 | last 6 months |
|---|---|---|---|---|---|---|---|
| Ben Conte | 9 of 131 emailed | 3 of 72 emailed | 1 of 15 emailed | 1 of 29 emailed | 0 of 20 emailed | 3 of 21 emailed | 17 of 288 emailed, 5.9% (17 of 288) |
| Michael Lipman | 4 of 84 emailed | 3 of 102 emailed | 0 of 21 emailed | 3 of 23 emailed | 0 of 19 emailed | 1 of 15 emailed | 11 of 264 emailed, 4.2% (11 of 264) |
| Christopher Hubler | 3 of 47 emailed | 2 of 45 emailed | 2 of 23 emailed | 1 of 20 emailed | 0 of 8 emailed | 0 of 0 emailed | 8 of 143 emailed, 5.6% (8 of 143) |
| Other owners | 6 | 7 | 2 | 0 | 0 | 1 | 16 |
| Team | 22 | 15 | 5 | 5 | 0 | 5 | 52 |

## By opener, channel, timing and builder stage

| Cut | Status | Why |
|---|---|---|
| Channel: email | measured above | every touch in HubSpot since 2026-10-14 is an email (E1, C1) |
| Channel: call | not logged | 0 outbound calls logged by either rep in the month to date (C1); the call reply rate cannot be measured until calls are logged |
| Channel: text | not logged | HubSpot has no text object; 0 calls carry the Texted disposition (C2) |
| Opener / hook version | not logged | no opener field on EMAIL; Outreach Prep's hooks.csv will carry the version per brief once briefs run, and HubSpot still cannot tie a reply to it |
| Timing (day, hour) | not logged | hs_timestamp exists on every email, but no reply can be tied to the touch it answers; a time-of-day cut needs the closed-loop fields |
| Builder stage at touch (plat / plan / building) | not logged | no filing field on COMPANY or on an activity; Keenan's closed-loop build adds county stage at first touch and filing date |
