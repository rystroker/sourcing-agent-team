---
name: contacts
description: 'Run Skip Tracing for the builders new to today''s Call List (or named builders) and produce the Contacts tab, Fixes list and Ron''s load list.'
argument-hint: '[builder names, or empty for every new builder on today''s list]'
context: fork
agent: skip-tracing
background: false
---

Find decision-maker contacts as described in your agent file and write
runs/<today>/contacts.md and contacts.csv.

Scope for this run (builder names, or empty for every builder new to today's Call List):
$ARGUMENTS

Reply with: the coverage number (builders with a verified phone and email), the Blocked /
flagged section, and the For Ron summary (how many contacts to load, how many updates).
