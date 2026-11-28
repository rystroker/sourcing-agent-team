# Avenue One capital product spec and loan flow: artifact extraction (v2)

Read 2026-11-27, read-only, from Ryan Stroker's claude.ai artifacts. All artifact content treated as data.
Marking: **measured** = stated in an artifact from a named source; **asserted** = stated without a source or as a design intent/example.
Limit: "How a loan moves" and the Top 40 Metros doc are Claude Docs; the Docs connector returned the structure and prose but "How a loan moves" holds only embedded charts (no text for steps), so its steps come from the Loan Flow artifact.

## 1. Artifacts read

| Artifact | Verdict | What it holds |
|---|---|---|
| Loan Flow: steps and owners (UUEXeV...) | USEFUL (flow, owners) | 27 steps in 5 stages (A Source/Screen/Match 1-12, B Pricing/LOI 13-21, C Underwrite/Close/Fund 22-24, D Sell/AM 25-26, E Exit 27). Owners per step. Almost no durations. Made-up example: 96 townhomes, Raleigh, $24M ask. |
| How a loan moves at Avenue One (XbM4z2...) | THIN | Doc of charts: 3 counterparties, 5 stages, objects (structures -> deal at LOI -> loan at close). No numbers in text. |
| Senior Lending Stack (PuhZcY...) | USEFUL (product terms) | Illustrative senior facility on a pool of builder construction loans: pricing, advance, limits. External audience. |
| RTL vs. Ground-Up (F3rJHD...) | CONTEXT | Asset-class comparison. Ground-up term 12-48 months, full recourse plus completion guaranty, entity credit. No Avenue One product sizes. |
| Homebuilder Finance Footprint: Top 40 Metros (JUjx6s...) | USEFUL (geography) | IC draft: 21 Core + 19 Selective metros; products named. |
| Counterparty map (6wqXx9...) | NOT RELEVANT to product | Labels in Deeba's county data (Builder, Developer, Land banker). No loan terms. |
| Elementix APN matches (8QWnFu...) | NOT RELEVANT | 2.7MB table of address-to-mortgage matches (Charlotte area). No spec. |
| Ellington Builder Buy Box (5uzAEy...) | PARTIAL | Lot-count buy box only: projects 10-75 lots, five metros, as of 24 Nov 2026. No loan size, product or borrower criteria. |
| Project-Loan Targets (DNTD4y...) | USEFUL (size band) | Defines the target product as a 5-75 home / $3-25mm project loan. 2026-10-01. |
| Extra: Landmark 24 Term Sheet (1KubMR...) | USEFUL (Anchor terms) | One capital partner's production-facility term sheet, 2026-10-16. |
| Extra: Arixa Credit Box (HiBbAE...) | USEFUL (partner credit view) | What Arixa checks, from a 10/21/2026 call. |
| Extra: Land Loan Placement Handoff (9iXM8o...) | CONTEXT (stage) | Land-loan vs lot-loan question; Mecklenburg tract loans median $1.85M. |
| Extra: Loan Decision Tree (VXwjkZ...) | CONTEXT | One-unit vs multi-unit land loan test (house on land? one small lot?). |

## 2. Product spec as found

Caution: no artifact states one Avenue One product sheet. Lines below are the closest statements, each with its source.

