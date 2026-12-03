# Draft SPEC.md edits (for approval, not yet applied)

## Bottom line
- With all four edits applied, a scratch copy of the rebuild matches the live board on **all 1,395 rows**: group, lead project, lots, stage name, months and loan check.
- Edit 2's tie-break rule is inferred from 3 builders. It fits all three, but nobody has confirmed it is the board's rule. [Inference]
- Edit 3 writes down what the board does now. Ryan may prefer to change the board instead.

---

## Edit 1. New-lead builders get a row (9 rows)

**Bottom line, first bullet**

Replace:
> One row per builder on Keenan's sheet: 1,493 builders minus the ones Keenan excluded.

With:
> One row per builder: every `builders.csv` builder with a blank `excluded`, plus every builder that has a qualifying project but no `builders.csv` row (new leads; their site codes start with `NL-`). **Check: 1,395 rows.**

**Output contract**, add after the column list:
> Check: 1,395 rows (1,386 from `builders.csv`, 9 new-lead builders).

---

## Edit 2. Lead-project tie-break (1 row)

**Step 3, last bullet**

Replace:
> Ties: newest step date first, then most lots, then project name.

With:
> Ties: highest recency first, then most lots, then project name. Recency = max(0, 730 − days since `entered_stage_on`) (`rules.json` `priority_score.recency_zero_days`); a blank `entered_stage_on` scores 0. This is the only place `entered_stage_on` is read for a platted project: it breaks ties and never sets a step date.

**Known open questions**, delete:
> The Step 3 tie-break is approximate.

Evidence: Scott Lee Homes leads with Big Pine 2 (12 lots, entered 2025-05-20) over Kamdon Ranch Ph 2B (18 lots, no date). Wjh LLC leads with Ashley Place (42, no date) over Ebenezer Village (24, entered 2018). NW Lake Wylie leads with South Shores (72, no date) over Mclean-South Shore (16, entered 2013). Under the rule above, dates more than 730 days old score 0, so lot count decides.

---

## Edit 3. Loan check on every row (225 rows)

**Output contract, last bullet**

Replace:
> `loan_check` is filled only for the three Priority groups.

With:
> `loan_check` is filled on every row. Priority LOAN IN PLACE rows show the lender (Step 6, item 1). Every other row, including Step 5 rows, shows the builder's `loan_screened` mapped as in Step 6, item 2, and is blank when the builder is not in `loan-screen.csv`. A `drop` decision changes only group E rows.

Alternative (Ryan's call): keep the spec as written and blank `loan_check` outside Priority on the board.

---

## Edit 4. Lead-project text for builders with no qualifying project (1,142 rows)

**Step 5, "For both" bullet**

Replace:
> For both: lead project blank, months blank, lots = `lots_all` as a whole number.

With:
> For both: months blank; lots = `lots_all` as a whole number; lead project = the first of these that matches, read from `builders.csv`:
> 1. `projects_2_4`, `projects_5_9`, `projects_10_75`, `projects_76_plus` and `projects_no_lot_count` are all 0 → `no project of 2 or more lots on the sheet`
> 2. `projects_lots_planned_platted` and `projects_building` are both 0 → `no live project (sold out, built out or stalled)`
> 3. Otherwise → `no live project of 5 or more lots`

Rule found by testing it against the board; it fits all 1,142 rows (103 / 773 / 266).
