# Spec questions (blind rebuild, 2026-12-03)

Each entry: section · what was unclear · reading chosen · rows affected on the board (1,395 rows) or qualifying projects (534).

| # | Section | Unclear | Reading chosen | Affected |
|---|---|---|---|---|
| 1 | Step 1, drop 3 vs tier 4b | Drop 3 runs before drop 4 (tier), but tier 4b rows skip drop 3, so the tier must be known before drop 3. | Compute the tier first; skip the lot check only for 4b rows. | 0 (no land row's `tract_of_site` matches a buy-box site) |
| 2 | Step 1, tier 4b | Must the buy-box site belong to the same builder, and must it itself survive drop 1 (builder_unverified)? | No to both: any in-market site meeting the listed test, any builder. | 0 |
| 3 | Step 1, drop 5 | `homes_permitted` blank on a Building row. | Treat blank as 0. | 0 (no qualifying Building row has it blank) |
| 4 | Step 2, plan filed | "`note` contains `lead stage: Plans in review`" vs parsing the lead stage text. | Parse the text after `lead stage:` up to `;`, trimmed, then compare exactly. Same result here. | 0 |
| 5 | Step 2, plan filed + other lead stage, no `plat_review_on` | Spec says "Plan approved with no date", even when lead stage is `Site work permitted` / `Bonding / platting lots`. | Built as written: step `Plan approved`, no date, key (8,0). | 6 projects; 4 lead rows |
| 6 | Step 2, plan in review dated in the future | `entered_stage_on` after today (new lead SSC LLC, 2026-12-15). age is negative. | Window falls to group 4 (today < opens); months = 0 (days floored at 0). | 1 project; row ends up in group A anyway (#12) |
| 7 | Step 2, group-5 reason text | "plat N months old": N's rounding not given. | N = floor(age×12/365). Not in the output. | 0 output cells |
| 8 | Step 3, rough slots | Match on project name only: exact or fuzzy? What if the builder has two qualifying projects with that name? | Exact trimmed match. All 23 rough-slot projects matched one qualifying project. | 23 rows |
| 9 | Step 3, rough slots override | The rough-slot prefix outranks timeliness, so a rough project can beat a timely or building project. | Built as written. | 2 leads changed vs no-prefix: Niblock Homes (Cordera instead of Cumberland, both group 2, group unchanged); Northway Homes (lead becomes a no-date project instead of a Building lot-by-lot one, so group D instead of B) |
| 10 | Step 3, ties | "Highest recency first, then most lots, then project name" — ascending name assumed. | Ascending name. | 11 builders had a tie on (group, key) broken by these rules |
| 11 | Step 4 A (1)–(2) | Parent-map class `builder` with confidence `low`, or class `not_found`: neither "stop" nor "this group". | Fall through to tests (3) and (4). | 3 builder/low names (Charleston CMI Ltd, MADISON BEND LTD, PHHOU - SC 103 LLC) and 11 not_found names; all then hit test (4) and land in group A |
| 12 | Step 4 A, new-lead builders | Does row A apply to new-lead (NL-) builders? Spec says "lead-project builders only", so yes. | Yes. SSC LLC and Deep Roots Group LLC (new leads) go to group A via the LLC regex, even though SSC LLC is screened `yes` and is a confirmed owner-builder in new-leads.csv. | 2 rows |
| 13 | Step 4 A (4) | Regex is given with escaped pipes `\|` (markdown table). | Read as alternation `|`. Applied to the trimmed builder name. | 16 group-A rows come from test (4) |
| 14 | Step 5, undated test | "whose project … has no `plat_review_on` in projects.csv" when several projects.csv rows share the key, or none. | True when no projects.csv row with that `site_code|builder` key has a valid dated `plat_review_on` (also true if the key is missing). | 0 rows without a match; 8 undated rows have a dated review and are therefore skipped |
| 15 | Step 5 vs builders that do have qualifying projects | undated-builders.csv lists 20 builders that also have a qualifying project. | Ignored for them: they get a lead-project row (Step 5 only covers builders with no qualifying project). | 20 builders |
| 16 | Step 6, lender | Case and spacing differences (e.g. `First National Bank` vs `First National Bank in Pinckneyville`). | Exact string after removing `( … )`, trimming and collapsing spaces; case-sensitive. | 0 (no LOAN IN PLACE rows, see summary) |
| 17 | Step 6 / Output | `loan_screened` blank in loan-screen.csv. | `NOT RUN` (spec: "any other value, including blank"). | 181 rows show NOT RUN |
| 18 | Step 7, months | Floating-point ceil. | Integer ceil: `-(-days*12 // 365)`. | 0 differences expected |
| 19 | Output, lots | Lead project lots blank (only possible on a 4b land row). | Blank. | 0 |
| 20 | Step 1, drop 2 | Drop 2 never fires: no excluded builder has any project row in projects.csv. | Kept the check. | 0 |

## Concerns (built as written, not changed)
- Spec's own open questions: undated-builders.csv is frozen (2026-12-02); loan check is per builder but LOAN IN PLACE is per lead project.
- #9: a rough slot can pin a builder to a worse project than its best one (Northway Homes is shown as "No date on record" though it has a Building lot-by-lot project).
- #12: the LLC regex sends confirmed owner-builder new leads (SSC LLC, Deep Roots Group LLC) to "Not a builder".
- Every `drop` decision in loan-decisions.csv sits on a lead project that is in group B, C or D, or on a non-lead project, so "Priority LOAN IN PLACE" is empty. Either expected or a sign the decisions were keyed to a previous lead-project choice.
