# Conversion read, 2026-12-18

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
| Michael Lipman | trailing 8 full weeks from 2026-10-19 | 221 (217 emails, 4 calls; E1, C1) | 57 (E2, C2, M1) | 25.8% (57 of 221) per touch | 10 (G2) | 6 (D5) | 3 (D6) | 3 of 6 (under 10, no rate) |
| Michael Lipman | month to date | 106 (95 emails, 11 calls) | None | not logged per touch | 7 (G2d) | 3 (D4) | 2 (D3) | 2 of 3 (under 10, no rate) |
| Ben Conte | trailing 8 full weeks from 2026-10-19 | 250 (232 emails, 18 calls; E1, C1) | 136 (E2, C2, M1) | 54.4% (136 of 250) per touch | 23 (G2) | 8 (D5) | 6 (D6) | 6 of 8 (under 10, no rate) |
| Ben Conte | month to date | 108 (72 emails, 36 calls) | None | not logged per touch | 18 (G2d) | 4 (D4) | 4 (D3) | 4 of 4 (under 10, no rate) |

Reply per touch is replies in the period over touches in the period (not per builder; a builder gets several touches). Capital Review per submission in a period compares deals that entered each stage in that period, not the same deals.

## Newly engaged builders per month (activity method; Ryan's rule 2026-11-27)

Source: scoreboard-engagement.json (`scripts/scoreboard_engagement.py`; queries RW, MW, RP, MP, EM). Newly engaged = first-ever incoming email or logged meeting, credited to the owner of that first activity.

| Rep | 2026-07 | 2026-08 | 2026-09 | 2026-10 | 2026-11 | 2026-12 | last 6 months |
|---|---|---|---|---|---|---|---|
| Ben Conte | 3 of 72 emailed | 1 of 15 emailed | 1 of 29 emailed | 0 of 20 emailed | 3 of 23 emailed | 1 of 32 emailed | 9 of 191 emailed, 4.7% (9 of 191) |
| Michael Lipman | 3 of 102 emailed | 0 of 21 emailed | 3 of 23 emailed | 0 of 19 emailed | 1 of 16 emailed | 4 of 38 emailed | 11 of 219 emailed, 5.0% (11 of 219) |
| Christopher Hubler | 2 of 45 emailed | 2 of 23 emailed | 1 of 20 emailed | 0 of 8 emailed | 0 of 0 emailed | 0 | 5 of 96 emailed, 5.2% (5 of 96) |
| Other owners | 7 | 2 | 0 | 0 | 1 | 1 | 11 |
| Team | 15 | 5 | 5 | 0 | 5 | 6 | 36 |

## By opener, channel, timing and builder stage

| Cut | Status | Why |
|---|---|---|
| Channel: email | measured above | every touch in HubSpot since 2026-10-14 is an email (E1, C1) |
| Channel: call | not logged | 0 outbound calls logged by either rep in the month to date (C1); the call reply rate cannot be measured until calls are logged |
| Channel: text | not logged | HubSpot has no text object; 0 calls carry the Texted disposition (C2) |
| Opener / hook version | not logged | no opener field on EMAIL; Outreach Prep's hooks.csv will carry the version per brief once briefs run, and HubSpot still cannot tie a reply to it |
| Timing (day, hour) | not logged | hs_timestamp exists on every email, but no reply can be tied to the touch it answers; a time-of-day cut needs the closed-loop fields |
| Builder stage at touch (plat / plan / building) | not logged | no filing field on COMPANY or on an activity; Keenan's closed-loop build adds county stage at first touch and filing date |
