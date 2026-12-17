# Using lat/long when there is no street address (research, 2026-12-17)

Ryan, 2026-12-17: "use lat/long when there's no street address - however I need you to research how this can
functionally be implemented first with the goal of helping to validate or qualify more leads".

## What we have
- Signal Explorer (data/sheet-2026-12-17/consolidated.csv): `lat`, `lon` on 597 of 634 rows, with `location_basis`
  (filing's parcels outline, site outline, filing point, geocoded address, parcel at the address) and `outline_acres`.
- The sheet tab also carries `site_outline_geojson` (the site polygon). `scripts/import_consolidated.py` drops it today.
- Engine 2026-12-17: 75 leads read "no address" at the loan or parcel gate; 25 of them have lat/long.

## What Elementix can do with coordinates
`list_transactions` takes `bounds`: a box (north/south/east/west) or a polygon of up to 100 [lon, lat] points.
It returns mortgages, deeds and satisfactions on the parcels inside, with borrowers, grantors, grantees, lender type,
loan purpose, open/closed status and each document's own lat/long. Read-only; no unlocks.

## Test: Keystone Custom Homes, Mayes Meadows Ph 2 (pi:1674735, no street address, 135-acre site outline)
Box about 1.1 km around the point, recorded since 2023-01-01:
- 27 mortgages, 44 deeds in the box (2024 onward). Most are neighbours' home loans; the business-purpose filter
  narrows it to the site's actors.
- Deeds: KEY COG HOLDINGS NC II LLC (the builder's land entity) sold lots on Mayes Meadow Dr to individuals at
  $250,000 each (2025-09 to 2026-06, 7 seen); each buyer's lender recorded a $980k-$1.3M loan the same day
  (First National Bank, Fulton Bank). So: the site owner is the builder's affiliate, lots are being sold, and the
  construction money sits with the homebuyers, not the builder.
- One business loan in the box: Blue Heel Development LLC, refinance, satisfied 2024-05 (not on this site's lots).
Result for the gates: builder confirmed on site (gate 2 evidence), parcel owner tied to the builder (gate 5),
loan check CLEAR for the builder (no open builder construction loan) with "loan intel: buyer construction loans".

## How it would work (proposal)
1. Site area: the site polygon (`site_outline_geojson`, simplified to <=100 points) when present; else a box sized
   from `outline_acres` around lat/long; else a ~300 m box around a filing point.
2. Parcel owner (gate 5): business-purpose deeds in the area, newest first: the current owner(s) of record and any
   company selling lots there. Tie to the builder through the registry, as today.
3. Builder evidence (gate 2): count lot or home sales in the area by the named entity or a principal-sharing sister.
4. Loan check (gate 4): mortgages in the area whose borrower is the builder, owner or a related LLC, then the four
   checks (who, where, still open, kind). Homeowner loans are ignored for the screen and noted as loan intel.
5. Also use the area search when a street address exists but `match_address` finds no exact parcel (today's
   "no exact parcel" flags), not only when the address is missing.

Rules unchanged: lot count still comes only from the Signal Explorer (D-050); a lot-sale count is evidence, not a
lot count. Recorded the usual way (verify_queue --merge, lead-loan-checks CSV), every fact with its Elementix link.

## Test on 25 leads (2026-12-17), results in runs/2026-12-17/dryruns/latlong-25/area-search-results.csv
6 live leads + 19 held at "Entity named" (no company on the filing); a box sized from outline_acres around lat/long.
| Outcome | Leads |
|---|---|
| Firm help: owner and/or builder found, or loan read possible | 6 (Keystone, Averette Reserve, Sunset Creek II = NVR, Stonyford, Orchard Townhomes 4 = ALP developer, Eagle Ridge loan only) |
| Partial help: candidate owner/builder or loan, tie by location only | 3 (Newell Townhome = Aveline LLC $5M loan, Fox Creek Village = NSPT Homes, William's Reserve = Olympia & Wright) |
| Loans the address check missed | 3 (Averette $4.24M land loan in Wake, 321 Latta land loan, Oakmont 2022 land loan) |
| Named builder absent from the site area (red flag) | 2 (Risewell / Canopies Sec 6, Gracepoint / Kresston Sec 14) |
| No help | 16 (infill boxes catch neighbours; Forsyth GA has no Elementix coverage) |
Limits: boxes on a filing point or geocoded address mostly return neighbours; a site polygon (site_outline_geojson,
dropped at import today) should fix most of that. "Open" = no satisfaction on record.
