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
**Subject:** Sourcing: what I need from you, in one place

Ron,

You were out yesterday, so here's everything in one place. We'll walk through it this morning with Keenan.

**Bottom line**
- Ben and Mike got their first 19 builders yesterday and start calling now. Contacts are already loaded.
- They need to work the Loop out of HubSpot, and right now they have no view connected to it.
- You're the critical path: the sequence, one view per rep, three new fields.

**What I need from you, in order**
1. **The Loop sequence**, one rep first. 6 touches in 15 business days: calls Day 1, 6, 11; emails Day 3, 8, 14. Emails are tasks the rep edits and sends, nothing auto-sends. A reply stops it. Only "Loop" builders go in (10 of the 19).
2. **API access for sequences** plus four Loop fields (Loop arm, Loop start date, Project name, Filing to mention). I store the key myself as a secret.
3. **A "My Rough" view per rep**: their builders, next task, Loop step. I'll build it with you.
4. **Three new company fields** our system fills: Past lenders · Other live projects · Project to call about (name and address).
5. **Parent company links**: can reps set a parent company themselves? If not, can you turn it on?
6. **Two builders still need a direct contact**: Massengill Design-Build (only the main line and general inbox) and Rock Service Station (nothing yet, and the company match isn't confirmed).

The full spec is on the "What must be true in HubSpot" page. The owner cleanup is in my other email (Friday). Lifecycle Stage stays with your Domestique automation.

**Keenan**, I'll also cover your side: the county health meter for the reps, the missing plat dates, entity merges (Durham Building / Garman), and repo access.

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
| 25–30 | Two missing contacts; Ron's questions; dates | Ron's order of work |

## Attachments to add
- Allocation (19): Ryan's "First Focus list for Nov 30th".
- Contacts needed (23 timely builders, 31 rows incl. header): `runs/2026-11-30/ron-monday/contacts-needed.csv` (branch `ron-monday-2026-11-30`).
- Cleanup files: `runs/2026-11-28/hubspot-writes/hubspot-import-remaining-1284.csv`, rollback `blank-owner-remaining.csv`, `runs/2026-11-28/cleanup-v2/tag-fixes.csv`.

## Check
- Sent-mail history read 2026-12-01; only three emails reached Ron since 2026-11-20, none about the Loop.
- Hopper conflict resolved: the 2026-11-30 `owner-blank-20.csv` listed Hopper, but today's master list (`owner-to-blank-master.xlsx`) has none of the 19 allocated builders.
- The 1,284 cleanup is still marked "proposal, not approved" in `runs/2026-11-30/ron-monday/README.md`; item 8 is worded as "not urgent" for that reason.
- Ground rules: agents never write to HubSpot until Ron approves the permissions; the key never appears in email or chat.
