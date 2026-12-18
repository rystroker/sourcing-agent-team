# Held-project research brief (D-NEW-heldresearch; first run Ryan, 2026-12-17: "run all 350 Elementix and 131 web searches now"; daily from 2026-12-18, "a")

Batches come from `python3 -I scripts/held_research_queue.py --date <today>` (runs/<today>/dryruns/held-research/elementix-N.json, web-N.json; caps in rules intake.held_research). Each result file is `<batch name>-results.csv` beside its batch.

Read-only research. Contact nobody. Never record a phone number, email or an individual's name (count individuals; name companies only).

## Elementix batches (elementix-N.json)
Tools: prefix mcp__Elementrix__ (ToolSearch "+Elementrix"; call welcome once). Read-only. NEVER call get_contact_info,
get_contact_status, submit_contact_enrichment, list_contact_unlockers, get_document_pdf, estimate_export, get_export.
countyName filters miss records: use bounds / dateStart and filter in code. scope='count' first. Budget: rules intake.held_research.calls_per_project calls per project.

Per project, by its group:
- "No company named on the filing" / "No street address or lat/long": find who owns the site. With address → match_address then
  get_address_ownership; with lat/lon → a small bounds box (±0.004) deeds/transactions; with only a project name → search it as an
  address in the state. Report the owner (company name, or "individual"), owner type, the site address and lat/lon if found.
- "Builder not confirmed (research done)" / "No website found (web check)": match_entity on the builder (state) → get_entity_deeds
  (since 2023-01-01) → count single-family homes SOLD to individuals (deeds where the entity is grantor to a person) and lots it
  BOUGHT. builder_role = homebuilder if it sold 3+ homes to individuals since 2023; developer if it mostly sells lots to builders;
  investor if it buys and resells without building; unknown otherwise.
- "Already building …" / "Stalled …" / "Plat recorded, past the window" / "Plat over 12 months …" / "No date on record": on the site
  (bounds or address) and the builder entity: latest lot purchase date by the builder, first lot deed date, homes sold to
  individuals, lots the builder still owns unsold (lots_owned_now).

Write ONE CSV (path given in your task) with exactly this header:
id,group,found,owner_name,owner_type,builder_role,homes_sold_since_2023,lots_bought_since_2023,lots_owned_now,latest_lot_purchase_on,first_lot_deed_on,address_found,lat_found,lon_found,evidence,elementix_url
found = yes/no. owner_type: builder, developer, investor, trust, individual, government, other, "". Dates YYYY-MM-DD. evidence ≤ 140 chars.
One row per project id, every id in your batch, even when nothing was found.

## Web batches (web-N.json)
Per builder: up to two web searches ("<builder> <market> home builder"); read the best hit. A directory listing (Angi, Houzz,
BuildZoom, BBB, Zillow, LinkedIn, Facebook, NewHomeSource, MapQuest …) is not a website of its own.
Write ONE CSV with header: builder,site,is_builder,legit,url,note   (site/is_builder/legit = yes|no|unknown; note ≤ 120 chars)
Use the builder name exactly as given. Do NOT run web_lookup.py: `python3 -I scripts/held_research_merge.py --date <today>` records every result.
