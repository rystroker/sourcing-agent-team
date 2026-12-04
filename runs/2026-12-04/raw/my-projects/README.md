# My Projects pull, 2026-12-04 (HubSpot, read-only)
1. search_crm_objects COMPANY: hubspot_owner_id IN (404745642 Ben, 81820750 Mike) AND lifecyclestage IN
   (salesqualifiedlead, opportunity, customer): 90 companies (total 90). Only the 12 that match a live project on
   master-ranking.csv (by company id, or the Rough's own id for JR Homes, Ben Stout, Designer Construction) are kept
   in companies.csv; the other 78 have no project on the ranking (lenders, law firms, investors, builders outside
   Keenan's sheet). Dates are day only (UTC).
2. search_crm_objects DEAL associated with those 12 companies: 15 deals, all in pipeline 791216433 (deals.csv).
City Choice Homes (36267256757, Pipeline, in Mike's Rough until today) is owned by 488628763 (Chris Hubler, departed),
so it is not "owned by the rep" and is not in Mike's My Projects.
