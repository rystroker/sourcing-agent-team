# The allocation board: how every builder is grouped (spec v0, 2026-12-03)

Written for an LLM that will rebuild this logic as a database. Read all of it before building.

## Bottom line
- One row per builder: every `builders.csv` builder with a blank `excluded`, plus every builder that has a qualifying project but no `builders.csv` row (new leads; their site codes start with `NL-`). **Check: 1,395 rows.**
- Each row gets exactly one **group**, a **lead project**, a **stage name**, **months since the latest dated step**, and, for the three Priority groups, a **loan check**.
- The groups decide who a sales rep calls. Avenue One lends to builders at the moment they need capital, so the board ranks builders by **timing on the public record**, never by relationship or size.

## Rules for you, the builder of this logic
1. **Never estimate.** A missing date stays missing and the row says "no date"; it is never filled in from another column.
2. **Do not "improve" a rule.** If a rule looks wrong, build it as written and list the concern separately.
3. **Every input is listed below.** Do not use outside knowledge about any builder.
4. **Run date (today) = 2026-12-03.**

## Inputs (folder `inputs/`)

| File | What it is | Owner |
|---|---|---|
| `projects.csv` | Keenan's Projects tab. One row per project (`site_code` + `builder`). | Keenan |
| `builders.csv` | Keenan's Builders tab. One row per builder, with roll-up counts and `excluded`. | Keenan |
| `new-leads.csv` | Keenan's new project leads tab. Contacts only; its stages are already merged into `projects.csv` `note`. | Keenan |
| `rules.json` | The ranking rules as data. Use `lot_band`, `market_order`, `tiers`, `builder_unverified`, `call_window`. | Ryan approves changes |
| `undated-builders.csv` | Builders whose 5+ lot projects have no date: the list sent to Keenan on 2026-12-02. | Agents → Keenan |
| `parent-builder-map.csv` | Bare LLC / LP names researched to the real builder behind them (`class`, `confidence`). | Keenan (handed off 2026-12-01) |
| `not-a-builder.csv` | Names Ryan ruled are not builders. | Ryan |
| `hubspot-companies.csv` | Sheet builder name → HubSpot company id, where one is matched. | HubSpot |
| `loan-screen.csv` | Per builder: the result of the recorded-mortgage screen (`loan_screened`: yes / unsure / no data / no entity / other). | Mortgage screen (Keenan to own) |
| `loan-decisions.csv` | Per project `key`: decision `drop` means an open construction loan covers the project; `mortgage_detail` lists the loans. | Mortgage screen |
| `rough-slots.csv` | Builders already in a rep's active list, with the project their call sheet uses. | Agents |

Key formats: a project key is `site_code|builder` (both trimmed). Builder names join on the exact trimmed `builder` string.

## Step 1. Qualifying projects (which projects count at all)

Take every `projects.csv` row whose `metro` is in `rules.json` `market_order`. Work out each row's tier (below) first, because drop 3 is skipped for tier 4b rows. A row **qualifies** unless one of these drops it, checked in this order:

| Order | Drop when | Why |
|---|---|---|
| 1 | Its key is in `rules.json` `builder_unverified.rows[].key` | Who the builder is, is in doubt; never shown as that builder (Ryan, 2026-11-29). |
| 2 | Its builder has a non-blank `excluded` on `builders.csv` | Keenan excluded it on purpose (balance-sheet, build-to-rent). |
| 3 | `lots` (commas stripped) is blank or under `lot_band.min` (5); no upper limit | Buy box: "drop the project size to a min of 5 homes"; "larger than 75 lots is still in our scope" (Ryan, 2026-11-30). Exception: the land row in tier 4b below skips this check. |
| 4 | Type and stage match no tier (below) | Only these stages can need a loan now or soon. |
| 5 | Building homes and `homes_permitted / lots >= 0.5` (a blank `homes_permitted` or `homes_sold` counts as 0, here and in Step 2) | Once most homes are permitted, the construction capital is already in place. |

