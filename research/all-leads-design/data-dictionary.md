# All Leads: data dictionary, by column (proposal, 2026-12-18)

One row = one lead on the Project Ledger (D-067). Every column sorts; default **Filed, newest first** (Ryan, 2026-12-18).
Counts are today's: Status and Source from the ledger list (909 leads); Stage, Market, Lots, Filed from the Signal Explorer
file (894 rows); Furthest gate from the gate run (799 leads). The build makes all of them read the same 909.

---

## 1. Builder
**Source:** Project Ledger (`data/events/funnel.csv`), which takes the `builder` column from Keenan's sheet (lead tabs, Projects & land).

**Output:** the builder's name, e.g. `CEDA Investments LLC`.
Sorts A→Z.

## 2. Project
**Source:** Project Ledger, which takes `project` + `site_code` from Keenan's sheet.

**Output:** the project name, e.g. `White Oak Terrace Estates replat no 1`.
Sorts A→Z.

## 3. Market
**Source:** Keenan's sheet, `metro` column: the Radar lead tab for Radar leads, the Projects & land tab for the rest (Call List rows carry the same column through the master ranking).

**Options (5):**

| Market | Leads |
|---|---|
| Houston | 305 |
| Raleigh | 264 |
| Charlotte | 238 |
| Atlanta | 45 |
| Austin | 42 |

## 4. Lots
**Source:** Keenan's sheet, `lots` column (Radar lead tab or Projects & land; Call List uses its `units`). Keenan reads it from the plat or plan.

**Output:** a number, e.g. `42`, or `not on record` (141 today). Sorts high→low; "not on record" last.

## 5. Stage
**Source:** Keenan's sheet: the Radar lead's `window`, or the Projects & land `stage` + `plat_recorded_on` date; mapped to the 8 words below by code (`ledger_view`, at build).

**Options (8, in order of the land's progress):**

| Stage | Loan it points to (tooltip) | Leads |
|---|---|---|
| Land | none yet | 22 |
| Plan filed | land development loan coming | 222 |
| Plan approved | AD&C loan now | 127 |
| Plat in review | construction loan next | 39 |
| Plat recorded | construction loan now | 303 |
| Building | — (Timely holds it) | 131 |
| Stalled | — | 29 |
| Sold / built out | — | 21 |

Replaces 12 mixed labels today ("plat recorded", "Plat recorded, in the window: …", "Project (subdivided)" …).
Sorts by the order above.

## 6. Filed
**Source:** Keenan's sheet: the Radar lead's filing `date` (plat, plan or deed), or Projects & land `entered_stage_on`. An "est." date = first filing + the county median for that step (ground rule 4).

**Output (3 forms):**

| Form | Example | Leads |
|---|---|---|
| a date on record | `2026-10-14` | 626 with a date |
| an estimate | `2026-10-14 est.` (grey; hover shows the basis) | (inside the 626) |
| none | `not on record` | 268 |

**Default sort:** newest first; an estimate sorts by its date; "not on record" last.

## 7. Furthest gate
**Source:** the gate engine's run (`runs/<date>/gates.json`), recorded per lead in the Project Ledger. Each gate's own evidence comes from Keenan's sheet, Elementix (builder, loan, parcel), web lookups and HubSpot.

**Output:** `<step> · <result>`: the last step the lead reached (Ryan, 2026-12-18).

| Group | Options | Leads |
|---|---|---|
| Free gates (run order) | Company named · held | 58 |
| | Address · held | 55 |
| | Timely · held | 502 |
| | Homebuilder · held | 134 |
| | Project · held | 30 |
| | Not financed · held / flagged | 0 held |
| | Owns the land · held / flagged | 0 held |
| Waiting on data | `<gate> · waiting` (a check not run yet) | 7 |
| After the gates | Contact on file · needed | 0 |
| | Paid lookup · found / none | 0 |
| | Your approval · waiting | 0 |
| | HubSpot · needed | 2 |
| | Pool | 2 |
| With a rep | Rep (Ben) / Rep (Mike) | 9 in the gate run; 110 rep rows join at build |

Sorts by run order (Company named first, Rep last).

## 8. Status
**Source:** Project Ledger (`ledger_view.lead_status`): the lead's step, plus HubSpot company owner for the "With a rep" groups.

**Options (where it stands today; words from the ledger):**

| Group | Status | Leads |
|---|---|---|
| Held | Held: Timely | 413 |
| | Held: Homebuilder | 128 |
| | Held: Company named | 58 |
| | Held: Address | 31 |
| | Held: Project | 28 |
| Waiting | Waiting on data | 7 |
| Next steps | Ready for your approval | 0 |
| | Needs contact | 0 |
| | Needs HubSpot | 2 |
| | In the Pool | 2 |
| With a rep now | With Ben now | 80 |
| | With Mike now | 71 |
| With a rep before | With a rep before (Ben) | 58 |
| | With a rep before (Mike) | 24 |
| | With a rep before (rep not on record) | 5 |
| | With a rep before (rep has left) | 2 |
| **Total** | | **909** |

Gate names shown without numbers if Ryan picks Q2 = A.

---

## Filter only (not a column)

| Filter | Options |
|---|---|
| Source | Radar 381 · Projects & land 267 · Call List 223 · Radar + Call List 38 |
| Intel | has loan check · has Elementix result · has web lookup · has rep Quick check · none |
| Search | builder, project, site code |

## Under each row (opens with ▸)

Where it stands · Gate path · Project · Builder · Land/parcel · Financing intel (D-032) · Contact readiness (no phone or
email) · Rep & HubSpot · Research history · Ledger history. Every line = fact · source · date.
