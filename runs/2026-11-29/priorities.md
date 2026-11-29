# Priorities, 2026-11-29 (Sunday; unattended run)

## Blocked / flagged

- **Split test not started: cleanup of owned accounts first, loop size not yet approved.** No builders were allocated and no `cadence-arms.csv` was written.
- Connectors: HubSpot, Google Sheets, Elementix and Gmail all answered (Gmail was only listed, never written). Jev doctor ok (jev-1.14.0).
- This run was barred from writing to HubSpot, Gmail and Google files. So: no Gmail drafts for the briefs (files only), no rep dashboard push, and Ron's list is a file only.
- Rep dashboards not updated: allocation not approved.
- Skip Tracing on hold (Ryan, 2026-11-27): no contacts.
- Callbacks cannot be measured: HubSpot has no `callback_date` or `call_outcome` company property (Scoreboard CB1; Call List).
- Calls: 0 logged this month by either rep; the loop cannot be measured until calls are logged (`scoreboard.md`).
- Keenan's sheet is still the 24 Nov snapshot; live row counts unchanged today (2,930 and 1,494), so no new filings can be shown.
- HubSpot company and deal exports were reused from 2026-11-28 after live counts matched (Call List); owner edits since then do not feed ranking.
- Robuck Homes ranks #2 with its loan screen unsure (no Elementix entity found). Builder Prioritization's agent file says such a row goes to "Needs a person"; the rules file and `CLAUDE.md` say flag, not hold. The rules file was followed. The two texts need reconciling (build session).
- Briefs: 5 written as files (`briefs/`), no Gmail drafts. Contacts are HubSpot records only, unverified. McVaugh has no contact. Every comparable candidate is a deal later lost and is flagged in the brief. Windstone uses a neutral opener (hook unsure, Jev shadow). Three briefs were trimmed to under 200 words and a few trimmed lines were not re-read by the agent.
- Dashboard row F reuses external sources read on 2026-11-27; no new web research was run today.
- The header "recommended cadence, not approved" printed by `strategist_status.py` on the Overdue block is stale wording; the cadence was approved 2026-11-28.

## Strategist pass on today's Call List

Read against `ryan-principles.md` (2026-11-28: "A project worth calling about is the gate", "Warm engagement is the primary focus", "Remove the relationship weight") and the panel.

- **#2 Robuck Homes is the row Ryan will look at first.** It is a warm builder (4 - Engaged, a lost deal before) with a plan filed 55 days ago, 51 lots, and its HubSpot owner is Christopher Hubler, who has left. Under "a relationship gets an owner when a project appears, one at a time", this is the first such case. But the HubSpot record is a Raleigh NC company and the project is in Houston, with no entity tying them (Outreach Prep, today), so the match itself is in doubt. Filings-officer voice: settle the applicant name on the plan before treating it as warm. My recommendation is on the note below.
- **#1 GFO Home**: 10 of 11 lots carry Prosperity Bank lot loans from 2026-10-16. Lot loans are intel, not a drop (construction loans only), so it ranks; a rep should expect "we have a bank". CFO voice: lot loans do not fund the houses, agrees it ranks. CEO voice: he will take the call if it opens on the houses, not the lots.
- **#5 Windstone Crossing Inc** is listed "Building homes, 0 of 23 permitted" and its HubSpot match is unsure. Filings-officer voice: 0 permits means the stage label may be early; it strains nothing, but Ron should settle the match before a rep is given it.
- **#4 McVaugh Custom Homes** is not in HubSpot. It cannot be given to anyone until the company exists.
- The ranked table is 5 rows because the cap is 5 a day for the team. With nobody allocated, the cap only limits what is shown; the 58 Next up rows are the same builders as yesterday.
- Nothing I would change in the rules today.

## Ryan's note

**Split test not started: cleanup of owned accounts first, loop size not yet approved.**

Where each stands:
1. **Cleanup: started, not finished.** Done on 2026-11-28 through your access: Hubler's 9 deals and their companies to Ben, lenders to Gavin, 110 zero-effort companies to no owner. Still owned today, Homebuilder-tagged: Ben 746 (was 839), Michael 753 (was 756), Christopher Hubler 346 (was 354). Hubler has 0 open deals.
   Query, 2026-11-29: `SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE company_sub_type = 'Homebuilder' GROUP BY hubspot_owner_id`; deals: `SELECT hubspot_owner_id, COUNT(*) FROM DEAL WHERE hs_is_closed = 'false' AND hubspot_owner_id IN (...) GROUP BY hubspot_owner_id`.
2. **Loop size: 15 per rep, rolling.** You said 15 on 2026-11-28 and it is in the rules. Dashboard row F is my determination with the numbers; it needs one tick from you. It is the first allocation that is not approved, not the number.

