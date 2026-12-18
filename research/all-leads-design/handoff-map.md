# Leads data: how the files connect (handoff, updated 2026-12-18 evening)

For Matt, Keenan and Trevor, who are taking the lead data effort over (Ryan, 2026-12-18).
Every file below is in the private repo `rystroker/sourcing-agent-team`, branch `main`.
Link base: `https://github.com/rystroker/sourcing-agent-team/blob/main/`

## The map

```
              SOURCE
┌──────────────────────────────────┐
│ Scraped county filing records    │
└────────────────┬─────────────────┘
                 ▼
┌──────────────────────────────────┐
│ MARKET DATA COPY                 │
│ raw, as received (6 lists)       │
└────────────────┬─────────────────┘
                 ▼
┌──────────────────────────────────┐
│ MARKET DATA TABLE                │
│ cleaned: 8,325 records           │
└────────────────┬─────────────────┘
                 ▼
┌──────────────────────────────────┐      OTHER SOURCES
│ GATE RUN (the check)             │   ┌────────────────┐
│ tests each lead against 7 gates  │◄──│ Elementix      │
└────────────────┬─────────────────┘   │ Web lookups    │
                 ▼                     │ HubSpot        │
┌──────────────────────────────────┐   └───────┬────────┘
│ LEAD LEDGER                      │           │
│ logs every gate result, move     │           │
│ and rep hand-off                 │           │
└────────────────┬─────────────────┘           │
                 ▼                             │
┌──────────────────────────────────┐           │
│ MASTER LEADS TABLE               │◄──────────┘
│ 906 leads, 39 columns            │
└────────────────┬─────────────────┘
                 ▼
┌──────────────────────────────────┐
│ All Leads tab                    │
│ (Signal Explorer, GTM app)       │
└──────────────────────────────────┘
```

| Step | What happens | Reads |
|---|---|---|
| Market data copy | The scraped filings, stored exactly as received | the source |
| Market Data table | Cleans the copy: one record per project, land parcel or lead filing | the copy |
| Gate run | Tests each lead. Adds no data of its own | the Market Data build, plus loan checks (Elementix), web lookups and HubSpot |
| Lead Ledger | Records what the gate run found, and every move after it | the gate run |
| Master Leads table | One row per lead: market facts + ledger status + research | the Market Data table, the ledger, the research files |
| All Leads tab | Shows the Master Leads table | the Master Leads table |

**Status of the gate-run step (2026-12-18, evening).** The gate run reads a folder (`data/sheet-<date>/`). Until now that
folder came from earlier pulls. `market_data.py --emit-sheet` now writes it from the Market Data build. Run both ways on
2026-12-18, the gate results were identical for all 799 leads, so the switch changes nothing but the route. It goes live when
the main trunk merges it into the morning run. Two older stored files also still feed the gate run and the Master Leads
table and are not drawn above: the Signal Explorer file and the Call List (both built from the same market data).

## From a lead to a deal: where the Sourcing app comes in

The first map ends at the All Leads tab. This one starts there and shows what the app's five tabs do, and what each one records.

```
┌──────────────────────────────────┐
│ MASTER LEADS TABLE + LEAD LEDGER │
└────────────────┬─────────────────┘
                 ▼
┌──────────────────────────────────┐
│ 1 SIGNAL EXPLORER  (raw leads)   │
│ All Leads: every lead, its gate  │
│ and its research. Nothing is     │
│ decided here                     │
└────────────────┬─────────────────┘
                 ▼  leads that passed the gates
┌──────────────────────────────────┐
│ 2 SIGNAL RADAR  (validation)     │──► records: the sales manager's
│ The sales manager approves or    │    Approve or Hold on each lead
│ holds each lead                  │
└────────────────┬─────────────────┘
                 ▼  approved → HubSpot company, contact and Lead created
┌──────────────────────────────────┐
│ 3 ALLOCATION POOL (qualified)    │──► records: which lead went
│ Priority groups by loan check.   │    to which rep, and when
│ The sales manager releases       │
│ leads to a rep                   │
└────────────────┬─────────────────┘
                 ▼  25 open slots per rep ("the Rough")
┌──────────────────────────────────┐
│ 4 CALL SHEETS  (outreach)        │──► records: every touch (call or
│ The rep's working list: 7        │    email), replies, the rep's
│ touches in 10 business days      │    Quick check answers
└────────────────┬─────────────────┘
                 ▼  builder engages → project submitted
┌──────────────────────────────────┐
│ 5 SCOREBOARD  (pipeline)         │──► shows: Project submissions,
│ HubSpot numbers only             │    Capital Review, Deals
└──────────────────────────────────┘

        every record above flows back:
  HubSpot + app answers ─► LEAD LEDGER ─► MASTER LEADS TABLE
```

