# Ron + Keenan walkthrough, 2026-12-01 (draft for Ryan; nothing sent)

## What Ron has had from Ryan so far (Gmail, sent, checked 2026-12-01)
| Date | Email | Status |
|---|---|---|
| 2026-11-23 | "Lifecycle Stage - simplify to 6 stages, all automatic" | Ron: lifecycle is automated by Domestique, do not touch. Settled by phone the same day. |
| 2026-11-24 | "Next Step: Skip Tracing" (how key contacts are found) | No reply from Ron on record |
| 2026-11-25 (cc) | "Parent Builder Names" (to Deeba) | Ron only cc'd |

Nothing on the Loop, the sequence, the allocation, the rep view or the new fields has gone to him. So one combined email.

---

## Email (Ryan's voice)

**To:** Ron · **Cc:** Keenan
**Subject:** Sourcing: everything you need from yesterday, in one place

Ron,

You were out yesterday, so here's everything in one place. We'll walk through it this morning with Keenan.

**Bottom line**
- Ben and Mike got their first builders yesterday (19 total). They start calling now.
- They need to work from HubSpot. Right now they don't have a working view connected to it.
- You're the critical path: the sequence, one view per rep, and three new fields.

**What I need from you, in order**

1. **The Loop sequence.** One per rep (Ben, Mike). 6 touches in 15 business days, at least 3 calls. Pattern: Day 1 call, Day 3 email, Day 6 call, Day 8 email, Day 11 call, Day 14 email. Every email lands as a task/draft the rep edits and sends. Nothing auto-sends. A call and an email on the same day is fine. Templates are ready (Email 1 approved, Emails 2 and 3 drafted).
2. **API access for sequences**, so the system can build each rep's sequence and enroll their builders. I'll store the key myself as a secret. Never in email or chat. Plus four Loop fields on the company: Loop arm, Loop start date, Project name, Filing to mention.
3. **A "My Rough" view for each rep.** Their allocated builders, next task, Loop step. I'll help build it with you.
4. **Three new company fields** the system fills and you load:
   - Past lenders (from Elementix)
   - Other live projects (from Keenan's sheet)
   - Project to call about: name and address
5. **Parent company links.** Can reps set a parent company on a builder themselves? If not, can you turn that on?
6. **Owners for the 19 allocated builders.** List attached (Ben 9, Mike 10). Deal owner = company owner.
7. **Contacts.** 23 timely builders still have no named decision maker (list attached). And I still need your process for finding key contacts (my 11/24 email), so skip tracing can start.
8. **The cleanup**, as one batch with a rollback file: clear the owner on 1,284 never-engaged companies, 191 company-type fixes, merge the two PresPro records, City Choice to Homebuilder. Not urgent for this week.

We won't touch Lifecycle Stage. That stays with your Domestique automation.

**Keenan**, on the call I'll also cover what's on your side: the county health meter for the reps, the missing plat dates, entity merges (Durham Building / Garman), and repo access.

Thanks,
Ryan

---

## Meeting agenda (30 min, Ryan + Ron + Keenan)
| Min | Topic | Decision or output |
|---|---|---|
| 0–5 | Where we are: allocation done, reps calling, the Loop | Ron and Keenan up to speed |
| 5–15 | Sequence + API access + Loop fields | Ron's yes and a date |
| 15–20 | "My Rough" view and the three new fields | Build the view together after the call |
| 20–25 | Keenan: health meter, plat dates, entity merges | Owners and dates |
| 25–30 | Owners for the 19, contacts for 23, cleanup batch | Ron's order of work |

## Attachments to add
- Allocation (19): Ryan's "First Focus list for Nov 30th".
- Contacts needed (23 timely builders, 31 rows incl. header): `runs/2026-11-30/ron-monday/contacts-needed.csv` (branch `ron-monday-2026-11-30`).
- Cleanup files: `runs/2026-11-28/hubspot-writes/hubspot-import-remaining-1284.csv`, rollback `blank-owner-remaining.csv`, `runs/2026-11-28/cleanup-v2/tag-fixes.csv`.

## Check
- Sent-mail history read 2026-12-01; only three emails reached Ron since 2026-11-20, none about the Loop.
- Conflict to fix before sending: `owner-blank-20.csv` (2026-11-30) blanks the owner of Hopper Communities, which Ryan allocated to Ben the same day. The Strategist reconciles the owner list against the allocation first.
- The 1,284 cleanup is still marked "proposal, not approved" in `runs/2026-11-30/ron-monday/README.md`; item 8 is worded as "not urgent" for that reason.
- Ground rules: agents never write to HubSpot until Ron approves the permissions; the key never appears in email or chat.
