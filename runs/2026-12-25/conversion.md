# Conversion read, 2026-12-25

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
| Michael Lipman | trailing 8 full weeks from 2026-10-26 | 231 (220 emails, 11 calls; E1, C1) | 48 (E2, C2, M1) | 20.8% (48 of 231) per touch | 15 (G2) | 7 (D5) | 3 (D6) | 3 of 7 (under 10, no rate) |
| Michael Lipman | month to date | 121 (109 emails, 12 calls) | None | not logged per touch | 8 (G2d) | 3 (D4) | 2 (D3) | 2 of 3 (under 10, no rate) |
| Ben Conte | trailing 8 full weeks from 2026-10-26 | 258 (222 emails, 36 calls; E1, C1) | 170 (E2, C2, M1) | 65.9% (170 of 258) per touch | 27 (G2) | 9 (D5) | 8 (D6) | 8 of 9 (under 10, no rate) |
| Ben Conte | month to date | 126 (83 emails, 43 calls) | None | not logged per touch | 20 (G2d) | 5 (D4) | 4 (D3) | 4 of 5 (under 10, no rate) |

Reply per touch is replies in the period over touches in the period (not per builder; a builder gets several touches). Capital Review per submission in a period compares deals that entered each stage in that period, not the same deals.

## Newly engaged builders per month (activity method; Ryan's rule 2026-11-27)

Source: scoreboard-engagement.json (`scripts/scoreboard_engagement.py`; queries RW, MW, RP, MP, EM). Newly engaged = first-ever incoming email or logged meeting, credited to the owner of that first activity.

| Rep | 2026-07 | 2026-08 | 2026-09 | 2026-10 | 2026-11 | 2026-12 | last 6 months |
|---|---|---|---|---|---|---|---|
| Ben Conte | 3 of 72 emailed | 1 of 15 emailed | 1 of 29 emailed | 0 of 20 emailed | 3 of 23 emailed | 2 of 33 emailed | 10 of 192 emailed, 5.2% (10 of 192) |
| Michael Lipman | 3 of 102 emailed | 0 of 21 emailed | 3 of 23 emailed | 0 of 19 emailed | 1 of 16 emailed | 4 of 41 emailed | 11 of 222 emailed, 5.0% (11 of 222) |
| Christopher Hubler | 2 of 45 emailed | 2 of 23 emailed | 1 of 20 emailed | 0 of 8 emailed | 0 of 0 emailed | 0 | 5 of 96 emailed, 5.2% (5 of 96) |
| Other owners | 7 | 2 | 0 | 0 | 1 | 2 | 12 |
| Team | 15 | 5 | 5 | 0 | 5 | 8 | 38 |

## By opener, channel, timing and builder stage

| Cut | Status | Why |
|---|---|---|
| Channel: email | measured above | every touch in HubSpot since 2026-10-14 is an email (E1, C1) |
| Channel: call | not logged | 0 outbound calls logged by either rep in the month to date (C1); the call reply rate cannot be measured until calls are logged |
| Channel: text | not logged | HubSpot has no text object; 0 calls carry the Texted disposition (C2) |
| Opener / hook version | not logged | no opener field on EMAIL; Outreach Prep's hooks.csv will carry the version per brief once briefs run, and HubSpot still cannot tie a reply to it |
| Timing (day, hour) | not logged | hs_timestamp exists on every email, but no reply can be tied to the touch it answers; a time-of-day cut needs the closed-loop fields |
| Builder stage at touch (plat / plan / building) | not logged | no filing field on COMPANY or on an activity; Keenan's closed-loop build adds county stage at first touch and filing date |
