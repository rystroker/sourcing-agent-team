# Handoff: TESTA-CLONE (2026-12-11)

Code word: **TESTA-CLONE**. Pick up from here in a LOCAL Claude Code session (desktop app, folder ClaudeGTM) with Claude in Chrome on and HubSpot (portal 20687613) signed in.

## Task
Clone the HubSpot sequence "The Loop: Land development" (ID 325678518) in the browser and rename the clone **TEST-A-Land Development**. Do NOT enroll anyone. Stop and report the new sequence ID and its 7 steps.

## Why a browser
The HubSpot MCP has no sequence tools (CRM records only). Ron's doc reads and enrolls via API; sequences are built in the UI. Cloud sessions cannot reach the user's Chrome.

## Expected 7 steps (business days, task queue "The Loop" 14127327)
D1 Call, D1 Email, D3 Email 1, D6 Call, D8 Email 2, D11 Call, D14 Email 3.
Templates read company props `project_name`, `filing_to_mention` (also `loop_track`, `filing_date`).

## Rules in force
- Ground rule 2: HubSpot writes need Ryan's yes; sequences are written only once Ron approves permissions. Ryan said "open a browser and implement" on 2026-12-11 for this one draft clone only.
- Draft only: no enrollment, no email sent.
- Source of the plan: Ron's "The Loop: HubSpot API handoff for the signal system" (2026-12-11).

## Decided so far (this thread)
- Three tiers: Construction Signal (403 records, raw) -> Lead (one per worked project, D-002/D-004) -> Deal only at Project submission.
- Sequence tokens read only HubSpot properties (contact/company/deal), not Lead data; so the project data is copied onto the company (4 "The Loop" fields). Lead keeps every project.

## Open
- [ ] New sequence ID (to be read back)
- [ ] Ron: custom company props show as tokens in the sequence editor? Can a workflow copy Lead fields to company?
- [ ] First real enrollment needs a rep with a connected inbox (`PUBLIC_ENROLL_NO_CONNECTED_EMAILS` otherwise)

## First message to paste in the new thread
TESTA-CLONE: read reference/handoffs/TESTA-CLONE.md on branch claude/blissful-archimedes-869ec1, then do the Task.
