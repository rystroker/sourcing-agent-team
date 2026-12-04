# Worked example: Avenue One allocation board → Keenan's LLM (Dec 3–4, 2026)

## The ask
On Dec 3, Ryan wrote: "I'm handing this off to Keenan so he can build a database that fulfills the current logic of this output. How would you suggest I communicate to Keenan all of the necessary inputs, calculations or critical data cleaning necessary".

The artifact was a live allocation board. It had one row per builder (1,395 rows) in eight groups, which decided who the sales reps call.

## What each step produced

| Step | Output |
|---|---|
| 0. Reader | Ryan: "he's going to upload this spec to an LLM, so assume that is the viewer". The spec became an instruction package, not a walkthrough. |
| 1. Inventory and trace | The board's outputs were traced to the board script, `facts.py`, `prioritize.py` and `rules/prioritization.json`. Reasons came from a dated decision log of Ryan's words. |
| 2. Freeze | 11 input files: Keenan's 3 sheet tabs, plus 8 from our side (rules.json, undated list, parent-builder map, not-a-builder list, HubSpot company matches, loan screen, loan decisions, rough slots). Run date fixed at 2026-12-03. The answer key was kept back. |
| 3. Spec | `SPEC.md`, about 180 lines: bottom line, rules for the builder, inputs table, 7 ordered steps, an output contract of 7 columns, and open questions. Check counts: 534 qualifying projects, 1,395 rows. |
| 4. Blind test 1 | A new session on a weaker model (to mimic the recipient's), on an orphan branch holding only the spec and inputs. Result: 1,385 of 1,386 rows, 24 judgment calls. |
| 5. Compare and fix | Diffing against the live board, not the author's answer key, found 4 gaps: 9 new-lead builders missing, a fuzzy tie-break, a column filled on 225 rows the spec said were blank, and placeholder text on 1,142 rows. The 4 edits were tested on a scratch rebuild first. |
| 4–5 again | A new branch and a new session. Result: 1,395 of 1,395 rows, 0 differences. Its 20 judgment calls were each written into the spec as rules. 4 business concerns went to open questions. |
| 6. Package | A Gmail draft to Keenan, in Ryan's voice and not sent. It had the spec, the history, and the 8 input files from our side attached, plus the live board link. Ryan was reminded to share the private artifact and to decide on cc. |

## Corrections the user made (build them in, don't repeat them)
- **"Does your output communicate how the data needs to be grouped and why?"** The first outline was organized around the code and missed the grouping logic. Fix: inventory from the artifact (Step 1), and prove completeness with a blind test.
- **"If that's the part his LLM most needs… why did you miss it the first time around?"** Your own read of "complete" isn't evidence. Only the rebuild score is.
- **"The rebuild is an exercise to prove that the prompt sent to Keenan is sufficient."** A test session that says "buildable" hasn't proven anything until it is compared with the live output.
- **"Look at all of the approvals you've been asking me. None of them are needed — why didn't you keep going until completion?"** Reversible steps the user already asked for need no approval.
- **"adhd"**: shorter. One screen, the answer first, tables for choices.
- **A missing attachment.** The draft said "see the second attachment" when there was none. Check every promise in a message against what is actually attached.
