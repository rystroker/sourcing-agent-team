# Ron + Keenan walkthrough, 2026-12-01 (draft for Ryan; nothing sent)

## What Ron has had from Ryan so far (Gmail, sent, checked 2026-12-01)
| Date | Email | Status |
|---|---|---|
| 2026-11-23 | "Lifecycle Stage - simplify to 6 stages, all automatic" | Ron: lifecycle is automated by Domestique, do not touch. Settled by phone the same day. |
| 2026-11-24 | "Next Step: Skip Tracing" (how key contacts are found) | No reply from Ron on record |
| 2026-11-25 (cc) | "Parent Builder Names" (to Deeba) | Ron only cc'd |

Nothing on the Loop, the sequence, the allocation, the rep view or the new fields has gone to him. So one combined email.

---

## Email (Ryan's voice) — revised 2026-12-01 after checking today's work

Already done today, so left out: contacts (our system added a decision maker for 17 of the 19 allocated
builders, `runs/2026-12-01/hubspot-writes.csv`), Loop/Control arms (10 / 9, `cadence-arms.csv`), and owners
(Ryan's 8:00 am email "Owner to BLANK - master list, Ron implements Friday 12/4"; none of the 19 allocated
builders are on that list, checked 2026-12-01).

**To:** Ron · **Cc:** Keenan
**Subject:** Sourcing: three things I need from you

Ron,

You were out yesterday, so here's where we are. We'll walk through it this morning with Keenan.

Ben and Mike got their first 19 builders yesterday and start calling now. Three things from you:

1. **The Loop sequence**, so the reps can run it out of HubSpot. One rep first. 6 touches in 15 business days: calls Day 1, 6, 11; emails Day 3, 8, 14. Emails are tasks the rep edits and sends, nothing auto-sends. A reply stops it.
2. **API access for sequences**, so our system can set up each rep's sequence and enroll their Loop builders (plus the four Loop fields it fills: Loop arm, Loop start date, Project name, Filing to mention). I'll store the key myself as a secret.
3. **A skip tracing plan, starting with the live builders.** Our system found a decision maker for 17 of the 19; Massengill Design-Build (main line only) and Rock Service Station (nothing yet) are the first two. Then the next builders queued for the Rough. How do you find them, and what do you need from me? (Same ask as my 11/24 email.)

The detail is on the "What must be true in HubSpot" page. Owner cleanup is in my other email (Friday). Lifecycle Stage stays with your Domestique automation.

**Keenan**, I'll cover your side too: how reps see a builder's past lenders, its other live projects, the address of the project they're calling about, and parent company links (your call how); the county health meter; missing plat dates; entity merges (Durham Building / Garman); and repo access.

Thanks,
Ryan

---

## Meeting agenda (30 min, Ryan + Ron + Keenan)
| Min | Topic | Decision or output |
|---|---|---|
| 0–5 | Where we are: allocation done, reps calling, the Loop | Ron and Keenan up to speed |
| 5–15 | Ron: Loop sequence + API access | Ron's yes and a date |
| 15–20 | Ron: skip tracing plan, live builders first | Ron's process and first dates |
| 20–25 | Keenan: how reps see lenders, other projects, address, parent links; health meter; plat dates; merges | Keenan's plan |
| 25–30 | Questions, dates | Who does what by when |

## Attachments to add
- Allocation (19): Ryan's "First Focus list for Nov 30th".
- Contacts needed (23 timely builders, 31 rows incl. header): `runs/2026-11-30/ron-monday/contacts-needed.csv` (branch `ron-monday-2026-11-30`).
- Cleanup files: `runs/2026-11-28/hubspot-writes/hubspot-import-remaining-1284.csv`, rollback `blank-owner-remaining.csv`, `runs/2026-11-28/cleanup-v2/tag-fixes.csv`.

## Check
- Sent-mail history read 2026-12-01; only three emails reached Ron since 2026-11-20, none about the Loop.
- Hopper conflict resolved: the 2026-11-30 `owner-blank-20.csv` listed Hopper, but today's master list (`owner-to-blank-master.xlsx`) has none of the 19 allocated builders.
- The 1,284 cleanup is still marked "proposal, not approved" in `runs/2026-11-30/ron-monday/README.md`; item 8 is worded as "not urgent" for that reason.
- Ground rules: agents never write to HubSpot until Ron approves the permissions; the key never appears in email or chat.
