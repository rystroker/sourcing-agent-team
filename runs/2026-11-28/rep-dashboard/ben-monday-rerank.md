# Ben's Monday preview: re-rank at current weights (2026-11-28)

Both buckets now rank by `priority_score` from `runs/2026-11-28/dryruns/no-relationship-weight/call-list.csv` (weights recency 0.444, stage_need 0.278, unfinanced 0.222, relationship 0, lots_in_play 0.056; `rules/prioritization.json`). Builder's lead row is used. Page text now reads "Ranked by urgency: filing recency, stage, financing, lots."

**Warm (same 17 builders):** no builder moved. Every warm row was scored at relationship 1.0, so removing the weight lowered each score by the same-sized step without changing the order (Garman 0.822 to 0.802 at the top; Clarity 0.255 to 0.172 at the bottom). Only the displayed scores changed.

**Rough (15):**
- In: PRECISION CUSTOM HOMES & RENOVATIONS (new score 0.481, unowned, "next up" 18; now Ben's unowned position 13).
- Out: LILIUM HOMES INC (new score 0.436, "next up" 23; falls out of the odd-position slots).
- Order of the other 14 is unchanged except Precision slots in at 10th (between BUILD RALEIGH and HCH SANTA FE). Routing: Ben-owned first, then unowned alternating by the new rank, Ben on odd positions; warm, other owners, Disqualified, Recycle and lifecycle 4+ non-warm excluded.
