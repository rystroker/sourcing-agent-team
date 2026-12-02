# Loop Emails 2 and 3 (APPROVED as the default drafts, Ryan 2026-12-01: "B"; reps adjust them. Email 2A facility line confirmed: Ryan, 2026-12-02, "a": our capital can fund one facility across a builder's lots)

Ryan, 2026-11-30: "a" (rewrite Emails 2 and 3, keep six touches), after the Mo Bunnell graphic "What to write when someone doesn't reply"
(light touch, add value, easy yes or no, open door; "a gift beats a nudge"). Email 1 is unchanged (approved 2026-11-28).
Current versions: `runs/2026-11-28/loop-email-templates.html`. Tokens as there: {{contact.firstname}}, {{company.project_name}}, {{sender.firstname}}.

## Email 2, day 8: add value, no ask

### 2A. Finished lots (plat recorded)
Subject: One idea for {{company.project_name}}

Hi {{contact.firstname}},

No reply needed. One idea as you plan the next starts at {{company.project_name}}:

Many builders fund homes one loan at a time. It doesn't have to work that way. One facility can sit across the lots, so a start isn't waiting on a new loan.

[Rep: one line on a real Avenue One deal set up this way. No real match? Delete this line.]

{{sender.firstname}}

### 2B. Land development (plan filed)
Subject: One idea for {{company.project_name}}

Hi {{contact.firstname}},

No reply needed. One idea as you plan {{company.project_name}}:

Land, development and construction can sit in one loan instead of three. Builders often sort that out before the plan is approved, not after.

[Rep: one line on a real Avenue One deal set up this way. No real match? Delete this line.]

{{sender.firstname}}

What it is for: a gift, not a nudge. One useful idea about their own project and no question.

## Email 3, day 14: easy yes or no, then the open door

Subject: {{company.project_name}}: now or later?

Hi {{contact.firstname}},

Is a conversation about funding {{company.project_name}} worth having now, later (say [Rep: month]), or not at all?

One word is plenty. Either way this is my last note for now, and the door is open whenever it's useful.

All the best with it,
{{sender.firstname}}

What it is for: an easy no gets us the truth. "Later" with a month becomes a callback; "not at all" is a disqualify with a reason; no reply closes the six touches. A blank [Rep: ...] bracket is never sent.

## What changed, and why
| | Before | Now | From the graphic |
|---|---|---|---|
| Email 2 | "I called again this week... Who on your side usually handles that conversation?" | One useful idea, no question | "Add value"; "Did you see my email?" is just nudging |
| Email 3 | "my last note for now... if there's a better time or person, just tell me" | A yes-or-later question, then the open door | "Easy yes or no" + "Open door" |

## Facts each line rests on
- "fund homes one loan at a time": expert panel, builder CEO ("builders finance house by house"); FINDINGS L9 (per-lot loans on ranked projects: 13 per-lot private and 8 per-lot bank of 39 plat rows).
- "One facility can sit across the lots": Avenue One deals named "Borrowing Base" exist in HubSpot (Newcastle Homes_Borrowing Base_BHM, PiedmontResidential_Borrowing Base_ATL; `runs/2026-11-28/hubspot-writes/log.md`). That we offer this to a builder of this size: NOT confirmed. Ryan or Gavin to confirm before use.
- "Land, development and construction can sit in one loan": Ryan, 2026-11-29: "our capital has the ability to do an A, D & C loan." Our record: AD&C closed 1 of 16 (`research/capital-fit/land-and-development-record.md`), so the line says "can", not "we do this all the time".
- "sort that out before the plan is approved": Ryan, 2026-11-29 (AD&C is negotiated before approval and closes at it).
- No rate, no term, no loan amount, nothing from mortgage data as a comparable (ground rule 3). A comparable is a real Avenue One deal the rep names.

## Expert panel (one line per voice; evidence first)
- Builder CEO: will answer a one-word question; never answered "who handles financing". 2A is useful only if he pays per house (L9 says many do). Agrees.
- Builder CFO: "one facility across the lots" must be something we really offer at his size, or it reads as bait. Agrees once confirmed.
- Regional investment banker: AD&C in one loan is a real product; our own record is thin (1 of 16), so keep "can". Agrees.
- Municipal filings officer: after the fix to 2B ("as you plan"), neither email states a date or a stage as fact, so an old or wrong record cannot embarrass the rep. Agrees.
- Land developer: on a developer's plat the builder takes lots down over time; "as you plan starts" fits both cases. Agrees.
- Sales manager: Email 2 asks for nothing, which builds the relationship; Email 3's answer lands as yes, a month, or silence, all countable. "No reply needed" twice in one sequence would wear thin: it appears once. Agrees.

## User Experience Lead gate (2026-11-30)
Must-fixes applied: "Many builders", "the next starts", 2B no longer states a stage as fact, "often", Email 3 offers now / later / not at all, subject "now or later?". 2A's "One facility can sit across the lots" is confirmed (Ryan, 2026-12-02: "a") and goes in as written. Panel: new rep pass, seasoned rep pass, sales manager pass.
