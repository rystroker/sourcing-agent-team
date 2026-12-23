# Step 0: Add leads (draft app tab for Keenan; BPP, 2026-12-23)

Ryan, 2026-12-23: "any time Keenan uploads new leads, thats the beginning of the entire process"; "why don't you add a
tab that guides him how to best add leads?"; "In fact, make it \"Step 0\"". Tab name: **Step 0: Add leads**, first in the app, before the Lead gates. Draft content for that tab. Wording: User Experience Lead review. Columns:
Matt, Keenan and Trevor sign off (they own the load, D-083, D-094). Nothing here is live yet.

## The one rule

**Every upload starts the whole machine.** Add the leads, run the load, and the system takes them through every gate
the same day. You never need to tell anyone.

## 3 steps

| Step | You do | The system does |
|---|---|---|
| 1 Put the leads in the template | one row per project, the columns below | — |
| 2 Run the load | in your Claude session: "load these leads" (`market_data.py`) | adds them to the Market Data table and starts the chain |
| 3 Read the load receipt | check the counts | gates every row; sends back any row it can't use, with the reason |

## The template: what makes a lead go all the way

| Column | Required? | Why it matters (the gate it feeds) |
|---|---|---|
| builder (company name) | **required** | no company named = held at gate 0 (8 of 33 on 12-23) |
| project | **required** | the lead's name everywhere |
| county, metro | **required** | market and loan check |
| stage (plan filed / plan approved / plat in review / plat recorded) | **required** | the timely gate |
| stage date (the filing date) | **required** | no date = no call window |
| lots | strongly wanted | 5+ lots = buy box; blank = held at project (3 of 33) |
| address, or lat + long | strongly wanted | no location = held at address; also needed for the loan check |
| site code or parcel APN | when you have it | matches the lead to the county record |
| builder entity (the LLC on the filing) | when you have it | names the company; helps the loan check |
| source (permit or record number) | **required** | every fact names its source |
| contact name, phone, email | when you have it | skips a paid lookup |

Any tab name works: the system reads every row, not a list of tabs (fix 1).

## The load receipt (live on the tab: Keenan's last upload)

| Line | Example (12-23 load) |
|---|---|
| Records added | 33 |
| Reached the gates | 0 → target: all 33 the same day |
| Sent back, with the reason | 8: no builder named |
| Waiting on a check (loan, contact) | 8 |
| Ready for Ryan | 0 |

Alarm: a load not through the gates 2 hours after it landed shows on the GTM tab (`scripts/load_watch.py`).

## Mistakes to avoid

| Avoid | Because |
|---|---|
| A row with no builder | it can't pass gate 0 until a deed names the buyer |
| A filing with no date | no call window, so it can't be timed |
| Building homes rows as new leads | already building = not prioritized |
| Editing an old row to add a new phase | add a new row; history stays clean |