Tiers that qualify (exact `type` / `stage` strings):
- **Tier 1:** `Project (subdivided)` + `Lots planned or platted, no homes started`.
- **Tier 3:** `Project (plan filed)` + `Lots planned or platted, no homes started`.
- **Tier 4a:** `Project (subdivided)` or `Project (plan filed)` + `Building homes`, with homes_permitted / lots under 0.5. Check the drop in row 5 first.
- **Tier 4b:** `Builder land (not subdivided)` whose `tract_of_site` equals the `site_code` of a "buy-box site". A buy-box site is an in-market row with 5+ lots, type subdivided or plan filed, stage `Lots planned or platted, no homes started`, and a builder that is not excluded. The site may belong to any builder, and it counts even if drop 1 removes it.

**Check:** 534 qualifying projects.

## Step 2. Each qualifying project's latest dated step, and its call window

Avenue One's call is timed from the project's **latest dated step**: plan in review → plan approved → plat in review → plat recorded → building. The step's date comes only from the column named here, never another one.

| Project | Step | Its date (only this column) |
|---|---|---|
| `stage` = `Building homes` | Building | `entered_stage_on`, the first permit or sale |
| type `Project (plan filed)`, lead stage = `Plans in review` | Plan in review | `entered_stage_on` (the filing) |
| type plan filed, lead stage = `Plan approved` | Plan approved | `entered_stage_on` (on new leads, the approval date) |
| type plan filed, any other lead stage (e.g. `Site work permitted`, `Bonding / platting lots`) or none | Plat in review if `plat_review_on` is dated, else **Plan approved with no date** | `plat_review_on` |
| any other type (subdivided, builder land) | Platted if `plat_recorded_on` is dated, else Plat in review if `plat_review_on` is dated, else **Platted with no date** | `plat_recorded_on`, else `plat_review_on` |

The lead stage is the text after `lead stage:` in `note`, up to the next `;`, trimmed, compared exactly. No `lead stage:` in `note` means no lead stage.

A plan-filed row whose lead stage is anything else (`Site work permitted`, `Bonding / platting lots`, none) and has no dated `plat_review_on` is **Plan approved with no date**, whatever the lead stage says.

**Plat date rule:** a platted project's date is `plat_recorded_on` only, never `entered_stage_on` and never `first_lot_deed_on`. A lot deed is a sale, not the plat (Ryan, 2026-11-29 and 2026-11-30).

Dates accept `YYYY-MM-DD`, `MM/DD/YYYY`, `MM/DD/YY`, `YYYY-MM-DD HH:MM:SS`, `DD-Mon-YYYY` and `Mon DD, YYYY`. Anything else counts as no date.

### Window lengths (`rules.json` `call_window`)
- Plat to first permit: **120 days**.
- Plan filing to approval: **143 days**.
- Lead time: **90 days**. That's when a builder starts talking to capital (Ryan's assumption).
- Stale: **365 days**.
- Plat review to plat recorded: **24 days**, the median on Keenan's sheet.

### Window group per project (1 to 5), with a tie-break key
Let `d` be the step's date and `age = today − d` in days. A date after today gives a negative age; apply the rules as written (it lands in group 4). The reason texts below are for reading only and are not in the output.

**Platted project with date `d`, or plat in review with date `rv`** (for plat in review, use `d = rv + 24`, an estimated record date):
- opens = d + 30, closes = d + 120.
- today < opens → **4 Not yet open**; key (0, days until opens).
- today ≤ closes → **1 In the window**; key (0, days until closes).
- age ≤ 365 → **2 Just past**; key (0, age).
- else → **5**, "plat N months old, nothing started"; key (7, age).

For plat in review, age is measured from the estimated record date.

**Plan in review with date `d`:**
- opens = d + 53, closes = d + 143.
- today < opens → **4**; key (0, days until opens).
- age > 365 → **5**, "in review over 12 months"; key (6, age).
- today ≤ closes → **1**; key (0, days until closes).
- else → **1** "still in review, past typical approval"; key (1, age).

