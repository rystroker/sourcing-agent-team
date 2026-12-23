**Tabs 3 and 4 read no field from Master Leads today. 0 of 51 lead fields come from it.**

Data: 2026-12-23, `main` @294bfdf2. Tab 3 = `runs/2026-12-23/launch/allocation.html`. Tab 4 = `call-sheets/shared.html`, which git does not keep, so it was rebuilt into scratch. Compared: 94 rows shown (42 on tab 3, 52 on tab 4) against `data/master-leads/leads.csv` (978 leads).

| Count | n |
|---|---|
| Lead fields audited (tab 3: 31, tab 4: 20) | 51 |
| Already read from Master Leads | 0 |
| Same meaning as an ML column (only the source differs) | 6 (lots, market, county, project, HubSpot id) |
| Has an ML column, but the meaning or values differ | 34 |
| Not in ML at all | 11 |
| Shown rows with no ML lead | 6 (Caruso / Copia Pines, RiverWILD / Sommerset Pond, CMC Homes, Riverway / Thornton Oaks) |

**Largest mismatches (out of 94 shown rows)**
- Contacts differ: 67. Pages show HubSpot contacts; tab 4 uses a frozen 2026-11-30 board. ML holds only Keenan's 2 contacts.
- Loan check differs: 50. Tab 3 uses `decisions-loan.csv` codes (ENTITY MATCH, lender names). Tab 4 uses Rough slot flags, and 17 cards say "not screened" where ML has a result. Example: Rea Farms shows NO ADDRESS where ML has No data.
- Address: 5 tab-3 rows and 3 tab-4 cards show no address where ML has one. ML also has map points the page lacks (Rea Farms, R & A).
- Stage: 15 differ (e.g. "Plat in review" on the page, "Plan filed" in ML).
- Stage date: 12 differ (est. dates; Durham Building Apr 2026 vs 2024-01).
- DSLD Two Step Farm: 2 lots vs 186. The tab 4 card carries a stale site code (S-48039-00094; ML has S-48339-00092).
- Rep: 5 differ (City Choice: Mike on the page, Ben in ML).
- 5-lead sample (Rea Farms included): 24 values differ outright; another 7 come from a different source or date.

**Columns Master Leads would need to add**
- builder_display, state, area
- latest_step, latest_step_date, date_is_est, est_basis
- call_window_group, window_verdict, window_opens, window_closes
- homes_permitted, homes_sold
- HubSpot contact ids + has_phone / has_email (values stay in HubSpot)
- hubspot_owner, hubspot_name
- loan_decision, loan_confidence, loan_found / meaning / settle, loan check detail (or a loan_record_id), lenders / mortgage_detail
- Entity match as a loan_check value
- funding intel (builder-level lenders)
- web_flag, web_url, entity_flag, homebuilder_flag, builder_notes

**One field to remove:** "Funding today" on tab 3. It is a frozen 2026-11-30 line; ML loan_note should replace it.
