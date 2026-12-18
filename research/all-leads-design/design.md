# All Leads tab: design (GTM Strategist, 2026-12-18)

**One row per lead on the Project Ledger; one click opens everything we know about it, each fact with its source and date.**
Every count on the tab is read from the ledger (D-067, D-074); a mismatch shows on the tab and in check_run.

Ryan, 2026-12-18: "designs the ALL LEAD tab In The Signal Explorer for the sake of alignining with the Lead Ledger and
as well as Including all research or Intel we have about a specific raw lead".

## 1. The job the tab does

| For | It answers |
|---|---|
| The Strategist (turn raw leads into qualified ones) | Where is each lead stuck, what one fix moves it, what do we already know |
| Keeping the list honest | Does every number equal the ledger; is any fact unsourced or stale |

## 2. The row (9 columns, one line each)

```
▸ | Builder | Project | Market | Lots | Stage | Filed | Furthest gate | Status
```

| Column | Shows | Rule |
|---|---|---|
| ▸ | opens the full record | — |
| Builder, Project, Market | as today | — |
| Lots | number or "not on record" | never blank (ground rule 4) |
| Stage | one word set (section 3) | never a type, never the window |
| Filed | the stage date; "est." in grey when extrapolated | blank → "not on record" |
| Furthest gate | the last step the lead reached, in run order, with its result: "Timely · held", "Not financed · flagged", "Your approval · waiting", "Pool", "Rep (Ben)". Sorts by run order. Ryan, 2026-12-18: "one column should be the furthest gate that was reached" | read from the ledger's gate path; the 7-dot strip moves into the record's Gate path |
| Status | the ledger's one status (`ledger_view.lead_status`) | unchanged words |

Source moves from a column into a filter and the record (it is provenance, not a decision input).

## 3. One stage vocabulary, one gate naming

**Stage** (8 steps; every current value maps to one):

| Stage | Today's values that map to it |
|---|---|
| Land | Builder land (not subdivided); Land, not yet subdivided |
| Plan filed | plan filed; Plan filed: land development loan coming; Project (plan filed) |
| Plan approved | Plan approved: AD&C loan now |
| Plat in review | Plat in review: construction loan next |
| Plat recorded | plat recorded; Plat recorded, in the window / past the window / not open yet / not graded; Project (subdivided) with a plat date |
| Building | Project (subdivided) + Keenan "Building homes" |
| Stalled | Keenan "Stalled" |
| Sold / built out | Keenan "Sold out", "Built out (inactive 3+ yrs)" |

"Project (subdivided)" with no plat date takes Keenan's own stage ("Lots planned or platted, no homes started" → Plan filed).
The window ("in the window", "past") is the Timely gate's result, shown in the Gates strip, not in Stage.
The loan meaning ("construction loan now") is a tooltip on the stage, not part of its name.

**Gates** = the ledger's 7 free gates, in the order the engine runs them, same names as the Lead gates page:

```
Company named → Address → Timely → Homebuilder → Project → Not financed → Owns the land
   → Contact on file → Paid lookup (D-070) → Your approval → HubSpot → Pool → Rep
```

| Lead gates page column | Ledger gate |
|---|---|
| Entity named | Company named |
| Builder research + Web lookup | Homebuilder (web is a check inside it) |
| Lot count | Project |
| Loan check | Not financed |
| Parcel owner | Owns the land |
| HubSpot contact | Contact on file |

Held status reads "Held: Timely", "Held: Company named" … (names only; see question Q2).

## 4. Every number ties to the ledger

```
data/events/funnel.csv ──► ledger_view.leads()/lead_status() ──► All Leads rows + counts
                                     │
                                     └──► Lead gates page, Signal Radar, GTM tab (same as-of, same rules hash)
check_run views_agree: All Leads total and each status group = ledger's
check_run lead_pages:   the tab's as-of = the ledger's newest event
```

- Header line: "909 leads = Project Ledger 909 · as of 14:24 ET · rules e02c41d7".
- Mismatch → red line on the tab naming the group and both numbers; check_run warns (D-067: warn, never block).
- Each status filter count is the ledger's count for that group, not a count of rendered rows.

## 5. The full record (opens under the row), grouped

Every line = **fact · source · date**. Missing = "not on record" / "not run". Nothing filled in (ground rule 4).

| Group | Lines | Source |
|---|---|---|
| **Where it stands** | Status; next step and who does it; the one fix that would move it | ledger, gates.json |
| **Gate path** | 7 gates + contact/lookup/approval: result + why | gates.json, ledger |
| **The project** | name, site code, stage + date (est. basis), lots, acres, plat review / bond / plat recorded / first lot deed dates, land use | Keenan's sheet `<snapshot date>` |
| **The builder** | name, entity, homebuilder evidence (homes sold, lots bought), web site found, other qualifying projects, Call List rank | Elementix results, web-lookups, master-ranking |
| **Land / parcel** | address or "coordinates only", APN, parcel owner and since, tie to builder | Elementix parcel, data/verify/facts.csv |
| **Financing (loan intel)** | loan check result (CLEAR / UNCLEAR / LOAN IN PLACE / not run), lender, kind, date, p_financed | decisions-loan, loan-out (D-032: never a rank or an opener) |
| **Contact readiness** | "on file (HubSpot)" / "lookup found" / "lookup found no one" / "none"; confidence; HubSpot company id | HubSpot pull `<date>`, unlock log. **No phone or email** |
| **Rep and HubSpot** | rep, allocated on, rep status, Quick check answers (project, lots, stage, financing) | HubSpot, engage_checks |
| **Research history** | each Elementix / web / loan run: date, what was asked, what it found | research files |
| **Ledger history** | every event for this lead: date, step change, actor, rules hash | funnel.csv |

## 6. Filters and sort

| Filter | Values |
|---|---|
| Status | ledger groups (counts from the ledger) |
| Held at | the 7 gate names |
| Stage | the 8 stages |
| Market, Source | as today |
| Intel | has loan check · has Elementix · has web · has rep Quick check · none |
| Search | builder, project, site code |

**Sort (Ryan, 2026-12-18, Q1):** "give me sort functionality across all columns - default to the most recent filing date".
Every column header sorts (click again to reverse). Default: Filed, newest first; an "est." date sorts by its estimate;
"not on record" (268 today) sorts last. Gates sorts by how far the lead got; Status by the ledger's group order.

## 7. What stays out

Phones and emails (HubSpot only). Openers. Loan amounts as a rank. Any count not on the ledger.

## 8. Build plan (after Ryan's answers; branch from origin/main once switch-counts and held-triage are merged)

- [ ] `ledger_view`: stage map (`stage_word`), gate names in one dict shared with gates_page; self-test
- [ ] `make_gtm_app.explorer_table`: Gates strip, record groups, Intel/Held at/Stage filters, ledger header line
- [ ] `check_run`: views_agree covers All Leads groups; `--test` case for a mismatch
- [ ] check_run --test, tool_guard --test, check_alignment, browser check at phone and desktop width
