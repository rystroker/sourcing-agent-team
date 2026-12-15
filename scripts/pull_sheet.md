# Pulling Keenan's sheet to a dated snapshot

Python cannot call the Google Sheets connector, so the pull is done by the agent (or a
subagent) and everything after it is done by scripts. The rows never go into prose.

Sheet: `1p0shdxbhwXp3C0J3iBIAMRSGACQuoVLor8Ja3DzmN6o` ("builders and projects for Ellington").
Tabs: `Projects & land` (A..W, 23 cols), `Builders` (A..Z, 26 cols), `Definitions` (A..C), and since 2026-12-02
`just new project leads` (A..X, 24 cols; pulled to `raw/new-leads-00.json` and read by `scripts/new_leads.py --emit`, which writes the leads' contacts; a lead reaches the project list only through the Radar loader, `scripts/load_approved.py`).
Connector: Google Sheets, prefix `mcp__d03c7b6b-c34a-4a5f-8dcc-7cd7c54f7d9c__`, tool `get_values`.

## Steps

1. Get the row counts: `get_spreadsheet` with
   `fields: ["sheets.properties.title","sheets.properties.gridProperties"]`.
1b. Keenan's last edit, for the data health meter (Ryan, 2026-12-04): Google Drive `get_file_metadata` on the sheet id
   (`excludeContentSnippets: true`; read-only) and save `{"modifiedTime": ..., "pulled_at": <now, UTC>}` to
   `data/sheet-<YYYY-MM-DD>/raw/meta.json` once the folder exists.
2. Make `data/sheet-<YYYY-MM-DD>/raw/` (today's date, US Eastern). One folder per pull;
   never overwrite an earlier day's folder.
3. Pull each tab in ranges of 500 rows with `get_values`, e.g.
   `'Projects & land'!A1:W500`, `A501:W1000`, ... and `Builders!A1:Z500`, ...
   Write each result's `values` array verbatim (the JSON array of arrays, nothing else)
   to `raw/projects-NN.json` / `raw/builders-NN.json` / `raw/definitions-00.json`.
   Do this in a subagent so the rows stay out of the main context. The subagent must not
   alter a single cell: the converter below checks counts and headers.
4. Convert and check:

   ```bash
   python3 -I scripts/sheet_json_to_csv.py data/sheet-<YYYY-MM-DD>
   ```

   This writes `projects.csv`, `builders.csv`, `definitions.csv` beside `raw/`, pads short
   rows to the header width, and prints row counts, the header check against
   `reference/keenan-sheet.md`, and the set of `type` / `stage` values seen. Stop and
   re-pull a part if any count or header is wrong.
5. Spot-check three random rows: `get_values` on the single sheet row (e.g.
   `'Projects & land'!A1234:W1234`) and compare with the CSV line (`sed -n 1234p`).

## Why parts, not one call

A 2,929-row range in one tool result is large and the writer has to re-emit it; 500-row
parts keep each write small enough to be exact and let one bad part be re-pulled alone.

## The Signal Explorer Projects tab ("consolidated projects list", gid 582686848)

Source Repoint plan, chunk 1 (Ryan approved 2026-12-15). Tested in the cloud 2026-12-15: 21 calls, all succeeded; the stitched
copy matched the Mac export on all 634 rows (only number format and trailing spaces differed).

1. The tab is 653 rows x 112 columns. Pull it in a subagent in 100-row chunks of three column sets. The sets skip the
   contact phone and email columns (CK, CL, CO, CP) and the site outline (DH), so those never reach disk:
   set a = `A..CJ`, set b = `CM..CN`, set c = `CQ..DG`; e.g. `'consolidated projects list'!A1:CJ100`, `A101:CJ200`, ...
   Row 1 (the header) is in each set's first chunk. Check the header first (`A1:DH1`): if the columns moved, stop and
   update this list and `data/source-map.json`.
2. Set a chunks exceed the tool's inline limit and come back as a saved tool-results file: write that file's `values`
   array verbatim. Never copy an inline answer cell by cell (a hand copy changed 89 rows in the test).
3. Write each chunk's `values` as `data/sheet-<date>/raw/consolidated/<set>-NN.json` (NN = 00, 01, ... in chunk order;
   git-ignored: the CSV below is the committed copy).
4. Convert: `python3 -I scripts/import_consolidated.py --date <date> --raw data/sheet-<date>/raw/consolidated`
   (same dedupe as the export path; it stops if the sets disagree on row count or a phone/email column appears).
5. Check: `python3 -I scripts/source_map.py --check --date <date>`.
Cost: about 180k subagent tokens for the whole tab.
