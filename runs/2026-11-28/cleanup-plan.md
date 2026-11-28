# Cleanup plan: return the reps' unconnected builders to the manager

Run date 2026-11-28 (Saturday). Author: GTM Strategist. Status: **ready for Ron; nothing has been changed in HubSpot.**
Snapshot taken **2026-11-28 12:10 ET** from fresh HubSpot pulls; 90-day cutoff **2026-08-30** (connected on or after it).
Files, all in `runs/2026-11-28/`: `cleanup-ron-list.csv` (1,949 rows, the snapshot change list, not applied), `cleanup-before-export.csv` (2,471 rows, the rollback file),
`cleanup-ron-runbook.md` (one page for Ron, for Ryan to forward), `cleanup-checks.md` (the Sunday-evening checks), `cleanup-counts.md`, `cleanup-expected.json`.
Everything regenerates with `python3 -I scripts/cleanup_snapshot.py` from the pulls in `cleanup-pulls/` (queries CL1 to CL7 in `reference/scoreboard-queries.md`).
**Tell Ben and Mike at the snapshot moment: their lists are fixed as of 12:10 ET Saturday and calls logged after it do not bring a builder back.** If that is long after 12:10, re-run the snapshot first (about 10 minutes).

**Thread (Ryan, 2026-11-28):** this plan and its open decisions, including who owns Chris's 9 open deals, are owned by the child thread "Builder-book cleanup (Ron applies Sunday)", cloud session session_0126ACQhWs4rm7LEEUrNDHnB, reporting to the Strategist parent thread.

### Decided by Ryan (2026-11-27/28)
- **Start now.** Snapshot and prep Saturday 2026-11-28, Ron applies Sunday 2026-11-29, checks Sunday evening, ready for Monday 2026-11-30, the launch of the new sales effort (replaces the earlier Monday go date).
- **Returned builders get a blank owner** (no owner), with the Pool status and Previous owner properties.
- **Keep rule:** a rep keeps a builder only if, in the last 90 days, the builder replied to that rep or the rep logged a call where they spoke; everything else returns to the manager.
- **Connected** = the builder's reply or a logged call with outcome Connected or Verified Contact; outgoing email, voicemail and no-answer do not count.
- **Itani Development** stays with Ben while its two Clear to Close deals are open.
- **The 11 open deals with no connection** are treated as not live until each is decided or closed.
- **Christopher Hubler's builders (2026-11-28):** the ones that never engaged get a blank owner (not Ryan, not a rep). His engaged builders are not handed to a named rep; they go through the cleanup with Ben's and Mike's, so they return too, tagged `Warm: engaged before`. **Engaged for the cleanup = a logged reply or meeting, OR any Builder Deal Pipeline deal, OR lifecycle stage 4 (Engaged) or later** (a deal with no logged reply is a logging gap).
- **Only the Strategist approves an allocation, via Ryan;** no hand is dealt and no loop size is set in this cleanup.

