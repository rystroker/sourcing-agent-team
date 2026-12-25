---
name: scoreboard-queries-that-worked
description: HubSpot object types, property names and SQL quirks confirmed for the Scoreboard on 2026-11-27
metadata:
  type: reference
---

Full SQL, one per metric, is in `reference/scoreboard-queries.md` (the contract). The things that cost time to find:

- Object types: `CALL` (0-48), `EMAIL` (0-49, rerouted through ENGAGEMENT), `MEETING_EVENT` (0-47; plain MEETING is not a type here).
- `COUNT(hs_object_id)` returns a SUM of ids: use `COUNT(*)`. Max 2 GROUP BY dimensions (a third is silently dropped). Aggregate ORDER BY is ignored; no HAVING; results capped at 500 rows (footer says "Showing N of M").
- Association columns fan out (one email per contact and company; a deal with two companies shows twice). Dedupe row-level pulls on (activity id, company id); deal counts come from the plain aggregate.
- Calls: direction `INBOUND/OUTBOUND`, disposition ids (Connected `f240bbac-...`, Verified Contact `734d1a5e-...`, Texted `96643d3f-...`). Texts exist only as the Texted disposition.
- Emails: `hs_email_direction` `EMAIL` (outgoing) / `INCOMING_EMAIL`; status `SENT`/`BOUNCED`. Incoming emails on all companies are 5 to 40 times the ones on sourcing-flagged companies (`COMPANY.sourcing_pipeline_outreach_attempted_date IS NOT NULL`).
- Entered Engaged: `hs_v2_date_entered_salesqualifiedlead` (the custom `engaged_date` is empty for recent builders); `sourcing_pipeline_outreach_attempted_date` looks stale (latest 2026-08-06 for Michael, 2026-11-04 for Ben) and no company had `first_contacted_date` on or after 2026-11-23.
- Meeting outcome is blank on every row.
- Subagent pulls: Haiku copies rows by hand; always verify saved rows == footer count (a pull came back 2 rows short on 2026-11-27).

## Added 2026-11-29
- `query_crm_data` takes the param `sql` (not `query`); `tool_guidance` takes `toolNames`. Results come back inline only (no saved file), so raw TSVs are typed by script; verify rows == footer+1.
- Raw header names the builder expects differ from the tool's: D3 `New Submission entered`/`Capital Review entered`, D4 `Company entered Engaged`, D5/D6/G2 `week owner count`, G2d `day owner count`; rewrite line 3 of those files after saving.
- Pre-window sets (B2, B3, B5) are identical while WSTART is unchanged: re-query with `GROUP BY ... LIMIT 1` to read the footer total, compare to the old footer, and copy the old files. Ben's B2/B5 need V2/V5 re-run for the current candidate ids.
- Engagement raw: only add a new RW/MW chunk (last run date to run date+1); EM.csv for the current month via `LIMIT 1` footer totals.
- `callback_date` / `call_outcome` do not exist on COMPANY (HubSpot suggests `latest_call_outcome`, `hs_last_logged_call_date`): CB1 saved as `# error`.

## Added 2026-12-01 (no-subagent run, 20 turns)
- Fast path when WSTART is unchanged: `cp -r` yesterday's scoreboard-raw, then re-pull only rows from the last pulled day (the previous pull ran in the morning, so its last day was incomplete): E1/E2/M1/C1 by day, K1, B1, G2/G2d, D1/D2/D7 monthly, D3/D8 from the first of last month, G1, X1-X7.
- Empty ARM-* files must still carry a header line (Company [hs_object_id], Activity date ..., Call outcome ...) or the builder marks the pull incomplete.
- Ben's new-builder candidates need V2/V5 re-run for every window company absent from the pre-window sets (34 ids on 2026-12-01; all empty).
- `cadence_arm` company property still does not exist (HubSpot error); IN filter on COMPANY.hs_object_id works for EMAIL, CALL (positive control Sandcastle Homes).
- Cadence section showed "0 builders touched in the window" while B1 shows 2 new builders for Ben on 11-30: unexplained, check the builder's cadence_rows logic.

- 2026-12-02: a hand-assembled K1/K2 file MUST carry its header row (`Company name [name]\tActivity [hs_object_id]\tActivity date [hs_timestamp]\tCompany [hs_object_id]`); without it the builder skips every row and Cadence reads 0. Tail re-pull from 2026-11-30 works for E1/E2/E3/C1/C2/M1/D5/D6/G2/G2d. When a short B pre-window set leaves candidate new builders, add supplementary B3d/B5d rows from a direct query plus V2/V5 listing every remaining candidate. `callback_date`, `call_outcome`, `cadence_arm` still do not exist on COMPANY.

