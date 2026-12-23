# BPP build thread → main trunk, handoff (2026-12-23, evening)

Ryan, 2026-12-23: "hand this off to the main trunk".

## Shipped today (on main)
| Item | Commit on main | Live |
|---|---|---|
| Step 0 tab "0 · Add Leads", load_watch receipt, upload alarm, LOAD line, fix 1 live path behind its switch | 9e53371e (D-116) | GTM v222 |
| Searches first: held pie shows only what searches did not find; owed held searches on the Processing to-do (behind fixes.processing_step) | 249dda3c | GTM v222 |
| Sheet snapshot gap check + rebuild in every refresh; check_run sheet_snapshot (refresh block) | 7f615b73 | yes |
| Signal Radar Timeline label (Garman Ponder "Lots bought 11-24") | b3139f7b | 5:37 PM refresh |

## Waiting on the trunk
- **Match picker (D-108)**, branch `claude/bpp-match-picker` @ 46482a4: merge after the Radar release frees the lock; in that refresh, read-only HubSpot name search for the builders `company_match.py --date <d>` lists → `runs/<d>/company-candidates.csv`; `company_match.py --date <d> --apply runs/<d>/company-picks-made.json`; build; publish. Today's 4 cards: JS Dev/Envision → Envision Homes 30377209750 (Ben, NC) 55%; Marquis Homes & Co → Marquis Homes 62906387557 (Mike) 45%; TL Hardin Group → TL Hardin 70%; William Ryan Homes Texas → William Ryan Homes 39253454082 (Ben, IL, williamryanhomes.com) 60%.
- Per-lead calls go only to the Sales Manager choice in the app, never to Ryan in chat (Ryan, 2026-12-23).

## Switch schedule (each only if no Job 1 score is worse; one fix live per weekday; rules_log with Ryan's words)
| Date (ET) | Switch | Rehearsal |
|---|---|---|
| Thu 12-24 8:15 | `fixes.processing_step.on` true (compare runs/2026-12-24/job1-score.json with research/bpp-agent/job1-baseline-2026-12-23.json) | — |
| Fri 12-25 8:20 | `fixes.gate_every_project` {on true, mode "live"} | worktree gates.py: 0 duplicate ids, rerun 0 new funnel events, rep files unchanged |
| Mon 12-28 8:20 | `fixes.load_trigger.on` true | planted upload: load_watch --due exits 2, then 0 after the chain |
| Tue 12-29 | rest of one-step approval (D-107 to D-110) | — |

## Not built (owner now: the trunk)
- Rest of D-107 to D-110 (design `research/bpp-agent/design-one-step-approval.md`): Approval processing routine rename and debounce, `approved:queued` state with a 24 h alert, auto-deal to a rep on Approve (D-109), Reject with reason (D-110), "waiting on HubSpot" count must show all 4 (William Ryan x2, HAT Aero, Moody Stewart; today 3).
- Weekend Data refresh (Systems Engineer: run trig_01AbJ6UQjejX8V39C2uUwanK 7 days) and Keenan's access to Step 0: trunk's two questions for Ryan.
- Pre-existing check_run blocks (not from this work): facts Niblock held name; funnel Rough log Risewell.
