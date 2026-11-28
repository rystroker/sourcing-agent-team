# Cloud smoke test 2026-11-28

Git push: PENDING

| Check | Result | Detail |
|---|---|---|
| CLAUDE.md read | pass | read, not acted on |
| TYPESAFE_API_KEY | set | value not recorded |
| Jev doctor | pass | ok true, model jev-1.14.0, no error |
| HubSpot | answered | present; prefix `mcp__HubSpot__` (CLAUDE.md lists `mcp__45c57313-754c-4932-8827-be49a084e80e__`); get_user_details answered |
| Google Sheets | answered | present; prefix `mcp__Google_Sheets__`; get_spreadsheet answered |
| Google Drive | answered | present; prefix `mcp__Google_Drive__`; list_recent_files answered |
| Gmail | answered | present; prefix `mcp__Gmail__`; list_labels answered |
| Elementix | answered | present; prefix `mcp__Elementrix__` (note spelling); welcome answered |
| Fireflies | answered | present; prefix `mcp__Fireflies__`; fireflies_get_user answered |
| Claude Meetings | answered | present; prefix `mcp__Meetings__`; list_meetings answered |
| python3 --version | pass | Python 3.11.18 |
| scoreboard_render.py --help | pass | runs, exit 0 |

Note: actual connector prefixes differ from the opaque ids in CLAUDE.md's connector map; the map needs updating for this cloud environment.
