# Worker output checks, 2026-12-14

Each Worker's output checked by code (scripts/check_run.py). A finding means the output breaks a rule Ryan set; the Worker is run once more, and if it fails again the output is held back and this leads Ryan's note.

| Worker | Result | Findings |
|---|---|---|
| Leads: one file; views agree; no failed gate in the Pool | pass | 0 |
| Contacts: every lookup is in the tracked contact ledger | pass | 0 |

## Publish gate

Rule: no_regression; flags never block (county, dates, hubspot_link, pool_hubspot, touches).

- Nothing blocks the publish.
