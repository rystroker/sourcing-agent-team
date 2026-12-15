# Walkthrough review: frameworks.html (Next Up, Day Sheet, Slot Board)

Independent reviewer, 2026-11-28. Walkthrough as Ben Conte, Monday 2026-11-30 9:00am, HubSpot in another tab.
Playwright, chromium, 1440x900, dsf 1. Screenshots: `/tmp/claude-0/-home-user-sourcing-agent-team/46f9640a-16a9-5aef-b30e-7ff348e665f4/scratchpad/review-*.png`
(1 Next Up, 1b bottom, 1c card 2, 1d card 18, 1e full page, 2 Day Sheet, 2b to 2d rows, 3 Slot Board, 3b after N, 4 Compare).
Job tested: "enable the rep to turn this outreach into a project that gets presented to capital."

## Data check against `ben-callsheet.json`

All 32 cards compared by script (project, filed date, lots, bucket, HubSpot id, every contact name and phone, last note date, gist and source). **No value mismatches.**
Five read in full: Garman (1), Hopper (2), Stoneworks (3), Four Corners (20), Gracepoint (23). Problems are in how the data is presented, not in the copy:
- **Hopper (2):** the "Decision maker" chip shows a green check for **Bart Hopper, President**, the contact the red flag directly above it says is **marked Disqualified**. The card puts Marcus Hughes first; the chip was not changed to match.
- **Hopper (2):** "Last time" is an internal research note ("Note · Research note. Research note: ...", with the words repeated), not a touch. The VP's real ask, Aug 2025, appears only inside that note.
- **Garman (1):** "Financing on record" names two different banks, "First National Bank in Pinckneyville" (on the project) and "First National Bank (PA)" (the $20M line). The lender chip just says "First National Bank (on record; confirm)". Also, the callsheet's own `financing_line` reads "screen says drop (0.95) ... the project already has a lender". The card softens this to a talking point and gives no reason the #1 call survived the screen. It does survive under the "construction loans only" rule, because lot loans are on 3 of 30 lots, but the card never says so.
- **Four Corners (20):** the lender chip shows a green check (have it) for "Kiavi, Anchor", yet the financing line says "No loan on record on the project itself". It should be amber (partial). The phone shows unformatted ("+17047132602").
- **Gracepoint (23):** matches; the office line and mobile are split correctly.

## Verdict per framework

All three render the same project file, so the card-level failures (must-fix 1 to 7) fail all three. Results per framework:

### 1 Next Up: FAIL
- Call 1 from the screen: the phone (tel: link) is on the card with 0 clicks to find it. Dialing takes 1 click on a softphone, or 2 (O, then Call in HubSpot) to place the call where the cadence can count it. Still to look up: why Garman is Warm (the 2025-02-13 reply or meeting is not on the card) and which First National Bank finances the site.
- "Yes, we need money": the chips show 4 have, 1 partial and 3 to get (type, amount, timing), which makes it clear what to ask. Nothing says what to do next: no "create the New Submission deal" step, no list of deal fields.
- Call 2: 1 click or key (L), but you first come back from the new HubSpot tab. There is no Back, no Skip and no undo. The "Up next" rows cannot be clicked. A reload resets you to card 1.
- Must-fix specific to Next Up: add Skip (with a reason) separate from "Logged it", so an undialable card (8 of the 15 Rough) is not marked as logged. Make "Up next" clickable. Persist the position.

### 2 Day Sheet: FAIL
- Call 1: the same card is selected on load, so dialing takes 0 to 1 clicks. The lookups are the same as Next Up.
- "Yes": same as Next Up.
- Call 2: 1 click on the row, but **that click also opens a new HubSpot tab and takes focus**. You cannot preview a builder with the mouse without spawning a tab (only J/K previews). The tick means "opened", not "called or logged", so by the afternoon you cannot tell done from looked-at. A reload clears every tick.
- The list shows about 9 of 32 rows at 1440x900. Rows carry no flag marker (the five "Before you call" warnings are invisible from the list) and no "no phone" marker.
- Must-fix specific to Day Sheet: a row click selects only (opening HubSpot is a separate button or key). Add a called/logged mark kept apart from "opened". Show a flag and no-phone marker on each row.

### 3 Slot Board: FAIL
- Call 1: same card on load, 0 to 1 clicks.
- Call 2: N then Enter. "Do this next (N)" really means "go to the next one not opened"; the label reads as if it acts on the current card.
- The Loop pips are hard-coded: the first pip is always the "due" one (`n===0` in the code), whatever the step. The six Loop pips also appear on the 17 Warm tiles, which are not in the Loop. At load only 3 of the 15 Rough tiles are visible, so the "15 slots" idea is below the fold. The file pane scrolls (728 vs 638px), which puts the after-call fields out of sight.
- Must-fix specific to Slot Board: drive the pips from the real step. Remove the pips from Warm tiles. Rename "Do this next" to "Next not opened".

## Ranked must-fix list (most severe first)

1. **The card gives no path from "yes" to a Project submission.** No step says "create the Builder Deal Pipeline record at New Submission". The deal fields to fill are not named (`requested_loan_amount`, `requested_close_date`, `product_name`, `recourse`, `number_of_units`), and nothing links to or prefills them. The package to request (site plan, sources and uses, pro forma, track record; `submission-facts.md`) is missing. The "After the call: set these 5" box asks for stage, lender, homes planned, outcome and callback, **not** amount, timing or structure, and its footnote admits those 5 fields do not exist yet. The rep is told to set fields that are not in HubSpot.
2. **8 of the 15 Rough slots cannot be called on Monday.** Seven have no contact and no HubSpot company (skip tracing is on hold), and Risewell has two contacts with no phone. Every card still says "Day 1: call". This breaks the Rough rule (15 workable prospects) and the cadence (at least 3 logged calls); without a HubSpot company the calls cannot be logged at all. Fill those slots only with builders that have a dialable decision maker, or show them as "not yet callable" outside the 15.
3. **The Hopper decision-maker chip contradicts its own flag.** It shows a green check for the contact marked Disqualified. Derive the chip from the first callable, non-flagged contact.
4. **The opener is the cold Q1 for every Warm builder.** Stoneworks is a customer with 2 funded deals and a meeting on 2026-11-16. Riverway's CEO asked for terms on 2026-11-23. Both get "Congrats on [project]. I saw it moving through the county." For Warm rows, lead with the last conversation and keep Q1 for the Rough. The Q1 text itself matches the approved wording exactly.
5. **Warm cards never say why they are warm.** The last reply or meeting (callsheet `last_contact`, e.g. Garman 2025-02-13) and the past deals are missing, and "Last time" shows only the latest outbound touch, which usually reads "no reply logged". The rep has to open HubSpot before call 1 to know the relationship. That is the "look up elsewhere" failure.
6. **The date conflicts with the plan.** Riverway ("this is that call") and MTY are flagged as calls Ben offered for **Dec 1 or Dec 2**, yet both sit in Monday 2026-11-30's fixed order at 15 and 16. Next Up forces them on Monday. Schedule them as callbacks on the offered day.
7. **Some "Before you call" flags need a pre-call lookup the page cannot do.** Clarity: "Confirm before you call" who builds the project. Caruso: "Agree who calls before Monday" (Mike vs Ben). Stoneworks: HOLD reason "not on record". These belong in a pre-Monday clean-up for Ryan, not in Ben's 9am order, or should sit at the bottom.
8. **The rules on the page contradict each other on the daily cap.** Monday shows 15 new Rough builders at Day 1. `rules/prioritization.json` `daily_cap.new_builders_per_rep` is 1 (and `new_builders_per_day_team` is 5 in the same block). The page notes this as a "risk" and does not resolve it. The Strategist must set one number and the page must show it.
9. **Every "Open in HubSpot" opens a new tab and takes focus** (`window.open(...,'_blank')`). By the afternoon that is up to 32 HubSpot tabs, and every click loses the dashboard. Reuse one named window (`window.open(url,'hubspot')`), which is what "beside HubSpot" needs.
10. **Progress is lost.** No state survives a reload in any framework (no storage), and there is no done/called mark separate from "opened". Persist the position and marks per day in localStorage, wrapped in try/catch.
11. **The cadence is not shown beyond "Day 1: call".** The page never shows day 3, 6, 8, 11 and 14, the 15 business days, the minimum of 3 logged calls, or the next step's date (Day 3 email on Wed 2026-12-02). The approved Email 1 template with the "$3Bn" line is not linked from the email address, which is a blank mailto. The Warm rows carry Loop steps ("Day 1: call") even though Warm builders are not in the Loop.
12. **The labels and numbers in the outcomes strip are off.** "Engagement 25.2% (100 of 397)" is Ben's blended **reply** rate (`runs/2026-11-27/conversion.md`), not engaged/attempted by lifecycle, and the label omits "Ben" while the Capital Review gauge says it. CLAUDE.md's 23% is the pooled figure. Rename it "Ben's reply rate (cold builders)" and cite the run file. Capital Review 77% (20 of 26) vs above 80%, 10 submissions a month and the gate for +5 slots all match the rules.

