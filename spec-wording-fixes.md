# SPEC.md wording fixes from blind test 2 (applied 2026-12-03)

## Bottom line
- The 20 judgment calls from test 2 (`rebuild-test-2026-12-03b`, `spec-questions.md`) are now written into SPEC.md as rules.
- Logic is unchanged: each fix writes down the reading test 2 chose, and that run matched the board on 1,395 of 1,395 rows.
- Four business concerns went to **Known open questions** for Ryan. They are not spec bugs.

| Q | Fix in SPEC.md | Section |
|---|---|---|
| 1 | Work out the tier first; drop 3 is skipped for 4b rows | Step 1 intro |
| 2 | A buy-box site may belong to any builder and counts even if drop 1 removes it | Step 1, tier 4b |
| 3 | Blank `homes_permitted` / `homes_sold` = 0 | Step 1, drop 5 |
| 4 | Lead stage parsed, trimmed and compared exactly; table rows use "lead stage =" | Step 2 |
| 5 | Other lead stage, no plat review date → Plan approved, no date, whatever the lead stage says | Step 2 |
| 6 | Future date → negative age, rules apply as written (group 4) | Step 2 window |
| 7 | Reason texts are not output | Step 2 window |
| 8 | Rough slot: exact trimmed project-name match | Step 3 |
| 9 | Concern: rough slot outranks timing (Northway Homes) | Known open questions |
| 10 | Project name A to Z | Step 3 ties |
| 11 | Other parent-map rows (builder/low, not_found) go on to test (3) | Step 4 A |
| 12 | Test A applies to new-lead builders; concern on SSC LLC / Deep Roots Group LLC added | Step 4 A, Known open questions |
| 13 | Regexes moved out of the table, unescaped | After the Step 4 table |
| 14 | Undated test: no `projects.csv` row with that key has a dated review; missing key = no date | Step 5 |
| 15 | A builder with a qualifying project never gets a Step 5 row | Step 5 |
| 16 | Lender trimmed, spaces collapsed, case-sensitive | Step 6 |
| 17 | No change: spec already says blank → NOT RUN | — |
| 18 | Months in integer arithmetic | Step 7 |
| 19 | Lots: commas stripped; blank if blank | Step 7 |
| 20 | Concern: tier 4b and drop 2 never fire today | Known open questions |
