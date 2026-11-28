# Improvement Log (Ryan, 2026-11-28: "Yes set up the improvements log")

Owner: the **GTM Strategist**. Every agent may file; only the Strategist sorts, proposes to Ryan and records outcomes.

## How it works
1. **File.** Any agent that sees an improvement appends one row to its own inbox, `improvements/inbox-<agent>.csv`
   (same columns as the log, `status` = new). One row per idea. The User Experience Lead also files what it
   hears from reps, Ryan and Ron.
2. **Sort (every Friday, in the Strategist's run).** The Strategist merges the inboxes into `log.csv`, drops
   duplicates, and gives each row a status: proposed (goes to Ryan as a dashboard row with a recommendation),
   parked (with a reason), or declined (with a reason). Inboxes are then emptied.
3. **Decide.** Ryan's answer is recorded in the row (adopted / declined) with his date, and in
   `ryan-principles.md` in his words.
4. **Check.** Every adopted row gets a `check_date` and the number it should move. On that date the
   Strategist records what the number did (`result`), from HubSpot or the dashboards; never estimated.
5. **Learn.** Every agent reads `log.csv` before filing, to see which kinds of ideas Ryan adopts and which
   ones paid off.

## Columns
id, date_filed, from_agent, what, why, evidence, metric, expected_change, status, ryan_date, check_date, result, notes
