# Rep pages republished, 2026-12-04

Step 1c and 1a5 of the morning run. `check_run.py` reported every Worker as pass, The Rough included, on the first run. The live page was read before the publish; `force` was not used. The file was published as the scripts built it (`scripts/make_app.py`); at 2.9 MB it was checked by code before publishing (title, outbound links, runtime calls the same as yesterday's app), not read line by line.

| Rep | Page | URL | File | Result |
|---|---|---|---|---|
| Ryan, Ben and Mike | The sourcing app: Allocation and Call Sheets under one top bar (Ryan, 2026-12-03) | https://claude.ai/artifact/1MxkQPm8jLbTLzwjgRJqPz | runs/2026-12-04/launch/app.html | republished, version 60 (id 1796382903-b881); was 1796337175-6b79; database, HubSpot read and viewer-profile capabilities carried forward |
| Mike Lipman | Old call sheet link, now a pointer to the app | https://claude.ai/artifact/SEa7re7z2LZ8VCiSpHQsHi | none | not republished: since 2026-12-03 it points to the app and a call sheet is never published to it again (/daily step 1a5) |
| Ben Conte | Old call sheet link, now a pointer to the app | https://claude.ai/artifact/4Rvzwa6wTPMvf29goBZKDb | none | not republished: same reason |

**Two instructions disagree.** `rules/rep-pages.json` still lists three pages (the shared call sheet to Mike's old link, a pointer page to Ben's, the bare allocation board to the board link). The /daily skill, step 1a5 (Ryan, 2026-12-03: "Combine the Call Sheet and the Rough Allocation under one artifact"; "yes, point the old link to the app"), says the board link holds the app and the old links are never published to again. This run followed the newer one and edited nothing in `rules/`. For the Agent Architecture thread.

Sharing, as the service reported it at publish (not changed by this run): the app is shared with the organization.

## Seen in the page (not changed)

- Call sheets: Mike 12 builders, Ben 11. `check_picks.py`: picks and call sheets aligned (Mike 12, Ben 11).
- Board: 1,395 builders; 20 Priority Projects, 7 Priority UNCLEAR LOAN, 0 LOAN IN PLACE; kept Ben 11, Mike 12.
- HubSpot pulled today for the board (81 companies, 399 contacts) and the call-sheet history (19 rows new today).
- The page has no gallery picture (pages that use the database get no automatic screenshot); one can be set from the Share menu.
