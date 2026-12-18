# Leads data: how the files connect (handoff, 2026-12-18)

For Matt. Every file below is in the private repo `rystroker/sourcing-agent-team`, branch `main`.
Link base: `https://github.com/rystroker/sourcing-agent-team/blob/main/`

## The map

```
            SOURCES
┌────────────────────────────────┐
│ Scraped county filing records  │
│ HubSpot                        │
│ Elementix                      │
│ Web lookups                    │
└───────────────┬────────────────┘
                ▼
          STORED DATA
┌────────────────────────────────┐
│ Market data copy               │
│ Signal Explorer file           │
│ Call List                      │
│ Loan checks and research       │
└───────┬─────────────────┬──────┘
        │                 ▼
        │            THE CHECK
        │      ┌────────────────────┐
        │      │ Gate run           │
        │      │ tests each lead    │
        │      │ against 7 gates    │
        │      └─────────┬──────────┘
        │                ▼
        │      ┌────────────────────┐
        │      │ LEAD LEDGER        │
        │      │ the log of every   │
        │      │ gate result, move  │
        │      │ and rep hand-off   │
        │      └─────────┬──────────┘
        ▼                │
┌──────────────────┐     │
│ MARKET DATA      │     │
│ TABLE            │     │
│ 8,325 records    │     │
└───────┬──────────┘     │
        ▼                ▼
┌────────────────────────────────┐
│ MASTER LEADS TABLE             │
│ 906 leads, 31 columns          │
└───────────────┬────────────────┘
                ▼
┌────────────────────────────────┐
│ All Leads tab                  │
│ (Signal Explorer, GTM app)     │
└────────────────────────────────┘
```

## Three things people mix up

| Name | What it is | File |
|---|---|---|
| Signal Explorer **file** | An older combined project list (894 rows) built before today. It still supplies our Stage and our Site code to the Master Leads table. It is **not** the Master Leads table | [data/signal-explorer/projects.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/signal-explorer/projects.csv) |
| Master Leads **table** | The new table: one row per lead, with a permanent id. This is what the All Leads tab shows | [data/master-leads/leads.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/master-leads/leads.csv) |
| Lead Ledger | Not a table of leads but a log of events: every gate result, approval, release and rep hand-off, one row per event. It decides which projects count as leads and what each one's status is | [data/events/funnel.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/events/funnel.csv) |

## Sources

