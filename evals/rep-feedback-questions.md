# Rep feedback: three things to find out (Ryan, 2026-11-27)

> **Call-note version approved by Ryan, 2026-11-28 (final, with the sales manager lens).** Rep asks Q1 always, Q2 and Q3 if the conversation allows:
> 1. "Congrats on [project]. I saw it moving through the county. How's it coming along? Are roads and utilities in yet?"
> 2. "How do you usually fund the land work and the homes? If you could change one thing about it, what would it be?"
> 3. "What would it take for you to start more homes next year?"
> Then five HubSpot company fields (Ron creates them): Project stage (rep), Current lender, Homes planned next 12 months, Call outcome (needs capital / has a lender / timing off / wrong person / dead), Callback date. A callback date creates a call task for the owner on that day (HubSpot workflow) and puts the builder in the Call List's "due today" section.
> The sections below are the earlier design; the label fields still apply.


> Capture: Ryan locked (2026-11-27, stage-research session) that the after-call capture is built by
> Keenan in Avenue OS, HubSpot or elsewhere (one outcome tick plus stage at first touch, filing
> date, lost reason; spec in `research/stage-timing/build-plan.md`). Agents build no interim
> columns. The three items below are what the rep tries to learn on the call; the fields the rep
> ticks afterwards are Keenan's, and `scripts/eval.py` reads them once shipped.

Ryan: only the most critical questions with the biggest return on effort, each answering several
unknowns; the rep gets the next call and judges capital need, not rank. Q1 is multiple choice with
"other"; Q2 is a goal the rep reaches in their own words. The answers are the label set for every
rules change.

## 1. Where is the project right now? (ask; tick one)
- [ ] plan under review with the county
- [ ] approved, bonding or posting the improvements bond
- [ ] plat recorded, lots finished, no homes started
- [ ] lots finished, selling some lots to others
- [ ] building homes
- [ ] other: ______

Answers for us: the stage, the sheet's accuracy, whether we led with the right project.

## 2. Goal: find out whether the money for THIS project is already arranged, and if so what kind.
Ask it your own way. Come back with:
- funded today: nothing yet / one loan per house as they go / a bank line (who) / a project or
  A&D loan (who) / own cash / lot sales
- if there is a line or lender: does it cover this project, and would they consider another lender
  for the rest (room / appetite)

Answers for us: p_financed by stage, per-lot vs facility, the bank-line rule, and whether there is
a deal for us at all.

## 3. When do you next need money for it, and roughly how much? (ask)
Months from now, and a dollar figure if they'll say it.

Answers for us: capital urgency, the recency window, and the call outcome.

## After the call, the rep's own two fields
- reached: yes / voicemail / wrong person / bad number
- outcome: interested / not now (date) / not a fit (why)

Eval label: money needed within 12 months or interested = call; not a fit, or a project loan
already in place = skip; later = wait. Corrections to a stage, a funding assumption or a timing
become principles-log entries in the rep's words and a rules diff for Ryan.
