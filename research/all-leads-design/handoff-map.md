# Leads data handoff: one lead's journey (2026-12-18)

For Matt, Keenan and Trevor, who are taking the lead data effort over (Ryan, 2026-12-18).
Repo: `rystroker/sourcing-agent-team`, branch `main`. Link base: `https://github.com/rystroker/sourcing-agent-team/blob/main/`

**The job in one line:** turn a county filing into a builder a rep calls, and keep one record of what happened to it.

## Yours now

| | |
|---|---|
| **You own** | The scraper feed, the Market Data table, the Master Leads table, Keenan's contact data |
| **Do not break** | Lead ids are permanent, never reused (D-080) · The Lead Ledger is the one record of a lead's status (D-067) · The two `changes.csv` logs only grow · Keenan's workbook is not read (D-082) · Contact details never show in a view (D-083) · Gate rules and merges to `main` belong to the main trunk thread (D-060) |
| **You decide** | Whether Keenan's phones and emails stay in the repo (D-083) |

## The story: one lead, six beats

Lead `L-000686`: Rockhaven Homes, Etowah Landing Phase 3, Atlanta (Forsyth County), 97 lots.

| # | What happens | Where it lives |
|---|---|---|
| 1 | The county records a plan on 2026-08-25. The scraper stores it exactly as received | Market data copy |
| 2 | The filing is cleaned into one record with one id | Market Data table |
| 3 | The gate run tests the lead: named company, location, timely, a homebuilder, a real project, no loan in place, owns the land. It adds no data | Gate run (a check) |
| 4 | Every result is logged. The lead shows as one row: stage "Plan filed", loan check "Clear" | Lead Ledger, then Master Leads table |
| 5 | The sales manager approves it and releases it to Ben. Status: "With Ben now". Ben's calls and emails are logged in HubSpot | Sourcing app, HubSpot, back to the Lead Ledger |
| 6 | Not yet for this lead: the builder engages, then Project submission, Capital Review, Deal | HubSpot, Scoreboard |

## Map 1: from a filing to the All Leads tab (beats 1 to 4)

Square box = stored data. Rounded box = a check.

```
Scraped county filing records
        │
        ▼
┌──────────────────────────────────────────────┐
│ 1 MARKET DATA COPY                           │
│ raw, as received. 6 lists                    │
└──────────────────────────────────────────────┘
        │
        ▼ cleaned
┌──────────────────────────────────────────────┐
│ 2 MARKET DATA TABLE                          │
│ 8,325 records, one id each                   │
└──────────────────────────────────────────────┘
        │
        ▼
╭──────────────────────────────────────────────╮
│ 3 GATE RUN  (a check, not a source)          │
│ tests each lead against 7 gates              │
│ also reads: Elementix loan checks,           │
│ web lookups, HubSpot                         │
╰──────────────────────────────────────────────╯
        │
        ▼ every result is logged
┌──────────────────────────────────────────────┐
│ 4 LEAD LEDGER  (a log of events)             │
│ gate results, approvals, releases,           │
│ rep hand-offs, touches                       │
│ The app writes here too: see Map 2           │
└──────────────────────────────────────────────┘
        │
        ▼
┌──────────────────────────────────────────────┐
│ 5 MASTER LEADS TABLE                         │
│ 906 leads = table 2 (market facts)           │
│ + ledger 4 (status) + research files         │
└──────────────────────────────────────────────┘
        │
        ▼
6 All Leads tab (Signal Explorer, in the app)

Not drawn: the old Signal Explorer FILE and the
Call List still feed 3 and 5 (stage, site code).
```

Step 3 today: the gate run reads a folder, `data/sheet-<date>/`. `market_data.py --emit-sheet` now writes that folder
from the Market Data table. Run both ways on 2026-12-18, all 799 gate results were identical. Ryan approved the switch;
it goes live when the main trunk merges it into the morning run.

## Map 2: from the All Leads tab to a deal (beats 5 and 6)

The Sourcing app has five tabs. Each box says what the tab records, and where.

```
┌──────────────────────────────────────────────┐
│ LEAD LEDGER + MASTER LEADS TABLE (Map 1)     │
└──────────────────────────────────────────────┘
        │
        ▼
┌──────────────────────────────────────────────┐
│ 1 SIGNAL EXPLORER · raw leads                │
│ All Leads: every lead, its gate result       │
│ RECORDS: nothing. Read only                  │
└──────────────────────────────────────────────┘
        │
        ▼ passed the gates
┌──────────────────────────────────────────────┐
│ 2 SIGNAL RADAR · validation                  │
│ Sales manager approves or holds              │
│ RECORDS ► ledger: approve / hold             │
└──────────────────────────────────────────────┘
        │
        ▼ approved: HubSpot company,
          contact and Lead are created
┌──────────────────────────────────────────────┐
│ 3 ALLOCATION POOL · qualified                │
│ Groups by loan check. Sales manager          │
│ releases a lead to a rep                     │
│ RECORDS ► ledger: lead, rep, date            │
└──────────────────────────────────────────────┘
        │
        ▼ 25 slots per rep (the Rough)
┌──────────────────────────────────────────────┐
│ 4 CALL SHEETS · the rep's list               │
│ 7 touches in 10 business days                │
│ RECORDS: touches, replies in HubSpot;        │
│ Quick check answers in the app               │
└──────────────────────────────────────────────┘
        │
        ▼ builder engages, project submitted
┌──────────────────────────────────────────────┐
│ 5 SCOREBOARD · HubSpot numbers only          │
│ Project submissions, Capital Review, Deals   │
└──────────────────────────────────────────────┘
        │
        ▼
┌──────────────────────────────────────────────┐
│ LEAD LEDGER: tabs 2 to 4 and HubSpot write   │
│ here, then it feeds the Master Leads table   │
│ and tab 1. This closes the loop              │
└──────────────────────────────────────────────┘
```

