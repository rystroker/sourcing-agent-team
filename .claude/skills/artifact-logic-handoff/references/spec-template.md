# Spec template (for an LLM reader)

Copy this shape. Replace the angle-bracket parts. Delete any section that doesn't apply, but keep the order.

```markdown
# <Artifact name>: <what each row is and how it is decided> (spec v<N>, <date>)

Written for an LLM that will rebuild this logic as a database. Read all of it before building.

## Bottom line
- One row per <entity>: <who is included>. **Check: <N> rows.**
- Each row gets <the computed fields, in plain words>.
- <One sentence on what the output is for and the principle that orders it.>

## Rules for you, the builder of this logic
1. **Never estimate.** A missing value stays missing and the row says so; it is never filled in from another column.
2. **Do not "improve" a rule.** If a rule looks wrong, build it as written and list the concern separately.
3. **Every input is listed below.** Do not use outside knowledge.
4. **Run date (today) = <YYYY-MM-DD>.**

## Inputs (folder `inputs/`)
| File | What it is | Owner |
|---|---|---|
| `<file>` | <one line> | <who owns it> |

Key formats: <how files join; exact trimmed strings; composite keys>.

## Step 1. <Which records count at all>
<Filter source, then an ordered drop table:>
| Order | Drop when | Why |
|---|---|---|
| 1 | <condition> | <reason; who decided, date, quote> |

**Check:** <N> records.

## Step 2. <Per-record computation>
<Which column feeds each value — "only this column, never another". Formulas with named constants and where they live in the rules file. Tie-break keys spelled out.>

## Step 3. <Choosing one record per entity, if any>
<Smallest tuple wins, and the exact tuple. Overrides. Ties: each criterion and direction, ending in a unique key such as a name A to Z.>

## Step 4. <Groups / bands> (checked in this order; the first match wins)
| Order | Group (exact label) | Test | Why |
|---|---|---|---|
| A | **<label>** | <test> | <reason> |

<Regexes and long patterns here, outside the table, unescaped.>

## Step 5. <Entities with no qualifying record, if they still get a row>
<What group, label, and placeholder text they get, and in what order the placeholder rules are checked.>

## Step 6. <Any split that uses a second source, e.g. a loan or credit check>
<The value mapping, including blank and unknown values, and what each value means.>

## Step 7. <Display fields>
<Exact formulas: rounding in integer arithmetic, and what happens when a value is blank.>

## Output contract
Write `<file>.csv` with one row per <entity> and these columns, in this order:
`<col1, col2, ...>`
Check: <N> rows (<breakdown>).
<If the page shows text beyond the rows (a headline, group titles with counts, filters, card order), also define `page-view.json`: its keys and how each value is built.>
- <the allowed values of each enumerated column>
- <which columns are blank when, and which are always filled>

## Known open questions
Build as written, and list these as concerns, not changes:
- <concern, with the rows it affects>
```

## Checklist before the blind test
- Every item from the Step 1 output inventory points to a section of the spec.
- Every group label in the spec matches the artifact character for character.
- Every number the artifact shows has a formula, including rounding and blanks.
- Every hand-kept list is an input file, not prose.
- There is at least one check count per stage.
