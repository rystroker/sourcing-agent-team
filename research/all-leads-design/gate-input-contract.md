# Gate input contract: what the 7 gates read today (chunk 1, 2026-12-18)

Read from the code: `scripts/gates.py` (`run`, `evaluate`, `pl_lead`, `ranked_lead`), `scripts/verify_rule.py` (`gates`),
`scripts/leads.py`, `scripts/new_leads.py`. Nothing here changes a rule.

## Finding 1: the gate run has three doors, and each reads market data from a different file

| Door | Leads (today) | Market data it reads | Through |
|---|---|---|---|
| Radar leads | ids `pi:`, `x…` | the two lead tabs + the consolidated list | `data/sheet-<date>/new-leads.csv`, `consolidated.csv` → `lead_triage.py` → `runs/<date>/lead-triage.json` → `leads.py` → `runs/<date>/leads.json` |
| Projects & land | ids `pl:` | only the Projects & land rows that are on the consolidated list (318 of 7,868) | `data/sheet-<date>/consolidated.csv` + `runs/<date>/candidates.csv` (from `prioritize.py` on `projects.csv`) |
| Call List | ids `cl:` | Projects & land, through the ranking | `data/sheet-<date>/projects.csv`, `builders.csv` → `prioritize.py` → `build_call_list.py` → `runs/<date>/call-list.csv` |

All three start from one folder: `data/sheet-<date>/` (`projects.csv`, `builders.csv`, `new-leads.csv`, `consolidated.csv`).
That folder is the single switch point.

## Finding 2: what each gate reads

| Gate | Radar door | Projects & land door | Call List door | Market field? |
|---|---|---|---|---|
| Company named | builder; builder entity, land-deed buyer, plat owner (consolidated); parcel owner (Elementix) | same | same | yes, except the Elementix owner |
| Address | address (lead tab, consolidated); lat/long (consolidated); parcel address (Elementix); rep's Quick check | same | same | yes, except Elementix and the rep's answer |
| Timely | filing date, estimated-date flag, call-window order (lead triage) | type, stage, plat recorded date, lot purchase / permit dates; prioritizer's verdict; our plat-date file | `call_window` on the Call List | yes: dates, stage, type. The window itself is our rule |
| Homebuilder | builder confidence, target fit (lead tab); Builders tab; web lookup; Elementix research | prioritizer's verdict; held-names list | held-names list | partly: confidence, fit, Builders tab. Web and research are ours |
| Project | lots (lead tab; our lot research) | lots (sheet, or the prioritizer's count) | lots / units on the Call List | yes: lots. Our research count is ours |
| Not financed | loan check (Elementix), map-area loan result | "not run" until the call window | `loan_screened` on the Call List | no: Elementix |
| Owns the land | parcel owner vs builder (Elementix), map-area owner | builder named on the record | applied upstream | no: Elementix, except the builder name |

After the 7: Contact on file reads HubSpot, the paid lookup, and **the phone and email on Keenan's lead tab**.

## Finding 3: gaps between what the gates read and what the Market Data table holds

| # | Gap | Effect if the gates read the table as it is |
|---|---|---|
| 1 | Contacts: the table holds no phone or email (ground rule 2). The Contact on file step reads Keenan's lead-tab contacts today | Leads whose only contact is on Keenan's tab would show "none on file" and go to the paid lookup |
| 2 | The Projects & land door only sees the 318 rows on the consolidated list | No change from the switch; noted because the table holds all 7,868 |
| 3 | 35 rows our own pipeline adds to `projects.csv` from the lead tabs | The table leaves them out; the pipeline step that adds them would run again on the new folder |
| 4 | The consolidated list in the table is the live tab (652 rows); the folder today holds a 14 Dec file (634 after merging 18 repeats) | Some Radar results can change because the data is newer, not because of the switch |
| 5 | Not market data, unchanged by the switch: Elementix facts, web lookups, HubSpot, the rep's Quick check, our plat-date file, the held-names list | none |

## The simplest adapter (chunk 2)

Write a `data/sheet-<date>/`-shaped folder **from the Market Data table**: `projects.csv`, `builders.csv`, `new-leads.csv`,
`consolidated.csv`, same columns as today. Every script downstream (prioritizer, triage, Call List, gates) runs unchanged.
One setting says which folder the run reads; setting it back restores today's route.

## The shadow run (chunk 3)

Run the pipeline steps on both folders for the same date, then compare `gates.json` lead by lead:
result per gate, step, and the named check: do the 18 "already building" leads with a mismatched lot count clear?