HubSpot is the record for touches and deals; the app shows them, it does not replace them.

## Files

| Item | File | Built by | Not the same as |
|---|---|---|---|
| Market data copy | [data/workbook/2026-12-18/](https://github.com/rystroker/sourcing-agent-team/tree/main/data/workbook/2026-12-18) | stored once, 2026-12-18 | the Market Data table: the copy is raw intake |
| Market Data table | [data/market-data/market.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/market-data/market.csv) + `changes.csv` | [scripts/market_data.py](https://github.com/rystroker/sourcing-agent-team/blob/main/scripts/market_data.py) | the copy: the table is cleaned, one id per record |
| Gate run | [runs/2026-12-18/gates.json](https://github.com/rystroker/sourcing-agent-team/blob/main/runs/2026-12-18/gates.json) | [scripts/gates.py](https://github.com/rystroker/sourcing-agent-team/blob/main/scripts/gates.py) (main trunk's) | a source: it only tests |
| Lead Ledger | [data/events/funnel.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/events/funnel.csv) | [scripts/funnel.py](https://github.com/rystroker/sourcing-agent-team/blob/main/scripts/funnel.py); read with [scripts/ledger_view.py](https://github.com/rystroker/sourcing-agent-team/blob/main/scripts/ledger_view.py) | a list of leads: it is a log of events |
| Master Leads table | [data/master-leads/leads.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/master-leads/leads.csv) + `changes.csv`, `ids.csv` | [scripts/master_leads.py](https://github.com/rystroker/sourcing-agent-team/blob/main/scripts/master_leads.py) | the Signal Explorer file |
| Signal Explorer file (older) | [data/signal-explorer/projects.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/signal-explorer/projects.csv) | [scripts/signal_explorer.py](https://github.com/rystroker/sourcing-agent-team/blob/main/scripts/signal_explorer.py) | the Master Leads table: it only supplies our Stage and Site code |
| All Leads tab | https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S | `master_view()` in [scripts/make_gtm_app.py](https://github.com/rystroker/sourcing-agent-team/blob/main/scripts/make_gtm_app.py) | contact details show as icons only |
| Every column explained | [data-dictionary.md](https://github.com/rystroker/sourcing-agent-team/blob/main/research/all-leads-design/data-dictionary.md), [market-data-dictionary.md](https://github.com/rystroker/sourcing-agent-team/blob/main/research/all-leads-design/market-data-dictionary.md) | generated from `schemas/` | |

Contacts (D-083): names, titles, phones and emails are kept in full in the first, second and fifth rows above (81 of 906
leads have a phone or email). The repo's contact guard skips those paths ([rules/pii.json](https://github.com/rystroker/sourcing-agent-team/blob/main/rules/pii.json)).

## Decisions you inherit (`data/decisions.csv`)

| Id | Decision |
|---|---|
| D-067 | The Lead Ledger is the source of truth for which projects are leads and where each one stands |
| D-080 | Master Leads table: one lead per site + builder, one permanent id, fixed loan-check values, a reason on every held lead |
| D-082 | Keenan's workbook is no longer read. New filings arrive when the scraper writes into the Market Data table |
| D-083 | Keenan's contact details are kept in the repo, in both tables, never shown in a view. Yours to revisit |
| D-060 | One merger: the main trunk thread. Push a branch and message it |

## Open, yours

| Item | State |
|---|---|
| Scraper feed into `data/market-data/market.csv` | Not built. Until it is, no new filing reaches the Radar |
| Phones and emails in the repo | Kept for now (D-083) |
| Two stage vocabularies | Our Stage and Keenan's stage (`market_stage`) differ on about 350 leads |
| Loan checks | 117 of 151 leads with a rep have no loan check on their own project (passed to the trunk as a finding) |
| Gate run switch to the Market Data table | Approved, tested (0 of 799 change); waits on the trunk merge. Plan: [plan-gates-on-market-data.md](https://github.com/rystroker/sourcing-agent-team/blob/main/research/all-leads-design/plan-gates-on-market-data.md) |

## Day one

```
python3 -I scripts/market_data.py  --date 2026-12-18 --check
python3 -I scripts/master_leads.py --date 2026-12-18 --check
```

Then open `L-000686` (Etowah Landing Phase 3) on the All Leads tab and follow it down Map 1.
Rebuild either table with the same command without `--check`. Ryan's decisions in his words:
`.claude/agent-memory/gtm-strategist/ryan-principles.md`.
