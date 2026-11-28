# Priority framework for the Call List (draft for Ryan, 2026-11-27)

How the information we hold on a project turns into a priority the GTM Strategist can
reason about. Every number lives in `rules/prioritization.json`; this file explains them.

## 1. The question behind every row

A builder needs outside capital at two moments, each marked by a county filing:

| Filing | What it means | What is needed next | Loan that would show up in records |
|---|---|---|---|
| **Plan filed** (`Project (plan filed)`) | Lot count approved, no plat yet. Land is owned; roads and utilities are ahead. | Acquisition and development (A&D) money, soon. | A development loan, recorded against the parent tract, usually after the plan and before the plat. |
| **Plat recorded** (`Project (subdivided)`, no homes started) | Roads and utilities are in. Lots exist as collateral. | A construction loan, now. This is our product. | Construction or lot loans against the new lots, usually within months of the plat. |
| **Building homes** | Permits or sales exist. | Only the remaining unpermitted lots can still need money. | Per-lot construction loans already recorded. |

So "stage recently entered" is the #1 signal, and the stage date means something
different in each row: a filing date for the first two, a permit or sale date for the
third. Ranking sorts the two filing stages together by date and puts Building-homes rows
after them.

## 2. Which is least likely to be financed: planned or platted?

**Planned.** A plan-filed project has not started the work that needs capital, so the
loan it needs is still ahead of it. A platted project has already paid for horizontal
work (from a development loan, a bank line or its own cash), which shows capacity, and
the construction loan that follows a plat is normally recorded within months. Today's
screen agrees: of the plan rows screened, none had a site-tied loan; of the recent plat
rows, one in seven did; of the Building-homes rows, eight of 27 did.

The spec still puts **platted first**, because the loan it needs is our product and is
needed now, while a plan-filed project needs A&D money soon. The framework keeps both
ideas apart: `stage_need` scores urgency and fit, `p_financed` scores the chance the loan
is already there. The Strategist weighs them.

## 3. `p_financed`: the graded loan match

Probability that this project already has its loan. Built from the three-part Elementix
screen (entity, site box, related LLCs), never binary:

| Evidence | p_financed |
|---|---|
| A mortgage tied to the site after the filing, by the builder or a sister LLC | 0.95 → row dropped |
| No screen run | 0.50 (unknown) |
| Record name has no Elementix entity | 0.50 (unknown; clean-up item) |
| Entity found, site box clean | prior by stage (plan 0.10, plat 0.15, building 0.35) + age (up to +0.30 / +0.50 / +0.40 over 730 days) |
| Entity found but no site-level check possible | at least 0.35 |
| Bank facility of $5M+ in the metro within 12 months, no site tie | at least 0.60 (Ryan to decide if this should be higher) |
| Screen "unsure" (unplaceable same-county loans, financed buyer of a site parcel) | at least 0.60 |
| Ceiling without a site-tied loan | 0.85 |

Each row carries `p_financed_basis` saying which lines applied. The numbers are priors
for Ryan to review; they get calibrated against `evals/call-list-labels.csv` once labels
exist (and against Keenan's per-project loan column once it exists).

## 4. Priority components and the one rank

Urgency of capital outranks amount of capital. Recency and stage need carry 0.65 together;
lots in play is a 0.05 nudge.

| Component | Weight | Score 0–1 |
|---|---|---|
| recency | 0.40 | 1 at the filing date, 0 at 730 days, linear |
| stage_need | 0.25 | plat 1.0, plan 0.7, building 0.4 |
| unfinanced | 0.20 | 1 − p_financed |
| relationship | 0.10 | Customer / Pipeline / Engaged 1.0; Working, Sales Ready 0.6; Known 0.4; not in HubSpot 0.5; Recycle 0.3; Disqualified 0.2 |
| lots_in_play | 0.05 | lots in play / 150, capped at 1 |

The lot band (10–70) is a gate in `scripts/prioritize.py`, not a score.

**Lots in play** = lots on the lead filing + lots on the builder's other qualifying plats
and plans filed inside the recency window + undated qualifying rows at half weight.
Building-homes rows do not count: their capital is found. **Projects in play** is the
count of those same filings. Both are columns on the Call List next to the footprint
text. A small urgent project outranks many lots in play: 150 lots in play is worth 0.05
of score, while 100 days of recency is worth about 0.055.

**One rank.** Rows are ordered by the score, with one hard rule on top: filing-based rows
(plat recorded, plan filed) come before every Building-homes row, because a permit date
is not a filing. The CSV keeps `date_rank` (pure filing-date order) so a reviewer can see
where the score moved a row and why; the `why it ranks here` sentence spells out each
component. No second rank appears on the list.

## 5. Whose job this is

- **Builder Prioritization** applies `rules/prioritization.json` exactly, every morning.
  It holds no opinion about weights.
- **GTM Strategist** owns the opinion: it reads `date_rank` against `rank`, the
  `p_financed_basis` and the Clean-up list, and proposes weight, prior or window changes
  as a diff to the rules file, scored against `evals/call-list-labels.csv`, on the daily
  dashboard with its evidence. It sends the clean-up lines to Keenan, Ron and the reps.
- **Ryan** approves or declines each proposal; nothing changes without his yes, and every
  change is a line in `rules/CHANGELOG.md`.

## Ground-rule note

CLAUDE.md rule 3 says mortgage data has one use: dropping a project with a recorded
loan. `p_financed` is that same use, graded: it only ever lowers a row for being likely
financed, and it never appears in a brief or any other score. The wording in the spec
should say so once Ryan approves this framework.
