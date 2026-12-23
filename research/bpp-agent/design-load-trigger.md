# Design: a Keenan upload starts the whole machine (BPP, 2026-12-23)

Ryan, 2026-12-23: "any time Keenan uploads new leads, thats the beginning of the entire process. The Builder Priortization
and Processing Agent needs to determine a way such that any time that happens, so begins our entire machine."
Implements D-094 ("any load starts the full chain at once, any day"); fix plan step 11, moved up by Ryan's words.

## What happens today (12-23 load, 33 leads)

| Step | 12-23 |
|---|---|
| Keenan's session copies the workbook and runs `market_data.py`; his Mac's sync pushes it | 6 pushes, 9:35 to 11:20 AM ET |
| Market Data table | 33 records added ✅ |
| Prioritizer, gates, checks, Ready list | **0 of 33** (new tab not read; nothing starts the chain) |
| Anyone told | no (found by hand in this thread) |

## The design: one door in, three ways to start, one alarm

```
Keenan uploads ──► market_data.py adds records (a "load")
                        │
   ┌────────────────────┼──────────────────────────────┐
   ▼ 1 at once          ▼ 2 every scheduled run         ▼ 3 alarm
 Keenan's session      morning run, each Data refresh,  health check: a load still
 fires the Data        each health check run            pending 2 h after it landed
 refresh, load mode    load_watch.py first; pending     → alert on the GTM tab + the
                       → run the load chain now         trunk's note to Ryan
                        │
                        ▼
 LOAD CHAIN: Market Data → prioritizer → gates on EVERY project row (fix 1) → Processing: loan, web,
 company match, contact lookup (fix 3) → Master Leads updated → Ryan's Ready list (new in-window first)
                        │
                        ▼
 Ryan approves → HubSpot company, contact, Lead (D-035) → Allocation Pool → a rep's Rough next morning
```

| Part | What | Built? |
|---|---|---|
| Load detector | `scripts/load_watch.py`: a load = records added on one date; DONE when each has a gate row or a labeled stop; exit 2 = pending | **built** (read-only) |
| One door in | every load reaches the gates whatever tab it came on: fix 1 reads every Market Data project row, not a list of tabs | fix 1, count-only built |
| Start 1: at once | `market_data.py` ends with "LOAD: N records added → fire the Data refresh (load mode)"; Keenan's session fires `trig_01AbJ6UQjejX8V39C2uUwanK` | to build |
| Start 2: backstop | the morning run, the Data refresh and the health check run `load_watch.py` first and run the load chain when it exits 2. Weekends: a small Sat/Sun load watch every 2 hours that stops at once when nothing is pending | to build; the weekend task is a new scheduled task (trunk) |
| Load chain | the Data refresh in load mode also runs the prioritizer and every gate before Processing (today it does not rebuild candidates) | to build |
| Alarm | health check: pending > 2 h = alert, named load and count | to build |
| Reps not disrupted | the load chain reaches Ryan's Ready list the same day; rep screens still change once a day (D-062) | rule kept |

## Ship order (one switch, `fixes.load_trigger`, then one step live per weekday)

1. Detector + alarm (read-only): this chunk plus the health-check line.
2. Fix 1 live (every row gated), after Ryan sees the count.
3. Load mode in the Data refresh + the `market_data.py` "fire" line + the morning-run backstop.
4. Weekend load watch (new scheduled task, created by the trunk).

## Open (to the trunk, D-061)

- Matt, Keenan and Trevor own the load side (D-083, D-094): the "fire the refresh" line runs in Keenan's session.
- 2026-12-18 shows 138 records never reached: the 134 never-gated rows plus 4, all from the first table build. Fix 1 clears them.
