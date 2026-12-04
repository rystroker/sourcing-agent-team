---
name: artifact-logic-handoff
description: Hand off the logic behind a live artifact (a board, dashboard, ranking, report or list) so someone else, usually another team's LLM or database, can rebuild it exactly. Traces every output back to its rules, freezes the inputs, writes a spec, proves the spec with a blind rebuild in a fresh session, fixes the spec until the rebuild matches the live output, then packages the delivery (spec, inputs, how-it-was-built history, draft email). Use this whenever someone says they are handing an artifact, dashboard or report off to a person or team "so they can build a database / system that does the same thing", asks how to communicate the inputs, calculations or data cleaning behind an output, wants a spec or rebuild instructions for an artifact, or wants to prove a spec is complete — even if they never say "spec" or "handoff".
---

# Artifact logic handoff

Turn a live artifact into a package someone else can rebuild it from, and prove the package is enough before it leaves.

The core idea: **a spec is complete only when a fresh reader, given nothing but the spec and the inputs, rebuilds the live output row for row.** Judgment can't prove completeness; a blind rebuild can. In the case this skill comes from, the first plan skipped a whole section (how rows are grouped, and why), because it was outlined around how the code was organized instead of what the reader had to reproduce. The blind rebuild caught gaps like that, and nothing else did.

Six steps, in order. Steps you have been asked to do and that can be undone (writing files, branches, test sessions, drafts) need no approval; just keep going to the end and report. Stop only for decisions that are the user's: who the reader is, a business rule that looks wrong, and anything that goes outside (sending, sharing, posting).

## Step 0. Name the reader and what "done" means

Ask the user who will read the spec, and offer suggestions with a recommendation, because the answer changes the whole format:

| Reader | What they need | Recommend when |
|---|---|---|
| An LLM that will build it (most common) | An instruction package: hard rules, every rule with its order and reason, exact strings, an output contract, numeric checks | The recipient says they'll "upload it", "have Claude/GPT build it", or is building a database |
| A person (analyst, engineer) | The same spec, plus a one-page overview and a walkthrough | The recipient builds by hand or reviews before building |
| Both | Write for the LLM; add a 5-bullet human summary at the top | The person will hand it to their LLM but wants to understand it first |

