# How the allocation board was built (Nov 29 to Dec 3, 2026)

Context for the board spec (`allocation-board-spec.md`). It comes from three Claude build threads: Agent Architecture v1.1, v1.2 and v1.3.

## Bottom line
- The board ranks every builder on your Builders tab by **timing on the public record**, never by relationship or size. Each rule in the spec traces back to a decision Ryan made in these threads. They're dated below.
- The spec was written in v1.3 so your LLM can rebuild the board as a database from your files alone.
- **Two blind rebuilds** from the spec and inputs alone matched the live board. The first got 1,385 of 1,386 rows; the gaps were fixed. The second got 1,395 of 1,395.

## Timeline

| Thread | Dates | What it settled for the board |
|---|---|---|
| Agent Architecture v1.1 | Nov 29 to Dec 1 | The rules: what counts as timely, the call windows, the buy box, which builders get filtered out |
| Agent Architecture v1.2 | Dec 1 to Dec 3 | One source for each fact. The board and call sheets rebuild every morning. Your new-leads tab gets read daily |
| Agent Architecture v1.3 | Dec 3 | Projects are timed from their latest dated step. The Priority groups are split by loan check. Then the spec and the blind rebuilds |

## v1.1: the rules (Nov 29 to Dec 1)
- **The date is the plat date** (Nov 29). A lot deed is a sale, not a plat, so it never stands in for one.
- **A builder in doubt never reaches a rep** (Nov 29). Example: Robuck's Houston plans. These are the `builder_unverified` rows in `rules.json`.
- **Timely prospects only** (Nov 30): "we are not making relationship calls - we are only prioritizing prospects who are timely."
- **Call windows** (Nov 30), using medians from the Charlotte area:
  - Plat to first permit: 120 days.
  - Plan filed to approval: 143 days.
  - The window opens 90 days before that close. That's when a builder starts talking to capital (Ryan's assumption).
- **Buy box** (Nov 30): 5+ lots, no upper limit. "The 1493 should be all the builders we care about."
- **Every builder goes on the board** (Nov 30). Builders past the window go to the bottom and are never removed. Builders with nothing live go on too, flagged.
- **Bare LLC names are filtered out until mapped to a builder** (Dec 1). This is where your parent-builder map comes in.
- **"Infill" renamed "Active Projects in Construction"** (Dec 1).
- **Tell you what must be true, not how** (Dec 1). The mortgage data and how you check it are yours.

## v1.2: one home per fact (Dec 1 to Dec 3)
- Each fact (call window, held names, who's reachable, who's in each rep's Rough) now lives in one place. The window lengths moved into `rules.json` `call_window`.
- The board and the call sheets are rebuilt and republished every morning. **The board always matches the rep's call sheet** (Dec 2). This is the `rough-slots.csv` rule in Step 3 of the spec.
- **Your "just new project leads" tab gets read every morning** from Dec 3. Its stages are merged into `projects.csv` `note`, and its builders join the board (the 9 `NL-` builders).
- **"No date on record" holds only undated builders** (Dec 2). Builders that are dated but have nothing live of 5+ lots get their own group.
- Found and corrected: the 516 "newly dated" builders reported on Dec 2 had always been dated. Your main tabs didn't change between Nov 30 and Dec 2.

## v1.3: timing, loan checks, the spec (Dec 3)
- **Plat in review is a dated signal.** Every project is timed from its latest dated step: plan in review, plan approved, plat in review, plat recorded, building. A step with no date gets no window. This followed Ryan's Dec 2 email asking you for the four filing dates.
- **Building projects need more certainty that no loan is in place** before a rep spends time on the call (an expert-panel review agreed).
- **"In the window" was split into three Priority groups by loan check:** Priority Projects (CLEAR), Priority UNCLEAR LOAN, and Priority LOAN IN PLACE (which shows the lender).
- **Elementix was added to the daily refresh** for new Priority projects. A re-check of 20 unclear loan checks settled 14.
- **The spec, written for your LLM** (Ryan: "he's going to upload this spec to an LLM, so assume that is the viewer"):
  - Blind rebuild 1 used spec v0 and your files only. It matched 1,385 of 1,386 rows.
  - Two gaps came out of it: a fuzzy tie-break, and the 9 new-lead builders were missing. Both are fixed in the spec.
  - Blind rebuild 2 matched all 1,395 rows. It logged 20 judgment calls, and each one is now written into the spec as a rule.

## Open questions for Ryan (listed at the end of the spec)
- `undated-builders.csv` is a frozen list from Dec 2, not recomputed from today's sheet.
- The loan check is per builder, but LOAN IN PLACE is per lead project. Today LOAN IN PLACE is empty.
- A rep's call-sheet slot outranks timing. Example: Northway Homes shows "No date on record" even though it has a project building lot by lot.
- The bare-LLC test catches two confirmed owner-builders: SSC LLC and Deep Roots Group LLC.
- Tier 4b and drop 2 never fire on today's inputs.