## Nice-to-haves (max 5)

1. Say county project names in spoken form inside the opener ("LONG CREEK", "DSLC- POWELL COTTAGE COURT", "Plat 11149 (Goodnight)", "Anderson Creek , Anderson Creek Club" are read aloud as written). Drop "Are roads and utilities in yet?" for projects already building homes (e.g. Scott Felder, 10 of 24 permitted).
2. Fix the name casing: "Eht of Texas", "Hch Santa Fe LLC", "Build Raleigh, LLC". Format the phone numbers consistently.
3. Reclaim the top 250px (draft banner, h1, tabs, idea bar, preview bar, four gauges), which repeats on every tab. Collapse the gauges to one line during calls. The design-review notes below each workspace ("User panel", "Risks") are for reviewers, not reps.
4. Show chip sources inline (today they are on hover only), and drop the two-line truncation on the partial chips (Hopper's and Caruso's loan-type text is cut off).
5. Show the five dated plats with no date ("Plat recorded (date not on record)": Brookline, RiverWILD, McKinley, Classica, Peachtree) as a weaker "why now", or rank them below the dated rows.

## Which framework best serves the job

- **Day Sheet, with Next Up's "Logged it / next" bolted on.** The Monday list holds callbacks that are due on certain days (Riverway, MTY), rows that cannot be called and pre-call clean-ups. A rep has to see and choose across the day; Next Up's fixed tunnel forces a false "Logged it" to get past any of them.
- It keeps the full project file on screen beside the list at the lowest build cost. The Ready for Capital chips, which are the part of the page that actually moves a call toward a submission, are equally good in every framework.
- Slot Board's value (Loop pips per slot) depends on step history that does not exist yet, and today it draws wrong pips and puts most of the Rough below the fold. Revisit it once the Loop has two weeks of logged steps.

## Fixes, round 2 (UX Lead, 2026-11-28; self-check only, still "Draft, not yet reviewed", independent re-review owed)

Playwright, chromium, 1440x900, screenshots `.../scratchpad/r2-*.png`; no page errors, no horizontal overflow. Not changed by instruction: Q1 opener text, daily cap and staging, rule numbers.

