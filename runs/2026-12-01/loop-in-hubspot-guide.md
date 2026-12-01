# The Loop in HubSpot (draft for Ryan; text first, page after approval)

Ryan, 2026-12-01: "The openers can be used as default drafts, but we want the sale reps to be able to adjust them."
Replaces, for the sequence, "Ron's Implementation Checklist" (`runs/2026-11-28/loop-sequence-build-sheet.html`, never sent; its
after-call fields, cleanup and 2,000-contact items are dropped).

---

## Part A. Build spec (for Ron)

**Bottom line**
- One sequence per rep, called **The Loop**: six tasks over 15 business days. Nothing sends by itself.
- Emails come pre-filled with our default drafts. The rep can change any of them before sending.
- Build it for Ben first. Once it works for one builder, turn on Mike.

**The six steps (business days)**
| # | Day | Task | Note on every task |
|---|---|---|---|
| 1 | 1 | Call | "Mention the filing: see Filing to mention. Log the call with a disposition." |
| 2 | 3 | Manual email: Email 1 | Default draft, rep edits and sends |
| 3 | 6 | Call | same note |
| 4 | 8 | Manual email: Email 2 | Default draft, rep edits and sends |
| 5 | 11 | Call | same note |
| 6 | 14 | Manual email: Email 3, closes the Loop | Default draft, rep edits and sends |

Days 15 to 20 are a reply window. A call and an email on the same day are fine if the rep wants.

**Settings**
- Manual email tasks only. No automated sends.
- Stop on reply or meeting booked.
- Business days only.
- Tasks land in a queue per rep named **The Loop**.
- Each call step: tick "pause the sequence until the task is completed" (proposed, Ryan to confirm), so the next email never goes out before the call is made.
- The rep's dashboard is HubSpot's **sales workspace** (Prospecting): today's, overdue and tomorrow's Loop tasks, calls included, worked one by one in the prospecting queue with HubSpot Calling. Needs a Sales seat (Sales Hub Professional or Enterprise).

**Who goes in**
- Only builders marked **Loop** (9 of the first 19, per the Strategist 2026-12-01; list: `runs/2026-12-01/cadence-arms.csv`). Never **Control** builders.
- One primary contact per builder (already loaded for 17 of 19).

**The default drafts, and how reps adjust them**
- Email 1 (approved 2026-11-28) has two versions: 1A finished lots, 1B land development. The rep picks the one that fits the builder.
- Emails 2 and 3: the 2026-11-30 rewrite (Ryan, 2026-12-01: "B"): Email 2 one useful idea, no ask; Email 3 easy yes or no, then an open door. Text: `runs/2026-11-30/loop-emails/emails-2-3-draft.md` (branch `ron-monday-2026-11-30`); defaults in `scripts/hubspot_sequences.py`.
- Email 2 also has two versions, picked by the same rule as Email 1: 2A finished lots (plat recorded), 2B land development (plan filed). 2B (one AD&C loan) goes in as written. In 2A the "one facility across the lots" idea is held behind a rep placeholder until Ryan or Gavin confirms Avenue One can fund that.
- Load them as the sequence's templates. Each rep can:
  - edit any email in the task before sending (every send), and
  - save their own version of a template as their new default.
- Fixed for every version: "$3Bn" line only in Email 1; a comparable only if it's a real Avenue One deal, else delete that sentence; no rate or term promises.

**Four company fields the sequence reads**
| Field | Type | Filled by |
|---|---|---|
| Loop arm | Dropdown: Loop / Control | our system, when the Rough is set |
| Loop start date | Date | our system |
| Project name | Single-line text | our system, from the Call List |
| Filing to mention | Single-line text | our system, from the Call List |

**API access** (so our system can set up each rep's sequence and enroll their Loop builders)
- A private app with: sequences read/write, sequence enrollments write, companies read/write, contacts read.
- Ryan stores the token himself as a secret. Never in email, chat or a file.
- Also tell us each rep's connected inbox address. Each rep needs a Sales seat and a connected inbox.

**Two questions back to Ron**
1. Can a task note or email template show the company's "Filing to mention" value?
2. Can contacts be enrolled automatically in our account, or only by the rep?

---

## Part B. Rep walkthrough (Ron uses this to train Ben and Mike, ~15 min)

**Every morning**
1. Open HubSpot's **sales workspace** (Prospecting). The Summary tab shows a card for The Loop with today's and overdue tasks, calls first. Click the number to start the queue. That's today's work.
2. Your Rough is up to 15 builders. A builder leaves when it replies, is disqualified, gets a callback date, or finishes six touches. The next one is added the next morning.

**A call task**
1. Open the builder. Read Filing to mention and Project name.
2. Call. Open with their project, not with us.
3. Call from the queue (HubSpot Calling opens with the task), so the call logs itself. Set the disposition (Connected, Left voicemail, No answer, Wrong number, Texted). Every call, every time.
4. The task completes when the call is logged; the queue moves to the next builder.

**An email task**
1. The draft is pre-filled. Email 1: pick 1A (finished lots) or 1B (land development).
2. Make it yours. Change anything. Mention their filing.
3. Comparable: name a real Avenue One deal, or delete that sentence. Never invent one. No rates.
4. Send. To change your default for next time, save your own version of the template.

**When they reply**
- The sequence stops by itself. Log the reply's outcome as a call note, and set a callback date if they ask for later.
- The builder moves to your Corral. A new builder fills the Rough slot tomorrow.

**Why logging matters**
- Your logged calls and emails are the only way the system sees your work. They drive the Scoreboard, who's next in your Rough, and whether the Loop is working.
- No log, no credit, and the next builder doesn't come.

**Loop vs Control**
- Half your builders are in the Loop (the six tasks). The other half are Control: work them the way you normally would.
- It's a test. After four weeks we'll know whether the Loop wins more replies.

---

## Check
- Steps, days, settings and fields match CLAUDE.md (cadence Option A), Ron's "What must be true" page (2026-12-01) and `scripts/hubspot_sequences.md`.
- Alignment risk: `scripts/hubspot_sequences.py` writes each rep's sequence from their dashboard and updates it when they save. With the dashboard in HubSpot for now, the script must not overwrite a rep's own template edits. Flag for the Strategist before the script is switched on.
- Emails 2 and 3: Ryan chose the 2026-11-30 rewrite ("B", 2026-12-01).
- HubSpot features from knowledge.hubspot.com (prospecting queue, sales workspace, sequence call tasks), read 2026-12-01; confirm in our account, as names and betas vary by plan.
- Not yet reviewed by the User Experience Lead; it reviews before this becomes a page.
