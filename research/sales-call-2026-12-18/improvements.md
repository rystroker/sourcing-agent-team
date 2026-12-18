# Improvements from the end-of-week sales call, 2026-12-18

**Top pick: put a builder-specific email draft under "Log a call" on the call sheet. Both reps said writing the email takes most of their outreach time.**

- Call: "Sales: End of Week Outreach Review", Fri 2026-12-18, 1:31–1:53 PM ET. Ryan, Ben, Mike, Keenan, Kayla Doyle.
- Sources: Claude Meetings `01a28a67-2560-7059-b105-4d23258e860f` (full transcript with names, used for the quotes); Fireflies `01MA56RBNBWQXEVHZA13S4JDRG` and `01MA56RNJJ04B4JAB92DHEFSJ9` (summaries only).
- Times are ET. Quotes are short and taken word for word from the transcript.
- Repo state checked against `origin/main` @ `de2711e6`, 2026-12-18 18:59 UTC.

## What's working (wins)

| Signal | Who, time |
|---|---|
| Reps use the call sheets every day | Ben 1:33 "I'm using it on a daily basis to check in." |
| The list is producing projects | Mike 1:34 "we've gotten a couple of projects this week that came directly from this." |
| Outreach has a clearer purpose | Mike 1:34 "way more purposeful than ... how we were previously conducting our outreach." |
| The Scoreboard reads right | Ben 1:50 "it looks accurate for me"; Mike 1:50 "this looks accurate to me." |
| Week 3 Scoreboard on screen | Mike 3 new builders engaged vs Ben 2; Project submissions 2 vs 2 |

## Ranked improvements

Impact = how directly the item raises Project submissions. Size: S = a format or data change, M = one build thread, L = a new pipeline or a dependency on someone else.

| # | Improvement | Who said it (quote, time) | Where it lands | Already done? | Size | Impact on Project submissions |
|---|---|---|---|---|---|---|
| 1 | **Re-run the gates on builders already in a Rough.** Late, no-address, no-contact and no-date rows stay on the list today | Ben 1:45 Niblock "look how far back"; Ben 1:46 Pinnacle "I have no address ... the timeline isn't there"; Ben 1:46 Evans Coghill "no one to call"; Mike 1:48 "CMC doesn't have a date"; Ryan 1:46 "in the new gate system ... these wouldn't make it through" | gate engine (`gates.py`), `rough.py`, Call Sheets › The Rough | **No.** D-057 holds every allocated project as "allocated", so it is never re-gated. About 100 leads were passed by hand before the gates existed. Ryan said "we'll remove those" (1:46) for 5 named builders. That is a one-builder call (D-047); the repeatable rule is not set | M | **High.** Rough slots stuck on dead rows slow refills, and refills feed submissions. Ben 1:48: "the point of this is to be targeted" |
| 2 | **A builder-specific email draft under "Log a call"**: copy and paste, built from HubSpot history, prior engagement, recently closed deals in the same metro, and similar projects | Ben 1:38 "that's what takes the most time"; Mike 1:39 "specific to a builder and the builder situation"; Ryan 1:40 "add a like suggested outreach email right below like log a call" | Call Sheets › Project Status panel; Outreach Prep agent | **Built on this branch (Ryan, 2026-12-18: "turn the outreach prep back on to focus on this task").** Outreach Prep is on, scoped to call-sheet drafts (`rules/workers.json`); `scripts/email_drafts.py` puts a "Suggested email" under "Log a call" on 58 of 58 cards. Samples: `draft-samples.md`. Briefs and Gmail drafts stay off | M | **High.** This is the reps' biggest time cost. It also means the Loop can start from a draft ("hit send ... kicks off a loop", Ryan 1:37) |
| 3 | **A "Bad / questionable lead" button** on each Rough row. It sends the lead back to Ryan for review and frees the slot | Ben 1:47 "can you create something that like we can send these back to you?"; Ryan 1:49 "a little like button ... puts it back into allocated ... to dive deeper" | Call Sheets row control → shared app db → gate feedback panel (GTM) | **No** for Rough rows. The "Rep feedback → gates" panel (branch `claude/feedback-all-gates`) reads only Quick checks on engaged builders. HubSpot Disqualified notice exists (D-034) | M | **High.** It gives the gates labeled misses. Ryan's ~800 leads are expected to net 15–20%, and these labels tune that |
| 4 | **Rep email examples → a style file for drafts.** Pull the last year of builder outreach, keep first-touch emails only, and mark which ones got a reply | Keenan/Room 1:41 "if you guys can send all the emails you've drafted that would probably help"; Ryan 1:41 "identify which of them worked and which of them didn't ... filter it down to the original email" | `research/` analysis; Outreach Prep style input; `evals/` | **No.** `runs/2026-11-27/reply-rate-by-touches.md` counts replies by touch, not by email wording | M | Medium. It makes #2 good rather than generic. Mike agreed to provide examples (1:44 "I can get you those") |
| 5 | **No HubSpot task or reminder emails for Loop days.** Reps want the draft, not a nudge | Ben 1:37 "I don't think I need an email per se telling it to me ... it just clutters email"; Mike 1:38 "I would agree with that" | Ron's Sequence spec (OI-21, `scripts/hubspot_sequences.md`) | **Contradicts the current spec.** OI-21 builds 6 tasks per rep. Mike 1:36: "I don't know that I know what you guys are talking about." Keenan 1:36: "We might need to check with Ron" | S (spec edit) | Medium. It avoids building something reps say they won't use |
| 6 | **Weaver Homes points at the wrong HubSpot company** (Pennsylvania instead of Fayetteville NC) | Mike 1:49 "it's still associating to the wrong company record ... there's 2 Weaver homes" | Ron's list; company match | **On Ron's list as item 1** (`runs/2026-12-18/ron-hubspot.md`: 56012774916 PA vs 61859839855 NC). Not fixed yet | S | Low on its own. It is one case of a wider risk: there are 3 Weaver records in `duplicates.md` |
| 7 | **Large and franchise builders show up in the Rough** (e.g. Arthur Rutenberg Homes franchise) | Ben 1:33 "larger builders or maybe not groups we're necessarily would target" | `rules/prioritization.json` `capital_fit` | **Open.** `capital_fit.still_open_for_gavin` lists "size range". There is no builder-size gate | S–M (after Gavin answers) | Medium. It protects rep time |
| 8 | **Wrong-industry company in a Rough** ("SSC ... it's a painting company") | Mike 1:47 | Homebuilder gate (gate 2/3, D-055) | **Partly.** A Homebuilder gate exists. SSC was likely allocated before the gates (D-057), so this is the same fix as #1 | S | Low on its own. It is covered by #1 |
| 9 | **Scoreboard: show where each submission came from** (from the call list vs from other work) | Mike 1:50 "I've only had one project submitted from this call list ... I don't know if this is picking up HDI" | Scoreboard agent; Scoreboard tab | **No.** `scoreboard.md` counts HDI_VCI_KNX; the builder never entered Engaged, and the deal has no company link (Ron item 30) | S | Low. It tests the agents' own score (call-list builders → submissions) |
| 10 | **"AI smart notes": 2–3 bullets summarizing the builder's HubSpot history**, as an alternative to a full draft | Mike 1:42 "a section that's like ... AI, like, smart notes ... gives you a couple bullets" | Project Status panel ("Our history" / "Know this") | **Partly.** The panel already has "Our history", "Know this", "Deals like this one" and "Similar projects". It has no summary of notes or email bodies | S–M | Medium. It is a fallback if #2 waits on the Sequence |
| 11 | **Loop status check with Ron.** Nobody on the call knew where the Sequence stands | Ryan 1:35 "where does that stand?"; Keenan 1:36 "We might need to check with Ron" | PLAN.md OI-21; Ron's Friday list | **Open since 2026-12-01** ("Being built"). The CEO step is still live=false (OI-03) | S (one ask) | Medium. It unblocks #2 and #5 |
| 12 | **Lead volume and quality vs counties.** Decide between more counties and better filtering of the current data, so reps get enough leads to hit the numbers | Ryan 1:51 "do we need to double the number of counties, or do we need to refine identifying which leads ... are actually valuable?"; Ryan 1:52 "new leads like for fucking Monday" | Signal Explorer intake; Keenan's county coverage | **In progress** (held research D-076, gate tuning). There is no written Monday target | L | High, but upstream |

