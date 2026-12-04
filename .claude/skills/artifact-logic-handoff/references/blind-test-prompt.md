# Blind rebuild prompt

Send this to a fresh session, filling in the angle brackets. The workspace it sees must hold only `SPEC.md`, `inputs/` and a README that says: "Test of the spec. Do not read anything outside this folder or branch."

```
You are testing a written spec. Your checkout is <branch or folder>, which holds only README.md, SPEC.md and inputs/.

The point is to prove the spec alone is enough for someone else's LLM to rebuild <artifact>. "It runs" is not the bar: your output will be compared row by row with the live output.

Task: build the logic in SPEC.md from scratch (<language>, standard library only) and produce `<output file>` exactly per its Output contract.

Hard rules:
- Use ONLY SPEC.md and the files in inputs/. Do not read any other branch, commit or file in this repository, do not open any artifact or web page, and do not use outside knowledge about any <entity>.
- Where the spec is ambiguous or silent, make the most reasonable reading and log it in `spec-questions.md`: section, what was unclear, the reading you chose, how many rows it affects.
- Do not contact anyone, send anything, or write to any connector, except the one report-back message below.
- Don't stop to ask for approval; finish the whole task.

Deliver (<commit and push to the branch | save in the folder>):
1. `<build script>` (your implementation)
2. `<output file>`
3. `spec-questions.md`
4. `summary.md`: rows per group, the check counts versus the spec's checks, and anything that surprised you.

When finished, report back <to session <id> with send_message | in your final message>: <the commit hash and> a 5-line summary.
```

## If you don't have `create_session` or a subagent
Run the same prompt headless, started inside the blind-test folder, for example: `cd blind-test/round-1 && claude -p --model sonnet "$(cat PROMPT.md)"`. Then check its tool log for reads outside the folder.

## After it reports
- Diff its output against `expected-output.csv` (extracted from the live artifact) column by column.
- Read `spec-questions.md`. Every entry becomes either a spec rule or an open question.
- For round 2, use a **new** workspace cut from before round 1, and a **new** session. Don't reuse the old one: it remembers the answers.
