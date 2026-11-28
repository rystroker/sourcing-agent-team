---
name: briefs
description: 'Write call briefs and openers for the builders new to today''s Call List (or named builders), as files and unsent Gmail drafts.'
argument-hint: '[builder names, or empty for every new builder on today''s list]'
context: fork
agent: outreach-prep
background: false
---

Prepare briefs as described in your agent file and write them to runs/<today>/briefs/,
mirrored as Gmail drafts (never sent).

Scope for this run (builder names, or empty for every builder new to today's Call List):
$ARGUMENTS

Reply with: the INDEX table (builder, rep, contact chosen, hook, draft id, flags) and the
Blocked / flagged section.