What remains before the test can start:
- **Ron's owner clears.** 1,284 zero-effort companies still wait for Ron's import and bulk edit (`runs/2026-11-28/hubspot-writes/hubspot-import-remaining-1284.csv`). Nothing in the files says Ron has started. I do not know whether the wider cleanup list (1,924 to return, `runs/2026-11-28/cleanup-v2/`) is covered by that file or needs a second batch; I will check that against HubSpot once Ron reports.
- **Reset date.** You said "start now, ready for Monday". It will not be done by Monday 2026-11-30 unless Ron runs the import today.
- **Christopher Hubler's engaged builders.** Settled by your 2026-11-28 rule: no owner until a project appears. One has appeared (Robuck, below).
- **Ron's bulk method.** Written (import by Record ID, then bulk edit to no owner, with the rollback file). Waiting on Ron.
- **Row F tick, then the first allocation.** I approve the allocation, through you, once the checks after Ron's batch pass.

What moved: nothing was logged by either rep on 11-28 or 11-29. Month to date: 3 Projects to Capital Review (2 of the 3 are dated 11-01 and are now Lost/Dead or HOLD), 6 Project submissions (Michael 5, Ben 1), 3 Deals at LOI Issued. Calls logged this month: 0.

Who is overdue: nobody by the test (no 15-business-day window has closed; the first closes 2026-12-02). 41 builders are short of touches inside their window (Michael 17, Ben 24). Chasing is yours; I message no rep.

Decisions, in order (one at a time):
1. **Tick row F (15 per rep, rolling).** Recommend yes. Evidence: follow-up is the gap (319 of 729 non-repliers never got a second touch; 0 calls logged this month). Changes my mind: both reps log every call and hit 90% on time in the first 15 business days, then I raise it faster than 5.
2. **Who takes Robuck Homes, once it is confirmed as the same company.** Outreach Prep found today that the HubSpot Robuck Homes is a Raleigh NC company (3 Lost/Dead deals, all Raleigh, latest closed 2026-10-30; 11 meetings) while the plan on the Call List is in Houston, and no Elementix entity ties the two. So first Keenan confirms the applicant on the Harris County filing. If it is the same builder, recommend Ben (he took Hubler's deals). If it is not, the Houston filer is a cold builder and no owner is needed. Changes my mind: Michael holds the Raleigh relationship.
3. **Ask Ron to create `callback_date` and `call_outcome` on companies.** Recommend yes. Without them callbacks are unmeasured.

Today's deal: none. No rep is given a builder until the cleanup is finished and the allocation is approved.

Set under the delegation, reported not asked: size 15 per rep and cap 5 a day for the team are unchanged today.

### What moved since the previous run

Previous run: 2026-11-28.
- Call List: 0 builders new to the ranked list (none); 11 left it (Accent Homes, Ascot Homes, City Choice Homes, EHT OF TEXAS, Four Corners of Charlotte, HOMES BY DICKERSON INC, Hopper Communities, NEW HOME INC LLC, Newmark Homes, Risewell Homes, Stoneworks).

### Overdue (Scoreboard cadence table; recommended cadence, not approved)

Window 2026-11-09 to 2026-11-29; Michael Lipman: 25 builders touched, 0 meet 6 touches + 3 calls, 25 with no logged call; Ben Conte: 30 builders touched, 0 meet 6 touches + 3 calls, 30 with no logged call.
Two or more days late: **none** by the Scoreboard's test (no builder's 15-business-day window has closed yet; the earliest closes 2026-12-02).
Due now (touches short, inside the window): 41 builders (Michael Lipman: 17; Ben Conte: 24). Names in scoreboard.md, Cadence.

### Next touch for every ranked builder (approved cadence, Ryan 2026-11-28, Option A: 6 touches in 15 business days, 3 calls)

| # | Builder | Rep today | Last logged touch | Touch due | Note |
|---|---|---|---|---|---|
| 1 | GFO Home | Michael Lipman | 2026-11-24 | today (next touch of 6; window closes 2026-12-15) | inside a 15-business-day window |
| 2 | Robuck Homes | 488628763 | 2026-06-10 | today (touch 1 of a new loop) | last touch 2026-06-10, 172 days ago; quiet > 14 days, re-queued |
| 3 | GARMAN HOMES LLC | Ben Conte | 2026-04-16 | today (touch 1 of a new loop) | last touch 2026-04-16, 227 days ago; quiet > 14 days, re-queued |
| 4 | McVaugh Custom Homes | unassigned | none | today (touch 1 of 6) | no touch logged |
| 5 | Windstone Crossing Inc | unassigned | none | today (touch 1 of 6) | no touch logged |

Note: "Touch due: today" is what the loop would say if these builders were allocated. They are not.

## Per specialist: what to do differently tomorrow

**Builder Prioritization.** Keep the rules as they stand. Carry Robuck with its unsure flag until Keenan supplies the applicant entity on the Harris County plan filing. Re-check the live sheet's row counts each morning and pull a new snapshot the day they change. Label seeded loan decisions with the current method name (the agent file says v3, the seeded rows say v2).

**Scoreboard.** Keep pulling D7 and D8. Keep the split-test section reading "not started" until a `cadence-arms.csv` exists. Carry the unnamed company 60790990962 and the emails with no company as flags until Ron fixes them.

**Outreach Prep.** Briefs as files only until an attended run allows Gmail drafts. Do not address a brief to a rep before an allocation.

**Skip Tracing.** On hold.
