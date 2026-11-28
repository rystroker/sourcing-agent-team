# Runbook for Ron: cleanup v2 (owner field only)

For Ryan to forward to Ron. Plain English. Nothing here is applied yet; **Ron makes every HubSpot change** (Ryan, 2026-11-28: only Ron writes, on purpose, to avoid inverted changes). The Strategist runs read-only checks afterwards and changes nothing.
Snapshot: **2026-11-28 12:10 ET**. Rule (Ryan): no relationship is owned unless there is a specific deal or project identified. A rep keeps a company only if it has an open or HOLD deal in the Builder Deal Pipeline (not Funded - Closed, not Lost/Dead). Everything else goes to a blank owner.
**The only HubSpot change is the Company owner field.** Create no property. Do not change any other field. Previous owner and pool status stay in our files.

## The files (all in `runs/2026-11-28/`, same names on GitHub)
- `cleanup-v2/change-list.csv`: 1,949 rows, one per Homebuilder company owned by Ben, Mike or Chris. Read the `action_v2` column:
  - **RETURN_TO_POOL** (1,924): clear the Company owner. Nothing else.
  - **KEEP** (18: Ben 14, Mike 4): change nothing.
  - **NEEDS_OWNER_DEAL_SPECIFIC** (7, all Chris's): change nothing. Ryan decides these one at a time.
  Columns `previous_owner` and `pool_status` are for our records; do not enter them in HubSpot.
- `cleanup-before-export.csv`: 2,471 rows, every company the three own now (all types), with owner, owner assigned date, stage, last contacted, contact count. **The rollback file. Do not edit it.**
- `cleanup-v2/plan.md`: the reasoning and the lists. `cleanup-v2/checks.md`: what the Strategist checks afterwards (Ron does not run it).

## Ryan does first
1. Tells Ben and Mike (his own message) that their lists are fixed as of 12:10 ET Saturday, and that each keeps only builders with an open or HOLD deal (Ben 14, Mike 4). If it is long after 12:10, he asks the Strategist to re-run the snapshot first so the file matches.
2. Forwards this page and the two CSV files to Ron. Chris's 7 companies and 9 deals wait for his decision, one at a time; Ron's steps do not depend on them.

## Ron's steps, in this order
1. **Do not start a step you cannot finish.** The work is only the Company owner field on the RETURN_TO_POOL rows. If any step below does not behave as written, stop and tell Ryan.
2. **Test on five records first** (about 30 minutes). Company ids: 21136389433 (Academy Development, Ben), 35448373079 (ACG, Mike), 35656760394 (47 North Development, Chris), 21134898817 (13th Floor Homes, Ben), 33759721627 (Ascot Homes, Mike). Clear the **Company owner** on each (no owner, not a person). Check: the owner stays empty after 15 minutes (no workflow puts one back; look at workflows that trigger on a company with no owner), the record history shows the old owner, and nothing else on the record changed. If the owner cannot be cleared, **stop and tell Ryan**; do not use another person as owner.
3. **Apply the other 1,919 returns in batches** (estimate 1 to 2 hours, not measured). Preferred: in the Companies list, filter **Record ID is any of** the ids of one batch, select all, Edit, clear **Company owner**. One batch per previous owner (Ben, Mike, Chris), at most 500 records at a time (HubSpot's limit is not documented here; use smaller batches if it refuses). Fallback: import the CSV as an update to existing companies, matched on **Record ID**, mapping only Company owner, left blank; run the five-record test the same way first, because whether a blank owner clears the owner on import is not confirmed. Skip the five test ids (already done) and every KEEP and NEEDS_OWNER_DEAL_SPECIFIC row.
4. **Check after each batch, before the next one.** Filter the same ids: every one has an empty owner and the count equals the batch size. Open three records and confirm lifecycle stage and contact count match `cleanup-before-export.csv`. If anything differs, **stop, do not start the next batch**, roll that batch back (below) and tell Ryan.
5. **When all batches are done**, tell Ryan one line per batch (previous owner, how many, time). Then Companies filtered to Homebuilder with no owner should be **4,241** (2,317 before plus 1,924), and Ben, Mike and Chris should own **14, 4 and 7** Homebuilder companies. Do not change anything else.
6. **Not in this runbook:** Chris's 9 open deals and 7 companies (Ryan decides who owns each), any non-Homebuilder company, any new property. Google (19109070614) and Roofstock (9127659191) are returned like the rest; no retagging step.

## If something goes wrong
Stop. For the affected ids, take **Company owner** from `cleanup-before-export.csv` and put it back: re-import as an update to existing companies, matched on **Record ID**, mapping only Company owner (use the owner name column), or set it by hand for a small batch. The owner assigned date on rolled-back records will show the rollback day; the old date is in the file. Tell Ryan.

## After Ron (the Strategist, read-only)
Nine HubSpot checks in `cleanup-v2/checks.md`: Homebuilder owners (Ben 14, Mike 4, Chris 7), the pool total 4,241, the 18 keeps and 7 deal-specific unchanged, every returned id owner-empty, the owned counts (Ben 190, Mike 247, Chris 110), the Scoreboard Engaged-by-owner counts, Chris's 9 deals unchanged, the rollback file, nothing else changed. A mismatch stops the work and goes to Ryan.

## Timing (estimates, not measured)
Test 30 minutes, returns 1 to 2 hours, checks per batch included, final count 15 minutes: about half a day.
