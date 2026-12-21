# Builder signals brief (D-100; Ryan, 2026-12-21: "Add this as the gate ... Go")

Read-only research in Elementix. One batch file per worker: `evals/homebuilder/pull/batch-NN.csv`
(columns key, builder, state, county, set, entity_hint, project). Write one result file beside it:
`evals/homebuilder/pull/batch-NN-results.csv`. Run no script, write no other file.

Contact nobody. Never call get_contact_info, get_contact_status, submit_contact_enrichment, list_contact_unlockers,
get_document_pdf, estimate_export, get_export or any unlock. Never record a phone, an email or an individual's name
(count individuals; name companies only). Do not use the `set` column to decide anything: judge only the records.

Tools: prefix `mcp__Elementrix__` (ToolSearch "+Elementrix"; call `welcome` once). `countyName` filters miss records:
use `dateStart` and filter in code. `scope='count'` first; small pages. Budget: about 5 calls per builder.

## Per builder

1. **Entity.** `match_entity` (builder name, the row's state; when state is blank, `search` with entityFilter "entity").
   Use `entity_hint` when given. For a name with a note in brackets or after a slash, use the company part. Match:
   `exact` (same name, same state), `unsure` (similar name, another state, or one of several candidates), `none`.
   A second entity that clearly belongs to the same builder (same name stem, shared officer in
   `get_entity_associated_people`) may be added as its own rows with match `related`; at most one such extra entity.
2. **Deeds since 2024-12-21** (`get_entity_deeds`, dateStart 2024-12-21): count
   - `home_sales`: deeds FROM the entity TO a person (an individual grantee), on a lot-size parcel (a house lot, not
     acreage or a bulk transfer). Count deeds.
   - `lot_takedowns`: the entity BUYS 3 or more lots from one seller within 90 days. Count such takedowns (each group
     of 3+ is one), not lots.
   - also note in `note` when most of its sales are vacant lots to other companies ("sells lots to builders").
3. **Mortgages since 2024-12-21** (`get_entity_mortgages`, dateStart 2024-12-21): count
   - `construction_loans`: loans to the entity that read as construction (per-lot or per-home loans, construction
     deed of trust, short term with a builder lender). NOT land, A&D, tract or bank-line loans. When the kind cannot
     be read, do not count it; say "N loans, kind unreadable" in `note`.
4. When the count comes from the first page only, write the count seen and put "+" after it in `note`
   (e.g. "25+ first page").

## Output: exactly this header, one row per (builder, entity, signal), and one row with signal `none` when nothing matched

```
key,builder,state,entity_id,entity_name,match,signal,count,first_date,last_date,source_url,pulled_at,note
```

- `key`, `builder`, `state` copied from the batch row. `entity_id` the Elementix entity UUID (blank when none).
- `signal` is one of: home_sales, lot_takedowns, construction_loans, none.
  Write a row for each of the three signals for every matched entity, with count 0 when nothing was found.
- `count` an integer. Dates YYYY-MM-DD (blank when count is 0). `source_url` the entity's `_elementixUrl`.
- `pulled_at` 2026-12-21. `note` at most 140 characters, no names of people.
- Every builder in the batch gets at least one row, even when Elementix returns nothing (`match` none, `signal` none).

Reply with one line per builder: builder | match | home_sales | lot_takedowns | construction_loans | note, and list any
builder Elementix did not answer for.
