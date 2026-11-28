# Builder Prioritization, last run: 2026-11-28 (five markets, rules v2026-11-27.8)

Result at cap 16: 16 ranked (Houston 7, Charlotte 5, Raleigh 3, Austin 1, Atlanta 0), 43 Next up, 50 Unverified, 46 Stale, 6 loan drops. 25 window builders are new-market (Raleigh 15, Austin 6, Atlanta 4); 4 are ranked.
Window = 59 builders (41 filings, 18 Building-homes); 19 have no loan screen (13 not run, 6 Wake).

## How to run it again (what worked)
- `match_hubspot.py --all-tiers` (default skips tier 4). Adjudication script: re-apply your edits after any re-run, the script rewrites decisions-hubspot.csv.
- Loop `build_call_list.py` -> `loan_screen_input.py --call-list` until it lists only rows already in decisions-loan.csv (unsure rows always re-list). Score re-sort can promote unscreened next-up rows; re-run until stable.
- Loan screen: split new rows into batches of 3 to 4 for Sonnet subagents, write `decisions-loan-v2<letter>.csv`, merge into `decisions-loan.csv`. Keep yesterday's file as the seed for unchanged keys.
- HubSpot: totals and lifecycle / deal-stage counts equal yesterday means yesterday's export can be copied; `hs_lastmodifieddate` is useless as a filter (bulk-touched nightly).
- Post-processing to mark "new since yesterday" is not in the scripts (see NOTES-for-build.md).

## Judgment calls to remember
- Dickerson (Chatham): subagent said drop 0.9; downgraded to unsure 0.6 (purchase loan on another street, $40M on one lot is not credible). Logged in loan_pattern_note.
- Garman, McKee, Scott Lee dropped as project-facility on thin evidence: P1 proposal pending Ryan.
- Suwanee Preserve: pre-filing loan on 17 of 21 lots recorded unsure, P2 proposal pending.
- Cap used 16 (rules); yesterday 20.
