# Cleanup v2 after-checks (read-only; the Strategist runs them after Ron reports done; per-batch checks are Ron's, in `ron-runbook.md`)

Snapshot 2026-11-28 12:10 ET. Adapted from v1 `cleanup-checks.md`; numbers from `expected.json`. Run with the HubSpot connector (`query_crm_data`, `tool_guidance` first). Owners: Ben 404745642, Mike 81820750, Chris 488628763.
A check passes only when every number matches; any difference stops the work and goes on Ryan's note. No new HubSpot property exists in v2, so v1's K4 (pool status) is replaced by K4 below.

**K1 Homebuilder companies by owner**
`SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE company_sub_type = 'Homebuilder' AND hubspot_owner_id IN ('404745642','81820750','488628763') GROUP BY hubspot_owner_id`
Expected: Ben 14, Mike 4, Chris 7 (the deal-specific seven).

**K2 Homebuilder companies with no owner (the pool)**
`SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE company_sub_type = 'Homebuilder' AND hubspot_owner_id IS NULL GROUP BY hubspot_owner_id`
Expected: Unassigned = 4241 (2,317 before + 1924).

**K3 the 18 KEEP rows and the 7 needs-owner rows are unchanged**
`SELECT hs_object_id, hubspot_owner_id FROM COMPANY WHERE hs_object_id IN ('21134974356','21136410667','21468796524','29955999753','30306322500','31379989834','31413599824','31573496140','34467421586','35907423085','41298787344','50113555871','50631438935','53509263397','54596537861','57724690734','58661518219','61434993301')`
Expected: 18 rows, owners as in `change-list.csv` (Ben 14, Mike 4).
`SELECT hs_object_id, hubspot_owner_id FROM COMPANY WHERE hs_object_id IN ('17253890422','18003574052','20622644258','21136474181','26592600219','42043669030','56586556180')`
Expected: 7 rows, all Chris.

**K4 every RETURN row has no owner** (Ron checks each batch; the Strategist checks the total)
`SELECT COUNT(*) FROM COMPANY WHERE hubspot_owner_id IS NULL AND hs_object_id IN (<batch ids>)` Expected: the batch size. Sum of batches: 1924. Pool status and previous owner exist only in `change-list.csv`, so no HubSpot query reads them.

**K5 what the three own now (all company types) against the before-export**
`SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE hubspot_owner_id IN ('404745642','81820750','488628763') GROUP BY hubspot_owner_id`
Before: Ben 1,015, Mike 999, Chris 457. Expected after: Ben 190, Mike 247, Chris 110 (Chris keeps non-Homebuilder companies and the seven).

**K6 Scoreboard owner counts (Engaged by company owner, query G1)**
`SELECT hubspot_owner_id, COUNT(*) FROM COMPANY WHERE lifecyclestage = 'salesqualifiedlead' GROUP BY hubspot_owner_id`
Expected for the three (all sub-types): before Ben 22, Mike 12, Chris 7; after Ben 7, Mike 6, Chris 4. Flag the fall on the Scoreboard note.

**K7 Chris's deals are untouched until Ryan decides**
`SELECT hubspot_owner_id, dealstage, COUNT(*) FROM DEAL WHERE pipeline = '791216433' AND hubspot_owner_id = '488628763' AND dealstage NOT IN ('1158225593','1158225664') GROUP BY hubspot_owner_id, dealstage`
Expected: 9 before and after this plan (Capital Review 1, LOI Issued 1, Document Gathering 1, Funded - Active 1, HOLD 5). As each deal is decided, the expected count drops by one.

**K8 rollback readiness**: `cleanup-before-export.csv` has 2,471 data rows and unique Record IDs (`wc -l` minus 1; `python3 -I` set count).

**K9 nothing else changed**: for 25 random returned ids, name, lifecycle stage and contact count equal the before-export row; open deals still attached (`SELECT COUNT(*) FROM DEAL WHERE pipeline = '791216433' AND dealstage NOT IN ('1158225593','1158225664')` unchanged from the pre-run count; deals are not touched).
