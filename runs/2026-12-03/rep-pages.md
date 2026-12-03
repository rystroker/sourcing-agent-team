# Rep pages republished, 2026-12-03

Step 1c of the morning run (Ryan, 2026-12-02: "make the run republish the rep pages"). `check_run.py` reported The Rough as pass on its retry (the first run failed on two held names; see `checks.md` and `priorities.md`). Each page was read before its publish; `force` was not used. The files were published as the scripts built them. The two large files (the shared sheet, 369 KB; the board, 2.4 MB) were checked by code before publishing (title, outbound links, runtime calls, chart date), not read line by line.

| Rep | Page | URL | File | Result |
|---|---|---|---|---|
| Ben Conte | Ben's old link: points to the shared call sheet | https://claude.ai/artifact/4Rvzwa6wTPMvf29goBZKDb | runs/2026-12-03/call-sheets/ben-moved.html | republished, version 28 (id 1796296307-d65b); was 1796222336-1e32 |
| Mike Lipman | The shared call sheet (Mike and Ben, with a switch) | https://claude.ai/artifact/SEa7re7z2LZ8VCiSpHQsHi | runs/2026-12-03/call-sheets/shared.html | republished, version 28 (id 1796296308-64e9); was 1796223308-0837; HubSpot read and viewer-profile capabilities carried forward |
| Ryan (Ben and Mike) | The Rough allocation board | https://claude.ai/artifact/1MxkQPm8jLbTLzwjgRJqPz | runs/2026-12-03/launch/allocation.html | republished, version 39 (id 1796296309-a27e); was 1796224239-09f2 |

Sharing, as the service reported it at publish (not changed by this run): all three pages are shared with the organization. Yesterday's flag (Ben's page private to its owner) no longer applies.

## Seen in the pages (not changed)

- Shared call sheet: Mike 13 builders, Ben 13; charts read "TODAY · Dec 3". `check_picks.py`: picks and call sheets aligned (Mike 13, Ben 13).
- Board: 1,395 builders; kept Ben 13, Mike 13.
- SSC LLC and Deep Roots Group LLC are on neither rep's sheet (held names).
- The six builders added today come from Keenan's new-leads tab; their cards were built from the tab and its contacts. Three have no HubSpot company, so their HubSpot status on the sheet cannot show a logged touch yet.
