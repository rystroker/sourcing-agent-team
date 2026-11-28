# Rule proposals from the 2026-11-28 five-market run (for Ryan; nothing in `rules/` changed)

**Update:** P1 and P2 are superseded by `confidence-framework.md` (version 2), which asks one question: which loan kinds count as financed.

Rules version applied: 2026-11-27.8. Each item shows a dry run. One decision per message when this goes to Ryan; the order below is my order.

## P1. A "project-facility" drop needs evidence the amount fits the lots

**Gap.** Three of the four new-market loan drops rest on thin evidence, not on a loan we can see financing the project:
- Garman Homes (Tupelo Junction South Ph3, Orange NC, 30 lots): one First National Bank loan recorded on the filing date (2026-07-21) on 3 lots; the amount is $20,000,000, the same figure Elementix repeats on six First National Bank loans for this builder across Orange, Wake and Forsyth. A repeated round number across counties is a master facility ceiling, not a loan sized to 3 lots.
- McKee Homes (The Walk @ East Village, Johnston NC, 20 lots): Regions $20M recorded per lot (2026-04-22, 2026-07-30) plus a $4M loan on 5 lots; 7 of 20 lots have a recorded loan.
- Scott Lee Homes (Big Pine 2, Johnston NC, 12 lots): one $2.7M United Community Bank loan recorded the day the land was bought for cash (2025-05-20, the filing date), on one lot; a house there sold 2026-05-18.
The fourth, GFO Home (10 of 11 lots under two $660k Prosperity loans), is a clean cluster drop and is not in question.

**Why it matters.** The rule drops a row on a "project-facility" classification at any coverage; per-lot and cluster loans under 75% of the lots only flag ("building one loan at a time", Ryan 2026-11-27, *Per-lot loans are intel, not a drop*). The classifier cannot tell a facility from a lot loan when the amount is recorded as a ceiling on each lot.

**Proposal.** Classify as project-facility (drop) only when the loan covers or is secured by the whole site or tract, or its amount is plausible for the lots named; an amount repeated unchanged on 3 or more lots or across counties, or a loan dated the filing day on a land purchase, is `unsure` (row ranks, flag, Clean-up line).

**Dry run** (`dryruns/loan-evidence/`, same inputs, those three rows classified per-lot with the lots the screen found): Garman Homes returns at rank 2 (p_financed 0.35, "3 of 30 lots financed"), McKee Homes at rank 14 (0.47, 7 of 20), Scott Lee Homes at Next up 13 (0.34, 1 of 12). Everything else keeps its order. Judgment call dropped: 6 becomes 3.

## P2. A loan recorded before the filing, still open on most lots, counts as site-tied

**Gap.** The screen only counts loans recorded on or after the filing date. Suwanee Preserve (Forsyth GA, 21 lots, plat 2026-05-08): the dated screen is clean, but a $2.1M 36-month loan recorded 2026-02-28 sits unsatisfied on 17 of the 21 lots and three finished homes have since sold under per-lot HomeTrust loans. By the literal rule this is `keep` at 0.9. I recorded it `unsure` (0.55) so a person decides; it ranks #1 in Next up (score 0.618, not ranked: Building-homes rows follow filings).

**Proposal.** A loan recorded within 120 days before the filing and not satisfied counts as site-tied when it names the site's lots (same screen, same 0.85 gate).

**Dry run.** 17 of 21 lots is 81%, over the 75% line, so Suwanee Preserve would drop. It is the only row of the five markets this changes today. Atlanta's best row would then be David Patterson Homes (Next up, score 0.594, not loan-screened yet).

## P3. Which cap

Rules `daily_cap` is 8 per rep x 2 reps = 16 (`approved: false`); yesterday's list used 20 as an override. Today's official list uses 16. Dry runs of the same inputs at 20, 25 and 50 are in `dryruns/cap-20/`, `cap-25/`, `cap-50/`. New-market rows in the ranked list, before option 1 was applied: 4 of 16, 5 of 20, 8 of 25, 13 of 46 (today's list with option 1: 6 of 16). At cap 50, 13 rows have no loan screen yet (screen them before they are dealt); 6 more Wake rows cannot be screened at all. This is the Strategist's dashboard row A (hand of 25 per loop), not a Builder Prioritization rule.

## Not proposals, noted

- **Wake County** (Raleigh's biggest, 241 sheet rows): 6 builders in the window, none ranked, the best at Next up 14 (score 0.494). p_financed is 0.50 "not screened", flagged "loan screen not possible (Wake)". It does not crowd the top, so no rule is needed today.
- **Johnston County plats are undated** (20 of 25 project rows in the new markets): six Johnston builders sit in Unverified stage. Keenan's plat-index ask (CLAUDE.md Open items) already names Johnston (20 of 21 undated).