| # | Must-fix | Round 2 |
|---|---|---|
| 1 | No path from "yes" to a Project submission | Fixed. Every card has "They need capital -> start the Project submission": create the deal in the Builder Deal Pipeline at New Submission, 9 fields pre-filled with source or marked "ask" (project and location, units, site stage, loan type, recourse, requested amount, requested close date, current lender, decision maker), each with its deal field, plus the package to request. After-call box points to it; "fields do not exist" wording replaced by "write them in the call note until Keenan's fields exist". |
| 2 | 8 of 15 Rough cannot be called | Mitigated, Ryan's call pending. Kept in place, marked "Can't dial yet: no contact on record / no phone on record, next: Ron's skip trace", sorted after the 7 dialable Rough (Warm: Classica after the dialable Warm). Disposition buttons disabled on them. |
| 3 | Hopper chip green for a Disqualified contact | Fixed. Chip now names Marcus Hughes (first callable) and says Bart Hopper is Disqualified: do not call. Rule applied to all rows. |
| 4 | Cold Q1 for Warm | Not changed by instruction (warm variant pending Ryan). Still open. |
| 5 | Warm cards never say why warm | Fixed. "Why warm" line: last reply or meeting date (callsheet last_contact), lifecycle in plain words, past deals with stages. |
| 6 | Riverway and MTY fixed on Monday | Fixed. Moved out of Monday's order to a "Callbacks, Dec 1 or Dec 2" band at the end, with a banner and source. |
| 7 | Pre-call lookups in flags | Not changed (belongs to Ryan's clean-up list). Still open. |
| 8 | Daily cap contradiction | Not changed by instruction (Strategist). Still open. |
| 9 | HubSpot opens a new tab each time | Fixed. One named tab "hubspot" (tested: two opens, one extra tab). |
| 10 | Progress lost, tick means opened | Fixed. Tick = called and logged with disposition (Connected, Verified Contact, Left voicemail, No answer, Texted); "opened" is a separate mark; kept across reload (localStorage in try/catch, per-viewer only). Day Sheet row click selects only; rows show flag and no-phone markers. Next Up has Skip (with reason), Back, clickable Up next. Slot Board "Do this next" renamed "Next not opened". |
| 11 | Cadence not shown | Fixed. Rough cards show Day 1 call, 3 email, 6 call, 8 email, 11 call, 14 email, 6 touches in 15 business days, at least 3 calls, next step Wed 2026-12-02. Slot Board pips driven from the step; no pips on Warm tiles. Email 1 template link not added. |
| 12 | Engagement label | Fixed. "Replied or met, of cold builders attempted": Ben 25.2% (100 of 397), team 23%, source runs/2026-11-27/conversion.md. |
| chips | Four Corners "have"; Garman lenders | Fixed. Every current-lender chip is amber unless a loan on the project is on record (none are): Four Corners, Stoneworks, Copper, McKinley, Spencer Lane. Garman names First National Bank in Pinckneyville (one $20M loan on 3 of 30 lots, 2026-07-21, type unsure) apart from First National Bank (PA) (a $20M line elsewhere), and says why it survives the screen (3 of 30 lots, under three quarters). Source: loan-status-c.csv, decisions-loan-v2c.csv. |
| Slot Board | 15 Rough visible | Fixed. All 15 Rough tiles and the Warm tiles show in the left pane at 1440x900 with no scroll. |

Still open for the Strategist or Ryan: item 4 (warm opener), 7, 8; nice-to-haves 1, 3, 5 not done (spoken project names, top-of-page space, undated plats).

## Review, round 2 (independent)

Second independent reviewer, 2026-11-29. I did not build the page and did not rely on the "Fixes, round 2" table. Ben, Monday 2026-11-30 9:00am, HubSpot beside the page.
Playwright, chromium, 1440x900, dsf 1, plus 390x844 and `colorScheme: 'dark'`. Screenshots: `/tmp/claude-0/-home-user-sourcing-agent-team/46f9640a-16a9-5aef-b30e-7ff348e665f4/scratchpad/rev2-*.png`
(1 Next Up, 1b bottom, 1c call 2, 1d undialable, 1e skip reasons, 2 and 2b Day Sheet, 3 and 3b Slot Board, 4 Compare, m1 to m4 at 390px, d1 to d4 dark). No page errors.
Not failed on (open items pending Ryan): cold Q1 for warm builders, 15 Rough on Day 1 against `daily_cap`, no-phone builders kept in the Rough as "Can't dial yet".

### Data check

I checked all 32 cards by script against `ben-callsheet.json`: project, filed date, lots, every contact name and every phone (as tel: links). **No mismatches.** I read 9 cards in full against `loan-status-a/b/c.csv` and the callsheet `financing_line`: Garman, Hopper, Stoneworks, McKee, Classica, Four Corners, Gracepoint, Suwanee Preserve and MTY. I also scanned the visible text and hover titles of all 32 cards for jargon. Findings:
- **Garman (card 1, the first call):** Financing shows "The screen alone said drop **(0.95)**", which is a probability on a rep surface. The same line says "open **construction** loans cover 3 of 30 lots", but `loan-status-c.csv` records that loan's type as "unsure", and the card says "Type unsure" one sentence earlier.
- **McKee:** "First National Bank $4M **on 5 lots**". `loan-status-b.csv` says "1 address attached in Elementix (52 Watauga Way); earlier screen read 5 lots, **not confirmable** from Elementix record." The card states an unconfirmed fact as true.
- **Suwanee Preserve:** the Current lender chip says "**HomeTrust Bank** (on record; confirm)". Every HomeTrust loan in `loan-status-b.csv` is **satisfied**. The open loan (the $2.1M on 17 lots) is from a lender Elementix does not name ("SUWANEE LENDER"). The chip names the wrong lender as current.
- **Classica:** "Why warm: Last reply or meeting 2026-09-14". The card's own "Last time" shows that this was an **automatic reply** to Ben's mass email. An auto-reply is not a reply under the Definitions, so the warm reason is false.
- **Gracepoint:** Financing names a builder loan recorded 2026-10-07 on the site street, yet the Current lender chip says "Ask who finances this project" (dashed, nothing on record). It should be partial: "loan on the site street 2026-10-07, lender not named".
- **Jargon in hover text on 15 cards:** the Site stage chip title reads "**subdivided** filed 2026-07-21 ...". On the 5 undated plats it reads "subdivided filed not on record **( days)**". The visible text says "Plat recorded" and is fine. Nowhere did I find "tier", "strict" or lifecycle numbers. Lifecycle appears in plain words ("Working", "Customer").
- Matches: Four Corners phone is now formatted and its lender chip is amber. Hopper's decision-maker chip names Marcus Hughes and says Bart Hopper is Disqualified. Garman names the two First National Banks apart. Every gauge number traces to a source: 25.2% (100 of 397) matches `runs/2026-11-27/conversion.md` line 41, and 77% (20 of 26) matches CLAUDE.md.

### Round-1 must-fixes

| # | Round-1 must-fix | Status |
|---|---|---|
| 1 | No path from "yes" to a Project submission | **Verified fixed.** Every card has the block: create the deal in the Builder Deal Pipeline at New Submission, 9 facts each marked have / partly / ask, each with its deal field and source, then the package to request. Small gap: "Site stage" maps to `collateral_type`, an option list (Finished Lots / Entitled Land / ..., `reference/hubspot.md`), but it is pre-filled with "Plat recorded 2026-07-21". The chip should name the option to pick. |
| 2 | 8 of 15 Rough cannot be called | Open item (Ryan). The mitigation works: "Can't dial yet" banner, disposition buttons removed, sorted after the dialable builders. |
| 3 | Hopper chip green for a Disqualified contact | **Verified fixed** (also McKee, Brookline, RiverWILD, Copper). |
| 4 | Cold Q1 for Warm | Open item (Ryan). Not failed. |
| 5 | Warm cards never say why warm | **Partly fixed.** The date, lifecycle in words and past deals now show. What was said in the reply or meeting does not, so for Garman (2025-02-13), McKee, Brookline, RiverWILD, Peachtree and MTY the rep still opens HubSpot to learn what the relationship is about. Classica's warm reason is an auto-reply (see above). |
| 6 | Riverway and MTY fixed on Monday | **Verified fixed.** They sit in a callbacks band (Dec 1 or 2), last in every framework, with a banner and source. |
| 7 | Pre-call lookups in flags | **Not fixed.** Caruso ("Agree who calls before Monday") and Clarity ("Confirm before you call" who builds) still sit in Ben's Monday order at 8 and 14 and need a lookup the page cannot do. Stoneworks is now workable ("Do not discuss it on this call"). |
| 8 | Daily cap contradiction | Open item (Ryan). Not failed. |
| 9 | New HubSpot tab every time | **Verified fixed.** Two opens created one extra tab. |
| 10 | Progress lost; tick means opened | **Verified fixed.** Logged Garman as Left voicemail, jumped ahead, skipped Classica with a reason, then reloaded. Next Up came back at card 16, the Day Sheet kept both ticks, and "opened" is a separate mark. Day Sheet row click selects only (0 new tabs). Rows show note, no-phone and callback markers. |
| 11 | Cadence not shown | **Mostly fixed.** Rough cards show Days 1/3/6/8/11/14, 6 touches in 15 business days, at least 3 calls, and next step Wed 2026-12-02 (correct). Warm cards have no Loop. The Email 1 template ($3Bn line) is still not linked; it is not needed until Day 3. |
| 12 | Engagement label | **Verified fixed.** |
| chips | Four Corners, Garman lenders | **Verified fixed**, but see the Garman (0.95), McKee, Suwanee and Gracepoint findings above. |

### New problems

1. **Enter is hijacked on Day Sheet and Slot Board.** The page-level key handler treats Enter as "open HubSpot" and cancels the default. Tested on Day Sheet: with "Connected" focused, Enter opened HubSpot and logged nothing; with the "1 Next Up" tab focused, Enter opened HubSpot and did not switch tabs. Keyboard users cannot log a call with Enter. Fix: skip the handler when the focus is on a button or link.
2. **The Day Sheet does not move on after a log.** Picking a disposition ticks the row but stays on it, so each call needs an extra click or J. At 1440x900 only 7 of 32 rows are visible (rows are now 3 to 4 lines with markers).
3. **At 390px:** no horizontal scroll on any tab, and Next Up stays usable. On the Day Sheet the project file starts about 3,300px down, below all 32 rows, and tapping a row does not scroll to it. On the Slot Board the file starts about 1,670px down, with the same problem. Both are unusable on a phone without scrolling back and forth.
4. **On the Slot Board, the project file is 1,296px tall in a 622px pane.** The submission chips and the after-call fields are one to two screens below the phone number.
5. **Minor:** the MTY tel: link drops "ext. 100" (the visible text keeps it). Dark mode renders legibly: no text pair below 4.5:1 in the Next Up workspace, and the chips, flags and buttons read well (rev2-d1 to d4).

### Verdict per framework

All three render the same card, so the card-level must-fixes (A to F) fail all three.

**Card-level must-fixes (all frameworks):**
- A. Remove "(0.95)" from Garman, and stop calling the unsure-type loan a "construction loan".
- B. McKee: "$4M recorded on one lot (52 Watauga Way); 5 lots not confirmed".
- C. Suwanee: the open lender is not named; HomeTrust loans are satisfied.
- D. Classica: an auto-reply is not a reply. Fix the warm reason, and check every `last_contact` for auto-replies.
- E. Gracepoint lender chip should be partial, not "ask".
- F. Replace "subdivided" and "( days)" in the Site stage hover text.
- G. Round-1 #7: take Caruso and Clarity out of the 9am order, or resolve them before Monday.
- H. Give "Why warm" a one-line gist of the last reply or meeting. Today the rep has to look it up for call 1 (Garman 2025-02-13).

**1 Next Up: FAIL** (A to H only).
- Call 1: phone, opener, why now and the submission block are on the card; the one lookup left is what Garman said on 2025-02-13 (H).
- "Yes": clear (what to create, 4 have, 1 partly, 4 ask, package to request).
- Log, next, skip and reload all work. This is the only framework that works at 390px.

**2 Day Sheet: FAIL** (A to H, plus must-fix new problems 1 and 3).
- Call 1, "yes" and reload: same as Next Up.
- Logging does not move on (new problem 2).
- Must-fix specific to Day Sheet: let Enter act on the focused button, and on narrow screens scroll to the file on row tap (or put the file first).

**3 Slot Board: FAIL** (A to H, plus must-fix new problems 1, 3 and 4).
- All 15 Rough tiles and all Warm tiles now fit with no scroll, pips are due only on dialable Rough tiles, and Warm tiles have none (verified).
- "Next not opened" jumps to Warm before Rough, while the board shows Rough first.
- The file pane is two screens tall.

### Which framework best serves the job

- **Day Sheet, with Next Up's "log moves to the next" behaviour added and the Enter bug fixed.** Its row markers (note, no phone, callback, ticked, opened) let Ben plan the whole Monday beside HubSpot, which the tunnel cannot.
- **Next Up is now a close second, and the one to use on a phone.** Skip with a reason, Back, the clickable Up next list and the saved position removed the round-1 objection that it forced a false "Logged it".
- **Slot Board stays third.** Its pips carry no information until Loop step history exists (every dialable slot is Day 1 today), and its narrow file pane pushes the submission block, the part that turns a call into a Project submission, furthest out of sight.

## Fixes, round 3 (UX Lead, 2026-11-29; self-check, still "Draft, not yet reviewed", re-review owed)

Build kept in `runs/2026-11-28/rep-dashboard/build/` (`build.py`, `script.js`, `frameworks.round1.html`, `check.py`; run `python3 build/build.py`). Playwright at 1440x900 and 390x844, no page errors, no horizontal overflow. Q1 opener, daily cap and "Can't dial yet" unchanged.

| Item | Round 3 |
|---|---|
| A Garman | Fixed. No "(0.95)" anywhere. The $20M Pinckneyville loan is "type not on record", not counted as a construction loan; the project stays because no open construction loan is confirmed on any of the 30 lots. |
| B McKee | Fixed. "$4M recorded 2026-06-30 against one confirmed address (52 Watauga Way); an earlier screen read 5 lots, not confirmed" (card and hover). |
| C Suwanee | Fixed. "Past lender HomeTrust Bank (loans satisfied)"; the open $2.1M loan has no named lender in Elementix. |
| D Classica | Fixed. Why-warm now says "Not confirmed warm: the only reply on record is an automatic reply to Ben's mass email". **For Ryan: Classica should come off Warm and sit in the Rough (it has no phone either, so it would show "Can't dial yet" there). Other Warm dates may also be auto-replies; HubSpot's last reply date does not say, and I could not check bodies.** |
| E Gracepoint | Fixed. Amber chip: builder loan on the site street, recorded 2026-10-07, lender not named; source decisions-loan.csv. |
| F Jargon | Fixed. "subdivided" and "( days)" removed from every Site stage hover; chip also names the Collateral type option to pick (Finished Lots / Entitled Land). |
| G Caruso, Clarity | Fixed. Each card has a "Check first" instruction with what to check; both sort after the clean Warm cards (positions 13 and 14), Classica last in Warm. |
| H Why warm gist | Partly. Gist shown where HubSpot notes hold it (Stoneworks 2026-11-16 meeting, Riverway CEO asked for terms); every other card says "what was said: not on record" because no reply or meeting text is in the saved pulls (Garman 2025-02-13 included). Getting the text needs a HubSpot read of the reply bodies (Strategist). |
| Email 1 | Link "Email 1 template" (artifact 5cTTpHWve51cP6koESj4Aq) beside the first contact's email on every card. |
| Enter bug | Fixed. Enter or Space on a focused button, link, row or tab activates it; it never opens HubSpot (tested: log and tab switch, no new tab). |
| Day Sheet | Fixed. Logging a call moves the selection to the next dialable row. |
| 390px | Fixed. Day Sheet and Slot Board show the selected file right after the outcome strip, the list below ("Pick another builder"); tapping a row scrolls to the file. |
| Also | MTY tel link keeps the extension; "Next not opened" tries Rough first; Slot Board left pane narrowed so the file pane can use two columns (file still about 1,250px tall, scrolls). |

## Fixes, round 4 (UX Lead, 2026-11-29; self-check, still "Draft, not yet reviewed")

Data: `callsheet-pulls/warm_last_reply.json`. Build: `build/build.py` (round-4 block). Playwright 1440x900 and 390x844, no page errors, no overflow.
- Why warm on all 17 Warm cards: last real reply (date, who and title, gist in italics, HubSpot source); where the sheet's last-contact record has no notes, the card says so (Stoneworks, JSJ, Clarity, Brookline).
- Top flag from the note for the call: Riverway, Hopper, ICG, Caruso, Stoneworks, Copper, Brookline, JSJ. Garman, McKee, RiverWILD, McKinley, DSLD say plainly "Past talks were about home sales, not lending" (Garman: they said not interested); MTY says its talks were about equity in MTY, not lending (that is what the reply says).
- Classica and Peachtree: "Not confirmed warm: only an automatic reply". [email:peachtreeres.com:784dd44d38163f75] removed from Peachtree's card (shows "Email not on record"), noted in the source line.
- Open: the Copper "about $29M, two luxury condo projects" line comes from the coordinator's message; it is not in the saved HubSpot pulls, so the card says "per the Strategist's note" and needs a HubSpot source.

## Review, round 3 (independent)

Third independent reviewer, 2026-11-29. I did not build the page or review it before, and I did not rely on the "Fixes, round 3/4" tables. Ben, Monday 2026-11-30 9:00am, HubSpot beside the page.
Playwright, chromium, 1440x900 dsf 1, plus 390x844 (touch) and `colorScheme: 'dark'`. Screenshots: `/tmp/claude-0/-home-user-sourcing-agent-team/46f9640a-16a9-5aef-b30e-7ff348e665f4/scratchpad/rev3-*.png`
(1 Next Up, 1b call 3, 1c skip menu, 1d can't-dial card, 2 and 2b Day Sheet, 3 and 3b Slot Board, 4 Compare, m1 to m4 and m2b at 390px, d1, d1b, d3, dm1 dark). No page errors.
Not failed on (pending Ryan): Q1 opener on Warm cards, 15 Rough on Day 1 against `daily_cap`, no-phone builders kept in the Rough as "Can't dial yet".

### What I tested and what held

- **Calls 1 to 3 (Garman, Hopper, Stoneworks) from the screen alone:** phone, who, why now, last reply with gist, the flag on how to open and financing are all on the card. I needed no HubSpot lookup for who, why or what was said. One outside need: Hopper's flag says to answer Marcus Hughes' Aug 2025 pricing ask on three structures, and the page gives no answer (product knowledge, not HubSpot).
- **"Yes, we need money":** every card has the New Submission steps, 9 facts with deal fields and sources, and the package list. Two of those pre-fills are wrong (must-fix 1 and 7).
- **Log, skip, reload, Enter:** I logged Garman with Enter on "Left voicemail", clicked "No answer" on Hopper and "Connected" on Stoneworks. Each one advanced. I skipped McKee by keyboard (Skip, then a reason), jumped to Classica and reloaded. Next Up came back on card 15, and the 3 marks and 1 skip were kept. With Enter, Back, the tab switch, a Day Sheet row and a Slot Board tile each did what they say. "Open in HubSpot" opened 1 named tab over 2 opens. The Day Sheet moves on to the next dialable row after a log.
- **Round-2 items A to F, H, the Enter bug and the MTY extension: verified fixed.** None of "tier", "strict", "subdivided", "(0.9x)", "drop/keep" or lifecycle numbers appears anywhere in the HTML. I checked all 32 cards by script against `ben-callsheet.json` (names and tel: links): no mismatches. I read 10 cards in full against the sources: Garman, Hopper, Stoneworks, McKee, Brookline, Copper, McKinley, Gracepoint, Grand Living and Suwanee. Garman, McKee and Suwanee match `loan-status-b/c.csv`.
- **390px:** no horizontal scroll on any tab. Tapping a row scrolls the file to the top. On load the file starts about 720px down, under the banner, tabs and gauges, so only its header shows on the first screen. It is usable. Collapsing the gauges on a phone would bring it up. **Dark mode:** legible (d1, d1b, dm1).

### Ranked must-fix list (card-level, so it fails all three)

1. **Gracepoint (17): the Recourse chip states something the builder never said.** It reads "Non-recourse required (their words, Nov 5 meeting)", source "HubSpot meeting notes 2026-11-05". That is Stoneworks' meeting. The words matched Ben's own outbound email to Gracepoint ("non-recourse AD&C loans"). The callsheet has no recourse fact for Gracepoint. Cause: `build/build.py` lines 64 to 67 match "non-recourse" in any text and stamp Stoneworks' source. Fix: limit it to Stoneworks, or take it from `submission_facts`.
2. **Brookline (8): the card contradicts itself on who to call.** "Who to reach" leads with Andi Bliss (big phone, flagged "marked Disqualified in HubSpot"). The Decision maker chip says "Magda Esola; Andi Bliss marked Disqualified: do not call". Andi is also the person from the 2025 meeting. Order the contacts the way the chip does. If Andi is the relationship, say so and send the Disqualified flag to Ron.
3. **McKinley (11): "Past talks were about home sales, not lending" is wrong.** `warm_last_reply.json` has CFO Andrew Gagne, the first contact on the card, writing on 2025-08-11 about the land-banking facility he was presenting to lenders (HubSpot email 85528952442). The source's own note says "The last lending topic on record is the 2025 land-banking facility". This is what was last said to the person Ben is calling, and it is missing.
4. **12 of 32 cards say "Financing: not on record" when the loan screen never ran.** These are ICG, McKinley and Build Raleigh (Wake), RiverWILD, Classica, Peachtree and Brookline's lead project (no stage date), and Copper, David Patterson, Ben Stout, Pacesetter and Scott Felder (not screened). Ben reads that as "checked, nothing found". Say "Loan screen not run (Wake County has no mortgage records / no filing date); ask who finances it". CLAUDE.md says "loan screen not run" holds a row, so the Strategist should also confirm these rows belong in Monday's order.
5. **Classica (15) and Peachtree (12) carry the Warm tag, band and order while their card says "Not confirmed warm".** Under the CLAUDE.md definition (a reply or meeting, any builder deal, or lifecycle Engaged or later), neither is warm. Move them to the Rough. Peachtree has a phone, so it would get the Loop.
6. **Grand Living (20) leaves out a fact from the callsheet.** On 2025-12-19 the builder deeded lots on Courtney Ln, Sophie Ln and Kendall Dr (the site address is 1003 Kendall Dr) to Toll Southeast (Elementix, decisions-loan.csv). The lots may already be sold. Put this on the card as "confirm what is still yours to build".
7. **Six "Loan type" chips are pre-filled as "partly on record" with notes that are not a loan type for this project.** Stoneworks has a recourse fact in the Product name field. DSLD has its lost Louisiana asset-sale deals. Copper has condo projects, not The Grove. Caruso has "a BTR project was mentioned", Riverway has "CEO asked our terms", and Brookline has "challenges getting development loans". Mark them "ask" and show the note as context.
8. **Clarity (14) needs a HubSpot lookup for "who" before dialing.** The card itself says "Open both in HubSpot and call only once you know whom to ask for". Caruso (13) needs Mike asked first. Settle both before Monday or take them out of the 9am order (round-2 G, still open).
9. **Logging "Connected" moves straight to the next card** in Next Up and the Day Sheet. The submission block leaves the screen just when the builder has said yes. On Connected or Verified Contact, stay on the card and offer "Next".
10. **JSJ (5) shows Ben "Ask Ben what was said on the 2026-09-17 call"**, a note meant for someone else. Reword: "Your 2026-09-17 call with Jay Johnson and Kevin Shortridge has no notes in HubSpot; log what was said."

### Verdict per framework

**1 Next Up: FAIL** (must-fix 1 to 10).
- Calls 1 to 3 pass. "Yes" is clear apart from the wrong pre-fills.
- Log, skip with reason, Back, jump, reload and Enter all work, and it works at 390px.
- No must-fix of its own beyond 9.

**2 Day Sheet: FAIL** (1 to 10, plus 2 minor ones).
- At 1440x900 only 6 of 32 rows show.
- Skips are not marked on the rows.
- The header says "Enter opens HubSpot", but Enter on a focused row selects it (the behaviour is right, the hint is wrong).

**3 Slot Board: FAIL** (1 to 10, plus these of its own):
- (a) "Next not opened" picks a Rough builder first, the opposite of the warm-first rule (CLAUDE.md, Ryan 2026-11-28) and of the order in the other two frameworks.
- (b) Pips do not move after a log: Four Corners, logged, still shows Day 1 as due.
- (c) Logging does not advance.
- (d) The file pane is 1,071px tall in a 622px pane, so the submission chips sit below the fold.

### New problems (not in rounds 1 and 2)

Must-fix 1, 2, 3, 6, 7, 9 and 10, and Slot Board (a) and (b). Minor:
- Compare's user panel still says the seasoned rep "cannot pick a different builder first", which is out of date now that Up next is clickable.
- The "Skip because: Can't dial yet" reason is offered on dialable cards.

### Which framework best serves the job

- **Day Sheet, narrowly.** It shows the whole Monday (Warm, Rough, callbacks, can't-dial and note markers) beside the full project file, and now advances after a log. Once must-fixes 1 to 10 are done, it is the one Ben can plan and run his day from beside HubSpot.
- **Next Up is level on behaviour and better on a phone.** Skip with a reason, Back, the clickable Up next list and the saved place make the tunnel safe. Use it as the phone view, or as a focus mode inside the Day Sheet.
- **Slot Board is third.** Its pips do not yet track steps, its "next" goes against the warm-first rule, and its narrow pane pushes the submission block, the part that turns a call into a Project submission, furthest out of sight.

## Fixes, round 5 (UX Lead, 2026-11-29; self-check, still "Draft, not yet reviewed")

Root cause fixed. `build/build.py` no longer matches keywords across builders or carries hand-written facts. Every pre-filled field now comes from one record of that builder: its `ben-callsheet.json` row, its `warm_last_reply.json` entry, or its `loan-status-*.csv` rows (same key), with that record's source, else "Ask on the call". Loan type and recourse are read only from that builder's own records (a builder-side reply or the callsheet's own loan-type note); they say "mentioned in a record; confirm", not "their words". Loan screen not run now reads "Financing: not checked" plus the reason (Wake County has no mortgage records / no filing date on the sheet / not screened yet). Checked at 1440x900 and 390px; no page errors, no overflow.

| # | Item | Result |
|---|---|---|
| 1 | Gracepoint recourse, audit | Fixed: Recourse is "Ask on the call". Audit list below. |
| 2 | Brookline | Fixed: leads with Magda Esola (VP of Sales); Andi Bliss (Disqualified) is not first and not called. |
| 3 | McKinley | Fixed: Why warm adds the CFO's 2025-08-11 email about the land-banking facility (HubSpot email 85528952442); Loan type says land-banking facility; the "home sales, not lending" line is gone (the note says the last lending topic is the land-banking facility). |
| 4 | Financing not checked | Fixed on the 12 cards. |
| 5 | Classica, Peachtree | Fixed: own group "Not confirmed warm: only an automatic reply is on record" at the end of Warm, in all three frameworks. |
| 6 | Grand Living | Fixed: top flag from its financing_line: the 2025-12-19 deed to Toll Southeast lists Courtney Ln, Sophie Ln and Kendall Dr lots; confirm what is still yours to build. |
| 7 | Loan type | Fixed: only a loan type from a record, else "Ask on the call". |
| 8 | Clarity | Fixed: both companies' contacts side by side (Leslie Bannister at clarityhomes.com, Suzette Crow at valuebuilders.com), "confirm which company on the call". |
| 9 | Connected | Fixed: Connected stays on the builder, shows "Connected: start the Project submission", scrolls to the submission block, opens the after-call fields and shows Next. Other dispositions advance. (Applies to Next Up, Day Sheet and Slot Board.) |
| 10 | JSJ | Fixed: "Meeting 2026-09-17: no notes logged." |
| 11 | Slot Board | Fixed: Next goes Warm first; pips move on a logged call (Day 1 done, Day 3 due) and a log advances; the gauge strip is collapsed to one line and lower sections (If the call goes well, After the call) are collapsed, so the submission block starts about 390px down a 680px pane. |
| also | Contacts, Skip, hints | Peachtree's dead address is derived from its own reply note; Skip no longer offers "Can't dial yet" on dialable cards; Compare and Day Sheet hint text updated. |

Not done: Caruso and Clarity still sit inside Warm (after the clean cards) with their own flags; "Financing not checked" rows are in Monday's order, which the Strategist should confirm against the "loan screen not run holds a row" rule.

### Audit: every pre-filled submission field that changed (round 4 to round 5)
Project, lots and site stage chips are unchanged except the Site stage wording. Wording-only changes ("Get on this call" to "Ask on the call") are not listed. Substantive changes:
- HOPPER COMMUNITIES, Loan type: "VP Finance Marcus Hughes asked Aug 2025 for pricing on finished lot + vertical t" (part) -> "Mentioned in a record: vertical townhomes, A&D; confirm" (part)
- HOPPER COMMUNITIES, Recourse: "Get on this call" (get) -> "Non-recourse mentioned in a record; confirm for this project" (part)
- Stoneworks Building Group,, Loan type: "Non-recourse is a firm requirement on all Stoneworks deals" (part) -> "Ask on the call" (get)
- Stoneworks Building Group,, Recourse: "Non-recourse required (their words, Nov 5 meeting); confirm for this project" (part) -> "Non-recourse mentioned in a record; confirm for this project" (part)
- Jsj Builders, Loan type: "Interest in land banking of developed lots discussed; lender minimum about $4M a" (part) -> "Mentioned in a record: land banking; confirm" (part)
- ICG Homes, Loan type: "Get on this call" (get) -> "Mentioned in a record: vertical; confirm" (part)
- DSLD Homes, Loan type: "Past submissions were Asset Sale deals in Louisiana (Traditions, Autumn Creek); " (part) -> "Ask on the call" (get)
- Brookline Homes, Loan type: "In 2025 Brookline cited challenges getting development loans from existing lende" (part) -> "Ask on the call" (get)
- Copper Builders, Loan type: "Condo projects (2129 Queens Rd, The Laurel at Eastover) discussed June 2026; det" (part) -> "Ask on the call" (get)
- Copper Builders, Recourse: "Get on this call" (get) -> "Non-recourse mentioned in a record; confirm for this project" (part)
- McKinley Homes, Loan type: "Get on this call" (get) -> "Mentioned in a record: land-banking facility; confirm" (part)
- Caruso Homes, Loan type: "A BTR project was mentioned by Caruso before the Dallas IMN conference" (part) -> "Ask on the call" (get)
- Gracepoint Homes, Recourse: "Non-recourse required (their words, Nov 5 meeting); confirm for this project" (part) -> "Ask on the call" (get)
- Riverway Homes, Loan type: "CEO asked for our deal structure and terms by email on 2026-11-23" (part) -> "Ask on the call" (get)

Current lender and Decision maker chips were regenerated for all 32 cards (same rule); the substantive ones:
- Garman Homes, Current lender: "First National Bank in Pinckneyville: one $20M loan on 3 of the 30 lots, recorde" (part) -> "Recorded on this project: First National Bank in Pinckneyville (type unsure); confirm" (part)
- HOPPER COMMUNITIES, Current lender: "Bank OZK, Anchor (other projects) (on record; confirm)" (part) -> "Told us: Bank OZK funds lot takedowns at North End Terraces; Anchor Loans on smaller projects (resea" (part)
- Stoneworks Building Group,, Current lender: "Center Street (builder said; no loan on this project on record, confirm)" (part) -> "Told us: Center Street is Stoneworks' current primary lender (only group doing non-recourse for them" (part)
- MCKEE HOMES LLC, Current lender: "Regions Bank, First National Bank (on record; confirm)" (part) -> "Recorded on this project: Regions Bank, First National Bank (type bank line or master facility); con" (part)
- Copper Builders, Current lender: "Builders Capital (builder said; no loan on this project on record, confirm)" (part) -> "Told us: Uses Builders Capital and is one of its bigger clients; confirm" (part)
- McKinley Homes, Current lender: "Anchor (builder said; no loan on this project on record, confirm)" (part) -> "Told us: Already connected with Anchor; confirm" (part)
- Caruso Homes, Current lender: "George Mason Mortgage, United Bank (on record; confirm)" (part) -> "See Financing on record: Jones Crossing: Eight lot loans from George Mason Mortgage / United Bank re" (part)
- Value Builders, Decision maker: "Leslie Bannister, Partner" (have) -> "Confirm on the call which company builds this; see Who to reach" (part)
- FOUR CORNERS OF CHARLOTTE LLC, Current lender: "Kiavi, Anchor (builder said; no loan on this project on record, confirm)" (part) -> "Told us: Using Kiavi and Anchor; confirm" (part)
- Gracepoint Homes, Current lender: "A builder loan on the site street, recorded 2026-10-07; lender not named. (Frost" (part) -> "See Financing on record: Kresston: A builder loan recorded 2026-10-07 on the site street (two doors " (part)
- Precision Custom Homes, Decision maker: "No senior contact with a phone on record" (get) -> "Sarah Gardner, Creative Manager" (have)
- Grand Living Homes, Current lender: "Builders Capital (on record; confirm)" (part) -> "See Financing on record: The Bluffs At Wesley Chapel: Two Builders Capital construction loans (2025-" (part)
- Spencer Lane Construction, Current lender: "Self-financed (builder said; no loan on this project on record, confirm)" (part) -> "Told us: Finances everything themselves (no outside lender); confirm" (part)
- not on record, Current lender: "Past lender HomeTrust Bank (loans satisfied). The open $2.1M loan on 17 lots has" (part) -> "Recorded on this project: SUWANEE LENDER (name as in Elementix) (type lot loan) · Past lender HomeTr" (part)
- not on record, Current lender: "International Bank of Commerce (not placed on site) (on record; confirm)" (part) -> "See Financing on record: The Enclave At Spring Branch: A $12M International Bank of Commerce loan wa" (part)
- MTY Builders, Current lender: "Guaranty Bank & Trust, Brick City Capital (on record; confirm)" (part) -> "See Financing on record: Scranton Estates: Guaranty Bank & Trust loan recorded 2026-09-29 against 8 " (part)

## Review, round 4 (independent)

Fourth independent reviewer, 2026-11-29. I did not build the page or review it before, and I did not rely on the "Fixes, round 5" table or its audit. Ben, Monday 2026-11-30 9:00am, HubSpot beside the page.
Playwright, chromium, 1440x900 dsf 1, plus 390x844 (touch) and `colorScheme: 'dark'`. Screenshots: `/tmp/claude-0/-home-user-sourcing-agent-team/46f9640a-16a9-5aef-b30e-7ff348e665f4/scratchpad/rev4-*.png`
(1 Next Up, 1b and 1d Connected, 1c skip menu, card2/card8/card18, 2 and 2b Day Sheet, 3 and 3b Slot Board, 4 Compare, m1 to m4, m1b, m2b at 390px, d1 to d3 and dm1 dark). No page errors.
Not failed on (pending Ryan): Q1 opener on Warm cards, 15 Rough on Day 1 against `daily_cap`, no-phone builders kept as "Can't dial yet", the 7 "Financing: not checked" rows.

### Fact audit (the main job this round)

**Cards checked: 32 of 32, in all three frameworks** (the file pane is one shared renderer; I confirmed every card's financing text renders identically in Next Up, Day Sheet and Slot Board). Method: the embedded data and the rendered text of every card, by script, against `ben-callsheet.json`, `callsheet-pulls/warm_last_reply.json`, `loan-status-{a,b,c,d}.csv`, `loan-screen-d.md` and, where a card quotes it, `decisions-loan*.csv`; then I read every card in full.

What holds:
- **No fact attributed to the wrong builder.** Every HubSpot record id on every card (288 submission chips, Last time, Why warm, Before you call, callbacks, financing) traces to that builder's own call-sheet row or warm entry. No other builder's contact names appear on any card. Company links match the call sheet on all 25 cards with a company; tel: links match the call-sheet phones on all dialable cards.
- **Why now** (project, lots, filing date, permitted count, plat vs plan, also-qualifying projects) matches the call sheet on all 32. **Why warm** (date, who, gist, source) matches `warm_last_reply.json` on all 17. No lifecycle numbers on any card.
- **Disqualified contacts are never the lead** (Hopper, McKee, Brookline, Copper, RiverWILD: all listed second, flagged).
- **Loan-status facts are correctly carried** for McKee (2 Regions $20M, First National Bank $4M, dates right), Suwanee ($2.1M lot loan 2026-02-28 on 17 lots; 4 HomeTrust loans total $4,346,729, satisfied: sum checked) and the five batch-d builders (Copper, Pacesetter, David Patterson, Ben Stout, Scott Felder: text matches `loan-screen-d.md`). Gracepoint, Caruso, MTY, HCH and Grand Living financing matches `decisions-loan.csv`.
- Every chip marked on record or partly on record has a source.

**Errors found: 5 (must-fix). F1 to F3 are on one card each; F4 and F5 touch every card:**

| # | Card | Error | Source that shows it |
|---|---|---|---|
| F1 | 18 Precision Custom Homes | Decision maker chip is marked on record (check) as "Sarah Gardner, Creative Manager". She is not a decision maker; the same card's flag says "Ask for the owner". This is a round-5 regression. | `ben-callsheet.json` decision_maker: "the call must get this (no senior contact with a phone on record)" |
| F2 | 2 Hopper | Current lender chip reads "Told us: Bank OZK ... (research note, not builder-stated)". "Told us" says the builder said it; the record is our own research note. | HubSpot note 120383041449 (the card's own Last time calls it "Research note (ours, not a touch)"); call sheet `lender_mentions_hubspot` |
| F3 | 1 Garman | "$20,000,000" is stated as fact twice: the loan on 3 lots, and the "bank line elsewhere" at First National Bank (PA). Both sources say the amount is not confirmed. Also "type unsure" (listed jargon). | `loan-status-c.csv` loan_type_basis: "$20M on three lots looks like a facility or a data error"; `decisions-loan-v2c.csv` bank_facilities: "Same $20M figure repeats on each loan ..., so what it measures is not confirmed" |
| F4 | 21 cards in the financing text, 12 in the source label, file paths on all 32 | Internal screen language shown to Ben in Financing on record: "Entity found", "site box", "map box", "site-level bounds check" (JSJ, DSLD, Clarity, Four Corners, Precision, Spencer, McVaugh, EHT, Risewell, Riverway, MTY, Scott Felder); "0.002 deg" / "0.0005 deg from the site centre" (Grand Living, MTY); "record name '(Southwest)' folds to DSLD HOMES LLC" (DSLD); "No Elementix entity for the record name" (Stoneworks: this is really "not checked"); "so it stays (rule: 75%+ to leave)" and "does not drop the row" (Copper, Pacesetter, David Patterson, Ben Stout, Scott Felder); "PRE-FILING", "(name as in Elementix)" (Suwanee); "type unsure" (Garman, chip and text). Source labels "callsheet financing_line (loan screen not run)" (12 cards), "decisions-loan.csv", "loan screen batch d", "Elementix loan-status", and the path `runs/2026-11-28/rep-dashboard/submission-facts.md` on all 32. | scan of rendered text; the brief's jargon list (drop/keep/unsure) and "any internal jargon" |
| F5 | all 32 (and Riverway's flag) | Every "N days ago" is computed for 2026-11-28 on a page dated Monday 2026-11-30, so each is 2 days short (Garman "130 days" is 132 on Monday). Riverway: "He asked for terms six days ago" is seven on Monday (reply 2026-11-23). | `ben-callsheet.json` days_since_filed (as of 11-28); `warm_last_reply.json` Riverway date |

Should-fix (not wrong, but weaker than the record): Grand Living's flag says "some of these lots may already be sold"; `decisions-loan.csv` says 12 of the 16 lots went to Toll Brothers on 2025-12-19 and several Kendall Dr homes have closed. The batch-d cards (Pacesetter, David Patterson, Ben Stout, Scott Felder) leave Current lender as "Ask on the call" although `loan-status-d.csv` names the lender on this project, unlike Garman, McKee and Suwanee (a, b, c). Five principals marked Disqualified get "do not call" on the chip, which is stronger than a contact lifecycle value; send the list to Ron to confirm. Peachtree's flag says "the call sheet still lists that email" (internal). McKee's lot note ("52 Watauga Way; earlier screen read 5 lots") belongs to the $4M loan only but reads as covering all three.

### Walkthrough (tasks 1 to 3, 5)

- **Calls 1 to 3 and a Rough call** (Garman, Hopper, Stoneworks; Four Corners and Gracepoint): who, phone, why now, last reply with what was said, how to open and financing are all on the card. No HubSpot lookup needed for who, why or what was said. Outside the page: Hopper's flag says "Open with the answer to his three structures" and the page has no pricing (product knowledge, not HubSpot).
- **"Yes, we need money" after Connected:** the card stays, shows "Connected. If they need capital, start the Project submission below", scrolls the pane to the submission block and offers Next. Verified in Next Up, Day Sheet (Caruso) and Slot Board (DSLD). Small: the scroll puts the Connected line and Next button above the visible pane.
- **Log, skip, reload, Enter:** Enter on "Left voicemail" logged Garman and advanced; No answer advanced; Connected stayed; Enter on Next, Back, an Up next row, a tab and a Day Sheet row each did what it says; Enter on Open in HubSpot opened one named tab. Skip on Classica (no phone) offered "Can't dial yet"; dialable cards no longer offer it. After reload Next Up came back on card 17 with 4 logs and 1 skip kept. Slot Board: "Next not opened" goes Warm first; pips moved (Day 1 done, Day 3 due) and the log advanced.
- **390px:** no horizontal scroll on any of the four tabs (scrollWidth 390); tapping a Day Sheet row brings the file up. **Dark mode:** legible on all tabs (d1 to d3, dm1).

### Verdict per framework

**1 Next Up: FAIL** on F1 to F5 (card-level). Behaviour passes: log, skip with reason, Back, jump, reload, Enter and Connected all work, and it works at 390px.

**2 Day Sheet: FAIL** on F1 to F5, plus minor: skipped rows are not marked in the list (Classica shows only "no phone"); 7 of 32 rows fit at 1440x900.

**3 Slot Board: FAIL** on F1 to F5, plus minor: skipped tiles are not marked; Rough tiles sit above Warm while "Next not opened" goes Warm first; names truncate on tiles.

Ranked must-fix list (applies to all three; all are text fixes in `build/build.py`):
1. F1 Precision: Decision maker back to "Ask on the call".
2. F2 Hopper: Current lender "Research note (ours), not builder-stated: ...".
3. F3 Garman: say the $20M is a recorded figure that may be a facility ceiling or a data error; drop "type unsure" ("kind not clear").
4. F4 Plain words in Financing on record and sources: "no loan found on the builder or at the site since the filing" instead of entity / site box / bounds / deg; Stoneworks reads "Financing: not checked (no matching company in the mortgage records)"; remove the 75% rule wording and file names from what Ben reads (keep them in a tooltip).
5. F5 Compute "days ago" for the day the page is used, or write "as of 2026-11-28"; fix Riverway's "six days ago".

### Which framework best serves the job

- **Day Sheet.** It holds the whole Monday (Warm, not-confirmed, Rough, callbacks, notes and no-phone markers) beside the full project file, advances after a log and stays on Connected; once F1 to F5 are fixed it is the one Ben can run his day from beside HubSpot.
- **Next Up is level on behaviour and best on a phone.** Skip with a reason, Back, clickable Up next and the saved place make the tunnel safe; keep it as the focus or phone view of the same data.
- **Slot Board is third.** It reads the Rough as slots, which suits the manager, but it lists Rough before Warm against its own Next order, does not show skips and truncates builder names.

## Fixes, round 6 (UX Lead, 2026-11-29; self-check, still "Draft, not yet reviewed")

Build: `build/build.py`, `build/fin6.py` (Financing lines), `build/script.js`. Playwright 1440x900 and 390px, no page errors, no overflow. A lint in the build prints any card text with "Entity found", "site box", "deg", "PRE-FILING", "rule: 75", "screen says", "unsure", file names or "(0.x)"; it prints nothing.
| # | Result |
|---|---|
| F1 Precision | Fixed. Decision maker is filled only from a not-Disqualified contact whose title is Owner, President, CEO, Founder, Principal, CFO, VP, Managing Member or Partner; else "Ask for the owner (no decision maker on record)". Sarah Gardner stays as a contact only. This also applies to Spencer Lane and Four Corners (no named officer). |
| F2 Hopper | Fixed. "Told us:" only where the source is an email, meeting or call; HubSpot notes read "Our note (not stated by the builder):" (Hopper, Copper, McKinley). |
| F3 Garman | Fixed. "A loan was recorded 2026-07-21 by First National Bank in Pinckneyville on 3 of 30 lots; amount and type not confirmed (it may be a facility)". No $20,000,000, no "type unsure". The First National Bank (PA) line is also stated without an amount. |
| F4 Financing | Fixed. All 32 Financing lines are in rep words (who lent, kind, when, how many lots, what it means), each paraphrasing that builder's own line; batch-d "rule: 75%" wording rephrased without editing the json; Stoneworks reads "Financing: not checked. Elementix has no record of this builder's company."; sources are short labels ("Elementix, checked <that record's date>"). The submission-facts path moved to a tooltip; Peachtree's "call sheet still lists" removed. The checked dates are each record's own (2026-11-27, -28 or -29), not rewritten to 11-29. |
| F5 Dates | Fixed. One `TODAY = 2026-11-30` (build and page); every "N days ago" is computed from it (Garman 132, Riverway reply 7 days ago). The preview bar says "Monday 2026-11-30 · day counts as of that day". |
| also | Connected line and Next button are a sticky bar at the top of the file pane. Day Sheet rows and Slot Board tiles show "skipped: reason". Slot Board lists Warm, Not confirmed warm, the Rough (all 15 visible, no scroll), then callbacks. |

## Review, round 5 (independent)

Reviewer: independent, first look at this page; no claimed fix trusted. Page: `frameworks.html` as built 2026-11-29 00:39. Method: the embedded card data (`const B`) extracted and checked by script against `ben-callsheet.json`, `callsheet-pulls/warm_last_reply.json` and `hubspot_intel.json`; every Financing line read by hand against that builder's `financing_line`, `loan-status-{a,b,c,d}.csv`, `loan-screen-d.md` and, where those cite it, the builder's row in `decisions-loan*.csv`. Playwright (Chromium, 1440x900, deviceScaleFactor 1; 390x844; dark), screenshots `rev5-*.png` in the session scratchpad. No page errors.

### Walkthrough (Ben, Monday 9:00am)

- **Calls 1 to 3 and a Rough call** (Garman, Hopper, Stoneworks; Four Corners): who, phone, why now, the last touch, the builder's own last words, the opener, financing and the submission chips are all on the card. Nothing needs HubSpot for who, why or what was said. Outside the page: Hopper's flag says "Open with the answer to his three structures", and the page carries no pricing (product knowledge, not HubSpot).
- **Connected, then "yes, we need money":** in all three the card stays, the green "Connected ... start the Project submission below" bar with Next is sticky at the top of the file pane and in view, the pane scrolls to the submission block (in view), and "After the call" opens. Verified on Garman (Next Up), Caruso (Day Sheet), Four Corners (Slot Board; pips go Day 1 done, Day 3 due).
- **Log, skip, reload, Enter:** Enter on Next advanced; Enter on Left voicemail logged and advanced; No answer advanced; S opened skip reasons ("Can't dial yet" correctly absent on a dialable card) and a reason advanced; after reload Next Up came back on the same card with "3 logged, 1 skipped"; K went back and showed the kept mark; O opened one named HubSpot tab; Enter on an Up next row jumped. Day Sheet: rows show ticks and "skipped: Do it later today"; Enter on a focused row selects it (does not open HubSpot). Slot Board: N went to the next unopened Warm builder.
- **390px:** scrollWidth 390 on all four tabs, light and dark; no element past the edge. **Dark mode:** legible on all tabs (`rev5-dark1-3`, `rev5-md1-4`).
- **Day counts:** every "(N days ago)" recomputed for 2026-11-30: all 32 correct; filed dates, lots, permitted counts, addresses and project names match the call sheet on all 32. Riverway "7 days ago" correct; Dec 1 is a Tuesday.

### Fact audit

Cards checked: 32 of 32 (script: identity, dates, day counts, lots, permits, address, last touch vs `last_note`, warm reply vs `warm_last_reply.json`, all 32 match; by hand: 32 Financing lines, 32 Current lender and Decision maker chips, all flags). Jargon scan of the rendered text of all 32 cards: no tier, strict, subdivided, probabilities, drop/keep/unsure, site box, Entity found, deg, PRE-FILING or lifecycle numbers. One file name is visible (A5).

**Errors (must-fix):**

| # | Card | Error on the page | What the source says |
|---|---|---|---|
| A1 | 1 Garman, Financing | "Talking point: First National Bank (PA), **a different bank**, has loans recorded in Wake and Forsyth ..." The record never says it is a different bank. | `decisions-loan-v2c.csv` (Garman): the same day an Orange County "First National Bank $20,000,000" loan is also recorded, and "Same $20M figure repeats on each loan ..., so what it measures is not confirmed". The Pinckneyville loan is also recorded at $20M. If anything the record points to one lender or one facility. Drop "a different bank"; say the same $20M figure appears on all of them, so they may be one lender's facility. |
| A2 | 32 MTY, Financing and Current lender chip | "Brick City Capital made 9 lot loans (2025-09-09) **inside the project**." | `financing_line`: "9 Brick City Capital lot loans ... inside the site box" (the map area around the site, not the plat); `decisions-loan.csv`: "9 same-day lot loans **on the adjoining street**" (Easthaven Blvd). The page makes them the project's loans. |
| A3 | 26 Suwanee Preserve, Financing and Current lender chip | "the lender is **not named** in Elementix" / "a lender Elementix does not name". | `loan-status-b.csv`: lender "SUWANEE LENDER (Elementix lender name; LLC address 267 S Dean St, Englewood NJ)"; `financing_line` lists "lenders HomeTrust Bank, SUWANEE LENDER". Say "a lender recorded as Suwanee Lender, an LLC with an Englewood, NJ address". |
| A4 | 16 Four Corners, Current lender chip | "**Told us:** Using Kiavi and Anchor". | HubSpot call 84548980031 is "outbound (Texted)": Ben texted Romil to call back, and "Chris noted they use Kiavi and Anchor". No reply or connected call is on record, so these are not the builder's words. Use "Our note (Chris Hubler; not stated by the builder on record)". The round-6 rule ("Told us" when the source is a call) let a texted call through. |
| A5 | 16 to 22, all seven dialable Rough cards | Visible text: "Cadence source: **CLAUDE.md**, Option A." | A file name in what Ben reads. Remove it or put it in a tooltip. |

**Should-fix (not wrong, but weaker than or loose with the record):**
- "No loan ... and **no related company has one**" (Four Corners, McVaugh, EHT, Riverway): the source says "no related entities", meaning none exist. Say "no related companies are on record".
- Stoneworks: "Elementix has no record of this builder's company". The record says no match above the threshold (closest, Stoneworks Custom Homes LLC at 0.48, has no loan since the plan). Say "no matching company was found in the mortgage records".
- DSLD: Decision maker is Jeff Neudecker (Division President, last activity 2025-07-15). The record names Lee Foster "COO, one of the owners" (call 100749917740), and every reply is his. The title list leaves out COO.
- Still open from round 4: Grand Living reads "part of the project may already be sold", but `decisions-loan.csv` says 12 (classified 13) of 16 lots were sold to Toll Southeast on 2025-12-19 for $4,416,000. Pacesetter, David Patterson, Ben Stout and Scott Felder keep Current lender at "Ask on the call" although `loan-status-d.csv` names their lenders on the project. Five principals with HubSpot contact lifecycle Disqualified get "do not call", which is stronger than the record; Brookline's President, Andi Bliss, is the person who promised a project to price.
- Copper: the chip says the Builders Capital line is "Our note (not stated by the builder)", but the same card's Why warm quotes the builder's own meeting recap ("uses Builders Capital"). That understates it.
- Brookline: Current lender reads "Ask on the call", while the builder's own `financing_line` shows Terraces at Cramerton Mills financed ($12M First National Bank, `loan-status-a.csv`). That is a talking point left out.

### Verdict per framework

All card text is shared, so A1 to A5 fail all three. Behaviour passes in all three.

**1 Next Up: FAIL** on A1 to A5. Log, skip with reason, Back, jump, reload, Enter, O and Connected (sticky bar, submission block in view) all work. It works at 390px.

**2 Day Sheet: FAIL** on A1 to A5. The list shows ticks, skips, notes, no-phone and the Dec 1 or 2 callbacks; Connected stays with the sticky bar; Next goes to the next dialable builder.

**3 Slot Board: FAIL** on A1 to A5. Minor: the intro says "15 slots ... then Warm tiles" but Warm is listed first, and names truncate on tiles ("Garman Ho...", "Hopper Co...").

Ranked must-fix list (text fixes in `build/fin6.py` and `build/build.py` or `build/script.js`; they apply to all three):
1. A2 MTY: Brick City loans are "on the adjoining street (Easthaven Blvd)", not inside the project (Financing and chip).
2. A1 Garman: remove "a different bank"; say the same $20M figure appears on all the First National Bank loans, so they may be one lender's facility.
3. A4 Four Corners: "Our note (Chris Hubler), not stated by the builder". Allow "Told us" only from an inbound email, a meeting with notes or a Connected call.
4. A3 Suwanee: name the recorded lender, "Suwanee Lender (an LLC, Englewood NJ)" (Financing and chip).
5. A5: remove "Cadence source: CLAUDE.md, Option A." from visible text.

### Which framework best serves the job

- **Day Sheet.** The whole Monday is one list (Warm, not confirmed, the Rough, callbacks) with ticks, skips and no-phone markers beside the full project file. Logging advances to the next dialable builder, and Connected stays with the submission block in view. It is the one Ben can run the day from beside HubSpot.
- **Next Up is the same file in a tunnel.** It is best for focus and on a phone: skip with a reason, Back, Up next and the saved place make it safe. Keep it as the focus or phone view of the same data.
- **Slot Board is third.** It shows the Rough as 15 slots with Loop pips, which suits the manager's view. For the rep, truncated names and the intro/order mismatch make it slower to scan.

## Fixes, round 7 (UX Lead, 2026-11-29; self-check, still "Draft, not yet reviewed")

Rule applied to every rewrite in `build/fin6.py`: it may only drop words or swap an internal term for a plain one; it adds no claim. All 32 Financing lines were re-read against that rule; the ones that added claims were cut back: Hopper ("so nothing shows a lender" removed, JBH Development LLC named), McKee ("look like a master line" removed), JSJ ("so nothing shows a lender yet" removed), Caruso ("appear to finance lot by lot" removed), Copper ("most lots have no construction loan" removed), Riverway, Clarity, McVaugh, EHT, Four Corners, Precision, Spencer ("no related companies are on record", not "have none"), Stoneworks ("No matching company was found in the mortgage records"), Stout ("He" removed), Felder (wording back to the record).
Checked at 1440x900 and 390px; no page errors, no overflow; the lint is clean.
| # | Result |
|---|---|
| 1 MTY | Fixed: Brick City Capital's 9 lot loans are on the adjoining street (Easthaven Blvd), not in the project. |
| 2 Garman | Fixed: "a different bank" removed; "the same $20M figure appears on First National Bank (PA) loans in Wake and Forsyth, so it may be one facility". |
| 3 Four Corners | Fixed: "Our note (not stated by the builder on record): Using Kiavi and Anchor". "Told us" now only for an email, a meeting, or a call whose note does not say texted; HubSpot notes are always "Our note". |
| 4 Suwanee | Fixed: "Suwanee Lender LLC, a private lender (Englewood, NJ)" in the chip, Financing line and source. |
| 5 Cadence source | Fixed: file name only in a hover tooltip. |
| Should-fix | DSLD decision maker is Lee Foster, COO (COO added to the officer list). Grand Living: 12 of the project's 16 lots sold to Toll Southeast 2025-12-19 for $4,416,000, at the top of the card and in Financing (from decisions-loan.csv). Current lender now shows the lender on the project for Pacesetter, David Patterson, Ben Stout, Scott Felder and Copper (from loan-status-d). Brookline: Financing adds the talking point on its other project (First National Bank loans, loan-status-a). Disqualified contacts show "marked Disqualified in HubSpot: do not call". Slot Board: tile names wrap (none cut off), all 15 Rough tiles still visible, intro and How it works in the board's order (Warm first). |
| Refill | `build.py` reads the callsheet from one constant, `CALLSHEET` (and `WARM_REPLIES`) at the top; switch it to `ben-callsheet-v2.json` when the refill lands. Note the layout base (`frameworks.round1.html`) is still the 32-builder plan, so the v2 order needs the base regenerated too. |
| Not done | Copper's chip says "Our note" for Builders Capital while Why warm quotes a meeting recap; the lender list in the chip is unchanged otherwise (needs the recap's source id in the call sheet). |
