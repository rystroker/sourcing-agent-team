# User-facing surfaces (registry)

| Surface | For | Artifact | Source | Status |
|---|---|---|---|---|
| The Loop: start here | reps | https://claude.ai/artifact/22z3hY2dA6NEjmNj8jDfwV | runs/2026-11-28/loop-start.html | draft for Ryan |
| The Loop (explainer) | reps | https://claude.ai/artifact/P3kByiFnYRdfVLvrgdVuym | runs/2026-11-28/loop-page.html | live: approved final by Ryan 2026-11-28 |
| The Loop: every path (the map, the index) | reps | https://claude.ai/artifact/79eJhp6utDWzT6EJMtpGZ7 | runs/2026-11-28/loop-map.html | draft for Ryan |
| Loop emails (defaults) | reps | https://claude.ai/artifact/5cTTpHWve51cP6koESj4Aq | runs/2026-11-28/loop-email-templates.html | draft for Ryan |
| Rep dashboard (template), one for every rep | Ryan (template); every rep via copies | https://claude.ai/artifact/44SpXJ7DrC427UbHXQFa7T | runs/2026-11-28/rep-dashboard/template.html; copies by scripts/make_rep_dashboard.py | draft for Ryan, sample data; no per-rep copy published |
| Sales manager view | Ryan only | https://claude.ai/artifact/2WgE3u5Ni3nDKRTVrwhn67 | runs/2026-11-28/rep-dashboard/manager.html | draft for Ryan, sample data |
| Ben's dashboard (earlier draft) | Ben | https://claude.ai/artifact/SQNJN6FwPUVT3wrmFFJAsH | runs/2026-11-28/rep-dashboard/ben.html | draft, sample data; left as is, regenerated from the template when the first Rough is approved |
| Comparable deals: dry run | Ryan | https://claude.ai/artifact/AHh4V5oRLa15epZxUqVVeD | runs/2026-11-28/comparables/comparables.html | review |
| Keenan county ask | Keenan (Ryan forwards) | https://claude.ai/artifact/ULQyc3URpqtAyPGghpcUnC | runs/2026-11-28/keenan-county-ask.html | draft for Ryan; built by the Strategist, gate check owed |
| Operating rules for Ryan (side-chat agenda, 13 rules, one card at a time, ADHD layout 2026-11-28) | Ryan only | https://claude.ai/artifact/DYD83JL1WVRb7UcQnAZM9g | runs/2026-11-28/operating-rules.html | draft for Ryan |
| HOLD reasons (21 HOLD deals with no reason, by owner after cleanup, quick-pick chips) | Ryan only | https://claude.ai/artifact/2uWmuXxvTokwc7uxAJnXqE | runs/2026-11-28/hold-reasons.html | draft for Ryan; data from research/hold-deals/context.csv |
| Cleanup list (7 tabs: kept 18, Hubler deals to Ben 9, lenders 7+2, owner fixes 3, type fixes 191, back to pool 1,924, changes 44) | Ryan only | https://claude.ai/artifact/JKdBmXQv7GP5hRf3WxDbWg | runs/2026-11-28/cleanup-v2/cleanup-list.html + data-*.json | draft for Ryan; gate 2026-11-28: vocabulary, look, 390/1100 light/dark, every tab and a search pass; no pasting; lenders and owner fixes labeled pending Ryan's confirmation; 25 of 26 warm-with-project builders in pool tab (Stoneworks is kept) |
| Rep dashboard: 3 frameworks, desktop-first project-file rebuild (Next Up, Day Sheet, Slot Board, Compare; each builder card = project file: contact with tel/mailto, why now, last time, opener, financing on record, Ready for Capital chips, flags, after-call 5 fields; outcomes strip; Ben's real Monday, 32 builders embedded, preview, not allocated) | Ryan only | https://claude.ai/artifact/4LwH8SN9oFBWuD4X564KfC (live version is the earlier layout; rebuilt file not republished) | runs/2026-11-28/rep-dashboard/frameworks.html | Draft, not yet reviewed (rebuilt 2026-11-28 per Ryan's success definition); walkthrough review owed (Monday 9am call 1 from the screen alone); self-check: 1440x900 and 390 light/dark screenshots, card 1 shows contact, why now, opener, Ready for Capital above the fold; HubSpot link uses portal 20687613 (pattern from the earlier file; 19949191 not found in reference/hubspot.md) |
| The Strategist's daily dashboard and note | Ryan | (file) | runs/<date>/dashboard.md, priorities.md | live daily; layout owned here, content by the Strategist |
| Ron's Implementation Checklist | Ron | https://claude.ai/artifact/Y37WvchTty1dKB1tDcaXFA | runs/2026-11-28/loop-sequence-build-sheet.html | draft for Ryan |