Also confirm:
- **The artifact**, as a link or file. It is the source of truth for "what the output is".
- **The recipient's model**, if known. Run the blind test on a comparable or weaker model.
- **Done** = the rebuild matches the live output on every row and column, or every difference is explained and accepted by the user.
- **How deep to go.** If an input is itself a stored judgment (a manual screen, a hand-made list, an agent's research), spec the artifact from the stored results, and describe the upstream process as context, not as rules. Ask the user if they want the upstream process specced too: that is a separate handoff.

The process scales. A 6-row list goes through the same six steps as a 1,400-row board; the spec is just shorter.

## Step 1. Inventory the outputs, then trace each one

Start from the artifact, not the code. Read the live artifact (with the Artifact tool's `read` for claude.ai links) and list every thing a viewer sees:
- columns and their formats;
- groups, bands and sections, with their exact labels;
- sort orders and tie-breaks;
- filters, and who is left out;
- computed numbers (counts, months, scores);
- label text that is derived (for example, "no live project of 5 or more lots").

Then trace each item to where it is made: a script, a rules file, a hand-kept list, a manual decision. Record it as a table (output item → source → rule in one line). Any item without a source is a gap you must resolve before writing. Any rule without an output is probably dead and stays out of the spec.

Also collect **the reasons**: decision logs, handoff notes, commit messages, the user's dated words. Each rule in the spec carries its why, because an LLM that knows why a rule exists won't "fix" it.

## Step 2. Freeze the inputs and the answer key

Make a frozen snapshot, so the spec, the test and the recipient all work from the same files:
- One flat file per input (CSV or JSON) in an `inputs/` folder. This includes derived or hand-kept lists (exclusions, mappings, overrides, manual picks), not just the main data.
- For each file, record what it is, who owns it, and the key format used to join it (exact trimmed strings, composite keys).
- Fix a **run date** for anything time-based.
- Extract the **answer key** (`expected-output.csv`) **from the live artifact itself**, not from your own re-derivation. An author-made answer key quietly shares the author's blind spots. In the source case, it hid gaps on more than 1,300 rows that a diff against the live board caught.
  - **Rows:** take them from the data embedded in the page (a `const D=` JSON, an inline CSV, a download link).
  - **Visible text the page's script builds** (headlines, group titles and counts, filters, card order): run the page's own script in node, or render the page with Playwright, and save that text as `expected-page-view.json`. Rows alone don't prove the page matches.
- **Check the snapshot is the one the page shows.** Run the source logic on your frozen inputs and confirm it reproduces the live data. If the repo has moved on since the page was last published, pin the spec to the data the page shows, and say so in the delivery.
- **Add edge cases when the real data is thin.** If the real rows never trigger some rules (fallbacks, blanks, ties, rare groups), build a small made-up input set that triggers each of them. Get its answer key by running the source code on it (`inputs-edge/`, `expected-output-edge.csv`). A small artifact can score 100% on real data while a rule in the spec is still wrong.
- Keep the answer key out of the package the test session sees.

## Step 3. Write the spec

Use `references/spec-template.md`. The principles:
- **Bottom line first**: what one output row is, what it carries, and the headline check (for example, "Check: 1,395 rows").
- **Rules for the builder**:
  - Never estimate: a missing value stays missing and says so.
  - Do not improve a rule: build it as written and list concerns separately.
  - Every input is listed: no outside knowledge.
  - The run date is fixed.
- **Ordered steps**, each a table or formula, in the order the logic runs. Where rules can overlap, give a precedence table (first match wins), with exact labels. An LLM given rules without an order will resolve overlaps its own way.
- **Exact strings and formulas**: exact column names and values, regexes outside markdown tables (pipes get escaped there), and integer arithmetic for rounding.
- **A "Why" for each rule**, with who decided it and when, quoted where possible.
- **Checks at each stage** (for example, "534 qualifying projects"), so the builder can find where they went wrong.
- **An output contract**: the file name, the columns in order, and the allowed values.
- **Known open questions**, kept separate: build them as written and list them as concerns.
- Keep it to one context window: under about 15 pages, with the data in separate files.

## Step 4. Blind rebuild in a fresh session

Prove the spec. Set up a clean workspace holding only the spec, `inputs/` and a short README: a fresh git branch (an orphan, or cut from before any work), or a fresh folder. Nothing else from the project should be reachable.

Start a **new session** with no memory of this work. Use whichever of these you have, in this order:
- In Claude Code on the web, use `create_session`, and choose a model like the recipient's.
- A subagent (the Agent tool) told to read only that folder.
- A headless CLI run started inside the folder, such as `claude -p --model sonnet "<prompt>"`.

Prove the test was blind: check its transcript or tool log for any read outside the folder, and say so in the report.

Give it the prompt in `references/blind-test-prompt.md`, and the edge-case inputs too if you made them. It builds from scratch, writes the output, and logs every judgment call (section, what was unclear, the reading it chose, rows affected) to `spec-questions.md`.

Tell the test session it is proving the spec is sufficient, not just that it can be built. A rebuild that "works" says nothing until it is compared.

## Step 5. Compare with the live output, fix the spec, repeat

Diff the rebuild against the answer key from the live artifact, column by column. Compare the page-view text and the edge-case answer key too, if you made them. Report it as a match score: rows on both sides, rows missing, and rows with each column different.

For each difference, decide what kind it is:

| Kind | Fix |
|---|---|
| The spec is missing a rule | Add the rule, with its why |
| The spec is ambiguous, and the rebuild guessed wrong | Rewrite the wording so only one reading is possible |
| The rebuild has a bug and the spec is clear | No spec change. Note it |
| The live output looks wrong | Don't change the spec to match a bug. Ask the user, and list it under open questions |

- Draft each spec edit as an exact old → new pair, with the evidence for it. Check each edit by patching a scratch copy of the rebuild before applying it.
- Then write **every logged judgment call** into the spec as a rule, even the ones that guessed right. The next reader might guess differently.
- Business concerns the test surfaced (a rule that buries a good row, a rule that never fires) go to open questions for the user, not into the rules.
- Re-run the blind test on a **new** clean workspace and a **new** session after any edit that changes logic. Stop when it matches 100%, or when every difference is explained. Pure wording fixes, after a run that already matched, are low risk: say so instead of re-running.

## Step 6. Package the delivery

Put together:
1. **The final spec.**
2. **The inputs.** Say which ones the recipient already owns and which come from your side. Say which snapshot date the checks are based on.
3. **A how-it-was-built history**, for context: a dated timeline tracing each major rule to the decision behind it, plus the blind-test scores. Build it from decision logs, handoff docs and the git history, not from raw transcripts.
4. **A draft message in the user's own voice.** Read 2 or 3 of their recent sent emails to the recipient and copy them: greeting, length, bold labels, how they ask, sign-off, and who they usually cc. It should cover:
   - what's attached;
   - the link to the live artifact;
   - that the spec has been tested, with the score;
   - what you need back ("run it through your LLM and tell me where it breaks");
   - the open items.

   Create it as a **draft**, never send it. Attach the files to the draft.
5. **Reminders** for things only the user can do, such as sharing a private artifact link with the recipient, or deciding who to cc.

Report the result to the user in one screen:
- where each file is;
- the match score from each test round;
- the open questions;
- what the user still has to do.

## Worked example

`references/worked-example.md` summarizes the case this skill comes from (Avenue One's allocation board, handed to Keenan's LLM): what each step produced, the scores, and the corrections the user made along the way. Read it when you want a concrete model of the output.
