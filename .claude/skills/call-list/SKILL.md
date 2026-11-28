---
name: call-list
description: 'Refresh today''s builder Call List only (Builder Prioritization agent), without the rest of the morning cycle.'
argument-hint: '[market order, cap or re-queue notes, e.g. "Charlotte first", "cap 10", "requeue: Nest Homes"]'
context: fork
agent: builder-prioritization
background: false
---

Build today's Call List as described in your agent file: step zero
`python3 -I lib/jev_decide.py --doctor --date <today>`, pull the sheet snapshot if today's
is missing, run `scripts/prioritize.py`, make the two judgment calls (HubSpot match via
`scripts/match_hubspot.py`, whose Jev pass settles what it can, plus your adjudication of
the rest; Elementix loan screen into `runs/<today>/decisions-loan.csv`), then
`scripts/build_call_list.py`, then the check.
Write to runs/<today>/call-list.md and call-list.csv. Run every script with `python3 -I`.

Instructions for this run from the Strategist or Ryan (may be empty): $ARGUMENTS

Reply with: a Strategist pass first (the rows Ryan is likely to dispute, which principle in
`.claude/agent-memory/gtm-strategist/ryan-principles.md` each strains, what you would change),
then the Blocked / flagged section, the tier and drop counts, the eval agreement, what the
check found, and the top 10 ranked rows with each builder's projects.