- 2026-12-03: fast path worked in about 12 turns: `cp -r` yesterday's raw dir, re-pull tails from the last day (E1/E2/C1/M1/K1/K2/B1/B4 from 2026-12-02; E3/C2 for the current week; G1, G2, G2d, X1-X7, D1-D8 live), merge by script. Also re-pull C3 for each rep (stale C3_ben made Cadence say 'last call 2026-10-14'). K2 files need their header row when the tail has rows. ARM pulls include rough-state company ids entered 2026-12-02 (City Choice, Northway, America Intownhomes). A new first-emailed company in the tail needs V2/V5 (JR Homes, empty). `callback_date`, `call_outcome`, `cadence_arm` still do not exist.

- 2026-12-04: ARM pulls need the Rough ids from rough-state.json slots; V2/V5 need every candidate id (Ben 37 incl. 31197305698) and a retry after a 502. Disposition ids: b2cf5968 = Left voicemail, 73a0d17f = No answer (2026-12-03 CSV had them swapped). Meeting tail pulls include future-dated rows. Deal stage can move LOI Issued to HOLD after entering (NovaCasa). Loop due day = entry + (n-1) business days. Engagement: add RWg/MWe (12-03 to 12-05) and update EM Dec. Turn limit hit: do notes+render earlier.

- 2026-12-09: fast path again (cp -r 12-07 raw, tails from 2026-12-04, merge by script). Pre-window B2/B3/B5 coverage check = one `GROUP BY COMPANY.hs_object_id ... LIMIT 1` footer per rep/object vs distinct ids in the files (+1 for Unassigned); files may hold more ids than HubSpot (safe). V2/V5 for any window company absent from the pre sets (Ben TSG Residential, TruForge; Mike Build Raleigh, TL Hardin). X7 is capped at 25 of 27 rows. Meeting tails reorder/shift (future-dated rows change); replace whole tail. callback_date, call_outcome, cadence_arm still absent. Calendar wins.json day = portal-formatted date; engagement-rate TE/TC for 12-08..12-09, Ben's 12-08 email went to a non-Homebuilder (empty TE_ben).

- 2026-12-10: fast path (cp -r 12-09 raw, tails from 12-07/08, merge script). X7 uncapped now (27 rows, two per-rep queries). Ben's M1 now shows a COMPLETED meeting outcome (first time). pull_queue --harvest works from the subagent transcript. Rough ids for ARM pulls = 29 old + rough-state extras (38). Typo risk: retyped ID lists in ARM queries; diff against the previous query line. Loop lateness: D1 call excluded when first attempt is email-only; Ascot call has no direction/company. callback_date, call_outcome, cadence_arm still absent.

2026-12-11: ARM-E id list in the 12-10 file omitted 62247088476 (the other ARM queries had it); added. Late-logged activity moves "yesterday" counts (Ben 12-10 calls 0 to 6 after the fact), so always re-pull tails from 3 days back. Loop lateness: scripts/loop.py assign() with K1/K2 touches; Day 3 CEO step is live:false.

- 2026-12-11 refresh (second pull same day): re-pulling B1/B4 in full (not only tails) caught B1_ben missing New Home Inc and a mistyped id (Beauxwright 21136363804 should be 61846631462; the typo sat in B1_ben and B3_ben). Always compare the live `LIMIT 1` footer total with distinct ids in B1/B4 files. ARM id list must be re-diffed against rough-state slots (two new ids 62356597011, 62356610688). Engagement: re-pull RWh/MWf from 12-09 to run date +1; EM December changes through the day.

- 2026-12-11 4th refresh (14:05 ET): cadence-arms.csv can change mid-day (Strategist added 13 rows at 14:04 ET): re-diff ARM id list against it (47 ids now). Deals with no company link are counted by D1/D2/D5/D6 aggregates but missing from D3/D4/D8 (COMPANY.* columns), so per-rep month-to-date submissions undercount (HDI_VCI_KNX, DalamarHomes_BorrowingBase). B1/B4 pulled with window 2026-10-05 in the files while WSTART is 2026-10-12: compare LIMIT 1 footers using the file's 10-05 window (85/74/14/4).

- 2026-12-14: fast path (cp -r 12-11 raw, tails from 2026-12-07, merge by script, ~20 turns). B1/B4 LIMIT 1 footers unchanged (74/85/4/14) and tail ids all already in sets, so no V2/V5. No 12-14 rough-state/cadence-arms yet: ARM id list reused (47), Loop lateness computed with scripts/loop.py from ARM-E/ARM-C vs 12-11 slots. Pull-queue --harvest works from the main session transcript. Wickenden deal dates reset to 12-11 (was HOLD 11-01): check D3 vs prior day.

