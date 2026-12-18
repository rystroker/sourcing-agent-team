# Master leads data table: MVP (proposal, 2026-12-18)

Ryan, 2026-12-18: "a master leads data table that Is the source of truth across all sources of market data as well as
operational data. This table will keep the history of how the data has changed or moved for the sake of audit." ...
"I need to define the MVP and deliver only to It - I cannot drift or add on functionality." ... "similar functionality
that a google sheet does In terms of formatting, sorting and filtering".

**MVP = the All Leads tab becomes the one table: one row per lead, research in columns, history under each row, sheet-style sort and filter.**

| In (MVP) | Out (not now) |
|---|---|
| One row per lead on the Project Ledger (909 today); no Source split in the grid | Editing a cell |
| 8 columns: Builder, Project, Market, Lots, Stage, Filed, Furthest gate, Status | New data sources, new gates or rules |
| 3 research columns: Loan check, Elementix result, Web result (each "not run" when empty) | Conditional formatting, saved views, export |
| History under each row: every ledger event (date, what changed, who, rules hash) | Any HubSpot write |
| Sheet-style: sort any column, a filter on every column header, search, frozen header, show/hide columns | Changes to the Held tab or other apps |
| Header check: "N leads = Project Ledger N" | Phones or emails |

Done when: all 909 leads show in one table; every column sorts and filters; a row opens its history; the header count
matches the ledger; check_run passes.
