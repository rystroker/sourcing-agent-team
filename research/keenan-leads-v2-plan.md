# Ingesting Keenan's new lead tabs (v2), plan, 2026-12-06

Source: Keenan's sheet, edited 2026-12-05 12:41 UTC. Snapshot `data/sheet-2026-12-06/raw/` (lead tabs only).
Status: plan for Ryan's review; nothing built.

## What changed in Keenan's sheet

| Tab | Dec 4 | Dec 5 |
|---|---|---|
| just new project leads | 23 rows, 24 columns | 122 rows, 38 columns; graded good 31, good: verify 63, hold 5, blank 23 (the old rows) |
| held leads (new) | none | 297 rows, 38 columns; 295 hold (152 builder not identified) |
| Projects & land | 7,891 rows | 7,868 rows (-23; not yet pulled to see which) |

New columns: first_filed, builder_land_date, new_to_our_list, target_fit, plan_filed_on, plan_approved_on,
plan_approved_basis, plat_review_on, plat_recorded_on, call_window, in_hubspot, data_loaded_on, lead_id, call_sheet,
lead_grade, lead_grade_reason, site_address, plat_pdf_owner.

## What breaks today

1. **60 of 122 leads would be dropped silently.** `map_stage` does not know Keenan's new stage words
   ("Site work / approval implied" 29, "Plan filed" 24, "On hearing agenda (plan filed)" 7).
2. **Duplicates.** 40 leads are "no (site already on Projects & land)"; emit adds them again as NL- rows.
3. **Wrong address.** emit writes the project name into `address` (the JR Homes "Chateau Estates" line).
   Keenan now gives `site_address` (113 of 122).
4. **Wrong date.** `signal_date` can be a hearing or agenda date (3 in the future). Keenan now gives each milestone date.
5. **One file only.** `new_leads.py` reads `new-leads-00.json`; pulls over 200 rows need parts.
6. **held leads is not read at all.**
7. **Name variants** split one builder: "Stout (Benjamin Stout)" / "Ben Stout Construction"; "Caruso Homes (carusohomes.com)".

## Changes

| # | Change | File |
|---|---|---|
| 1 | Pull both lead tabs (A..AL, parts of 200) and Projects & land; header check for 38 columns | `scripts/pull_sheet.md`, `scripts/sheet_json_to_csv.py`, `reference/keenan-sheet.md` |
| 2 | Map the call window from Keenan's `call_window` column first; stage words only as fallback; fail loudly on an unmapped row | `scripts/new_leads.py` |
| 3 | Use the milestone dates (plat_recorded_on > plat_review_on > plan_approved_on > plan_filed_on) for the window; signal_date only when none | `scripts/new_leads.py`, `scripts/facts.py` |
| 4 | Gate on `lead_grade`: hold stays out; good: verify ranks with a "Verify" flag and its reason; good ranks clean | `scripts/new_leads.py`, `rules/prioritization.json` |
| 5 | Merge, do not duplicate: "already on Projects & land" updates that row's stage and date (source cited); only new sites get NL- rows; key on `lead_id` | `scripts/new_leads.py` |
| 6 | `site_address` into address; `in_hubspot` link gives the HubSpot company id; `call_sheet` marks a builder a rep already has | `scripts/new_leads.py`, `scripts/pull_board_hubspot.py` |
| 7 | Builder aliases (one builder, several names), plus the NOT_A_BUILDER check (e.g. DreamKey Partners, a nonprofit) | `rules/builder_aliases.json` (new), `scripts/make_launch_sheets.py` |
| 8 | `plat_pdf_owner` and `builder_basis` shown under "Know this"; `data_loaded_on` drives a "New" tag | `scripts/make_launch_sheets.py`, `scripts/callsheet_body.html`, `scripts/brief_facts.py` |
| 9 | held leads go to Flow's "Waiting on Keenan", grouped by reason (builder not identified, not a home project, past window, built out) | `scripts/flow_page.py` |
| 10 | Elementix loan screen in batches for the new in-window projects (about 65); "not screened" rows show but cannot fill a slot | `scripts/board_loan_queue.py` |
| 11 | Checks: no lead silently dropped (every row lands in Allocation, Flow or Out with a reason); no duplicate site | `scripts/check_run.py` |

## Organizing the new leads (recommended: A)

- A: one ranking. New leads join the Priority groups by urgency, finished lots before land development, with a
  "New" tag and a "New from Keenan (N)" filter on Allocation. Keeps the master ranking rule.
- B: a separate "New from Keenan" section at the top of Allocation.
- C: a separate tab.
