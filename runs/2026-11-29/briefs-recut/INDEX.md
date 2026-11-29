# Briefs re-cut: three samples, 2026-11-29

Samples for Ryan and a reviewer. No Gmail drafts, no HubSpot writes, nothing sent. Recovery and question-form wording is DRAFT, not yet approved by Ryan.

Blocked / flagged
- Hooks printed by `scripts/hooks.py` for these three sites (saved as `hooks-sample.csv`; the real `runs/2026-11-29/hooks.csv` was restored after the script overwrote it with these three rows).
- Comparables: Proof left out on all three. Hopper's Sam Newell has no comparables row (the script ran on Mountain Park Village: no match); Peachtree is not in the comparables run; Four Corners has two (Raleigh HOLD deal, Charlotte deal 14 months old and later lost) but the project is already building homes, the hook is neutral, and comparables are not approved by Ryan.
- Skip Tracing on hold: contacts are HubSpot records only. Hopper's Bart Hopper is Disqualified, so not used.
- Jev doctor 2026-11-29: see `runs/2026-11-29/jev-doctor.json` (hook_choice in shadow).

Decisions: 2 made (0 cached), 0 auto, 2 escalated, 2 shadow (not acted on), 0 dry-run, 996 Jev input tokens

| builder | rep | contact chosen | hook | draft id | words |
|---|---|---|---|---|---|
| Hopper Communities | Ben Conte (HubSpot owner) | Marcus Hughes, VP of Finance | land development (rule); opener = hook, ask form first | none (sample) | 194 |
| Peachtree Residential | Ben Conte (HubSpot owner) | David Borreson, CEO | none, neutral opener (ambiguous row; Jev in shadow, finished lots p=0.68) | none (sample) | 180 |
| Four Corners of Charlotte | Ben Conte (HubSpot owner) | Romil Chudgar (title not on record) | none, neutral opener (ambiguous row; Jev in shadow, none p=0.79) | none (sample) | 191 |

Word counts are of the brief text excluding link URLs and markdown marks.

## Not flat-footed check

| builder | fact most likely wrong | opener as the builder hears it | line that covers it |
|---|---|---|---|
| Hopper | where it stands: Sam Newell plan not found on the county site under that name (research/plan-approvals/2026-11-29.md) | Ask form first: "Is that yours?" asserts nothing | "Good to know, thanks. The county had your name on it. What are you working on these days?" Log: not their project |
| Peachtree | where it stands: no filing date; and whether anyone ever read our email (only an auto-reply on record) | Ask form names no date or stage | "Glad it's moving. What's next in your pipeline?" Log: stage as told, CFO's right address |
| Four Corners | who funds it: Kiavi and Anchor come from our own 2025 note | Ask form asks who funds the homes; brief says the lenders are our note | "Makes sense. How's that setup working? Anything you'd change?" Log: the lender |

Ownership of the project is not in doubt for any of the three (no contradiction flag on the master ranking), so none is blocked.
Read-back as the rep: the call can be made from the brief alone. One lookup remains for Hopper: Gavin's pricing range and whether non-recourse is offered, which the brief says is not on record (`rules/prioritization.json` capital_fit, still_open_for_gavin).
