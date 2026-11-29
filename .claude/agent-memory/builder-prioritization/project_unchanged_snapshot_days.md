---
name: unchanged-snapshot-days
description: What a Call List run looks like while Keenan's sheet is still the 24 Nov snapshot, and which retries are pointless until new inputs arrive
metadata:
  type: project
---

While Keenan's sheet is unchanged (live row counts 2,930 / 1,494 incl. headers, checked 2026-11-29), a daily run is a re-rank only: 0 new builders, 0 rows to loan-screen, 2 HubSpot rows escalated.

**Why:** there is no filings feed and only one local snapshot (data/sheet-2026-11-27), so "new filing" cannot fire and every decision is cached or seeded from the prior run.

**How to apply:** verify cheaply (get_spreadsheet row counts; HubSpot lifecycle and deal-stage counts against the latest export) instead of re-pulling. Do not retry these without a new input: Robuck Homes has no Elementix entity in TX (tried 2026-11-27 and 2026-11-29; ROBUST HOMES LLC is a different company; needs the applicant entity from the Harris County plan filing); Windstone Crossing Inc vs Windstone Construction (Troutman NC) and Victory Builders of America stay "HubSpot match unsure" for Ron. If the live row counts change, do a full pull into a new data/sheet-<date>/.