**Plan approved with date `d`:**
- age ≤ 365 → **2**; key (1, age). Why: an AD&C loan typically closes at approval.
- else → **5**, "over 12 months ago"; key (6, age).

**Building with date `d`:** let started = max(homes_permitted, homes_sold).
- lots > 0 and started × 2 < lots → **3 Building lot by lot**; key (−(lots − started), age).
- else → **5**, "over half started"; key (5, age).

**Any step with no date → 5, "no date on record"**:
- Building, plan in review, or no step dated: key (9, 0).
- Plan approved with no date: key (8, 0).

Why "no date" is its own outcome: "no date means no window"; it is never guessed (Ryan, 2026-12-03).

## Step 3. One lead project per builder

A builder with several qualifying projects is shown by one: its lead project.
- Pick the project with the smallest tuple `(in_window ? 0 : 1, group, key)`, where in_window means group 1, 2 or 4.
- If the builder is in `rough-slots.csv`, put `0` in front of that tuple for the project named there (exact trimmed match on `project`) and `2` in front for its other projects. The board then shows the same project as the rep's call sheet (Ryan, 2026-12-02: the board and call sheets "always need to be aligned").
- Ties: highest recency first, then most lots, then project name A to Z. Recency = max(0, 730 − days since `entered_stage_on`) (`rules.json` `priority_score.recency_zero_days`); a blank `entered_stage_on` scores 0. This is the only place `entered_stage_on` is read for a platted project: it breaks ties and never sets a step date.

## Step 4. The group (checked in this order; the first match wins)

| Order | Group (exact label) | Test | Why |
|---|---|---|---|
| A | **Not a builder, or not yet mapped to one** | Lead-project builders only (not the Step 5 rows), including new-lead builders. Match the trimmed name to `entity_on_sheet`. Any other parent-map row (e.g. class `builder` with confidence low, or class `not_found`) goes on to test (3). In order: (1) `parent-builder-map.csv` has the name with class `builder` and confidence high or medium → **stop, not this group**. (2) Class `developer`, `land_banker` or `other` → this group. (3) The name is in `not-a-builder.csv` → this group. (4) The name matches the entity pattern, does NOT match the builder-word pattern (both below the table), and has no row in `hubspot-companies.csv` → this group. | "When not a clear Builder Name, and if it has an LLC, likely that it's an SPV for a land banking partnership. Filter these out unless we can map them to a builder" (Ryan, 2026-12-01). Nonprofits and land developers are not borrowers for this product. |
| B | **Active Projects in Construction** | Lead project in window group 3 | Building lot by lot. Calling needs more certainty that no loan is in place (Ryan, 2026-12-03). |
| C | **Probably too late** | Group 5 and the reason does not start with "no date" (stale plat, plan over 12 months, over half the homes started) | Ryan, 2026-11-30: "Projects that are clearly past the window, deprioritize ... do not remove." |
| D | **No date on record** | Group 5 with reason "no date on record" | No date, no window. Keenan was asked for the four dates on 2026-12-02. |
| E | Priority (split in Step 6) | Group 1, 2 or 4 | Timely: "we are only prioritizing prospects who are timely" (Ryan, 2026-11-30). |

Test A (4) patterns, case-insensitive, on the trimmed name (`|` is alternation):
- Entity: `\b(llc|l\.l\.c|lp|l\.p|llp|ltd|lllp)\b`
- Builder words: `home|builder|build|construct|communit|residential|custom|develop|design|propert|realty|craft|contract`

## Step 5. Builders with no qualifying project

Every `builders.csv` builder with a blank `excluded` that has no qualifying project still gets a row. A builder with a qualifying project never gets a Step 5 row, even if it is in `undated-builders.csv`. Ryan, 2026-11-30: "Include those in the allocation but flag them."
- If the builder has at least one row in `undated-builders.csv` whose key (`site_code|builder`) has no `projects.csv` row with a dated `plat_review_on` (a key missing from `projects.csv` counts as no date):
  - group **No date on record**; stage name `No date`.