**Count: 12 improvements; 5 wins.**

## Decisions Ryan needs to make

1. **Re-gate builders already in a Rough (#1).**
   - A: every morning, re-run the gates on all Rough rows. A row that fails Timely, Address or Contact leaves the Rough with its reason, and the slot refills the next morning. This narrows D-057 for Rough rows only.
   - B: flag those rows "fails today's gates" on the call sheet and let the rep pass on them (no auto-removal).
   - **Pick: A.** Ryan already said these "wouldn't make it through". A keeps the Rough at 25 live builders without a per-builder call (D-047).
2. **Where Loop reminders live (#2, #5).**
   - A: drop the HubSpot task reminders from the Sequence spec. The trigger becomes a ready-to-send draft on the call sheet, and sending it starts the Loop.
   - B: keep Ron's 6-task Sequence as specified and add drafts on top.
   - **Pick: A.** Both reps said task emails "clutter" and the draft is what saves time.
3. **Lift the Outreach Prep pause for call-sheet drafts only (#2).**
   - A: resume drafts now as copy-paste text on the call sheet (no Gmail), ahead of the Sequence.
   - B: keep the pause until OI-21 ships.
   - **Pick: A.** The pause was tied to the Sequence integration, and a draft shown on the panel does not depend on it.
4. **Builder size cap (#7).**
   - A: ask Gavin for a size range this week, then add a gate.
   - B: no cap; reps pass on large builders by hand.
   - **Pick: A.** The question has been open in `capital_fit` since before the gates existed.

## Quick wins we can ship as format changes

- [ ] Call sheet: a red "Past window" tag on any Rough row whose call window is LATE, so the rep sees it at a glance. Display only; no rule change. Owner: UX Lead.
- [ ] Call sheet: on Rough rows, show "No address · No date · No contact" chips next to the builder name, using fields already on the card. Owner: UX Lead.
- [ ] Scoreboard: a "from the call list" marker beside each Project submission (builder was in a Rough or My Engaged Builders when it submitted). Owner: Scoreboard. Uses only HubSpot plus the ledger, so it stays within ground rule 7.
- [ ] Project Status panel: move "Deals like this one" and "Our history" above the lender table. Those are the facts Mike said he looks for when writing an email (1:39). Owner: UX Lead.

## Action items said on the call (for tracking)

- [ ] Mike: send examples of builder outreach emails (1:44).
- [ ] Ben: work through Adeo and Marbella today; both are new this week (1:47).
- [ ] Ryan: bad-lead button, refine gates, new leads by Mon 2026-12-21, upload the transcript (1:49–1:52).
- [ ] Keenan / Ryan: check the Loop Sequence status with Ron (1:36).
- [ ] Ron: Weaver company association (already item 1 on his list).