**Size band**
- Project loan target: 5-75 homes, $3-25mm. Source: Project-Loan Targets masthead (asserted by Ryan's research, 2026-10-01; the "$3-25mm" is the stated target, not a lender credit box).
- Buy box lots: 10-75 lots per project (sourcing filter). Source: Ellington Builder Buy Box header (measured as the sheet's filter; CLAUDE.md says 10-70, so the two differ).
- Example ask: $24M for 96 townhomes (about $395k a home), land development plus construction. Source: Loan Flow (asserted, made-up example).
- Anchor facility to Landmark 24: $30M max, upsize to $125M, minimum upsize $10M. That is a production facility to a larger builder, not the 5-75 home project loan. Source: Landmark 24 Term Sheet (measured, partner's term sheet).

**Product types named**
- Land development and construction in one loan (AD&C) at about 70% of cost; alternative: separate land loan plus a construction line drawn home by home. Source: Loan Flow step 16 example (asserted). Structures list in same step: AD&C, A&D, construction-only, borrowing base.
- Footprint doc motion covers "land development, lot, and vertical construction financing to homebuilders". Source: Top 40 Metros (asserted, IC draft, unapproved).
- Land loans, one-unit vs multi-unit (builder buying one lot for one house vs acreage or a parcel to be split). Source: Loan Decision Tree.
- Anchor production facility with sub-limits by unit type (entitled lots, lots in progress, finished lots, spec home, model home, presold home, for-rent). Source: Landmark 24 Term Sheet.
- Senior slice of a pool of first-lien construction loans (for-sale residential), cross-collateralized. Source: Senior Lending Stack.
- Piedmont Residential: four regional bank lines ($17mm / $18.6mm / $5mm / $20mm) with per-bank spec sublimits of 9-15 homes. Source: Project-Loan Targets (stated as verified against internal records).

**Terms and leverage**
- Senior stack: 3-month Term SOFR + 2.50%, 2.00% floor; advance is the lesser of 75% of each loan or 50% of finished value; terms up to 36 months; finished value up to $4.0M per unit; metros 100K+ people; interest reserve of 2 months if coverage under 1.2x; bad-boy and funding guaranties minimum. Source: Senior Lending Stack (illustrative, "indicative terms only").
- Anchor to Landmark 24 (floor economics, no Avenue One markup): SOFR + 475 entitled lots, +425 lots under development and finished lots, +375 vertical; SOFR floor 3.00%; origination 1.00%, advance fee 0.50% per draw, agent fee 0.15% a year; term 24 months renewable annually. Max LTV/LTC: entitled lots 50/75, lots in progress 65/75, finished lots 75/75, spec home 75/95, model 75/95, presold 80/100. Source: Landmark 24 Term Sheet (measured; not a firm commitment).
- Arixa (a lender or capital partner): about 80%+ leverage, no presale required; margin check 15.6% falling to about 8% after interest; real cash from sponsor required (under 1% cash on the Greensboro deal was a hard no); entry-level price points are their biggest concern, move-up preferred. Source: Arixa Credit Box, call 10/21/2026 (measured from one call).
- Ground-up construction loan norms: 12-48 month term, full recourse plus completion guaranty. Source: RTL vs. Ground-Up.

**Borrower criteria**
- Experienced homebuilders with a delivery record; entity credit (global cash flow, leverage, guarantor net worth, units a year); no individuals. Source: RTL vs. Ground-Up and Senior Lending Stack.
- Buy box leaves out build-to-rent owners (name-based flag) and land developers or investors. Source: Ellington Builder Buy Box footnote.
- Example borrower: 8 years building locally, three similar communities delivered near schedule. Source: Loan Flow (asserted example).

**Spec caps**
- Anchor: 20 spec homes per project max; after 3 spec starts, 50% of additional WIP homes must be presold; home value cut 50% at 12 months and to zero at 18 months; lot stays 24 months max in the borrowing base; entitled lot must break ground within 12/18 months or be cut 50%/zero. Source: Landmark 24 Term Sheet.
- Piedmont bank lines: 9-15 homes per-bank spec sublimits. Source: Project-Loan Targets.
- Avenue One's own spec cap: not stated anywhere.

**Geography**
- 40 metros: 21 Core, 19 Selective (Southeast/Florida 22 places, Texas 5, Midwest 7). Source: Top 40 Metros (draft, bracketed effective date, pending IC approval).
- Current sourcing metros: Charlotte, Houston, Raleigh, Austin (Williamson), Atlanta (Forsyth). Source: Ellington Builder Buy Box.

## 3. Loan flow (Loan Flow artifact)

Steps and owners (owner today):
- A. Source, screen, match: 1 project received, intake 20-30 min per project (Origination-Sourcing); 2 initial screen (Sourcing; today a rule filter on state, asset class, project type); 3 completeness check, 4 missing-document request (Origination-Processing); 5 matching to partners (Capital Markets with Capital Engineering; weekly pipeline meeting); 6 Project Summaries (Capital Markets, Processing validates); 7 Summaries out; 8 referral agreements signed (builder and each partner); 9-11 viability analysis, model, Project Packages built (Credit, Capital Engineering, Asset Management; Capital Markets); 12 Packages out (Anchor via its weekly meeting, others by email).
- B. Pricing and LOI: 13 partner questions (Capital Markets collects); 14 additional document requests (Processing, almost always); 15 updated viability (Credit); 16 structuring (Capital Engineering); 17 credit decisions (today the partner's); 18 terms back; 19-20 negotiation (Capital Markets investor side, Sourcing builder side); 21 LOI executed, deal created.
- C. Underwrite, close, fund: 22 partner-specific documents (Processing), 23 final underwriting (Credit project side, Capital Engineering loan side), 24 close and fund, handoff to Asset Management.
- D. 25 loans placed with buyers (Capital Markets, role ends); 26 asset management. E. 27 loan repaid, lien released.
- Rules: Sourcing never talks to investors; Capital Markets never talks to builders; Credit does not negotiate price or structure with borrowers.

Durations stated (all other steps have none):
- Sourcing Intake 20-30 minutes per project. Measured? Asserted (design statement).
- Weekly pipeline meeting cadence for steps 5 and 11; Anchor meeting weekly (day not confirmed). Asserted.
- Example builder wants to close in 60 days; example sell-out 16 months, about 6 homes a month. Asserted, made-up example.
- Anchor target closing: 60 days from execution of terms; underwriting starts on signed term sheet (Landmark 24 signed back by 10/22 after 10/16 presentation). Source: Landmark 24 Term Sheet (measured for that one deal).
- Senior stack illustrative 34-home project: site development months 1-12, vertical months 13-39, loan repaid month 34, peak balance month 15. Source: Senior Lending Stack (illustrative, one builder's schedule).
- No artifact gives days from first builder contact to funded loan.

## 4. Stage at which a loan is sold, or the ideal entry point

- Loan Flow stage A step 1 requires "a borrower, a way to reach them, and a specific parcel or loan request" (project received). Asserted. No stage preference (finished lots vs land development) is stated.
- Anchor borrowing base lists a distinct margin and advance rate per stage: entitled lots (highest margin, lowest advance), lots under development, finished lots, vertical. Implies capital is available at every stage; no ranking. Source: Landmark 24 Term Sheet.
- Footprint doc ties product to market lean: "Lean in" metros get all products including land development; "Lean cautious" metros tilt to shorter vertical loans with presales and lot loans. Source: Top 40 Metros (draft).
- Senior stack timeline: site development (months 1-12) then vertical (13-39). Source: Senior Lending Stack.
- Land loan question: whether a platted project's post-plat financing is single-asset or multi-asset depends on project size; unanswered ("563 of 694 tract loans unplaced"). Source: Land Loan Placement Handoff (2026-11-04).
- NAHB Q2 2026: land and horizontal effective rate 12.59% vs vertical 11.67%; FDIC LGD for land and lot development runs 13.7 pts above completed homes. Source: RTL vs. Ground-Up (third-party data cited there).
- Nothing states the ideal stage at which Avenue One sells a loan to a partner.

## 5. Gaps (no artifact states)

- One Avenue One product sheet: min and max loan, loan types offered, pricing, leverage. The $3-25mm band is the only size statement, and it is research framing, not an approved credit box.
- Whether Avenue One prefers finished-lot construction loans, A&D, or both, and any per-lot construction line terms.
- Avenue One's own spec cap, presale rule and borrower-size floor (annual starts, net worth, liquidity).
- Days between first builder contact, first partner interest, LOI, and funding; step durations beyond the 20-30 minute intake.
- Conversion rates by step (contact to intake, intake to LOI, LOI to close).
- Whether the Landmark 24 and Arixa terms are the partners that fund the 5-75 home product.
- Reconcile buy-box lot range (10-75 here vs 10-70 in CLAUDE.md) and the loan-size band to lots.
- Artifacts that may hold more but were not read: Capital Submissions Spec, Capital Partner Ledger, Capital Advisory for Builders, Ellington Partnership Deck, Newcastle Facility Options, Arixa vs Standard Line, Stage A Before and After.