| What happens | Who does it | Where it is recorded | Shows up in |
|---|---|---|---|
| A lead passes or fails a gate | the gate run | Lead Ledger (`qualified`) | Signal Explorer, Signal Radar; Master Leads `furthest_gate`, `held_reason` |
| Approve or Hold a lead | the sales manager, on the Signal Radar | the app's own store (`triage`), then the Lead Ledger (`triage_decision`) | Radar; Master Leads `status` |
| HubSpot company, contact and Lead created | the release run, on approval | HubSpot; keys in `data/hubspot-writes.csv` | Allocation Pool |
| Priority group (Priority Projects / UNCLEAR / LOAN IN PLACE) | the loan check | Lead Ledger (`loan_check`) | Allocation Pool; Master Leads `loan_check` |
| A lead is released to a rep | the sales manager, on the Allocation Pool | Lead Ledger (`placed`, `rough`); HubSpot owner | Call Sheets; Master Leads `rep`, `status` "With Ben now" |
| A touch: a call or an email | the rep, logged in HubSpot | HubSpot activity, read into the Lead Ledger (`touch`) | Call Sheets (the 6 Loop circles), Scoreboard |
| The builder replies or a call connects | the builder / the rep | HubSpot activity, read into the Lead Ledger (`engaged`) | Call Sheets "My Engaged Builders"; a Rough slot opens |
| Quick check (project, lots, stage right? financing lined up?) | the rep, on the Call Sheet | the app's own store (`engage_checks`), then the Lead Ledger (`check_answered`) | Call Sheets; feeds the Address gate and the gate feedback on the GTM tab |
| A slot opens and refills | the morning run | Lead Ledger (`left_rough`, `rough`) | Call Sheets |
| Project submitted, Capital Review, Deal | the rep and the Capital Team, in HubSpot | HubSpot deal stages, read into the Lead Ledger | Scoreboard |

Two rules behind this: HubSpot is the record for touches and deals (the app shows them, it does not replace them), and
the Lead Ledger is the one log every tab reads, so a lead's history can be followed end to end.

## Decisions that shape this (in `data/decisions.csv`)

| Id | Decision |
|---|---|
| D-080 | The Master Leads table: one lead per site + builder, one permanent id per lead, fixed loan-check values, a reason on every held lead |
| D-082 | Keenan's workbook is no longer read. The Market Data table is the current market data. New filings arrive when the scraper writes into the table |
| D-083 | Keenan's contact details (names, titles, phones, emails) are kept in the repo, in both tables. Whether they stay there is for Matt, Keenan and Trevor to decide |
| D-067 | The Lead Ledger is the source of truth for which projects are leads and where each one stands |

## Three things people mix up

| Name | What it is | File |
|---|---|---|
| Signal Explorer **file** | An older combined project list (894 rows). It still supplies our Stage and our Site code to the Master Leads table. It is **not** the Master Leads table | [data/signal-explorer/projects.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/signal-explorer/projects.csv) |
| Master Leads **table** | One row per lead, with a permanent id. This is what the All Leads tab shows | [data/master-leads/leads.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/master-leads/leads.csv) |
| Lead Ledger | A log of events, not a list of leads: every gate result, approval, release and rep hand-off. It decides which projects count as leads and each one's status | [data/events/funnel.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/events/funnel.csv) |

Market data **copy** vs Market Data **table**: the copy is the raw intake, six lists kept as received. The table is the
cleaned version built from it: one record per project, land parcel or lead filing, one id each, one stage vocabulary.

## Sources

| Source | What it gives | Where it lands |
|---|---|---|
| Scraped county filing records | Projects, land parcels, plan and plat filings, and Keenan's contacts for a lead | [data/workbook/2026-12-18/](https://github.com/rystroker/sourcing-agent-team/tree/main/data/workbook/2026-12-18) (6 CSVs + [meta.json](https://github.com/rystroker/sourcing-agent-team/blob/main/data/workbook/2026-12-18/meta.json)). Stored 2026-12-18; nothing newer flows in until the scraper feed is connected |
| HubSpot | Company ids, rep owners | read into the ledger and the Signal Explorer file |
| Elementix | Recorded mortgages (loan checks), owner research | [data/verify/facts.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/verify/facts.csv), `runs/<date>/decisions-loan.csv`, `runs/<date>/dryruns/held-research/` |
| Web lookups | Does the builder have a website; does it build homes | [data/registry/web-lookups.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/registry/web-lookups.csv) |