### Still open (do not assume)
- **The owner of Chris's 9 open deals**, including StanleyMartin_Darlington_ATL: Ryan decides it in the block below ("Decision for Ryan"). Ryan's Chris rule does not cover deal owners.
- **Whether Chris's 7 builders with a live or HOLD deal and 17 with a reply or meeting in the last 90 days** should really return under the same rule; the file returns them and flags them (`OPEN_OR_HOLD_DEAL`, `CHRIS_REPLY_OR_MEETING_IN_90D`).
- **Whether the broader definition of engaged also applies to Ben's and Mike's books.** The script applies it to every book (it moves 6 of Ben's builders, with a deal or at Pipeline, into "engaged before, now cold"); Ryan's wording was about Chris's builders.
- **The loop size** (the Strategist sets it after the cleanup, on the dashboard).

### Decision for Ryan: who owns Chris's 9 open deals (Ryan decides here; fill in the last column)

Christopher Hubler has left and owns 9 Builder Deal Pipeline deals that are not closed or lost (HubSpot, 2026-11-28; query Q12 and
`SELECT hs_object_id, dealname, dealstage, amount, createdate, hs_v2_date_entered_current_stage, COMPANY.name FROM DEAL WHERE pipeline = '791216433' AND hubspot_owner_id = '488628763' AND dealstage NOT IN ('1158225593','1158225664')`, 17 rows because a deal on several companies repeats; 9 distinct deals).
A departed owner on a live deal needs a new deal owner on the same day the company owners change. Only the deal owner changes; the deal stage and
the company are untouched. Ron's runbook step 6 waits for this.

| Deal | HubSpot deal id | Stage (since) | Amount | Builder's owner today | Suggested | Ryan's choice |
|---|---|---|---|---|---|---|
| PiedmontResidential_Borrowing Base_ATL | 65355070586 | LOI Issued (2026-10-26) | $375,000 | Chris | Ben | |
| FarrellProperties_Aurora_BTV | 63027810440 | Capital Review (2026-09-29) | $500,000 | Chris | Ben | |
| Newcastle Homes_Borrowing Base_BHM | 64175470403 | Document Gathering (2026-11-09) | $500,000 | Chris | Ben | |
| StanleyMartin_Darlington_ATL | 61646341020 | Funded - Active (2026-07-01) | $53,920 | Ben (Stanley Martin) | Ben | |
| Brighton Communities_Pinnacle Phase 2_BOI | 43657404421 | HOLD (2026-07-01) | $79,664 | Chris | Ben | |
| BeachCompany_ParadiseIsland_CHS | 61640356409 | HOLD (2026-09-29) | $109,463 | Chris | Ben | |
| Southvale_Canton Hwy_ATL | 64986266737 | HOLD (2026-10-07) | $100,000 | Chris | Ben | |
| Ashton Gray_Ashton Bend_AUS | 63436461750 | HOLD (2026-10-25) | $130,000 | Chris | Ben | |
| HavennHomes_LocustGrove_ATL | 61916995991 | HOLD (2026-08-04) | $13,293 | Chris | Ben | |

**Recommendation: Ben for all nine.** He already corresponds with Chris's builders (36 of the 69 replies on Chris's builders that went to someone
other than Chris, Q11), he owns the most builders with deals (38, Q9), and he already owns Stanley Martin. The three moving deals (Piedmont, Farrell,
Newcastle, $1.375M together) are the ones where a gap in ownership costs the most. The five HOLD deals are also on the "decide or close" list in
`TASKS.md`; their owner can change now without deciding whether they stay open. Alternatives: split by market (not recommended: it adds a reason to
hand a deal to a rep with no relationship), or Ryan as owner of the HOLD deals until each is closed or decided.

- **The Pool status wording** (Returned / Warm: engaged before / Disqualified / Not a builder is my proposal; Ryan has not approved the labels).
Population: HubSpot companies with `company_sub_type = 'Homebuilder'` owned by Ben Conte (404745642), Michael Lipman (81820750) or Christopher Hubler (488628763).
Window: "connected" since 2026-08-30 (90 days before 2026-11-28). Every number below comes from HubSpot; the query is under it or in the Queries section at the end.

