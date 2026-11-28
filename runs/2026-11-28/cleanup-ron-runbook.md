# Runbook for Ron: return the reps' unconnected builders (Sunday 2026-11-29)

For Ryan to forward to Ron. Plain English. Nothing here is applied yet; Ron makes every HubSpot change.
Snapshot: **2026-11-28 12:10 ET**. Rule: a rep keeps a builder only if, on or after **2026-08-30** (90 days), the builder replied to that rep or the rep logged a call where they spoke. Everything else leaves the rep.

## What each file is (all in `runs/2026-11-28/`, same names in GitHub)
- `cleanup-ron-list.csv`: 1,949 rows, one per Homebuilder company owned by Ben, Mike or Chris. The `action` column is the instruction: **KEEP** (39, change nothing), **RETURN_TO_POOL** (1,821, clear the owner), **ASSIGN_NAMED_REP** (89, Chris's relationship builders; owner left as "(Ryan names)" until Ryan answers). `pool_status` and `previous_owner` are the values to put on each returned row.
- `cleanup-before-export.csv`: 2,471 rows, every company the three own right now (all types), with owner, owner-assigned date, stage, last contacted, contact count, create date. **This is the rollback file. Do not edit it.**
- `cleanup-checks.md`: what the Strategist checks afterwards. Ron does not run it.

## Ryan does first (before Ron starts)
1. Look at the 8 rows flagged `REPLY_OR_MEETING_LAST_14D` in the CSV (Rocklyn Homes, A&R Communities, Asteris Lending, and Chris's Encore Finance, Growth Homes, Havenn Homes, Lord Abbett, Piedmont Residential). The rule returns them. To hold one back, change its `action` to `HOLD` and tell Ron to skip HOLD rows.
2. Tell Ben and Mike yourself, at that moment: what the rule is, that their lists are fixed as of the snapshot, and that **calls logged after the snapshot do not bring a builder back**. If it is long after 12:10 ET Saturday, ask the Strategist to re-run the snapshot first (about 10 minutes) so the file matches the moment you tell them.
3. Forward this page and the three files to Ron. Name who takes Chris's 89 and who owns Chris's 9 open deals when you have decided (Ron's steps 6 and 7 wait for that; steps 1 to 5 do not).

## Ron's steps, in this order
1. **Create two company properties** (about 15 minutes). **Pool status**, single-select, values exactly: `Returned`, `Warm: replied before`, `Disqualified`, `Not a builder`. **Previous owner**, single-line text. Internal names should come out as `pool_status` and `previous_owner`; tell Ryan if they differ.
2. **Keep the before-export** as it is. If you want your own export too, export Record ID, Name, Company owner, Owner assigned date, Lifecycle stage, Last contacted, Number of times contacted, Create date for all companies owned by Ben, Michael Lipman and Christopher Hubler (expect 2,471 rows).
3. **Test on five records first** (about 30 minutes). Pick these five rows from the CSV: 21136389433 (Academy Development, Ben, Warm), 35448373079 (ACG, Mike, Disqualified), 35656760394 (47 North Development, Chris, Returned), 21134898817 (13th Floor Homes, Ben, Returned), 33759721627 (Ascot Homes, Mike, Returned). For each: clear the **Company owner** (no owner), set **Pool status** and **Previous owner** from the CSV. Check that the owner stays empty after 15 minutes (no workflow puts one back; look at workflows that trigger on a company with no owner), and that the record's history shows the old owner. If the owner cannot be cleared, **stop and tell Ryan**; do not use another person as owner.
4. **Apply the 1,821 returns** (estimate 1 to 2 hours, not measured). Preferred: in the Companies list, filter **Record ID is any of** the ids for one group, select all, Edit, clear **Company owner**, set **Pool status** and **Previous owner**. Do one batch per previous owner and Pool status (9 groups at most), each at most 500 records at a time (HubSpot's own limit is not documented here; if it is lower, use more batches). Fallback: import the CSV as an update to existing companies, matched on **Record ID**, mapping Company owner (blank), Pool status and Previous owner; run the five-record test the same way first, because whether a blank owner clears the owner on import is not confirmed.
5. **The two non-builders**: Google (19109070614) and Roofstock (9127659191) stay with Mike, but change their company type away from Homebuilder (for example "Other Not Target"). Do not return them.
6. **Chris's 89** (after Ryan names the rep or reps): set **Company owner** to that rep and **Previous owner** to Christopher Hubler on all `ASSIGN_NAMED_REP` rows. Four of the 89 are Disqualified in HubSpot (`DQ_CONFIRM_BEFORE_NAMING`): leave those four for Ryan.
7. **Chris's 9 open deals** (after Ryan names the owner or owners): Brighton Communities_Pinnacle Phase 2_BOI (HOLD), BeachCompany_ParadiseIsland_CHS (HOLD), Newcastle Homes_Borrowing Base_BHM (Document Gathering), Southvale_Canton Hwy_ATL (HOLD), Ashton Gray_Ashton Bend_AUS (HOLD), StanleyMartin_Darlington_ATL (Funded - Active), HavennHomes_LocustGrove_ATL (HOLD), FarrellProperties_Aurora_BTV (Capital Review), PiedmontResidential_Borrowing Base_ATL (LOI Issued). Change only the deal owner.
8. **Tell Ryan when done** with a one-line count per step. Do not change anything else in a company record.

## If something goes wrong
Stop. Re-import `cleanup-before-export.csv` as an update to existing companies, matched on **Record ID**, mapping only **Company owner** (use the owner name column). The owner-assigned date on rolled-back records will show the rollback day; the date is in the file. Tell Ryan.

## After Ron (the Strategist, Sunday evening)
Eight read-only HubSpot checks in `cleanup-checks.md`: Homebuilder owners (Ben 24, Mike 15, Chris 0 after naming), the pool total 4,138, the 39 keeps unchanged, every returned row has an empty owner and a Pool status (1,235 Returned, 318 Warm, 268 Disqualified), the owned counts, the Scoreboard's Engaged-by-owner counts, Chris's open deals, and the rollback file. A mismatch stops the work and goes to Ryan.

## Timing (estimates, not measured)
Properties 15 min, test 30 min, returns 1 to 2 hours, owner changes and deals 30 min, checks 15 min: about half a day.