## Stored data, the check and the ledger

| Item | File | Built by |
|---|---|---|
| Market data copy | [data/workbook/2026-12-18/](https://github.com/rystroker/sourcing-agent-team/tree/main/data/workbook/2026-12-18) | [scripts/pull_workbook.py](https://github.com/rystroker/sourcing-agent-team/blob/main/scripts/pull_workbook.py) (door checks; not run again under D-082) |
| Signal Explorer file | [data/signal-explorer/projects.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/signal-explorer/projects.csv) | [scripts/signal_explorer.py](https://github.com/rystroker/sourcing-agent-team/blob/main/scripts/signal_explorer.py) |
| Call List | [runs/2026-12-18/call-list.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/runs/2026-12-18/call-list.csv) | `scripts/build_call_list.py` |
| The folder the gates read today | `data/sheet-<date>/` (projects.csv, builders.csv, consolidated.csv, raw/) | earlier pulls; can now be written by `market_data.py --emit-sheet` |
| Gate run (the check) | [runs/2026-12-18/gates.json](https://github.com/rystroker/sourcing-agent-team/blob/main/runs/2026-12-18/gates.json) | [scripts/gates.py](https://github.com/rystroker/sourcing-agent-team/blob/main/scripts/gates.py) |
| Lead Ledger | [data/events/funnel.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/events/funnel.csv) | [scripts/funnel.py](https://github.com/rystroker/sourcing-agent-team/blob/main/scripts/funnel.py); read through [scripts/ledger_view.py](https://github.com/rystroker/sourcing-agent-team/blob/main/scripts/ledger_view.py) |

## Market Data table

Built by [scripts/market_data.py](https://github.com/rystroker/sourcing-agent-team/blob/main/scripts/market_data.py) from the market data copy.

| File | What it is |
|---|---|
| [data/market-data/market.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/market-data/market.csv) | 8,325 records, 144 columns: one per project, land parcel or lead filing. Includes Keenan's contacts (8 columns) |
| [data/market-data/changes.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/market-data/changes.csv) | Audit log, append-only: every record added and field changed, with its cause |
| [data/market-data/builders-without-projects.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/market-data/builders-without-projects.csv) | 204 builders with no project in the table |
| [data/market-data/definitions.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/market-data/definitions.csv) | The source's own column definitions |
| [schemas/market_data.schema.json](https://github.com/rystroker/sourcing-agent-team/blob/main/schemas/market_data.schema.json) | Every column and where it comes from |
| [market-data-dictionary.md](https://github.com/rystroker/sourcing-agent-team/blob/main/research/all-leads-design/market-data-dictionary.md) | Data dictionary, generated from the schema |

## Master Leads table

Built by [scripts/master_leads.py](https://github.com/rystroker/sourcing-agent-team/blob/main/scripts/master_leads.py).

| File | What it is |
|---|---|
| [data/master-leads/leads.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/master-leads/leads.csv) | 906 leads, 39 columns. One lead per site + builder |
| [data/master-leads/changes.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/master-leads/changes.csv) | Audit log, append-only, with a cause on each row |
| [data/master-leads/ids.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/master-leads/ids.csv) | ID registry: each lead's permanent id (L-000001…) and the source ids behind it |
| [data/master-leads/market-links.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/master-leads/market-links.csv) | Which Market Data record each lead points to (906 of 906) |
| [data/master-leads/exceptions.csv](https://github.com/rystroker/sourcing-agent-team/blob/main/data/master-leads/exceptions.csv) | 3 land leads whose name fits 2-4 parcels; each is linked to the newest |
| [data/master-leads/settings.json](https://github.com/rystroker/sourcing-agent-team/blob/main/data/master-leads/settings.json) | One setting: the market columns are read from `market-data` (set `signal-explorer` to switch back) |
| [schemas/master_leads.schema.json](https://github.com/rystroker/sourcing-agent-team/blob/main/schemas/master_leads.schema.json) | Every column, its one owner and its allowed values |
| [data-dictionary.md](https://github.com/rystroker/sourcing-agent-team/blob/main/research/all-leads-design/data-dictionary.md) | Data dictionary, generated from the schema |

## Where each Master Leads column comes from

| From | Columns |
|---|---|
| Market Data table | project, market, county, address, lat, lon, lots, filed, market_stage, contact_1_* and contact_2_* (name, title, phones, emails) |
| Lead Ledger | source, source_id, builder, builder_id, status, rep |
| Signal Explorer file + Call List | stage, stage_on_source, site_code |
| Gate run | furthest_gate, held_reason, held_detail, address_note |
| Gate run / Call List | loan_check, loan_source, loan_checked_on, loan_note |
| Research files | elementix, web |
| HubSpot | hubspot_company_id |
| Master Leads itself | lead_id, market_id |

Rule for the market columns: Market Data's value when it has one, otherwise the value we already held. Nothing is lost.
Our Stage and Keenan's stage (`market_stage`) sit side by side; they differ on about 350 leads.

## Contacts (D-083)

| Where | How they appear |
|---|---|
| Market data copy, Market Data table, Master Leads table | Names, titles, phones and emails, in full. 81 of 906 leads have a phone or email |
| All Leads tab | Not shown. A Contact column shows a check, a yield sign and phone / email icons only |
| The repo's contact guard | Skips six paths listed in [rules/pii.json](https://github.com/rystroker/sourcing-agent-team/blob/main/rules/pii.json) (`never_scan`); every other file is still scanned and tokenised |

## The view

| Item | Where |
|---|---|
| All Leads tab | GTM app, Signal Explorer: https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S |
| What it shows | 906 rows from the Master Leads table. 11 columns by default (Builder, Project, Market, Lots, Stage, Filed, Furthest gate, Status, Web, Loan, Contact); the rest in the Columns menu. Every column sorts and filters; a row opens to its fields, change history and full record |
| Viewer code | `master_view()` in [scripts/make_gtm_app.py](https://github.com/rystroker/sourcing-agent-team/blob/main/scripts/make_gtm_app.py) |
| Refresh order | Market Data, then Master Leads, then the app: [.claude/skills/daily/data-refresh.md](https://github.com/rystroker/sourcing-agent-team/blob/main/.claude/skills/daily/data-refresh.md) |

## The gates plan (gate run reads the Market Data build)

| # | Chunk | Status |
|---|---|---|
| 1 | What each of the 7 gates reads | Done: [gate-input-contract.md](https://github.com/rystroker/sourcing-agent-team/blob/main/research/all-leads-design/gate-input-contract.md). The gate run has three doors (Radar leads, Projects & land, Call List), all reading `data/sheet-<date>/` |
| 2 | Adapter | Done: `market_data.py --emit-sheet` writes that folder from the table's own copy. In a scratch comparison its files matched today's folder (number formatting aside) |
| 3 | Run the gates both ways; list every lead whose result changes | Not done |
| 4 | Read the list; switch | Not done |

Plan: [plan-gates-on-market-data.md](https://github.com/rystroker/sourcing-agent-team/blob/main/research/all-leads-design/plan-gates-on-market-data.md). The gate engine belongs to the main trunk thread.

## Commands

```
python3 -I scripts/market_data.py  --date <YYYY-MM-DD>              # rebuild the Market Data table
python3 -I scripts/market_data.py  --date <YYYY-MM-DD> --check      # verify it;  --dictionary  regenerates schema + dictionary
python3 -I scripts/market_data.py  --date <YYYY-MM-DD> --emit-sheet # write the folder the gates read (not switched on)
python3 -I scripts/master_leads.py --date <YYYY-MM-DD>              # rebuild the Master Leads table
python3 -I scripts/master_leads.py --date <YYYY-MM-DD> --check      # verify it;  --dictionary;  --shadow  compares the two routes
python3 -I scripts/master_leads.py --test                           # self-tests (also market_data.py, pull_workbook.py)
```

## Open, for Matt, Keenan and Trevor

| Item | State |
|---|---|
| The scraper feed into `data/market-data/market.csv` | Not built. Until it is, the table holds the copy stored 2026-12-18 and no new filing reaches the Radar |
| Whether Keenan's phones and emails stay in the repo | Kept for now (D-083); yours to decide |
| Gates plan chunks 3 and 4 | Not done |
| Known gate findings, passed to the trunk with no rule proposed | 117 of 151 leads with a rep have no loan check on their own project; 18 "already building" holds use a lot count that is not the lead's own; 72 Plan approved leads are held |
| The gates, the Call List and the Signal Explorer file still read the older folder | True until the gates plan is finished |
| Google Sheets copies of the Master Leads table in Ryan's Drive | Old snapshots; not kept up to date |

Other documents: [plan-market-feed.md](https://github.com/rystroker/sourcing-agent-team/blob/main/research/all-leads-design/plan-market-feed.md) (how the Market Data table came to feed Master Leads),
[design.md](https://github.com/rystroker/sourcing-agent-team/blob/main/research/all-leads-design/design.md) (the original All Leads design), `.claude/agent-memory/gtm-strategist/ryan-principles.md` (Ryan's decisions in his words).