**Blocked / flagged**
- The 90-day window moves one day per day, so Ron applies the frozen snapshot file, not a live query; re-run the script if the reps are told long after 12:10 ET Saturday.
- Not on record: the date the new hires start; how many records HubSpot lets Ron bulk-edit at once on this account; whether a blank-owner CSV import clears an owner here (the runbook's five-record test finds out).
- Not measured: companies not tagged Homebuilder that the three own (Ben 176, Mike 243, Chris 103; Q2). They are outside this plan, except Chris's 103 which also need an owner (risk 6).

---

## 1. The keep rule and the refreshed keep lists

**Rule (Ryan, 2026-11-27/28, not reopened).** A rep keeps a builder only if, in the last 90 days, the builder replied to that rep (an incoming email on an email the rep owns) or the rep logged a call where they spoke (outcome Connected or Verified Contact). Outgoing emails, voicemails and no-answer calls do not count. A deal does not keep a builder. Exception: Itani Development stays with Ben while its two Clear to Close deals are open. Chris has left: all his builders come back, and, per Ryan (2026-11-28), none is handed to a named rep: his non-engaged builders get a blank owner and his engaged ones go through the same rule (Section 3).

**Refreshed 2026-11-28** (Q3 replies, Q4 calls): same lists as 2026-11-27, nothing moved.

| Rep | Owns (Q1) | Keeps | Returns | How the keep is made up |
|---|---|---|---|---|
| Ben Conte | 839 | **24** | **815** | 23 builders that replied to Ben since 2026-08-30 + Itani (exception) |
| Michael Lipman | 756 | **15** | **741** | 15 builders that replied to Mike (one, Flintrock, also a spoken call 2026-09-21) |
| Christopher Hubler | 354 | 0 | **354** | departed |
| **Total** | **1,949** | **39** | **1,910** | |

Names and company ids: `runs/2026-11-27/reset-keep-list.md` (unchanged) and the `KEEP` rows of the CSV. Ben logged no spoken call on his own builders in the window; Mike logged one (Q4).

Two Mike keeps are not builders: Google and Roofstock (CSV flag `FIX_TAG_NOT_A_BUILDER`; fix the tag, owner stays). Four more kept names look like capital firms, not builders (DLP Capital for Ben; Material Capital Partners, Sutton Capital, Edgehill Real Estate Capital for Mike), flagged `NAME_REVIEW_NOT_A_BUILDER` for Ron or Keenan to confirm; they are a name check only, not a finding.

The 11 open deals with no connection are treated as not live (TASKS.md second item): 8 builders return (Watermark, Oak and Willow, Kristopher Homes, Owais, Stiles, Skanda, Stanley Martin for Ben; HDI for Mike) and Itani stays. Q7.

## 2. What the 1,910 returned builders are

Each returned builder is in exactly one row (first match wins: Disqualified, then engaged, then logged-contact count). "Engaged" (Ryan, 2026-11-28) = an incoming email or logged meeting on the company, ever, from anyone (Q5, Q6), OR any Builder Deal Pipeline deal (Q7), OR lifecycle stage 4 (Engaged) or later (Q8); "contacts" = HubSpot `num_contacted_notes` (Q8, any logged call, email or meeting). Counts check out against the 2026-11-27 research (242, 134 and 87 builders replied or met at some time; Q5+Q6).

| Category | Ben | Mike | Chris | Total | What it means |
|---|---|---|---|---|---|
| Never contacted (0 contacts) | 118 | 155 | 118 | **391** | given and never touched |
| Started, unfinished (1 to 3), no reply | 185 | 265 | 84 | **534** | a loop that was never finished |
| Finished, no reply (4 to 9) | 119 | 85 | 24 | **228** | a full loop, nothing back |
| Over-worked, no reply (10+) | 53 | 22 | 1 | **76** | more effort than the cadence allows, nothing back |
| Engaged before, now cold | 214 | 110 | 85 | **409** | the valuable group; see below |
| Disqualified (lifecycle stage) | 126 | 104 | 42 | **272** | |
| **Returned** | **815** | **741** | **354** | **1,910** | |

Of the 409 engaged-before, Chris's 85 are included (Section 3). Ben's and Mike's 324 go back to the pool; 318 of them engaged by a reply or meeting, aged by their last reply or meeting (today minus date): 84 within 91 to 180 days, 87 within 181 to 365, 147 older than a year; the other 6 (Ben's) are engaged by a deal or by stage (Stiles, Skanda and four more). 35 of the 318 have a deal on record. Their HubSpot stage is not a guide: 222 sit at "Working", 34 at "Sales Ready", 25 at "Known" (only 34 are at Engaged, Pipeline or Customer). 23 of the 272 Disqualified builders also engaged before.

**How to handle the engaged-before 409 (324 from Ben and Mike, 85 from Chris; recommendation, not a rule change).** They are the best prospects in the pool (reply rate of cold builders is 23%; a builder that has replied once is warm). Leaving them undifferentiated would put them behind 395 never-contacted builders in the deal order by accident. Proposal:
1. Ron tags them on the way back (a "Pool status" value `Warm: engaged before`, plus the date of the last reply where there is one), so the Call List can read it. They are not a separate pool owner.
2. The Strategist puts one dashboard row to Ryan: dealt in their own lane, 91 to 180 day group first (84 builders), with the call opening on the earlier reply, scored by the existing urgency-first score (relationship is already a 0.10 component of it; I propose no weight change here). The older two groups wait for the loop-size result.
3. Nothing is dealt until Ryan approves the allocation (Section 5).