- Otherwise:
  - group **Dated, but no live project of 5+ lots in scope**; stage name `Out of scope`.
  - Why: these builders have dated projects, but every project is old, sold out, built out or under 5 lots. "No date" would be untrue for them (2026-12-02).
- For both: months blank; lots = `lots_all` as a whole number; lead project = the first of these that matches, read from `builders.csv`:
  1. `projects_2_4`, `projects_5_9`, `projects_10_75`, `projects_76_plus` and `projects_no_lot_count` are all 0 → `no project of 2 or more lots on the sheet`
  2. `projects_lots_planned_platted` and `projects_building` are both 0 → `no live project (sold out, built out or stalled)`
  3. Otherwise → `no live project of 5 or more lots`
- Step 4 row A does not apply to these rows.

## Step 6. Priority split by loan check (group E only)
1. The lead project's key has `decision` = `drop` in `loan-decisions.csv` → **Priority LOAN IN PLACE**.
   - Loan check = the lender with the most loans in `mortgage_detail`. Loans are split on `||`; the lender is the 2nd `;` field with any `( … )` removed, trimmed and with runs of spaces collapsed, compared case-sensitively; ties go to the first seen. Add ` +N` when N other lenders are listed. With no lender, write `lender not on record`.
   - Why: the rep sees who already lends (Ryan, 2026-12-03: "show the Lender").
2. Else map the builder's `loan_screened`:
   - yes → `CLEAR`; unsure → `UNSURE`; no data → `NO DATA`; no entity → `NO ENTITY`.
   - Any other value, including blank → `NOT RUN`.
   - Builder not in `loan-screen.csv` → blank.
   - `CLEAR` → **Priority Projects**; anything else → **Priority UNCLEAR LOAN**.
   - Why: "only show those with a clear loan check" (Ryan, 2026-12-03).

What the loan checks mean:
- **CLEAR:** screened; no open construction loan covers 3/4 of the project's lots.
- **UNSURE:** a loan was found, but whether it is on this site is unclear.
- **NO ENTITY:** the builder's legal entity was not found in the mortgage data.
- **NO DATA:** the county has no mortgage records (Wake).

## Step 7. Stage name and months (every lead-project row)
- Stage name = the step from Step 2: `Plan in review`, `Plan approved`, `Plat in review`, `Platted` or `Building`. A step with no date keeps its name.
- Months = whole months since the step's date, **rounded up**: `ceil(days × 12 / 365)`, in integer arithmetic (`(days × 12 + 364) // 365`), with days = max(0, today − date), and 0 when days = 0. Blank when there is no date.
  - Plat in review uses the **review** date for months, not the estimated record date.
- Lots = the lead project's `lots` as a whole number (commas stripped); blank if `lots` is blank.

## Output contract
Write `rebuilt-board.csv` with one row per builder and these columns, in this order:

`builder, group, lead_project, lots, stage_name, months, loan_check`

Check: 1,395 rows (1,386 from `builders.csv`, 9 new-lead builders).

- `group` is one of the eight exact labels above.
- `loan_check` is filled on every row. Priority LOAN IN PLACE rows show the lender (Step 6, item 1). Every other row, including Step 5 rows, shows the builder's `loan_screened` mapped as in Step 6, item 2, and is blank when the builder is not in `loan-screen.csv`. A `drop` decision changes only group E rows.

## Known open questions
Build as written, and list these as concerns, not changes:
- `undated-builders.csv` is a frozen list from 2026-12-02, not recomputed from today's sheet.
- Loan check is per builder, but LOAN IN PLACE is per lead project.
- LOAN IN PLACE is empty today: all 13 `drop` keys are leads in groups B, C or D, or non-lead projects. Either expected, or the decisions were keyed to an earlier lead choice.
- A rough slot outranks timing: Northway Homes is pinned to a no-date project and shows "No date on record", though it has a Building lot-by-lot project.
- Test A (4) sends confirmed owner-builder new leads SSC LLC and Deep Roots Group LLC to "Not a builder".
- Tier 4b and drop 2 never fire on today's inputs, so neither is tested by the 1,395-row check.
