# Field ownership (generated; edit data/field-ownership.json, then run scripts/field_ownership.py --render)

One writer and one system of record per field of a lead's journey (Lead Ledger plan, standard 'Field ownership'). Before a HubSpot Lead exists the funnel log is the record; from Lead creation on HubSpot is the record for owner, stage and activity and the log mirrors it. scripts/field_ownership.py renders reference/field-ownership.md; reconcile_hubspot.py (chunk 5) compares the 'hubspot' column field by field.

| Field | Writer (only one) | System of record | HubSpot field |
|---|---|---|---|
| filing (county, doc type, filed date, parcel/address, lots, stage) | Keenan's sheet (county records) | data/registry/filings.csv (planned) via ingest_filings.py | — |
| filing_id, lead_id, builder_id | scripts (ingest_filings.py, registry.py) | data/registry/ | — |
| triage suggestion, gates (qualified) | scripts (lead_triage.py, leads.py) | funnel log | — |
| approve / hold / not a fit | Ryan, GTM app (Signal Radar) | funnel log (triage_decision) | — |
| loan check verdict | scripts (loan screen, Elementix) | findings ledger (data/events/findings.csv, check loan) -> funnel log (loan_check) | — |
| validation evidence (every check and what it found: loan dates, lots, address, web, contact status) | scripts/findings.py record() only | data/events/findings.csv (append-only; D-032) | — |
| web presence | scripts (web_lookup.py) | data/registry/web-lookups.csv -> funnel log | — |
| contact found (phone / email present) | scripts (unlock_queue.py, Elementix) | data/registry/contact-lookups.csv -> funnel log | contact record |
| phone and email values | Elementix / HubSpot | HubSpot only (never git) | phone, email |
| company, contact, Lead creation | scripts via the HubSpot MCP (ground rule 2) | HubSpot; data/hubspot-writes.csv keys -> funnel log | company / contact / Lead ids |
| pick, release (which rep) | Ryan, GTM app (Allocation) only | funnel log (picked, released) | hubspot_owner_id (set on release, D-028) |
| loaded into a Rough, slot | scripts (load_picks.py, rough.py) | funnel log (rough) | — |
| Loop arm, Loop start date | scripts (rough.py) | funnel log | Loop arm, Loop start date (after Ron's permission) |
| calls, emails, meetings | reps in HubSpot | HubSpot | CALL / EMAIL / MEETING activity |
| engaged (date) | derived from HubSpot activity (facts.efforts) | HubSpot activity; funnel log mirrors | lifecyclestage salesqualifiedlead (shown, never trusted alone) |
| engagement check answers | reps, Sourcing app (Call Sheets) | funnel log (check_answered) | — |
| company owner | Ryan's yes (D-028) / Ron | HubSpot | hubspot_owner_id |
| Project submission, Capital Review, Deal | reps / Capital Team in HubSpot | HubSpot (Builder Deal Pipeline) | dealstage 1158225588 / 1322133851 / 1158225589 |
| published app versions | repo threads only | data/publish-ledger.csv | — |
