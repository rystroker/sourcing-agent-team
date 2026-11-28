# Rep dashboard: one template for every rep (Ryan, 2026-11-28: "I only want to see a template for all reps, not specific to Mike or Ben")

| Page | Source | Artifact (private) | Status |
|---|---|---|---|
| Rep dashboard (template) | `template.html` | https://claude.ai/artifact/44SpXJ7DrC427UbHXQFa7T | draft for Ryan, sample data |
| Sales manager view (Ryan only) | `manager.html` | https://claude.ai/artifact/2WgE3u5Ni3nDKRTVrwhn67 | draft for Ryan, sample data |
| Ben's dashboard (earlier draft) | `ben.html` | https://claude.ai/artifact/SQNJN6FwPUVT3wrmFFJAsH | left as is; regenerated from the template when the first Rough is approved |

No per-rep copy is published until the first Rough is approved (CLAUDE.md, Allocation).

## How a copy is made (no hand edits)
`python3 -I scripts/make_rep_dashboard.py <rep_key> "<Rep Name>" <hubspot_owner_id> --date <date>` writes `runs/<date>/rep-dashboard/<rep_key>.html`.
It rewrites only the config block (rep name, owner id, the seven database paths `<collection>/<rep_key>`), the title and the banner. Everything else is identical for every rep.
Publish each copy with the same capability declaration as the template (identical for every rep, as Ben's was):
`{"db":{"rules":[{"path":"","read":"view","write":"admin"},{"path":"messages","read":"view","write":"interact"}]}}`
(the rep saves only `messages/<rep_key>`; the daily run writes everything else as admin). In the template itself saving and live reads are off.

## Tabs
Today, My Rough (15 slots, rolling, warm with a project first, "Why it's a diamond"), My Corral (warm with a project, then relationships), My messages (editable, Save; comparables sit here), How I'm doing, How the loop works.

## What the daily run must write for each rep (ArtifactData `set`, as owner; collection = file name, doc id = rep_key)
- `today/<rep>`: `{sample:false, date, due:[{kind,builder,project,filing,step}], overdue:[same], callbacks:[{builder,project,note,due}]}` (feed writes it)
- `hand/<rep>`: `{sample:false, allowed, used, rows:[{builder, project, metro, type, filed, days, lots, arm, day, step, lastTouch, outcome, why, noLoan?, warm?}]}` (feed writes it; a row is Warm when `warm:true` or its flag says "known builder")
- `comparables/<rep>`: `{sample:false, rows:[{builder, project, items:[{sentence, source, flags}]}]}` (feed writes it)
- `corral/<rep>`: `{sample:false, warm:[{builder, project, lifecycle, lastReplyOrMeeting, why}], relationships:[{builder, lifecycle, lastReplyOrMeeting}]}`. The feed today writes `rows` (the warm list, placeholder); the page reads `warm` or `rows`. `relationships` is not produced yet.
- `stats/<rep>` (new, NOT yet produced): `{sample:false, period, attempted:{n,of}, plays:{done,due,overdue}, engagement:{engaged,attempted,prior8Rate}, submissions:{n,prior8PerWeek}, capitalReview:{reached,of,window}, delivered4w, split:{rough,corral,other,target}}`. Every number from HubSpot or the Scoreboard; missing reads "not on record". Split comes from `time_split.py`.
- `live/<rep>`: written when a saved message goes live: `{texts, asOf}`. `messages/<rep>` is written only by the rep.
Until a `sample:false` doc exists, a section shows the embedded sample, labeled "Sample".

## Manager view
Page for Ryan only. Reps are columns generated from `team/summary` in the page's own database (admin write), plus a Team column (rates are worked out from team totals). Nothing is hard-coded per rep.
`team/summary`: `{sample:false, date, reps:[{key, name, ownerId, url, rough:{used, allowed, refilledToday, leftToday, growth:{verdict, callsLogged:{n,of}, onTime:{n,of}}}, stats:{same shape as stats/<rep>}}]}`.
Source: `rough-state.json` and `rough-status.md` (Rough block), the same stats as `stats/<rep>`, `time-split.json`. `url` is the rep's published dashboard, or null (then "Not published yet"). Not yet wired into `/daily`.

## Not done yet
`stats/<rep>` and `team/summary` writers (the feed script does not produce them), `corral` relationships, the corral/Rough time split is "not on record" until an approved allocation exists.
