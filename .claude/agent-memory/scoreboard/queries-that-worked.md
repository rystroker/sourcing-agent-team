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
