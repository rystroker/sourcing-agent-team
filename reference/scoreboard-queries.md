# Scoreboard queries (reproducibility contract)

Every number on `runs/<date>/scoreboard.md` carries a query ID from this file. Anyone can
paste the SQL into the HubSpot connector (`query_crm_data`, prefix
`mcp__45c57313-754c-4932-8827-be49a084e80e__`) and get the same number in under a minute.
Confirmed 2026-11-27. Raw results are saved as TSV in `runs/<date>/scoreboard-raw/<ID>.tsv`;
`scripts/scoreboard_build.py` turns them into `scoreboard-data.json`;
`scripts/scoreboard_render.py` turns that into the screen.

Placeholders: `{REP}` = `81820750` (Michael Lipman) or `404745642` (Ben Conte);
`{WSTART}` = Monday 8 full weeks before this week (2026-09-28 for the 2026-11-27 run);
`{CSTART}` = Monday two weeks back, the start of the cadence window for the Option A loop of 15 business days (Ryan, 2026-11-28; 2026-11-16 for a run on 2026-11-30; a holiday inside it is not subtracted). Before 2026-11-28 it was Monday of last week (10 business days).

## What HubSpot actually has (confirmed 2026-11-27)

| Thing | Object (typeId) | Properties confirmed |
|---|---|---|
| Logged calls | `CALL` (0-48) | `hs_call_direction` (INBOUND/OUTBOUND), `hs_call_status`, `hs_call_disposition` (Connected `f240bbac-87c9-4f6e-bf70-924b57d47db7`, Verified Contact `734d1a5e-3aee-47cf-97fc-d5abbaafb056`, Left voicemail `b2cf5968-551e-4856-9783-52b3da59a7d0`, No answer `73a0d17f-1163-4015-bdd5-ec830791da20`, Texted `96643d3f-e3ca-4ffb-803f-adbbfe5731fb`, Wrong number, Busy, Left live message, Voice message confirmed, Number not in service), `hs_timestamp`, `hubspot_owner_id`, company via `COMPANY.name` / `COMPANY.hs_object_id` |
| Logged emails | `EMAIL` (0-49), queried through ENGAGEMENT | `hs_email_direction` (`EMAIL` = outgoing, `INCOMING_EMAIL`, `FORWARDED_EMAIL`, `DRAFT_EMAIL`), `hs_email_status` (SENT, BOUNCED, FAILED, SCHEDULED, SENDING, DRAFT), `hs_timestamp`, `hubspot_owner_id`, company via `COMPANY.*`, contact via `CONTACT.email` |
| Logged meetings | `MEETING_EVENT` (0-47) | `hs_meeting_outcome` (SCHEDULED, COMPLETED, RESCHEDULED, NO_SHOW, CANCELED), `hs_timestamp`, `hs_meeting_start_time`, `hubspot_owner_id` |
| Deals | `DEAL`, pipeline `791216433` | `hs_v2_date_entered_1158225588` (New Submission), `hs_v2_date_entered_1322133851` (Capital Review), `dealstage`, `hubspot_owner_id`, `COMPANY.*` |
| Company status | `COMPANY` | `lifecyclestage`, `hs_v2_date_entered_salesqualifiedlead` (entered Engaged), `engagement_status`, `engaged_date`, `sourcing_pipeline_outreach_attempted_date`, `supply___sourcing__builders____need_outreach`, `lead_disposition`, `lead_disposition_detail`, `lead_quality`, `notes_last_contacted`, `num_contacted_notes`, `first_contacted_date`, `touches_this_week` / `touches_last_week` |

## HubSpot SQL behaviours that shape every query (all confirmed)

1. **`COUNT(hs_object_id)` is wrong** (it returns a SUM of record ids). Use `COUNT(*)`.
2. **At most 2 GROUP BY dimensions.** A third is silently dropped. Split queries instead.
3. **Aggregations match dates by day** and take `YYYY-MM-DD`. The day is the portal's day; row-level
   timestamps come back in UTC (`...Z`), so a late-evening ET touch can fall on the next UTC day.
4. **`ORDER BY <aggregate>` is ignored**; no `HAVING`. Result sets are capped at 500 rows; the footer
   says "Showing N of M". If M > 500 the pull must be split by date (every query below says how).
5. **EMAIL is not directly reportable**; HubSpot reroutes to ENGAGEMENT filtered to emails. With no
   association columns, counts are per email. **With `COMPANY.*` or `CONTACT.*` columns, an email
   appears once per associated contact and company (fan-out)**: counts per company can overstate.
   The same applies to deals associated with two companies. Row-level pulls (`hs_object_id`) are
   deduplicated in code on (activity id, company id).
