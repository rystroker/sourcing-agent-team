# Scheduled-run check, 2026-11-28 6pm ET

| Check | Result | Detail |
|---|---|---|
| 1. HubSpot | pass | `tool_guidance` loaded; `SELECT COUNT(*) FROM DEAL WHERE pipeline = '791216433'` returned 222 |
| 2. Google Sheets | pass | `'Projects & land'!A1` = "type" |
| 3. Elementix | pass | `welcome` returned connected: true |
| 4. Gmail | pass | `list_drafts` (pageSize 1) returned 1 draft; nothing created, updated or sent |
| 5. Scripts | pass | `python3 -I scripts/scoreboard_build.py --help` printed usage, exit 0; `git status` clean before and after |
| 6. Files | pass | this file written to `runs/` |

Permission mode: auto mode; no call stopped to ask for approval.

Sunday's 6am Strategist run (`strategist-daily-run-sunday-start`, enabled, fires 2026-11-29 06:00 ET) can be expected to work: every connector and the script it uses answered from a scheduled session, and it can write to the project folder.
