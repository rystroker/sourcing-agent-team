# Plan: finish the Market Data table and have it feed the Master Leads table (2026-12-18)

Ryan: "I want to execute on finishing the market data table and having that feed the master leads table."

```
Keenan's workbook ─► dated copy ─► MARKET DATA TABLE ─► MASTER LEADS TABLE ─► All Leads viewer
                                     (market columns)     + ledger, gates, HubSpot, Elementix, web
```

| # | Chunk | What happens | Done when |
|---|---|---|---|
| 1 | Fresh pull | Pull all 6 tabs from Keenan's live workbook (read-only) into a new dated copy | Row and column counts equal the live tabs, tab by tab |
| 2 | Finish Market Data | Rebuild from the fresh copy; settle the 3 land leads that match 2-4 parcels; write its data dictionary | No id repeats; every tab's rows accounted for; dictionary covers all columns |
| 3 | Link | Add `market_id` to every Master Leads row | Every lead has one market record, or is listed by name as "not on Keenan's workbook" |
| 4 | Feed | Master Leads reads its market columns (project, site code, market, county, address, lat, lon, lots, stage, filed) from Market Data. Ledger, gates, status, rep, loan check and research stay where they are | `master_leads.py` no longer opens the Signal Explorer file or Keenan's copy for a market column |
| 5 | Before / after report | One list of every lead whose market value changes because of the switch (old → new) | Ryan has seen the list; every change is in the audit log |
| 6 | Checks | The build fails if a lead has no market record or the two tables disagree | Both `--check` commands pass; self-tests cover the join |
| 7 | Hand to the trunk | Merge request; the trunk adds both scripts to the Data refresh in order (Market Data, then Master Leads) | Tables rebuild on every refresh |

Out of scope: gate rules; the Call List and the gate engine keep reading Keenan's copy the old way; a database; Keenan's direct feed.

Known consequence: after step 4 a lead's lots or stage in the table can differ from what the gate run judged, because the gates
still read the old route. Step 5 lists every such case; nothing is changed in the gates.
