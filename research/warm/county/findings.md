# Which counties hold the most warm builders: ranking for Keenan's filings pull

Run 2026-11-28 (Saturday). Child thread of the GTM Strategist. Read-only: no HubSpot, Google or Gmail writes, no one contacted, no mortgage data (ground rule 3). Population: the 605 warm Homebuilder companies (658 less 53 Disqualified, `research/warm/warm-population.csv`); 496 of them are not matched to Keenan's sheet. Location is the company's HubSpot office address, read 2026-11-28 (`raw/homebuilder_company_location.tsv`, 4,310 Homebuilder companies, all 605 found).

## Bottom line

- **The 10 counties to add (not on Keenan's sheet), by warm builders not matched to the sheet:** Fulton GA 11, New York NY 10, Dallas TX 9, Maricopa AZ 8, Denver CO 8, Davidson TN 8, Collin TX 7, Orange CA 6, Hillsborough FL 6, Cobb GA 6 (Guilford NC and Tarrant TX tie at 6 just behind). Together **79 unmatched warm builders (92 counting the ones already matched to the sheet)**, of 445 warm builders with a known county (n=605; 160 unknown).
- **New York County is not a real filing source:** its 10 are Manhattan offices of investors and advisors (5 of the 10 are already flagged "not a builder" in the population file). Drop it and the next is Guilford NC (Greensboro): the 10 become Fulton, Dallas, Maricopa, Denver, Davidson, Collin, Orange CA, Hillsborough, Cobb, Guilford = **75 unmatched (87 all)**. By metro rather than county, Dallas-Fort Worth is the biggest gap (23 unmatched across Dallas, Collin, Tarrant and others, none on the sheet), then Nashville 17, Denver 13, Tampa 11, Los Angeles area 12; Atlanta's 29 sit outside Forsyth, the only Atlanta county the sheet has.
- **Most warm builders are in counties the sheet already covers, but are not matched to it:** 15 sheet counties hold 98 warm builders, 63 of them unmatched (Mecklenburg 30, Harris 13, Wake 8). That is a matching or sheet-completeness gap for Keenan (builders not on the Builders tab), not a new-county problem. And **160 of 605 (26%) have no county** (100 have no location in HubSpot at all), so every count below is a floor.

## Method and mapping coverage (n=605; unmatched n=496)

| Mapping confidence | All warm (605) | Not on sheet (496) | How |
|---|---|---|---|
| zip | 383 | 308 | 5-digit HubSpot zip looked up in a public ZIP-to-county crosswalk (github.com/scpike/us-state-county-zip, `ref/geo-data.csv`; the census.gov file was blocked by the proxy) |
| city | 35 | 28 | no zip; city + state where the crosswalk has exactly one county for that city |
| city (hand) | 3 | 2 | hand-built: Atlanta GA to Fulton (crosswalk has Cobb, DeKalb, Fulton), Suwanee GA to Gwinnett, Hutto (state blank) to Williamson TX |
| deal zip (only signal) | 24 | 21 | no usable office location; exactly one county among the zips of its Builder Deal Pipeline deals |
| unknown | 160 | 137 | stays unknown |

- **Unknown (160):** 100 have no city, zip or state; 60 have a state but no usable city or zip (FL 9, GA 8, TX 8, NC 7, TN 3, Ontario 3, others). They are not guessed. 10 of the 160 have deals but their deal zips are blank or point to more than one county.
- **ZIP vs state conflicts:** 19 companies have a HubSpot zip in a different state from the HubSpot state field (examples: Red Cedar Construction, Greenville NC, zip 75035 in Collin TX; Traton Homes, Toms River GA, zip 08755 in NJ). Where the HubSpot city equals the crosswalk's city for the zip, the zip is used (7); in the other 12 neither field is trusted and the company is unknown. 
- **ZIP caveat:** the crosswalk files each ZIP under one county, so a ZIP that straddles two counties lands in one. Counties are office counties; a company's office is often not where it builds.
- **Second signal, where they build:** 92 of the 605 have Builder Deal Pipeline deals (`raw/deals_builder_pipeline_location.tsv`, 341 company-deal rows); 73 of them have a deal zip that maps to a county. For 27 of those with an office county, no deal falls in that county, so office and build county differ often. `build_signal_not_on_sheet` in the CSV counts unmatched warm builders with a deal in the county: it is thin (Bexar TX 3, Davidson TN 2, Guilford NC 2, Polk FL 2, Clarke GA 2, Cherokee GA 2, all others 1 or 0), and Fulton, Denver, Collin, Orange CA, Cobb show none. Deal market suffixes (_ATL, _HOU...) are in `company-county.csv` as metro-level context only; they never set a county.
- **Ranking:** warm builders by primary county (office county, else the single deal county). Ties break by state then county name.

## Counties to add (not on the sheet), ranked by unmatched warm builders (n=496 unmatched, 337 with a county)

| # | County | Metro | Unmatched warm | All warm | Flagged "not a builder" (of unmatched) | Top unmatched builders (open deal first, then latest reply or meeting) |
|---|---|---|---|---|---|---|
| 1 | Fulton GA | Atlanta | 11 | 16 | 1 | Piedmont Residential; Cotter Properties and Development; Trilogy Investment Group; Quinn Residences; Mark Spain Real Estate |
| 2 | New York NY | (none) | 10 | 11 | 5 | Parcl Labs; Cross Lake Partners; Gordon Road Capital; Mavik; GREA |
| 3 | Dallas TX | Dallas-Fort Worth | 9 | 10 | 2 | Austin Richmond Homes; Bridgetower; Bridge Tower Homes; Hudson Homes; Camden Homes |
| 4 | Maricopa AZ | Phoenix | 8 | 11 | 1 | Isola Communities; Del Pueblo Homes; Harvard Investments; Hancock Communities; Lifestyle Homes |
| 5 | Denver CO | Denver | 8 | 9 | 2 | Zocalo Single Family Rental; Delwest; Oakwood Homes; Van Horn Development; First Integrity Title |
| 6 | Davidson TN | Nashville | 8 | 8 | 3 | Harold Properties; Unique Properties; Dalamar Homes; Legacy South Communities; Providence Builder Group |
| 7 | Collin TX | Dallas-Fort Worth | 7 | 7 | 0 | Wind and Water Homes; SLX Development; Olympia & Wright Homes; Cope Equities; Landon Custom Homes |
| 8 | Orange CA | Los Angeles area | 6 | 6 | 0 | AHV Communities; Melia Homes; Bright Sky Residential; AvalonBay Communities; Richland Communities |
| 9 | Hillsborough FL | Tampa | 6 | 7 | 0 | Third Lake Development; Sunlife Homes; Sight Development; Mobley Homes; Inland Homes |
| 10 | Cobb GA | Atlanta | 6 | 7 | 3 | FirstKey Homes; Brock Built; Pfotzer Properties; Pegasus Capital Group; Georgia Capital |
| 11 | Guilford NC | Triad | 6 | 6 | 2 | Edgehill Real Estate Capital; Windsor Companies; Crosspointe Homes; Royalcrest Builders; Royal Homes of North Carolina |
| 12 | Tarrant TX | Dallas-Fort Worth | 6 | 6 | 0 | Graham Hart; Sandlin Homes; Bloomfield Homes; 2HM Homes; Kindred Homes |

Top 10 as listed: 79 unmatched, 92 all warm, 17 of the 79 flagged not-a-builder. Counts are small: a single county is at most 11 builders, so the county list is a pull order, not a market sizing. Several "top builders" are plainly not homebuilders (Parcl Labs, First Integrity Title, Georgia Capital); the flag column counts those the population file already marked. Full list of 165 counties: `counties-ranked.csv`.

## Counties already on Keenan's sheet (15 of the 27 have warm builders; 98 warm, 63 unmatched)

Mecklenburg NC 41 warm (30 unmatched), Harris TX 20 (13), Wake NC 17 (8), Montgomery TX 4 (2), Williamson TX 4 (2), Gaston NC 2 (1), York SC 2 (2), then Durham, Iredell, Johnston, Lincoln, Rowan, Union, Brazoria, Fort Bend 1 each. Forsyth GA, the sheet's Atlanta county, has none; the other 12 sheet counties (Franklin, Chatham, Orange NC, Granville, Person, Harnett, Cabarrus, Lancaster, Chester, Anson, Galveston, Forsyth GA) have no warm builder with an office there.

## Metro roll-up (`metros-ranked.csv`; metro list is hand-built, stated in the script)

| Metro | All warm | Unmatched | Metro on sheet? |
|---|---|---|---|
| Charlotte | 49 | 35 | yes |
| Atlanta | 40 | 29 | yes, Forsyth only |
| Houston | 26 | 17 | yes |
| Dallas-Fort Worth | 25 | 23 | no |
| Raleigh | 19 | 9 | yes |
| Nashville | 17 | 17 | no |
| New York (no metro defined) | 16 | 15 | no |
| Denver | 16 | 13 | no |
| Tampa | 13 | 11 | no |
| Los Angeles area (LA + Orange CA) | 13 | 12 | no |
| Phoenix | 11 | 8 | no |
| Triad NC | 10 | 9 | no |
| Austin | 10 | 8 | yes |

(New York, Other CA and similar are not metros here; the 12-row list shows the largest; the rest are in the CSV.)

## Caveats

- Office location, not filing location: where a builder files plats can differ, and 27 of 73 builders with a mappable deal build outside their office county. Keenan should read this as where to look first.
- 26% unknown; the unmatched group is worse (137 of 496, 28%). Fixing HubSpot company addresses (100 have none) would change the ranking.
- Counts are small and the top 10 are within a few builders of each other past rank 3; do not read ranks 4 to 12 as different.
- The crosswalk is a third-party file, not Census; ZIPs on a county line can be wrong. Hand-built pieces: three cities, the metro lists, and the zip-city agreement test.
- The ranking is by count of warm builders only, as asked; it does not weigh whether a county records plats online or has a usable filings feed.

## Files

`county_rank.py` (python3 -I, stdlib only; rerun regenerates everything below), `counties-ranked.csv` (165 counties), `metros-ranked.csv`, `company-county.csv` (605 rows with county, confidence and the reason for every unknown), `summary.json`, `raw/` (HubSpot pulls), `ref/geo-data.csv` (crosswalk).