## Gate check 2026-11-28: "The Rough" sweep (all pages republished to the same URLs, all keep the Draft for Ryan banner)
Changed: start page (Rough band is now the headline), explainer (+ link back to start, and loop-explainer-draft.md), every path (index label, links to start and details), Ben's dashboard (My Rough, "Why it's a diamond"), Ron's checklist and Loop emails (internal "hand dealt" -> "Rough set"; no builder-facing email text touched).
Check: vocabulary pass (no hand/tranche/dealt left in text; code keys hand/ben unchanged); look unchanged; 390 and 1100px, light and dark, no horizontal scroll; no pasting added; db rules unchanged, no data written.
| Voice | Line |
|---|---|
| New rep | Pass: the start page says what a Rough is and when the next one comes, in the first screen. |
| Seasoned rep | Pass: no new clicks; one extra line per builder row. |
| Sales manager | Pass: one name for the 25 across every page; no change to what he sees on progress. |
| Admin (Ron) | Pass: nothing to paste; wording only. |
| Systems coordination | Flag: "Why it's a diamond" shows the loan part only if the row carries `noLoan:true`; today's `hand/ben` rows have no loan-screen field, so it is omitted. The daily run must write `noLoan` from the loan screen to show it. |

## Gate check 2026-11-28: Rough size 15 and "the Corral" (Ryan: start even at 15, grow by 5)
Changed (same URLs, banners unchanged; explainer stays live, no banner): start page, explainer + loop-explainer-draft.md, every path (map), Ben's dashboard. "25 builders" -> "15 builders"; growth line "Your Rough grows by 5 when you finish one with every call logged and 90% of plays on time." added to start page, explainer, Ben's Rough sample note. Ben's sample Rough now 15 rows (rows 11-15 are Ben-owned rows from the 2026-11-28 Call List: Garman, New Home Inc, Risewell, McKee, Copper; last touch "not logged"). Ben's dashboard has a placeholder "My Corral: builders you already know (coming soon)", separate from My Rough. Ron's checklist and Loop emails: no size mentioned, no change. No time-tracking UI (method pending Ryan).
Check: vocabulary (Corral added); look unchanged; 390 and 1100px, light and dark, no horizontal scroll, 15 sample rows render; no pasting; no builder-facing text touched; no data written.
Panel: New rep pass (one line says the size and how it grows); Seasoned rep pass; Sales manager pass (Corral vs Rough visibly separate; tracking pending); Ron pass; Systems flag: "grows by 5" and the 90% on-time measure need the daily run to compute them; `hand/ben` must carry 15 rows. Note: "next Rough comes after day 15" wording still stands; reconcile with the growth rule when Ryan sets it.

## Gate check 2026-11-28: Rough is rolling (Ryan: "This should be steady - why batching")
Changed (same URLs; banners unchanged; explainer live, no banner): start page band ("You always have 15 builders in your Rough... a new one arrives the next morning"), explainer + loop-explainer-draft.md (slot refill + who leaves), every path (note "A new builder fills the slot next morning"), Ben's dashboard (15 numbered slots, day in loop, empty slots shown as Open slot, line "Open slots refill tomorrow morning."), Ron's checklist (next builder enrolled the next morning). Growth rule reworded: last 15 business days, every call logged, 90% of plays on time. 6-touch track unchanged. Retired wording removed everywhere (grep clean).
Check: vocabulary pass; look unchanged; 390 and 1100px, light and dark, no overflow, no page errors; 15 slots render; no pasting; no data written; no screenshots committed.
Panel: New rep pass; Seasoned rep pass (no extra clicks); Sales manager pass (steady flow, one rule on every page); Ron pass (wording only); Systems flag: the daily run must write `day` per row in `hand/ben`, refill vacated slots each morning, and compute the 15-business-day on-time and logged-call measure.

## Gate check 2026-11-28: the rep one-pager is now six tabs (Ryan: "different tabs for each section")
Changed: start page (same URL, source runs/2026-11-28/loop-start.html), Draft for Ryan banner kept. Tabs: The Rough, The Loop, On the call, Log it, How you're doing (sample numbers, labeled), Every path (links to map and details). Tap and arrow keys work; last tab remembered in localStorage (try/catch); print shows all tabs in order.
Check: vocabulary pass; look unchanged; 390 and 1100px, light and dark, every tab, no overflow, no page errors (Playwright with system Chrome); approved Q1-Q3 wording copied from the explainer; no pasting; no data written; no screenshots committed.
| Voice | Line |
|---|---|
| New rep | Pass: one idea per tab, action first. |
| Seasoned rep | Pass: one tap to any section. |
| Sales manager | Pass: How you're doing shows goals (33%, 40%, 80%) beside each number; values are sample. |
| Admin (Ron) | Pass: nothing to paste. |
| Systems coordination | Flag: How you're doing needs the daily run to write attempted, on-time, engagement, submissions, Capital Review and delivered per rep; "last 3 weeks" wording (Ryan) replaces "15 business days" on this page only, reconcile on the explainer and map. |

