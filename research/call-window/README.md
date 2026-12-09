# Call window visual: redesign in progress (handoff, 2026-12-09)

## Ryan's feedback so far (his words)
- "this call window visual is not consistent, so it doesn't offer any sense of relative urgency"
- Chose option A: one urgency track for every card (same zones, same proportions; only Today moves)
- "there are two call windows, one for land and one for construction"
- Earlier rule: no span drawn for a date not on record ("Approved (date not on record)" is invented today)

## Where things stand
- Today's chart: `time_chart()` and `_bar()` in `scripts/make_launch_sheets.py`. Each chart picks its own start and
  end (filing - 25 days to max(filing + 243, today + 45)), so scales differ per card; the "bonding" branch draws an
  Approved span from filing to today.
- Mock v1 (`mock-v1-one-window.html`): one track, four zones. Superseded by Ryan's two-window point.
- Mock v2 (`mock-v2-two-windows.html`, `.png`): left half = land loan (plan filed → plan approval, 143 days; window =
  last 90); right half = construction loan (plat recorded → first permits, 120 days; window = last 90); each half
  Before / Window / Past typical; the inactive half is grey with no dates; Today marker only in the active half.
  Five real projects (Kinger, South Creek, Riverway, Massengill, Caruso). Shown to Ryan; awaiting his reaction.
- Window lengths live in `rules/prioritization.json` `call_window` (one home; any change needs Ryan's yes + a row in
  `rules/prioritization-log.csv` via `scripts/rules_log.py`).

## Open
- Ryan's verdict on v2; then build it into `time_chart()` for every card (Allocation and Call Sheets share it via the
  board data), prove each card's verdict line is unchanged, screenshot 3 real cards, and ask before publishing.