6. `IN ('a','b')` works on owner ids. Cross-object WHERE (`COMPANY.prop IS NOT NULL`) works.
7. A company-grouped query with a null company returns a row named `Unassigned`; those are dropped.

## Definitions as measured

| Term | Measured as |
|---|---|
| Touch | OUTBOUND call (any disposition except `Texted`, which is shown separately) or email with `hs_email_direction = 'EMAIL'` and `hs_email_status = 'SENT'`, owner = rep. Bounced/failed excluded (E1 pulls status so bounces are visible). |
| Text | Not a HubSpot object. A call logged with disposition `Texted` is the only trace. Reported as "texts: not logged (N calls carry the Texted disposition)". |
| Reply | Incoming email (`INCOMING_EMAIL`) owned by the rep and associated to a company that has `sourcing_pipeline_outreach_attempted_date` set (E2), plus a call with disposition Connected or Verified Contact (C2), plus a meeting with outcome COMPLETED (M1). Incoming emails on companies outside the sourcing list are excluded: they are 5 to 40 times larger and are not builder replies. |
| New builder worked | A company whose earliest logged outbound touch by that rep (call or sent email, all history) falls in the period (B queries). Attribution is to the rep who made the touch. |
| Engaged (entered) | Company `hs_v2_date_entered_salesqualifiedlead` in the period, company owner = rep. |
| Project submission / Capital Review | Builder Deal Pipeline record (pipeline 791216433) with the New Submission or Capital Review stage-entry date in the period; owner = rep. HubSpot calls every such record a "deal"; the team says "Project" until terms are issued (Ryan, 2026-11-28). |
| Deal | A Builder Deal Pipeline record that entered LOI Issued (`hs_v2_date_entered_1158225589`): a capital partner (lender or Avenue One's own origination capital) has issued terms (Ryan, 2026-11-28). D7, D8. |

## Global queries (not per rep)

**D1: Projects delivered to the Capital Team by month** (records entering Capital Review)
```sql
SELECT DATE_TRUNC(hs_v2_date_entered_1322133851, 'MONTH'), COUNT(*) FROM DEAL
WHERE pipeline = '791216433' AND hs_v2_date_entered_1322133851 >= '2026-01-01'
GROUP BY DATE_TRUNC(hs_v2_date_entered_1322133851, 'MONTH')
```
**D2: Project submissions by month**
```sql
SELECT DATE_TRUNC(hs_v2_date_entered_1158225588, 'MONTH'), COUNT(*) FROM DEAL
WHERE pipeline = '791216433' AND hs_v2_date_entered_1158225588 >= '2026-01-01'
GROUP BY DATE_TRUNC(hs_v2_date_entered_1158225588, 'MONTH')
```
**D3: Capital Review deals this and last month (names, stage now, company, dates)**
```sql
SELECT hs_object_id, dealname, hubspot_owner_id, dealstage, hs_v2_date_entered_1322133851, hs_v2_date_entered_1158225588, COMPANY.name, COMPANY.lifecyclestage
FROM DEAL WHERE pipeline = '791216433' AND hs_v2_date_entered_1322133851 >= '{MONTH_START_LAST}'
```
**D4: Project submissions this month with the company's Engaged date (Engaged to Project submission)**
```sql
SELECT hs_object_id, dealname, hubspot_owner_id, dealstage, hs_v2_date_entered_1158225588, COMPANY.name, COMPANY.lifecyclestage, COMPANY.hs_v2_date_entered_salesqualifiedlead
FROM DEAL WHERE pipeline = '791216433' AND hs_v2_date_entered_1158225588 >= '{MONTH_START}'
```
(dedupe on deal id; a deal with two companies is one submission).
**D5: Project submissions per rep per week**
```sql
SELECT DATE_TRUNC(hs_v2_date_entered_1158225588, 'WEEK'), hubspot_owner_id, COUNT(*) FROM DEAL
WHERE pipeline = '791216433' AND hs_v2_date_entered_1158225588 >= '{WSTART}' AND hubspot_owner_id IN ('81820750', '404745642')
GROUP BY DATE_TRUNC(hs_v2_date_entered_1158225588, 'WEEK'), hubspot_owner_id
```
**D6: Capital Review per rep per week**: D5 with `1322133851`.
**D7: Deals (records entering LOI Issued) by month**
```sql
SELECT DATE_TRUNC(hs_v2_date_entered_1158225589, 'MONTH'), COUNT(*) FROM DEAL
WHERE pipeline = '791216433' AND hs_v2_date_entered_1158225589 >= '2026-01-01'
GROUP BY DATE_TRUNC(hs_v2_date_entered_1158225589, 'MONTH')
```
**D8: Deals entering LOI Issued since last month's first day (names, owner, stage now)**
```sql
SELECT hs_object_id, dealname, hubspot_owner_id, dealstage, hs_v2_date_entered_1158225589, COMPANY.name FROM DEAL
WHERE pipeline = '791216433' AND hs_v2_date_entered_1158225589 >= '{LAST_MONTH_START}'
```
(dedupe on deal id; a deal on two companies is one Deal. The Scoreboard shows this month's total from D7, per rep from D8 by deal owner. Checked 2026-11-28: October 6 and November 3, both matching the row list.)
**G1: Engaged right now, by company owner**
```sql
SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE lifecyclestage = 'salesqualifiedlead' GROUP BY hubspot_owner_id
```
**G2: companies that entered Engaged, per rep per week**
```sql
SELECT DATE_TRUNC(hs_v2_date_entered_salesqualifiedlead, 'WEEK'), hubspot_owner_id, COUNT(*) FROM COMPANY
WHERE hs_v2_date_entered_salesqualifiedlead >= '{WSTART}' AND hubspot_owner_id IN ('81820750', '404745642')
GROUP BY DATE_TRUNC(hs_v2_date_entered_salesqualifiedlead, 'WEEK'), hubspot_owner_id
```
**G2d: same by DAY for the last 10 days** (for the "yesterday" and "this month" columns): replace `'WEEK'` with `'DAY'`, `{WSTART}` with the first of the month or 10 days back, whichever is earlier.

## Cross-check queries (company status properties against logged activity)

**X1: outreach-attempted date set, but nothing logged on the company**
```sql
SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE sourcing_pipeline_outreach_attempted_date IS NOT NULL AND notes_last_contacted IS NULL AND hubspot_owner_id IN ('81820750', '404745642') GROUP BY hubspot_owner_id
```
**X2: outreach-attempted date set (total) per rep**
```sql
SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE sourcing_pipeline_outreach_attempted_date IS NOT NULL AND hubspot_owner_id IN ('81820750', '404745642') GROUP BY hubspot_owner_id
```
**X3: latest outreach-attempted date per rep** (is the property still being filled)
```sql
SELECT hubspot_owner_id, MAX(sourcing_pipeline_outreach_attempted_date) FROM COMPANY WHERE hubspot_owner_id IN ('81820750', '404745642') GROUP BY hubspot_owner_id
```
**X4: Engaged (lifecycle) with no outreach-attempted date**
```sql
SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE lifecyclestage = 'salesqualifiedlead' AND sourcing_pipeline_outreach_attempted_date IS NULL AND hubspot_owner_id IN ('81820750', '404745642') GROUP BY hubspot_owner_id
```
**X5: Engaged (lifecycle) with no `engaged_date`**: X4 with `engaged_date IS NULL`.
**X6: Engaged (lifecycle) with nothing logged** (`notes_last_contacted IS NULL`): X4 with that condition.
**X7: names for the flags (up to 15 per rep)**
```sql
SELECT name, hubspot_owner_id, lifecyclestage, sourcing_pipeline_outreach_attempted_date, engaged_date, notes_last_contacted FROM COMPANY
WHERE lifecyclestage = 'salesqualifiedlead' AND hubspot_owner_id = '{REP}' AND (sourcing_pipeline_outreach_attempted_date IS NULL OR notes_last_contacted IS NULL)
```
**X8: activity logged against the sourcing-flagged companies this month, by owner** (is the touch landing on the right company): see E3.

## Per-rep queries (run once for each rep; `{REP}` and `{WSTART}`)

**E1: sent/other outbound emails per day, by status**
```sql
SELECT DATE_TRUNC(hs_timestamp, 'DAY'), hs_email_status, COUNT(*) FROM EMAIL
WHERE hubspot_owner_id = '{REP}' AND hs_email_direction = 'EMAIL' AND hs_timestamp >= '{WSTART}'
GROUP BY DATE_TRUNC(hs_timestamp, 'DAY'), hs_email_status
```
**E2: replies: incoming emails on sourcing-flagged companies per day**
```sql
SELECT DATE_TRUNC(hs_timestamp, 'DAY'), COUNT(*) FROM EMAIL
WHERE hubspot_owner_id = '{REP}' AND hs_email_direction = 'INCOMING_EMAIL' AND hs_timestamp >= '{WSTART}'
  AND COMPANY.sourcing_pipeline_outreach_attempted_date IS NOT NULL
GROUP BY DATE_TRUNC(hs_timestamp, 'DAY')
```
(has association columns in the filter, so fan-out applies: an incoming email associated with two flagged
companies counts twice. Disclosed on the screen.)
**E3: incoming emails, all companies, per week (shows how much is not builder mail)**
```sql
SELECT DATE_TRUNC(hs_timestamp, 'WEEK'), COUNT(*) FROM EMAIL
WHERE hubspot_owner_id = '{REP}' AND hs_email_direction = 'INCOMING_EMAIL' AND hs_timestamp >= '{WSTART}'
GROUP BY DATE_TRUNC(hs_timestamp, 'WEEK')
```
**C1: calls per day, by direction**
```sql
SELECT DATE_TRUNC(hs_timestamp, 'DAY'), hs_call_direction, COUNT(*) FROM CALL
WHERE hubspot_owner_id = '{REP}' AND hs_timestamp >= '{WSTART}'
GROUP BY DATE_TRUNC(hs_timestamp, 'DAY'), hs_call_direction
```
**C2: calls per week, by disposition (outbound only)**
```sql
SELECT DATE_TRUNC(hs_timestamp, 'WEEK'), hs_call_disposition, COUNT(*) FROM CALL
WHERE hubspot_owner_id = '{REP}' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '{WSTART}'
GROUP BY DATE_TRUNC(hs_timestamp, 'WEEK'), hs_call_disposition
```
**C3: date of the rep's latest logged call (all time)**
```sql
SELECT hs_timestamp, hs_call_direction, hs_call_disposition, COMPANY.name FROM CALL WHERE hubspot_owner_id = '{REP}' ORDER BY hs_timestamp DESC LIMIT 3
```
**M1: meetings per day, by outcome**
```sql
SELECT DATE_TRUNC(hs_timestamp, 'DAY'), hs_meeting_outcome, COUNT(*) FROM MEETING_EVENT
WHERE hubspot_owner_id = '{REP}' AND hs_timestamp >= '{WSTART}'
GROUP BY DATE_TRUNC(hs_timestamp, 'DAY'), hs_meeting_outcome
```
(Meeting outcome is blank on every row seen, so "completed" cannot be measured; meetings are counted as logged.)

### New builders worked (first outbound touch by the rep)

A company is "new" in the window when it appears in the window set and in neither pre-window set.
Companies are grouped by id and name (2 dimensions). Rows named `Unassigned` (no company) are dropped.

**B1: companies with an outbound email in the window**
```sql
SELECT COMPANY.hs_object_id, COMPANY.name, MIN(hs_timestamp) FROM EMAIL
WHERE hubspot_owner_id = '{REP}' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '{WSTART}'
GROUP BY COMPANY.hs_object_id, COMPANY.name
```
**B2: companies with an outbound email before 2025-09-01** (same, `hs_timestamp < '2025-09-01'`)
**B3: companies with an outbound email from 2025-09-01 to before the window** (`hs_timestamp >= '2025-09-01' AND hs_timestamp < '{WSTART}'`)
**B4: companies with an outbound call in the window** (`CALL`, `hs_call_direction = 'OUTBOUND'`, `hs_timestamp >= '{WSTART}'`)
**B5: companies with an outbound call before the window** (same, `hs_timestamp < '{WSTART}'`)

Split B2/B3/B5 further by date if the footer says more than 500 rows. A "Showing 500 of M" footer
marks the file incomplete; the builder refuses to count new builders from an incomplete pre-window set
and the screen says "not logged (pre-window set capped)" instead of a number.

**B6: first outbound touch of the window companies, dated at day level**: B1 already carries MIN per company.
The first touch date of a new builder is the earlier of its B1 and B4 minimums.


**V2 / V5: direct verification when a pre-window set comes back short or capped**
A saved set with fewer rows than HubSpot's footer (a hand-copy slip) or a capped set cannot prove a company is new.
The builder then accepts the set only if `V2_<tag>.tsv` (emails) and/or `V5_<tag>.tsv` (calls) exist, list every
candidate new-builder id, and are empty. The candidates are the window companies absent from the pre-window sets.
```sql
SELECT COMPANY.hs_object_id, COMPANY.name, COUNT(*) FROM EMAIL
WHERE hubspot_owner_id = '{REP}' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp < '{WSTART}'
  AND COMPANY.hs_object_id IN ({CANDIDATE_IDS})
GROUP BY COMPANY.hs_object_id, COMPANY.name
```
(`V5`: same on `CALL` with `hs_call_direction = 'OUTBOUND'`.) Run a positive control with one id known to have a
touch; the `IN` filter works on associated ids (confirmed 2026-11-27). Empty means none of the candidates had an earlier touch.

### Cadence window (15 business days, Option A)

**K1: outbound emails, one row per email per company, since `{CSTART}`**
```sql
SELECT hs_object_id, hs_timestamp, COMPANY.hs_object_id, COMPANY.name FROM EMAIL
WHERE hubspot_owner_id = '{REP}' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT' AND hs_timestamp >= '{CSTART}'
```
(Split by date if the footer exceeds 500 rows; the pull files K1a, K1b, ... are concatenated.)

**CB1: callbacks per rep (added 2026-11-28; Ryan: a callback is a next touch due, not a rank change)** Property names are assumed
`callback_date` / `call_outcome` (config: `rules/prioritization.json` -> `hubspot.properties`). `{WEND}` = the Sunday of this week.
```sql
SELECT hs_object_id, name, hubspot_owner_id, callback_date, call_outcome FROM COMPANY
WHERE hubspot_owner_id = '{REP}' AND callback_date >= '{CSTART}' AND callback_date <= '{WEND}'
```
Saved as `CB1_mike.tsv` / `CB1_ben.tsv` (an empty result is saved with `# empty`; if HubSpot rejects the property, save `# error` and the
Scoreboard prints "Callbacks: not on record"). *Due this week* = callback date Monday to Sunday of this week. *Made* = a logged outbound call or sent email
by the rep on that company (K1/K2) on or after the callback date. *Missed* = callback date passed by 2+ business days with no such touch. Callbacks
dated before `{CSTART}` are outside this pull (K1/K2 only reach back that far); the Call List's "Callbacks due" section has no lower bound.
**K2: outbound calls since `{CSTART}`**
```sql
SELECT hs_object_id, hs_timestamp, hs_call_disposition, COMPANY.hs_object_id, COMPANY.name FROM CALL
WHERE hubspot_owner_id = '{REP}' AND hs_call_direction = 'OUTBOUND' AND hs_timestamp >= '{CSTART}'
```


## Split test: cadence loop vs control (Ryan approved 2026-11-28, dashboard row B2)

Arms come from `runs/<date>/cadence-arms.csv` (columns `date_assigned, rep, position_in_hand, call_list_rank, builder, key,
hubspot_company_id, arm, loop_terms, deal_status`; written by the Strategist; rows whose id is not numeric are left out and
counted; rows whose `deal_status` says proposed, pending or draft are not allocations and are skipped). Once Ron adds the `cadence_arm` company property, pull `ARM-prop` and the build prefers it. The build keeps each
builder's earliest assignment across all run folders up to the run date. `scripts/scoreboard_build.py` scores each arm
(`split_test` in `scoreboard-data.json`); `scoreboard_render.py` prints it under Cadence.

Loop arm: 4 touches in 10 business days, 2 to 4 days apart, at least 2 logged calls. Control: what the rep would have done,
logged the same way. Nothing is compared until both arms have 120 builders (the Scoreboard shows counts with "too early to
compare"); the difference is then shown with a two-sided two-proportion z test on "replied or met". Call exit condition: logged
calls connect below 1 in 20 (spoken = disposition Connected or Verified Contact; Gong's average connect rate is 5.4%); the
Scoreboard fires the flag only after 20 logged calls.

Pulls: row level (one row per activity per company, deduplicated on activity id, company id and date), saved as
`ARM-E*.tsv`, `ARM-C*.tsv`, `ARM-R*.tsv`, `ARM-M*.tsv`, `ARM-D*.tsv`; split any query by date or by company lists so each part is
under 500 rows, and check each file's row count against its footer. `{IDS}` = the arm builders' `hubspot_company_id` list;
`{FIRST}` = the earliest `date_assigned`.
```sql
-- ARM-E sent emails (any owner: a loop builder may be touched by a colleague)
SELECT hs_object_id, hs_timestamp, COMPANY.hs_object_id FROM EMAIL WHERE hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT'
  AND hs_timestamp >= '{FIRST}' AND COMPANY.hs_object_id IN ({IDS})
-- ARM-C outbound calls with outcome
SELECT hs_object_id, hs_timestamp, hs_call_disposition, COMPANY.hs_object_id FROM CALL WHERE hs_call_direction = 'OUTBOUND'
  AND hs_timestamp >= '{FIRST}' AND COMPANY.hs_object_id IN ({IDS})
-- ARM-R replies
SELECT hs_object_id, hs_timestamp, COMPANY.hs_object_id FROM EMAIL WHERE hs_email_direction = 'INCOMING_EMAIL'
  AND hs_timestamp >= '{FIRST}' AND COMPANY.hs_object_id IN ({IDS})
-- ARM-M meetings
SELECT hs_object_id, hs_timestamp, COMPANY.hs_object_id FROM MEETING_EVENT WHERE hs_timestamp >= '{FIRST}' AND COMPANY.hs_object_id IN ({IDS})
-- ARM-D deal submissions (any deal owner)
SELECT hs_object_id, hs_v2_date_entered_1158225588, COMPANY.hs_object_id FROM DEAL WHERE pipeline = '791216433'
  AND hs_v2_date_entered_1158225588 >= '{FIRST}' AND COMPANY.hs_object_id IN ({IDS})
-- ARM-prop (after Ron adds the property)
SELECT hs_object_id, cadence_arm FROM COMPANY WHERE cadence_arm IS NOT NULL
```
Confirm that `IN` on `COMPANY.hs_object_id` works for each object type before the first real pull (it did for EMAIL and CALL on
2026-11-27) and that `hs_timestamp` is returned for deals' date column under the column name the parser expects ("Date entered").

## Not available in HubSpot (so "not logged")

- Texts and WhatsApp: no object; only the `Texted` call disposition exists.
- Call connect status on emails and meeting outcome: meeting outcome is blank everywhere sampled.
- Anything that says "the reply came from the builder's contact" as opposed to any contact on the company.

## Newly engaged builders per rep per month (activity method; Ryan, 2026-11-27)

Replaces the lifecycle stage field for engagement history (the field shows 96 organic Engaged entries over
May 2025 to Oct 2026 against roughly 300 first replies, plus 440 entries stamped on five batch days).
Method, after the "Monthly Builder Funnel" artifact: population = `COMPANY.company_sub_type = 'Homebuilder'`
(4,310 companies; the artifact's cleaned list is 3,455); a builder is newly engaged in the month of its
first-ever incoming email or logged meeting, any rep, all history; credit goes to the owner of that first
activity; calls excluded. Raw files in `runs/<date>/scoreboard-raw/engagement/`; compute with
`python3 -I scripts/scoreboard_engagement.py --date <date>` (writes `runs/<date>/scoreboard-engagement.json`).

**RW (first reply in a date chunk, per builder and email owner)**: split by date so each part is under 500 rows
```sql
SELECT COMPANY.hs_object_id, hubspot_owner_id, MIN(hs_timestamp) FROM EMAIL
WHERE hs_email_direction = 'INCOMING_EMAIL' AND COMPANY.company_sub_type = 'Homebuilder'
  AND hs_timestamp >= '{CHUNK_START}' AND hs_timestamp < '{CHUNK_END}'
GROUP BY COMPANY.hs_object_id, hubspot_owner_id
```
**MW (first meeting in a date chunk)**: same on `MEETING_EVENT` without the direction filter; upper bound = run date + 1 (no future meetings).
**RP / MP (builders that replied / met before the window, 2025-05-01)**
```sql
SELECT COMPANY.hs_object_id, COUNT(*) FROM EMAIL
WHERE hs_email_direction = 'INCOMING_EMAIL' AND COMPANY.company_sub_type = 'Homebuilder' AND hs_timestamp < '2025-05-01'
GROUP BY COMPANY.hs_object_id
```
**EM (unique builders a rep emailed in a month)**: read M from the footer "Showing 1 of M total results" (no rows to copy)
```sql
SELECT COMPANY.hs_object_id, COUNT(*) FROM EMAIL
WHERE hubspot_owner_id = '{REP}' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT'
  AND COMPANY.company_sub_type = 'Homebuilder' AND hs_timestamp >= '{MONTH_START}' AND hs_timestamp < '{NEXT_MONTH_START}'
GROUP BY COMPANY.hs_object_id LIMIT 1
```
**Peak check (run for each rep's best month)**: the builders credited in that month, listed by id, must return
empty for incoming emails and for meetings before the month, and must show the rep as owner of the earliest activity in it:
```sql
SELECT COMPANY.hs_object_id, COMPANY.name, COUNT(*) FROM EMAIL
WHERE hs_email_direction = 'INCOMING_EMAIL' AND hs_timestamp < '{MONTH_START}' AND COMPANY.hs_object_id IN ({IDS})
GROUP BY COMPANY.hs_object_id, COMPANY.name
```
Checked 2026-11-27: Ben Conte 15 (Jul 2025), Christopher Hubler 10 (Jul 2025), Michael Lipman 7 (Apr 2026); all three exact.

## Reply rate by touches (per rep; added 2026-11-27)

Output: `runs/<date>/reply-rate-by-touches.md` and `.json`, computed by `python3 -I scripts/scoreboard_touches.py --date <date>`.
Raw files in `runs/<date>/scoreboard-raw/touches/`. Each file starts with `# query:`, `# footer:` and, for stage 1, `# total:`.
Window `{A}`..`{B}` = 2025-05-01 to the run date + 1; split a range by date if the footer shows a 500-row cap, then sum the counts
and take the earliest timestamp across parts.

**TE (rep's sent emails per builder: count and first timestamp)** — two aggregates in one query are allowed
```sql
SELECT COMPANY.hs_object_id, COUNT(*), MIN(hs_timestamp) FROM EMAIL
WHERE hubspot_owner_id = '{REP}' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT'
  AND COMPANY.company_sub_type = 'Homebuilder' AND hs_timestamp >= '{A}' AND hs_timestamp < '{B}'
GROUP BY COMPANY.hs_object_id
```
**TC (rep's outbound calls per builder)**: same on `CALL` with `hs_call_direction = 'OUTBOUND'` in place of the two email filters.
**Checksum for TE / TC**: the same FROM and WHERE with `SELECT COUNT(*)` and no GROUP BY; the tool answers "The total count is N".
The grouped sum equals N for calls and runs 1 to 9% above N for emails (an email on two builders is counted once per builder); a sum
below N, or more than 10% above, means a copy error.
**DS / DC (first New Submission / Capital Review date per builder, any deal owner)**
```sql
SELECT COMPANY.hs_object_id, COUNT(*), MIN(hs_v2_date_entered_1158225588) FROM DEAL
WHERE pipeline = '791216433' AND COMPANY.company_sub_type = 'Homebuilder' AND hs_v2_date_entered_1158225588 >= '2020-01-01'
GROUP BY COMPANY.hs_object_id
```
(`DC`: the same with `hs_v2_date_entered_1322133851`.)
**S2E / S2C (stage 2: one row per touch, only for builders that replied on a later day than the rep's first touch)**. The SQL is
generated by `scripts/scoreboard_touches.py --date <date> --stage2-sql` into `touches/sql/`, up to 40 builders per file:
```sql
SELECT hs_object_id, hs_timestamp, COMPANY.hs_object_id FROM EMAIL
WHERE hubspot_owner_id = '{REP}' AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT'
  AND COMPANY.hs_object_id IN ({IDS}) AND hs_timestamp >= '2025-05-01' AND hs_timestamp < '{DAY AFTER THE LAST REPLY IN THE FILE}'
```
A row-level SELECT returns TSV only when a `COMPANY.` column is selected; without one it returns JSON records.
First reply and first meeting per builder, and the builders that had engaged before the window, come from the "Newly engaged
builders" pulls above (`engagement/RW*, MW*, RP*, MP*`).

Reading the result: a bucket's reply rate is not the rate "if every builder got that many touches", because builders that replied
earlier have left. Use the per-touch table (replies at touch k over builders that received at least k touches with no reply yet)
and its cumulative figure.

## Cleanup snapshot (reset of the reps' books; added 2026-11-28)

Used by `scripts/cleanup_snapshot.py`, which turns these pulls into `runs/<date>/cleanup-ron-list.csv`, the rollback file
`cleanup-before-export.csv`, `cleanup-counts.md` and `cleanup-expected.json`. Plan: `runs/2026-11-28/cleanup-plan.md`; checks:
`runs/2026-11-28/cleanup-checks.md`. All pulls are read-only. Save each pull as TSV under `runs/<date>/cleanup-pulls/`.
Owners: ben `404745642`, mike `81820750`, chris `488628763`. Cutoff `{CUTOFF}` = the snapshot date minus 90 days (2026-08-30 for 2026-11-28).
The connector returns about 25 rows inline; for any row pull add `ORDER BY hs_object_id ASC LIMIT 500 OFFSET n`, page until a page
returns fewer than 500 rows, and convert the JSON file it saves by script (never retype rows).

**CL1 companies_{owner}.tsv: every company the owner has (all sub-types; this is also the rollback export)**
```sql
SELECT hs_object_id, name, hubspot_owner_id, company_sub_type, lifecyclestage, num_contacted_notes, notes_last_contacted,
  num_associated_deals, domain, lead_quality, state, hubspot_owner_assigneddate, createdate
FROM COMPANY WHERE hubspot_owner_id = '{OWNER}' ORDER BY hs_object_id ASC LIMIT 500 OFFSET {n}
```
**CL2 replies_{owner}.tsv: incoming email ever, per Homebuilder company of the owner**
```sql
SELECT COMPANY.hs_object_id, MAX(hs_timestamp), COUNT(*) FROM EMAIL WHERE hs_email_direction = 'INCOMING_EMAIL'
AND COMPANY.company_sub_type = 'Homebuilder' AND COMPANY.hubspot_owner_id = '{OWNER}' GROUP BY COMPANY.hs_object_id LIMIT 500
```
**CL3 meetings_{owner}.tsv:** the same on `MEETING_EVENT` without the direction filter.
**CL4 deals_{owner}.tsv**
```sql
SELECT hs_object_id, dealname, dealstage, hubspot_owner_id, createdate, COMPANY.hs_object_id, COMPANY.name FROM DEAL
WHERE pipeline = '791216433' AND COMPANY.hubspot_owner_id = '{OWNER}' AND COMPANY.company_sub_type = 'Homebuilder' LIMIT 500
```
**CL5 keepreplies_{ben|mike}.tsv: builder replies to the rep in the window (a reply to anyone else does not keep a builder)**
```sql
SELECT COMPANY.name, COMPANY.hs_object_id, MAX(hs_timestamp) FROM EMAIL WHERE hs_email_direction = 'INCOMING_EMAIL'
AND hubspot_owner_id = '{REP}' AND COMPANY.hubspot_owner_id = '{REP}' AND COMPANY.company_sub_type = 'Homebuilder'
AND hs_timestamp >= '{CUTOFF}' GROUP BY COMPANY.name, COMPANY.hs_object_id LIMIT 500
```
**CL6 keepcalls_{ben|mike}.tsv: spoken calls (Connected, Verified Contact) by the rep in the window**
```sql
SELECT COMPANY.name, COMPANY.hs_object_id, hs_call_disposition, MAX(hs_timestamp) FROM CALL WHERE hubspot_owner_id = '{REP}'
AND COMPANY.hubspot_owner_id = '{REP}' AND COMPANY.company_sub_type = 'Homebuilder' AND hs_timestamp >= '{CUTOFF}'
AND hs_call_disposition IN ('f240bbac-87c9-4f6e-bf70-924b57d47db7','734d1a5e-3aee-47cf-97fc-d5abbaafb056')
GROUP BY COMPANY.hs_object_id, hs_call_disposition LIMIT 500
```
**CL7 verification of the pulls (HubSpot's own totals)**: owned count `SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE
hubspot_owner_id IN (...) GROUP BY hubspot_owner_id`, Homebuilder owned with `AND company_sub_type = 'Homebuilder'`, `SUM(num_contacted_notes)`
by owner, unowned Homebuilder `SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE company_sub_type = 'Homebuilder' AND hubspot_owner_id IS NULL
GROUP BY hubspot_owner_id` (the row named "Unassigned"), and open deals by deal owner (`opendeals_by_owner.tsv`: `SELECT hubspot_owner_id,
dealstage, COUNT(*) FROM DEAL WHERE pipeline = '791216433' AND hubspot_owner_id IN (...) AND dealstage NOT IN ('1158225593','1158225664')
GROUP BY hubspot_owner_id, dealstage`).

## Calendar (Ryan, 2026-12-07; `scripts/pull_calendar.py`)
Effort per day reuses C1, E1, E2 and M1. Wins, last 10 business days (`{START}` = the first day shown):
```sql
SELECT hs_object_id, name, hubspot_owner_id, hs_v2_date_entered_salesqualifiedlead FROM COMPANY WHERE hs_v2_date_entered_salesqualifiedlead >= '{START}' AND hubspot_owner_id IN ('81820750', '404745642') LIMIT 200
SELECT hs_object_id, dealname, hubspot_owner_id, hs_v2_date_entered_1158225588 FROM DEAL WHERE pipeline = '791216433' AND hubspot_owner_id IN ('81820750', '404745642') AND hs_v2_date_entered_1158225588 >= '{START}' LIMIT 200
SELECT hs_object_id, dealname, hubspot_owner_id, hs_v2_date_entered_1322133851 FROM DEAL WHERE pipeline = '791216433' AND hubspot_owner_id IN ('81820750', '404745642') AND hs_v2_date_entered_1322133851 >= '{START}' LIMIT 200
```