- 2026-12-14 afternoon refresh: rough-state.json/cadence-arms.csv for the day can appear after the morning pull (written ~09:00 ET); re-diff the ARM id list against rough-state slots (4 ids added: Exeter 62356547696, SHAIL 62356544840, Speight 62356545637, Skyline 39089917359). B1/B4 LIMIT 1 footers moved for Michael (74 to 77, 4 to 5), so V2/V5 re-run for 3 new ids (empty). A call can carry an unknown disposition id (9d9162e7-6cf3-4944-bf63-4dff82258764). Michael's E1 day count can change during the run: spot-check total (`SELECT COUNT(*)` gives 'The total count is N').

- 2026-12-14 third refresh: merge-by-script helper (drop rows with date >= cutoff, append live rows, tag footer) works for E/C/M/K/ARM/G2d; D*/G1/G2/X are full replacements. ARM-E/C/R footers go stale after tail merges: rewrite 'Showing N of N' to the real row count. X7 is JSON from per-rep company queries: regenerate by hand (name, owner, engaged_date, notes_last_contacted date). Engagement EM for the current month changes through the day (Ben Dec 19 to 23).

- 2026-12-15 mid-day: a merge helper (drop rows with date >= cutoff, append live) fits E/C/M/K/D5/D6/G2; K1/K2 key on column 3. Rough-state "removed" slots carry company ids that are NOT arm ids (do not add to ARM lists). Calls/emails lateness flags: derive from rough-state.json slots[].plays (days_late>=2, live). Run out of turns once: write notes and render earlier.

- 2026-12-16: fast path ~45 turns. New Michael B1 ids found by diffing K1 tail company ids against B1 (3 ids from one bulk email 12-15: Southern Impression, JK Equities, The Cape Companies); V2 showed 2 of them had 18 earlier emails (they sit in his pre-window B3 sets), so only Cape is new. A `footer=` passed to a file writer must keep the '# footer:' prefix. C1 inbound rows need zero rows kept too. callback_date/call_outcome/cadence_arm still absent.

2026-12-21 (~15:45 ET): no hand copy needed. Query results are in the subagent transcript jsonl (~/.claude/projects/<proj>/<session>/subagents/agent-*.jsonl); a scratchpad script matched SQL to each raw file and wrote rows. Run query_crm_data in batches of 4 to 8 at most: 50 in parallel gave 'Unknown RPC service error'. Row-level ARM queries need COMPANY.name in the SELECT or they return JSON (25 rows, no company id). Pre-window B2/B3/B5: LIMIT 1 footer total is enough to confirm unchanged. X7 names come back HTML-escaped; blank name = '(no name)'.

- 2026-12-22: harvest from the own subagent jsonl (tool_use sql + tool_result results[].content; 'Dataset TSV:' or JSON records) then merge by SQL match; about 57 queries, batches of 6 to 14 all succeeded. X5 is `engaged_date IS NULL` alone (not combined with the outreach date condition). `replies` reads "not logged" for partial-week periods by design of disp_total in the builder.

- 2026-12-22 refresh: harvest script matched SQL to file by rules and merged tails in one pass (58 queries, 3 batches of about 20, none failed besides CB1).

- 2026-12-23: scoreboard-deals/submitted result is too big for the context (error message), but pull_queue --harvest still reads it. Calendar wins.json `day` must be ISO (the tool's formatted date is m/d/yy). Loop overdue: run loop.assign on loop-arm slots of the previous rough-state plus new K1/K2 rows.

- 2026-12-23: with about 50 queries in one batch roughly 10 failed with "Unknown RPC service error"; retry in batches of 3 to 5. E2 with a `>=` date can also return the prior day (timezone): filter rows by date when merging. A row-level DEAL pull can come back as JSON records without the company id (ARM-D).

- 2026-12-24: no pull_queue needed for deals/engagement-rate: run the SQL directly and write jsonl/TSV from the own subagent jsonl; the oversized "submitted" deal result is in a tool-results .txt file named in the error. ~60 queries in one batch all succeeded. Calendar wins.json day = tool's formatted date converted to ISO.

- 2026-12-25: about 60 queries in one batch all succeeded; one scratchpad harvest script (own subagent jsonl) merged tails, wrote deals jsonl, engagement-rate empties and calendar wins.json in one pass. Raw line 1 must hold bare SQL (bracket tags show up on the screen's Queries section): put run tags on the footer line only.

- 2026-12-25 refresh: tool results in the transcript are JSON-wrapped (`{"results":[{"content":...}]}`): decode before splitting TSV. A large batch had about 10 "Unknown RPC service error" failures; retry in batches of 5.

- 2026-12-25 second refresh (~17:55 ET): holiday; tail re-run from 12-21/23 plus full D/G/X compared by script against saved rows (no merge needed when only zero rows differ). Run date 2026-12-25, previous scoreboard 2026-12-24.
