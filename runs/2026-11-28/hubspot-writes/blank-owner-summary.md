# Blank-owner write: PARTIAL (in progress)

Totals so far: cleared 110 of 1,395; skipped (open deal) 0 (pre-pass found 0 plan companies with open Builder Deal Pipeline deals; 63 open-deal rows, none in plan); skipped (owner changed) 0; failed 0.
First batch verified: empty string clears hubspot_owner_id. Chunks of 50 (5 batches of 10) were pre-checked (COUNT with owner = previous_owner_id equals 50) and post-checked (COUNT owner IS NOT NULL = 0).
Remaining 1,285 rows: every row in blank-owner-plan.csv whose company_id is not in blank-owner-log.csv with result "cleared".
Rollback: set hubspot_owner_id back to previous_owner_id for each "cleared" row.
