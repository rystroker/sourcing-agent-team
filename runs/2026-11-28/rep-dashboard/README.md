# Rep dashboard (Ben, draft)

Page: https://claude.ai/artifact/SQNJN6FwPUVT3wrmFFJAsH (private, source `ben.html`). Sample data until the first hand is dealt.

## How Ben's saved messages are stored
The page uses the artifact `db` capability, not browser storage. Save writes one document, `messages/ben`:
`{rep, ownerId, texts:{e1a,e1b,e2,e3,vm}, savedAt, rev}`. Tokens like `{{contact.firstname}}` are kept as text.
Rules: root write = admin (the daily run); `messages` write = interact (Ben saves his own). The page blocks Save if a required token is missing, or the $3Bn line is not in Email 1 (or appears elsewhere).

## How the morning run reads them back
`ArtifactData` (action `get`, collection `messages`, doc `ben`) on the artifact url. Compare `texts` to `live/ben`; changed messages become Ron-approved HubSpot sequence updates (after permissions are on). Then write `live/ben` = `{texts, asOf}`; the page shows "Live" vs "Saved, goes live tomorrow morning".

## What the daily run must write (ArtifactData `set`, as owner)
- `today/ben`: `{sample:false, date, due:[{kind:call|email, builder, project, filing, step}], overdue:[same], callbacks:[{builder, project, note, due}]}`
- `hand/ben`: `{sample:false, rows:[{builder, project, metro, type, filed, days, lots, arm, step, lastTouch, outcome}]}`
- `comparables/ben`: `{sample:false, rows:[{builder, project, items:[{sentence, source, flags}]}]}` from `comparables/comparables.csv`
- `live/ben`: see above.
Until `sample:false` docs exist the page shows the embedded sample (2026-11-28 Call List, Ben's 10 rows from `cadence-arms-draft.csv`; the overdue and callback rows are marked Example).
Not yet done: `/daily` wiring, a per-rep copy for Mike, Ron's HubSpot sequence step.
