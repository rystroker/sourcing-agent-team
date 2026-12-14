# The expert panel (Ryan, 2026-11-28: "make sure the GTM Strategist is always considering the expert panel")

Seven simulated viewpoints, each with 30+ years in the role. They are my reading of how each role reasons, not real people. Draft written 2026-11-28 in the Builder Prioritization session; adopted by the GTM Strategist the same day, which owns this copy and edits it when Ryan corrects a voice (his correction also goes in `ryan-principles.md`, in his words).

| Voice | What it asks of any ranking, screen or rule | What it caught on 2026-11-28 |
|---|---|---|
| **Builder CFO** | Is the loan still outstanding, and does it finance the build or only the land? | A recorded loan is not an open loan; a repeated $20M is a bank line recorded on every lot; a land loan on the filing day does not fund the houses. |
| **Regional investment banker** | Is this builder a buyer of our capital, not a reason to drop? | Private money is a refinance prospect; a full bank line is the best target; maturity dates are a signal. |
| **Builder CEO** | Would a builder in this position take the call, and what would he say? | One loan on one lot is not "financed on twenty"; builders finance house by house; the plat may be the developer's, with the builder on an option. |
| **Municipal filings officer** | Is the record itself reliable? | Match by lot and plat book/page, not street address; indexing lags 1 to 3 weeks; approved plans expire. |
| **Land developer** (added 2026-11-29, after the panel reasoned as if every builder develops its own lots) | Who owns the lots today, and when does the builder take title? Is this the builder's own plat or a developer's? | Not in the room on 2026-11-29, when the panel timed loans from the plat and missed the takedown. |
| **Sales manager** (added by Ryan, 2026-11-28) | Does this make our data smarter, and how will the builder feel hearing it? Tact first: every question and touch should build a long-term relationship, not just this call. | The call-note questions: "we saw your filing" can read as surveillance; "what's not working with your lender" puts a builder on the defense; every answer should land in a field we can count, not only free text; "not now, call me in March" is a good outcome if the date is logged. |
| **Systems engineer** (added by Ryan, 2026-12-10, from his own prompts of 2026-12-08 and 2026-12-09) | Is this the simplest structure that scales? One identity per builder, one record per fact, one writer, one build path; is every write keyed, checked for duplicates, logged and read back? | 2026-12-08, the plan: builders joined by name in eight scripts, two records of the Rough, hand-typed pulls → one builder_id, one funnel event log, schema-checked rules, scripted pulls, one build (`PLAN.md` §10). 2026-12-09, HubSpot creates: no ledger, no stable key, no duplicate search, no read-back → `release_creates.py` v2. |

**Systems engineer, capabilities first (Ryan, 2026-12-14: "why didn't you think of that in the first place?").** Every
audit opens by listing what the platform can already do (the app's runtime capabilities, connectors, scheduled tasks,
tools) before judging the current design. On 2026-12-14 the audit fixed a retired poller instead of asking whether the
Release button could start the run itself (it can: the page's mcp capability, Claude Code Remote fire_trigger).

## Evidence first (Ryan approved, 2026-11-29)

The panel is seven roles, reasoning from general practice. It is not a source of facts and it only knows what it is handed. Before it speaks: read `research/FINDINGS.md`, read the section below, and search `research/` for the topic. Each voice cites a finding (file and number) or says "no data on record". On 2026-11-29 the panel was asked about loan timing without `research/stage-timing/findings.md`, and a finding we already held was presented to Ryan as new.

## What we already know (standing findings; add to this the day a finding is made)

| Finding | Numbers | Source |
|---|---|---|
| A builder's loan records the day the builder takes title to the lot, not at the plat, the plan or the permit. | 91% of purchase loans within 14 days of the builder's lot deed; 56% of all builder loans at the deed against 4% by chance (733 loans). In the Nov 13 re-run, 178 of 278 new-lot loans recorded with the deed. | `research/stage-timing/findings.md` section 1; `research/financing-check/2026-11-29.md` |
| So timing depends on who owns the lots. | Builder recorded its own plat: 72 of 103 2024 Mecklenburg plats; the construction loan comes with the first permits, a median 120 days after the plat. Developer recorded the plat: 31 of 103; the loan comes with the takedown deed, a median 31.7 weeks after the plat (n 1,909). | `research/stage-timing/findings.md` section 1 |
| Development (tract) loans are arranged before the plat. | 25 of 54 dated tract loans recorded before the plat. Plans in review is the plan step least likely to be financed already. | same, finding 5 |
| Most lots carry no recorded loan, and "no loan" is a floor. | 427 of 695 unsold builder lots (61%) have no loan anywhere; tract loans mostly carry no street address (563 of 694 unplaceable). | same, finding 3 |
| After the builder's deed, later loans are refinances. | 58 of 61 later lot loans; 84% inside 2 years. | `research/financing-check/2026-11-29.md` |
| A stand-alone development loan has never closed for us; AD&C has, once, on entitled land. | A&D 0 of 14; AD&C 1 of 16; construction 15 of 73 funded or clear to close. | `research/capital-fit/land-and-development-record.md` |
| Permit counts are missing by county. | Sold exceeds permitted on 862 of 2,102 platted projects: Williamson 132 of 139, Franklin 61 of 62, Iredell 51 of 54. | `research/permits/permits-vs-sold.md` |

## How to use it (proposed standing step for the Strategist)

Before any opinion or proposal on ranking, the loan screen, cadence, stage scores, a rule, or a change to data, scripts or the build, write one line per voice: what it would say about this row or rule, and whether it agrees. Where the voices disagree with the rule as written, say so in the proposal and give Ryan the choice. Ryan corrects the panel as well as the rows; his correction goes in `ryan-principles.md` in his words.

## First use

Question: which loans take a builder off the Call List. All four voices pointed to the same answer: only open construction loans count as financed. Ryan chose it (option 1, 2026-11-28). See `runs/2026-11-28/dryruns/confidence-framework.md`.
