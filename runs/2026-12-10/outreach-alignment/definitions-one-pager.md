# Two definitions for the funnel (draft for Ryan, Trevor, Ron)

Draft 2026-12-10, from "Systems Outreach Alignment" (Trevor: "those two things have to be defined in order for us
to build a system around it"). Source of the gates: PLAN.md section 11 and `rules/prioritization.json` intake.gates.

```
Raw signal ──► QUALIFIED LEAD ──► Loop (sequence) ──► Engaged ──► Quick check ──► PROJECT CREATED (deal)
 (Keenan)      definition 1        HubSpot Lead         reply /      rep confirms     definition 2
               6 gates, proven     stage: Attempting    connected    the project      Lead stage: Qualified
               HubSpot Lead: New                        Lead: Connected               Deal: New Submission
```

## 1. A lead is qualified when all 6 gates pass, each proven by a named source

One lead = one project (parcel) of one builder. Unknown is a fail, never a pass.

| # | Gate | Passes only if | Proof (named source) | Fails / waits as |
|---|---|---|---|---|
| 1 | Real homebuilder | builds homes for sale; not a land developer, vendor, nonprofit | Keenan's Builders tab + builder role check | NOT_A_BUILDER / BUILDER_UNCONFIRMED |
| 2 | Real project | 5+ single-family lots, named, on a filed plan or recorded plat | Keenan's filing | UNDER_5_LOTS / LOTS_UNKNOWN |
| 3 | Truly theirs | the parcel owner matches the builder | Keenan's filing + Elementix parcel owner (two sources) | NOT_THEIRS / NO_SITE |
| 4 | Timely | in or near its call window; not already building | filing date + permit count | TOO_LATE / NO_DATE |
| 5 | Not financed | open construction loans cover under 75% of its lots | Elementix loan check | LOAN_IN_PLACE / LOAN_UNCLEAR |
| 6 | Reachable | a deliverable email or working phone for a decision maker | HubSpot → Keenan → Elementix | — / NO_CONTACT |

- All 6 at "verified" → qualified automatically. Anything else is an exception, worked by pattern, not one by one.
- Accuracy check: the rep's Quick check on every first conversation + 10 leads sampled weekly. Target 90%+;
  auto-qualify pauses after 2 weeks under 80%.
- **On qualify, the app creates in HubSpot:** the company (reuse after the duplicate check, else create) + the Lead
  (one per project, carrying parcel, address, filing). Then the Lead is allocated to a rep.

## 2. A project (deal) may be created only when the rep confirms it on a conversation

| Must be true | Proof |
|---|---|
| The builder engaged (reply, connected call or meeting; not a voicemail) | HubSpot activity |
| The rep's Quick check confirms: the project is theirs, lots and stage right (or fixed) | Quick check save |
| The builder needs capital for it (no loan lined up, or open to terms) | Quick check: "financing lined up?" |

- Then: Lead → **Qualified**; a Builder Deal Pipeline deal → **New Submission**, associated to the Lead, company and contact.
  Lead fields (parcel, filing) carry over. Deal owner = company owner.
- Not a fit on the call → Lead → **Disqualified** with a required reason. No deal.

## Trade-offs to ratify (Trevor flagged these)

| Choice | Option A (tight, today's rule) | Option B (looser) | Pick |
|---|---|---|---|
| Gate 3 unknown (no site address) | wait for Keenan's APN | qualify on Keenan alone, flagged | A: 1 wrong builder costs a Rough slot |
| Gate 5 unclear loan | rep asks on the call, lead still qualifies | hold | A: the call answers it cheaper |
| Deal trigger | Quick check confirms need | any engaged builder with a named project | A: keeps Capital Review rate > 80% |