## Gate check 2026-11-28: one rep dashboard template and the sales manager view (Ryan: "I only want to see a template for all reps")
Changed: new template (tabs Today, My Rough, My Corral, My messages, How I'm doing, How the loop works; same tab pattern and look as the one-pager), new generator scripts/make_rep_dashboard.py (config block, title, banner only), new manager view (reps are columns from team/summary, Team column, Rough status, numbers, Rough vs Corral time, links). README rewritten. db rules identical to Ben's (root admin write, messages interact); template has saving off.
Check: vocabulary pass (Rough, Corral, attempt, Project submissions; no hand/tranche); look pass; 390 and 1100px, light and dark, every tab, no overflow, no page errors; sample labeled, rep shown as [Rep name]; no pasting; no data written; no screenshots committed.
| Voice | Line |
|---|---|
| New rep | Pass: Today opens with one count line (due, overdue, callbacks) and does overdue first. |
| Seasoned rep | Pass: same messages editor, comparables moved under it, one tap per section. |
| Sales manager | Pass: Who is behind first, team totals beside every rep; goals 33/40/80 shown with each number. |
| Admin (Ron) | Pass: copies are generated, nothing to paste. |
| Systems coordination | Flag: stats/<rep> and team/summary are not produced yet (feed has no stats writer); corral relationships not produced; "last 3 weeks" growth wording on the Rough tab matches the one-pager, explainer still says 15 business days. db rule `messages` is interact for any messages/* doc; safe because each copy is its own private artifact. |

## Gate check 2026-11-28: Operating rules for Ryan (new page, Draft for Ryan banner)
Check: vocabulary pass (Rough, Corral, Project submission, attempt; no hand/tranche); look same tokens as the Loop pages; 390 and 1100px, light and dark, no overflow, no page errors; no pasting; no data written; no screenshots committed. Every card has question, recommendation, choices; Validate by where data is missing (thresholds marked proposed). Approved rules not shown as open.
| Voice | Line |
|---|---|
| New rep | n/a: manager-only page. |
| Seasoned rep | n/a. |
| Sales manager | Pass: jump list, one card per rule, recommended choice in bold, validate-by line on each. |
| Admin (Ron) | Pass: nothing to paste; cards 3 and 15 flag what Ron waits on. |
| Systems coordination | Flag: dates assume Loop start 2026-11-30 (card 17); thresholds marked proposed are the Strategist's to confirm. |

## Gate check 2026-11-28: Operating rules for Ryan, ADHD rebuild (Ryan's standing rules)
Check: one card at a time, "Rule N of 13", Back/Next + arrow keys, All rules collapsed; per card question, My pick, 3 big choices, Validate by only where data is missing, rest under Why; marks in localStorage (try/catch), summary at end; same tokens; Playwright 390 and 1100, light and dark, all 13 cards plus summary, no overflow, no page errors; nothing sent; no screenshots. Fixes: old nav listed 17 cards but only 13 existed; "card 17" now Rule 13 (start dates). Numbers unchanged; "proposed" kept.
| Voice | Line |
|---|---|
| Sales manager (Ryan) | Pass: one decision per screen, pick first, choices 8 words or fewer, Why collapsed. |
| Admin / systems | Pass: no paste, no data written; thresholds marked proposed remain the Strategist's. |

## Gate check 2026-11-28: HOLD reasons
Pass: vocabulary; Loop look; 390 and 1100px, light and dark, no overflow, no page errors; chips remembered in localStorage (try/catch), nothing sent; Draft for Ryan banner; chips marked proposed; Skanda shown as known; no screenshots committed. Panel: Ryan pass (21 asks, one tap per deal, copyable summary); systems flag: static snapshot of 2026-11-28 HubSpot pull, not live; cleanup moves assumed applied.

## Gate check 2026-11-28: Ben: Monday preview (draft for Ryan, not allocated)
Surface: `runs/2026-11-28/rep-dashboard/ben-monday-preview.html` (+ `ben-monday-plan.csv`, generator `scripts/make_ben_monday_preview.py`), https://claude.ai/artifact/DGX9Qx9Hqg4PVPPbLmgx9d, private, status draft for Ryan. Static real data, no database, no HubSpot writes. Tabs: Monday plan, Warm, The Rough (deals, Corral, numbers marked "later").
Content: 17 Warm (previous owner Ben, strict project, ranked by relationship-1.0 score) then 15 Rough (non-warm, Ben-owned 7 first, then unowned odd positions 8; Disqualified, Recycle and lifecycle 4+ non-warm skipped) = 32 calls. Last contact kind is "not on record" because HubSpot does not say reply vs meeting and the Call List holds the date only.
Check: vocabulary (Rough, Warm, Loop step, attempt); look from the template; Playwright 390 and 1100, light and dark, three tabs, no overflow, no page errors; no pasting; no screenshots committed.
| Voice | Line |
|---|---|
| New rep | Pass: one ordered list, count and "Done = every call logged with a disposition" first. |
| Seasoned rep | Flag: 32 Day 1 calls in one day exceeds the daily cap of 1 new builder per rep; Strategist to decide staging. |
| Sales manager | Pass: routing shown on each Rough line; footer "Proposed routing; Ryan approves the allocation." |
| Admin (Ron) | Pass: nothing to set up or paste. |
| Systems coordination | Flag: static snapshot of 2026-11-28; not fed by the daily run. |

## Gate check 2026-11-28: Rep dashboard: 3 frameworks (self-check only; independent review owed)
Check: vocabulary (Rough, Warm, Loop step, attempt, Project submissions; no diamond imagery, no hand); look from the Loop pages; Playwright 390 and 1100, light and dark, all four tabs and each phone's taps, no overflow, no page errors; no pasting; no HubSpot or database writes; no screenshots committed. Ben's rows are real (ben-monday-plan.csv); stats not on record are labeled so.
| Voice | Line |
|---|---|
| New rep | 1 pass, 2 pass, 3 flag (needs "Do this next"). |
| Seasoned rep | 1 flag (forced order), 2 pass (1 tap), 3 flag (extra tap). |
| Sales manager | 2 best (ladder per rep ties to the +5 rule). |
| Admin (Ron) | 7 of 32 builders have no HubSpot company; shown as "No record". |
| Systems coordination | The page cannot see HubSpot live: Opened/Logged marks are the rep's own; the morning run confirms. 3 needs per-builder step history not produced yet. |

## Independent review 2026-11-28: Rep dashboard: 3 frameworks (by the GTM Strategist)
Checked against CLAUDE.md and rules: rewards only logged calls, on-time plays and earned slots (no volume, no rankings, no points); diamond imagery appears only in "never rewards" text; rows come from the re-ranked ben-monday-plan.csv (relationship weight 0); HubSpot record links use the account 20687613 company URL built per row. Flags kept on the page: rep marks ("Opened", "Logged it") are self-reported until the morning run confirms; 7 of 32 builders have no HubSpot company; Monday's 32 day-1 calls await the staging decision. Status: reviewed, draft for Ryan.

## Standing design rule 2026-11-28 (Ryan: "assuming that the reps are using their computers, not their phones")
Rep-facing pages are desktop-first (1280 to 1920px, mouse and keyboard, HubSpot open in another tab): list or board beside a detail panel, goals and clean-day ladder in a fixed top strip, keyboard shortcuts shown on the page, HubSpot links open in a new tab, side-by-side window tip once. They stack on a narrow window but phone is not the target. Ryan's own views (manager view, operating rules, cleanup list, HOLD reasons, review pages) stay phone-friendly. "Taps per call" is now "clicks per call (and keys)". Earlier rep pages (start page, template dashboard) were built phone-first and are not yet reworked; reconcile when Ryan picks a framework.

## Gate check 2026-11-28: frameworks page, desktop rework (same URL; banner "Draft for Ryan, not yet reviewed (desktop version; an independent review follows)")
Changed: all three frameworks rebuilt for desktop; concepts, gamification rules and data unchanged. Next Up: big card (project, filing, last contact, why today, 3 call questions) beside the next five; keys O, L, S. Day Sheet: ordered list beside detail panel; click or Enter opens HubSpot; J/K move. Slot Board: tile grid beside detail; arrows, Enter, N. Compare and recommendation re-checked (Day Sheet stays). Why-call-today text and last-contact kind now shown from ben-monday-plan.csv (display cleanup only: "filed filed" and "(Noned)" removed; source text has those generator bugs).
Check: Playwright (system Chrome) at 1280, 1440, 1920 light and dark and 900 light, all four tabs, no horizontal overflow, no page errors; keys and clicks exercised (O, L, J, Enter, N, arrows, row and tile clicks); no screenshots committed; no HubSpot or database writes; vocabulary pass (Rough, Corral, attempt not used wrongly).
| Voice | Line |
|---|---|
| New rep | Pass: the next action and the call questions are on one screen. |
| Seasoned rep | Pass: Day Sheet 1 click or 1 key per call; Next Up forces order (flag kept). |
| Sales manager | Pass: unchanged data and goals; ladder per rep still the glance. |
| Admin (Ron) | Pass: nothing to paste; 7 of 32 builders without a HubSpot record show a dashed line. |
| Systems coordination | Flag: needs company id, filing and a clean why-call-today reason per row from the run; at 1280x720 the detail panel scrolls inside its column. |

## Independent review 2026-11-28: 3 frameworks, desktop version (by the GTM Strategist)
Rendered the Day Sheet at 1440x900 and looked: list beside detail, next action dominant, call questions on screen, keys legend, HubSpot opens in a new tab (6 _blank links). Rules: no volume rewards, no rankings, diamond imagery only in "never" text, current ranking order. Follow-ups: Ben's engagement shows "not on record" although his blended rate (25%, runs/2026-11-27/reply-rate-by-touches.md) exists; the "filing" line reads "subdivided" where the sheet means plat recorded; the generator's "why" text slips need a source fix. Status: reviewed, draft for Ryan.

## Gate check 2026-11-30: Ron's Implementation Checklist (self-check only; independent walkthrough owed; NOT published)
Source `runs/2026-11-28/loop-sequence-build-sheet.html`, https://claude.ai/artifact/Y37WvchTty1dKB1tDcaXFA, draft for Ryan. Changed: three jobs in Ryan's order (23-builder contact load first, Loop set-up, cleanup last); bottom line in 3 bullets; table of the 23 from `runs/2026-11-30/ron-monday/contacts-needed.csv` (23 yes rows, 18 with no company id, Windstone Crossing and Victory Builders worded as "confirm match first"); removed the five after-call properties, callback workflow, call questions, top-2,000 line; added no-owner-allocation line, City Choice type, PresPro merge, 191 type fixes; Email 1 approved line (only Email 1).
Check: counts match CSV; vocabulary (Rough, Loop, Project name); no pasting; headless Chrome at 500 and 1100 (min window), no horizontal overflow, 23 rows, light and dark seen; 390 uses stacked cards (CSS, not rendered at exactly 390). Playwright not installed here.
| Voice | Line |
|---|---|
| New rep | n/a: admin page. |
| Seasoned rep | n/a. |
| Sales manager | Pass: bottom line in 3 bullets; order matches approval. |
| Admin (Ron) | Pass: first action and the 23 are on one page; flag: "how you find contacts" has no format. |
| Systems coordination | Flag: "After step 6" still lists callback date as a Rough exit, but no HubSpot field holds it now (Keenan's decision). |

## Gate check 2026-11-30 (second): "What must be true in HubSpot" (was Ron's Implementation Checklist; self-check only; independent walkthrough owed; NOT published, NOT committed)
Source `runs/2026-11-28/loop-sequence-build-sheet.html`, https://claude.ai/artifact/Y37WvchTty1dKB1tDcaXFA (live copy still the old checklist), draft for Ryan. Reason: Ryan, 2026-11-30: "I don't want to be so prescriptive with Ron - he is the most knowledgeable on how to deliver, I just want him to understand 'what must be true'".
Changed: step-by-step checklist replaced by three outcomes (reach 23; Loop runs out of HubSpot; ownership reflects reality), each a "True when:" list; "What must stay true"; "What we need back from Ron"; last section "Reference, not instructions" (files, done 2026-11-28, what our system can do, six-step day table, two open questions, only Email 1 approved). Table of 23 kept; "HubSpot today" now facts. All imperative how-to (import by Record ID, select all, API app, settings ticks, merge/set orders) removed.
Check: 23 rows match contacts-for-ron-23.csv; 18 with no company id (17 no record found, Victory has three candidates; worded exactly); Playwright at 390 and 1100, light and dark: no horizontal scroll, no page errors, title correct; vocabulary (Loop, Control, Rough); no pasting; no HubSpot access.
| Voice | Line |
|---|---|
| New rep | n/a: admin page. |
| Seasoned rep | n/a. |
| Sales manager | Pass: three outcomes, Ron's call on how; asks back are explicit. |
| Admin (Ron) | Pass: outcomes plus a clear "what we need back"; flag: no format yet for how he finds contacts, only that it must run without Ryan asking. |
| Systems coordination | Pass: Reference carries the token name, fields and day table; flag: "After step 6" text still lists no callback-date exit (matches Keenan's open decision). |
