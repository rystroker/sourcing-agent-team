# Ron: outstanding HubSpot items (as of 2026-12-08)

Checked read-only in HubSpot on 2026-12-08 where possible; items already done were dropped (TruForge Homes now exists,
62139887013). For the Friday 2026-12-11 batch, 3 pm ET. Each item: what, why, rollback.

## Urgent
- [ ] **1. Weaver Homes: three records.** 56012774916 (weaverhomes.com) and 61859839855 (weaver-homes.com, 910 area
  code) are both Mike's; the Rough tracks 57101861239, which no longer reads in HubSpot. Say which record is Mike's
  Fayetteville builder (likely 61859839855, where Mike's Dec 1 email sits) and merge or rename the other.
  Why: Mike's work lands on a record the Rough can't see. Rollback: check before merging (merges can't be undone).
- [ ] **2. Builder Deal Pipeline: require a reason to move a deal to HOLD.** Why: Ryan's rule, a deal cannot go to HOLD
  without a reason. Rollback: make the field optional again.
- [ ] **3. Company properties for the Loop: callback date (date), call outcome (dropdown), cadence arm (Loop / Control).**
  Create them, or name existing ones (is `latest_call_outcome` the one to use?). Why: the Rough needs them to track
  callbacks and the split test. Rollback: delete the properties.

## Email and call logging (new, 2026-12-08)
- [ ] **4. Turn on "Automatically create and associate companies with contacts"** (Settings > Objects > Companies),
  and run it on existing contacts. Why: emails only count toward a builder's Loop when the contact is linked to the
  company; some of Ben's work is missing from the call sheets. Rollback: turn the setting off.
- [ ] **5. Link contact [email:scottcommunities.com:861cc7c9a4ed3d5b] to Scott Communities (31385767760).** Why: Ben's active thread
  ("Connect next Tuesday", Dec 3) shows no company. Rollback: remove the association.
- [ ] **6. Make "Associated company" required when a rep logs an email or call by hand,** if HubSpot allows it.
  Rollback: make it optional again.
- [ ] **7. A CEO mailbox (or a property) so the Day 3 CEO reply can be told apart from a rep's email.** Why: Ryan sends
  the CEO reply; today HubSpot can't tell it from the rep's own emails, so the Loop status can't credit it.

## Record clean-up (carried)
- [ ] **8. Fix the name "Massengill Deisgn and Build" → "Massengill Design-Build" (30631757861).** Still misspelled
  today. Why: the typo keeps the Call List from matching it. Rollback: rename back.
- [ ] **9. Company 60790990962 has no name** (domain echsc.com, owner Mike). Add the name or merge it into the right
  record. Why: Mike's sent emails sit on it.
- [ ] **10. Concept 8: confirm 39089794103 "Concept Eight" is Ben's builder.** 29863267955 "Concept Builders Inc" is a
  different company (different domain): no action on it.
- [ ] **11. Confirm six HubSpot matches:** Windstone Crossing Inc, Victory Builders of America, Upright Builders,
  Brandywine Homes, CW Audubon Two, Lob West (candidates in `runs/2026-12-07/decisions-hubspot.csv`).

## Data model (carried, CLAUDE.md open items)
- [ ] **12. Deal properties: county stage at first touch, county filing date, loan-need date; a required Lost reason**
  (142 of 155 lost deals have none). Why: the closed loop needs them.
- [ ] **13. Loop as a HubSpot Sequence per rep:** 6 efforts in 10 business days (D1 call + Email 1, D3 CEO reply, D5
  call, D6 Email 2, D8 call, D10 Email 3), and approve the permissions for the agents to write each rep's Loop
  sequence and the Loop company fields.
- [ ] **14. Call-note template, and a reminder that reps log every call** (texts logged as a call with "Texted").

## Waiting on Ryan (FYI, no action yet)
- 161 companies still owned by Christopher Hubler; 39 new filings routed to owner clean-up at intake today. Ryan decides
  which go blank and which go through clean-up; then Ron sets owners in one batch.