| Source | What it gives | Where it lands |
|---|---|---|
| Scraped county filing records | Projects, land parcels, plan and plat filings | [data/workbook/2026-12-18/](https://github.com/rystroker/sourcing-agent-team/tree/main/data/workbook/2026-12-18) (6 CSVs + [meta.json](https://github.com/rystroker/sourcing-agent-team/blob/main/data/workbook/2026-12-18/meta.json)) |
| HubSpot | Company ids, rep owners | read into the ledger and the Signal Explorer file; contacts never leave HubSpot |
| Elementix | Recorded mortgages (loan checks), owner research | [data/verify/facts.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/verify/facts.csv), `runs/<date>/decisions-loan.csv`, `runs/<date>/dryruns/held-research/` |
| Web lookups | Does the builder have a website; does it build homes | [data/registry/web-lookups.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/registry/web-lookups.csv) |

## Stored data, the check and the ledger

| Item | File | Built by |
|---|---|---|
| Market data copy | [data/workbook/2026-12-18/](https://github.com/rystroker/sourcing-agent-team/tree/main/data/workbook/2026-12-18) | [scripts/pull_workbook.py](https://github.com/rystroker/sourcing-agent-team/blob/main/scripts/pull_workbook.py) |
| Signal Explorer file | [data/signal-explorer/projects.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/signal-explorer/projects.csv) | [scripts/signal_explorer.py](https://github.com/rystroker/sourcing-agent-team/blob/main/scripts/signal_explorer.py) |
| Call List | [runs/2026-12-18/call-list.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/runs/2026-12-18/call-list.csv) | `scripts/build_call_list.py` |
| Gate run (the check) | [runs/2026-12-18/gates.json](https://github.com/rystroker/sourcing-agent-team/blob/main/runs/2026-12-18/gates.json) | [scripts/gates.py](https://github.com/rystroker/sourcing-agent-team/blob/main/scripts/gates.py) |
| Lead Ledger | [data/events/funnel.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/events/funnel.csv) | [scripts/funnel.py](https://github.com/rystroker/sourcing-agent-team/blob/main/scripts/funnel.py); read through [scripts/ledger_view.py](https://github.com/rystroker/sourcing-agent-team/blob/main/scripts/ledger_view.py) |

## Market Data table

Built by [scripts/market_data.py](https://github.com/rystroker/sourcing-agent-team/blob/main/scripts/market_data.py) from the market data copy.

| File | What it is |
|---|---|
| [data/market-data/market.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/market-data/market.csv) | 8,325 records, 136 columns: one per project, land parcel or lead filing. No contacts |
| [data/market-data/changes.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/market-data/changes.csv) | Audit log, append-only: every record added and field changed, with its cause |
| [data/market-data/builders-without-projects.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/market-data/builders-without-projects.csv) | 204 builders with no project in the table |
| [data/market-data/definitions.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/market-data/definitions.csv) | The source's own column definitions |
| [schemas/market_data.schema.json](https://github.com/rystroker/sourcing-agent-team/blob/main/schemas/market_data.schema.json) | Every column and where it comes from |
| [market-data-dictionary.md](https://github.com/rystroker/sourcing-agent-team/blob/main/research/all-leads-design/market-data-dictionary.md) | Data dictionary, generated from the schema |

## Master Leads table

Built by [scripts/master_leads.py](https://github.com/rystroker/sourcing-agent-team/blob/main/scripts/master_leads.py).

| File | What it is |
|---|---|
| [data/master-leads/leads.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/master-leads/leads.csv) | 906 leads, 31 columns. One lead per site + builder |
| [data/master-leads/changes.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/master-leads/changes.csv) | Audit log, append-only |
| [data/master-leads/ids.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/master-leads/ids.csv) | ID registry: each lead's permanent id (L-000001…) and the source ids behind it |
| [data/master-leads/market-links.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/master-leads/market-links.csv) | Which Market Data record each lead points to |
| [data/master-leads/exceptions.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/master-leads/exceptions.csv) | Leads without a clean market match (3 today) |
| [data/master-leads/settings.json](https://github.com/rystroker/sourcing-agent-team/blob/main/data/master-leads/settings.json) | One setting: where the market columns are read from |
| [schemas/master_leads.schema.json](https://github.com/rystroker/sourcing-agent-team/blob/main/schemas/master_leads.schema.json) | Every column, its one owner and its allowed values |
| [data-dictionary.md](https://github.com/rystroker/sourcing-agent-team/blob/main/research/all-leads-design/data-dictionary.md) | Data dictionary, generated from the schema |

## Where each Master Leads column comes from

| From | Columns |
|---|---|
| Market Data table | project, market, county, address, lat, lon, lots, filed, market_stage |
| Lead Ledger | source, source_id, builder, builder_id, status, rep |
| Signal Explorer file + Call List | stage, stage_on_source, site_code |
| Gate run | furthest_gate, held_reason, held_detail, address_note |
| Gate run / Call List | loan_check, loan_source, loan_checked_on, loan_note |
| Research files | elementix, web |
| HubSpot | hubspot_company_id |
| Master Leads itself | lead_id, market_id |

## The view

| Item | Where |
|---|---|
| All Leads tab | GTM app, Signal Explorer: https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S |
| Viewer code | `master_view()` in [scripts/make_gtm_app.py](https://github.com/rystroker/sourcing-agent-team/blob/main/scripts/make_gtm_app.py) |
| Refresh order | Market Data, then Master Leads, then the app: [.claude/skills/daily/data-refresh.md](https://github.com/rystroker/sourcing-agent-team/blob/main/.claude/skills/daily/data-refresh.md) |

## Commands

```
python3 -I scripts/market_data.py  --date <YYYY-MM-DD>          # rebuild; --check to verify; --dictionary
python3 -I scripts/master_leads.py --date <YYYY-MM-DD>          # rebuild; --check to verify; --dictionary
python3 -I scripts/master_leads.py --test                       # self-tests (also market_data.py, pull_workbook.py)
```

## Open, as of 2026-12-18

- The market data copy is the one stored 2026-12-18. Ryan's decision (D-NEW-noworkbook, on branch `claude/all-leads-design`, not yet on `main`): Keenan's workbook is no longer read; new filings arrive when the scraper writes into the Market Data table. That feed is not connected yet.
- The gates, the Call List and the Signal Explorer file still read earlier copies of the market data, not the Market Data table.
- Plan and status: [plan-market-feed.md](https://github.com/rystroker/sourcing-agent-team/blob/main/research/all-leads-design/plan-market-feed.md). Decisions: `data/decisions.csv` (D-080 Master Leads).