Overlays on the 1,910 (flags in the CSV; none changes the action): 72 names that look like non-builders (lenders, brokers, law, banks; a keyword check, includes some real builders such as Capital Homes, so Ron or Keenan confirms, not me); 6 builders share a website domain with another in the three books (duplicate check, `SHARED_DOMAIN_DUPLICATE_CHECK`; Keenan's builder-name join, not HubSpot, is the proper duplicate test); 25 have a deal in open or HOLD status; 17 of Ben's and Mike's returned builders had a reply or logged meeting in the last 90 days that was not a reply to their owner (Q11 shows who else received replies: Ryan, Gavin and others).

## 3. Christopher Hubler's book (Ryan's rules, 2026-11-28)

Ryan: "Hubler's non-engaged builders go to blank. His engaged builders need to be part of the clean up process", and a builder with a deal counts as engaged ("It doesn't make sense that never-engaged builders have a deal"). Engaged = a logged reply or meeting, or any Builder Deal Pipeline deal, or lifecycle stage 4 or later.
Chris owns 354 builders: 87 replied or met (Q5, Q6), 2 more have a deal and no reply (Q7), none more by stage; **89 engaged, 265 never engaged**. How the file applies it:
- **Never engaged (265): blank owner**, Pool status `Returned` (227) or `Disqualified` (38).
- **Engaged (89): through the cleanup with everyone else's.** The same keep rule applies: no rep connected with them (Chris has left), so all return, 85 tagged `Warm: engaged before` and 4 `Disqualified`. The earlier suggestion to name Ben and Mike for them is withdrawn. No builder goes to a named rep, and nothing is held.
- What the 89 are (Q5, Q6, Q7): 17 replied or met in the last 90 days, 19 between 91 and 180 days ago, 13 between 181 and 365, 38 more than a year ago, 2 with a deal and no logged reply. 74 deals on 30 builders: 51 Lost/Dead, 16 Funded - Closed, 3 HOLD, 4 moving (1 LOI Issued, 1 Underwriting, 1 Document Gathering, 1 Capital Review); 7 builders have a deal that is not closed or lost. Where they are: 20 Texas, 14 Georgia, 10 North Carolina, 8 Tennessee, 6 Florida, 14 no state on record.
- Replies on Chris's builders since 2026-08-30 went to Chris 209 times and to others 69 (Ben 36, Ryan 17, Gavin 15, Mike 1; Q11): Chris's own mail is now with a departed user, so the pool tag is the only trace of who replied. The 17 recent repliers and 7 live-deal builders return like the rest, flagged `CHRIS_REPLY_OR_MEETING_IN_90D` and `OPEN_OR_HOLD_DEAL` so Ryan can see them (an open item in the decided block).

**Chris is also the deal owner on 9 deals in the Builder Deal Pipeline that are not closed** (1 Capital Review, 1 LOI Issued, 1 Document Gathering, 1 Funded - Active, 5 HOLD; Q12). A departed owner on a live deal needs a new deal owner; Ryan's rule does not name one, so it is an open item and Ron's step 6 waits for it.

## 4. Execution for Ron Kolias (552148675)

Agents cannot write to HubSpot; this is the instruction set. Every change is the CSV, nothing else.

**What a returned builder's owner is: blank (no owner). Decided by Ryan 2026-11-28.**
- Why: 2,317 Homebuilder companies are already unowned (Q13); the returned ones join the same pool, so the Call List and any later hand read one pool. It adds no record to Ryan's name (1,910 would otherwise land on his "my companies" views and could trigger owner-assignment notifications), and it needs no extra HubSpot seat.
- What HubSpot allows (checked 2026-11-28; the official pages give no number for the bulk-edit limit, so treat both as to be tested): the records list can be bulk-edited to a new owner; clearing an owner is reported to work from the list view but a CSV import with a blank owner is reported to either clear it or to be refused, depending on who you ask (HubSpot community threads). Ron tests five records first.
- Alternatives considered and not chosen: Ryan as owner (floods his views), a pool user (costs a seat; none exists in the owner list I read).
- Because blank is anonymous, Ron adds two properties so the pool is not undifferentiated: `Pool status` (dropdown: Returned, Warm: engaged before, Disqualified, Not a builder; the labels are my wording, not yet approved) and `Previous owner` (text). HubSpot's property history also keeps the old owner, but a file is the rollback.

**The file.** `cleanup-ron-list.csv`, one row per company: `company_id, name, current_owner_id, current_owner, action, pool_status, previous_owner, category, reason, flags, lifecycle_stage, logged_contacts, last_reply_or_meeting, snapshot_at, cutoff_90d`.
Actions: `KEEP` 39 (no change) and `RETURN_TO_POOL` 1,910 (clear the owner; Pool status 1,229 Returned, 409 Warm: engaged before, 272 Disqualified).

**Order of steps and the exact instructions** are in `cleanup-ron-runbook.md` (create the two properties; five-record test; apply returns in batches by previous owner and Pool status, preferred by Record ID filter and bulk edit, fallback an import; the two non-builder tags; the 9 deal owners after Ryan names them).
**Rollback:** `cleanup-before-export.csv` (2,471 rows, verified against HubSpot's owned counts 1,015 / 999 / 457 and the contact-count sums 8,591 / 7,248 / 4,545): re-import matched on Record ID with only Company owner mapped; the owner-assigned date will show the rollback day, which is why the file carries the old one.
**Checks:** `cleanup-checks.md`, K1 to K8, run by the Strategist after Ron reports done: Homebuilder owners (Ben 24, Mike 15, Chris 0), pool 4,227, 39 keeps unchanged, every returned row owner-empty with a Pool status, owned counts, Scoreboard Engaged-by-owner, Chris's open deals, rollback file.

## 5. Date and sequence (weekend schedule, Ryan 2026-11-28)

| When | Who | What |
|---|---|---|
| **Sat 2026-11-28, done** | Strategist | Fresh pulls, snapshot stamped 12:10 ET, the Ron list, the rollback file, the runbook and the checks, left for the project's sync to commit |
| **Sat, now** | Ryan | Look at the 8 rows flagged `REPLY_OR_MEETING_LAST_14D`; tell Ben and Mike (his own message; the Strategist contacts no rep); forward the runbook and the three files to Ron; name the owner of Chris's 9 deals |
| **Sat evening or Sun morning** | Ryan, the Strategist | If the reps were told long after 12:10, the Strategist re-runs the snapshot first |
| **Sun 2026-11-29, morning** | Ron | Properties, five-record test, returns (runbook steps 1 to 5) |
| **Sun, midday** | Ron | The two tags; the 9 deals as soon as Ryan has named the owner |
| **Sun evening** | Strategist | The eight checks (`cleanup-checks.md`); the cleanup is closed when all pass, a mismatch goes to Ryan |
| **Mon 2026-11-30** | | Launch of the new sales effort |
| **After the cleanup, not before** | Strategist, then Ryan | The Strategist determines the loop size and puts it on the dashboard; only then does it approve an allocation, via Ryan. No hand is dealt and no loop size is set here; the cadence split test starts after that. |

The new hires' start date is not on record; the cleanup finishes before they start either way.

## 6. Risks and the one decision

**Risks**
1. **A rep loses a builder mid-conversation.** 25 of Ben's and Mike's returned builders were touched in the last 14 days with no reply yet (13 Ben, 12 Mike; 12 are 1 to 3-touch loops, 8 finished). 8 returned builders replied to someone in the last 14 days or have a meeting on the calendar: Rocklyn Homes and A&R Communities (Ben's), Asteris Lending (Mike's), and five of Chris's (Piedmont Residential, Havenn Homes, Lord Abbett, Growth Homes, Encore Finance, which has a meeting logged 2026-12-01). The rule returns them; Ryan can read the 8 before Ron starts (Sunday morning) (flag `REPLY_OR_MEETING_LAST_14D`). I do not hold them back by myself.
2. **Contact that was not with the owner.** 17 of Ben's and Mike's returned builders had a reply or logged meeting in the last 90 days that was not a reply to their owner (flag `REPLIED_TO_SOMEONE_ELSE_IN_90D`; the recipient per builder is not in the file). Under the rule they return; Watermark (replied to Daniele Colbertaldo, inactive) is the known case.
3. **Deals.** 8 returned builders have a parked or moving deal, and 7 of Chris's returned builders have a deal that is not closed or lost, 4 of them moving. Returning the company does not touch the deal; the deal owner stays until Ryan decides each one (TASKS.md).
4. **Gaming the snapshot.** A rep could log back-dated "Connected" calls to keep builders; hence the snapshot is fixed before the reps are told, and a call logged after 12:10 ET Saturday does not count.
5. **Other markets.** Returned builders are in all markets (Texas 222, North Carolina 179, Florida 177, California 134, Georgia 127, Tennessee 90, 356 with no state on record, Q8), well beyond the default market order. The pool is not market-filtered by this plan; the Call List does that.
6. **Chris's 103 companies that are not Homebuilder-tagged** (Q2) also have a departed owner and are not in this file. They need a decision (Ron or Ryan) separately.
7. **Counts that move.** Reply and call data are logged activity only; a spoken call never logged does not count (Ryan's rule). The Homebuilder tag includes non-builders (above), so "returned" overstates real builders by up to the 72 name-flagged ones.
8. **A mistake in bulk edit.** Covered by the before-export and the checks; the test on five records is the gate.

**The one decision Ryan must make next: who owns Chris's 9 open deals** (4 are moving: Newcastle Document Gathering, Farrell Capital Review, Piedmont LOI Issued, Stanley Martin Funded - Active). Recommended: Ben, who is already the rep corresponding on Chris's builders (36 of the 69 replies not to Chris, Q11), unless Gavin should own deals that reach terms. Ron's steps 1 to 5 do not wait for it; step 6 does.

---

## Queries (HubSpot connector, run 2026-11-28; `COUNT(*)`, at most two GROUP BY, 500-row cap)

- **Q1** owned: `SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE company_sub_type = 'Homebuilder' AND hubspot_owner_id IN ('404745642','81820750','488628763') GROUP BY hubspot_owner_id` → 839 / 756 / 354.
- **Q2** all owned (not only Homebuilder): same without the sub-type filter → 1,015 / 999 / 457 (so 176 / 243 / 103 not tagged Homebuilder). Unowned Homebuilder: `... WHERE company_sub_type = 'Homebuilder' AND hubspot_owner_id IS NULL GROUP BY hubspot_owner_id` → 2,317 (Q13).
- **Q3** replies to the rep in 90 days: `SELECT COMPANY.name, COMPANY.hs_object_id, MAX(hs_timestamp) FROM EMAIL WHERE hs_email_direction = 'INCOMING_EMAIL' AND hubspot_owner_id = '{REP}' AND COMPANY.hubspot_owner_id = '{REP}' AND COMPANY.company_sub_type = 'Homebuilder' AND hs_timestamp >= '2026-08-30' GROUP BY COMPANY.name, COMPANY.hs_object_id` → Ben 23 of 23, Mike 15 of 15 (footers).
- **Q4** spoken calls in 90 days: `SELECT COMPANY.name, COMPANY.hs_object_id, hs_call_disposition, MAX(hs_timestamp) FROM CALL WHERE hubspot_owner_id = '{REP}' AND COMPANY.hubspot_owner_id = '{REP}' AND COMPANY.company_sub_type = 'Homebuilder' AND hs_timestamp >= '2026-08-30' AND hs_call_disposition IN ('f240bbac-87c9-4f6e-bf70-924b57d47db7','734d1a5e-3aee-47cf-97fc-d5abbaafb056') GROUP BY COMPANY.hs_object_id, hs_call_disposition` → Ben none, Mike 1 (Flintrock, already a reply keep).
- **Q5** replied ever, per company: `SELECT COMPANY.hs_object_id, MAX(hs_timestamp), COUNT(*) FROM EMAIL WHERE hs_email_direction = 'INCOMING_EMAIL' AND COMPANY.company_sub_type = 'Homebuilder' AND COMPANY.hubspot_owner_id = '{OWNER}' GROUP BY COMPANY.hs_object_id` → Ben 236, Mike 131, Chris 86 rows (footers); saved `scratchpad/pull/replies_*.tsv`.
- **Q6** meetings ever, per company: same on `MEETING_EVENT` → Ben 114, Mike 56, Chris 54. Replied or met (union) = 242 / 134 / 87, the same as the 2026-11-27 research.
- **Q7** deals per owner's builders: `SELECT hs_object_id, dealname, dealstage, hubspot_owner_id, createdate, COMPANY.hs_object_id, COMPANY.name FROM DEAL WHERE pipeline = '791216433' AND COMPANY.hubspot_owner_id = '{OWNER}' AND COMPANY.company_sub_type = 'Homebuilder'` → Ben 62, Mike 31, Chris 74 deals (footers); builders with a deal 38 / 19 / 30.
- **Q8** roster: `SELECT hs_object_id, name, hubspot_owner_id, lifecyclestage, num_contacted_notes, notes_last_contacted, num_associated_deals, domain, lead_quality, state, hubspot_owner_assigneddate FROM COMPANY WHERE company_sub_type = 'Homebuilder' AND hubspot_owner_id = '{OWNER}' AND lifecyclestage IN (...)` in 7 pulls by lifecycle stage. Verified: 839 / 756 / 354 rows, all ids unique; sum of `num_contacted_notes` 7,560 / 4,303 / 3,303, equal to `SELECT hubspot_owner_id, SUM(num_contacted_notes), SUM(num_associated_deals) FROM COMPANY WHERE company_sub_type = 'Homebuilder' AND hubspot_owner_id IN (...) GROUP BY hubspot_owner_id`. Never contacted per owner (`notes_last_contacted IS NULL`): 169 / 199 / 139 for the whole book (122 / 155 / 118 after keeps, Disqualified and replied-or-met builders are taken out).
- **Q9** builders with a deal: `SUM(num_associated_deals)` as above = 62 / 31 / 74 deals; builders from Q7.
- **Q10** Chris's replies and states: Q5, Q6 and Q8 grouped in code.
- **Q11** who replied to Chris's builders: `SELECT COMPANY.hubspot_owner_id, hubspot_owner_id, COUNT(*) FROM EMAIL WHERE hs_email_direction = 'INCOMING_EMAIL' AND COMPANY.company_sub_type = 'Homebuilder' AND COMPANY.hubspot_owner_id IN ('404745642','81820750','488628763') AND hs_timestamp >= '2026-08-30' GROUP BY COMPANY.hubspot_owner_id, hubspot_owner_id` (21 rows).
- **Q12** deals still open with the departed owner: `SELECT hubspot_owner_id, dealstage, COUNT(*) FROM DEAL WHERE pipeline = '791216433' AND hubspot_owner_id IN ('488628763','404745642','81820750') AND dealstage NOT IN ('1158225593','1158225664') GROUP BY hubspot_owner_id, dealstage` → Chris 9 (CR 1, LOI 1, DocG 1, Funded-Active 1, HOLD 5); Ben 16 (HOLD 10); Mike 9 (HOLD 5).
- **Q13** unowned Homebuilder: see Q2.

Category counts, flags and CSV: computed from the saved Q5 to Q8 files (`scratchpad/work/analyze.py`, not in the repo). Method limits: "replied or met" counts an incoming email on the company from any sender and a logged meeting (HubSpot has no meeting outcome; a scheduled meeting counts as met); 355 companies in the three books had a Connected or Verified Contact call at some time (`SELECT COMPANY.hs_object_id, MAX(hs_timestamp), COUNT(*) FROM CALL ... GROUP BY COMPANY.hs_object_id`); that history is not in the categories, so a builder spoken to long ago and never replying shows in a contact-count row, not the cold-replied row.
