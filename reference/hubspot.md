# HubSpot reference (as discovered 2026-11-27)

Portal (account) id: **20687613** ("Avenue One", US/Eastern; confirmed via get_organization_details 2026-11-28). Record links: https://app.hubspot.com/contacts/20687613/company/<id>.

Connector prefix: `mcp__45c57313-754c-4932-8827-be49a084e80e__`.
Call `tool_guidance` once before the first `query_crm_data` in a session. Confirm internal
property names with `search_properties` / `get_properties` before new queries.
`query_crm_data` is SQL-like: one object type per FROM, no JOIN, no aliases, no CASE.
Associated fields via `COMPANY.name` style; `associations.OBJECT` only in WHERE existence checks.

## Companies (builders)

`lifecyclestage` values:

| Label | Internal value |
|---|---|
| 1 - Known | `lead` |
| 2 - Sales Ready | `marketingqualifiedlead` |
| 3 - Working | `1191618385` |
| 4 - Engaged | `salesqualifiedlead` |
| 5 - Pipeline | `opportunity` |
| 6 - Customer | `customer` |
| Recycle | `1395504544` |
| Disqualified | `164524984` |

Other useful company properties: `hubspot_owner_id`, `notes_last_contacted` (last logged
call/email/meeting), `num_contacted_notes`, `hs_last_sales_activity_timestamp`, `name`, `domain`.

**Callbacks (Ryan, 2026-11-28).** Ron creates the company properties "Callback date" (date) and "Call outcome"
(dropdown: needs capital / has a lender / timing off / wrong person / dead); a HubSpot workflow gives the owner a call
task on the day. Internal names are ASSUMED `callback_date` and `call_outcome` until Ron confirms; they live in one
place, `rules/prioritization.json` -> `hubspot.properties`. The Call List's "Callbacks due" section reads one query
(not per record), saved as `runs/<date>/callbacks.csv` with these columns (`<today + 7 days>` is the date plus 7):
`SELECT hs_object_id, name, hubspot_owner_id, callback_date, call_outcome FROM COMPANY WHERE callback_date <= '<today + 7 days>' AND callback_date IS NOT NULL`
(`scripts/callbacks.py query` text; overdue ones are included because there is no lower bound). If the file is absent
or lacks the callback column (property not created yet), the section prints "Callbacks due: not on record (property
not created yet)". A callback is a next touch due and never changes a score or rank.

Sourcing-status properties (found 2026-11-27; confirm labels with `get_properties` before use):
`engagement_status`, `engaged_date` ("Engaged (Pipeline Status) Date"),
`time_between_engagement_date_and_today`, `sourcing_pipeline_outreach_attempted_date`,
`supply___sourcing__builders____need_outreach` ("Outreach Completed"), `lead_disposition`,
`lead_disposition_detail`, `lead_quality`. "Outreach attempted" on the Call List comes from
these, not from `lifecyclestage`. Include them in the companies export so the Call List can
show status beside lifecycle stage and flag conflicts (lifecycle Engaged but no outreach
date) as lines for Ron. The Scoreboard's touch and cadence counts should cross-check them.

"Engaged or later" = lifecyclestage in (`salesqualifiedlead`, `opportunity`, `customer`).
A builder with an open deal in the Builder Deal Pipeline is "in a deal". Per Ryan
(2026-11-27): such a builder is left off the Call List only when it has NO new qualifying
filing; with a new filing it goes to the top of the list.

## Deals: Builder Deal Pipeline (`pipeline = '791216433'`)

| Stage | dealstage id | Date-entered property |
|---|---|---|
| New Submission | `1158225588` | `hs_v2_date_entered_1158225588` |
| Capital Review | `1322133851` | `hs_v2_date_entered_1322133851` |
| LOI Issued | `1158225589` | `hs_v2_date_entered_1158225589` |
| Document Gathering | `1158225591` | `hs_v2_date_entered_1158225591` |
| Underwriting | `1158225592` | `hs_v2_date_entered_1158225592` |
| Clear to Close | `1319909426` | `hs_v2_date_entered_1319909426` |
| Funded - Active | `1319909427` | |
| Funded - Closed | `1158225593` | |
| Lost/Dead | `1158225664` | |
| HOLD | `1387982883` | |

Other pipelines (Credit Capital Partner, Equity Capital Partner, Credit Referral Partners)
are **not** builder sourcing and are excluded from every sourcing metric.

"Delivered to the Capital Team" = a deal whose `hs_v2_date_entered_1322133851` falls in the
period, regardless of where it is now. "Submission" = entered New Submission in the period.

## Comparable deals query (Outreach Prep; saved under `runs/<date>/comparables/raw/`)

Deal properties that exist: `number_of_lots`, `number_of_units`, `product_name` (Requested
Product Type), `product_category`, `collateral_type` (Finished Lots / Entitled Land /
Finished Homes), `property_type`, `market`, `city`, `state`, `zip_code`, `amount`,
`date_term_sheet_approved` (LOI Sent Date), `former_deal_stage`, and `hs_v2_date_entered_<stageid>`
per stage. `number_of_lots` is mostly blank (the script falls back to `number_of_units`).
Not present: a metro code (use the `_HOU`, `_CLT`, `_ATL`, `_RDU`, `_AUS` suffix of `dealname`
and `market`) and a lender-side deal type. A deal's associated companies include the lender,
so rows repeat per company; the script de-duplicates by deal id. Stage HOLD is `1387982883`.

```
-- pull 1: every deal that entered LOI Issued (134 rows, 76 deals on 2026-11-28)
SELECT hs_object_id, dealname, dealstage, amount, number_of_lots, number_of_units, product_name,
 product_category, collateral_type, property_type, market, city, state, zip_code,
 date_term_sheet_approved, hs_v2_date_entered_1158225588, hs_v2_date_entered_1322133851,
 hs_v2_date_entered_1158225589, hs_v2_date_entered_1158225591, hs_v2_date_entered_1158225592,
 hs_v2_date_entered_1319909426, hs_v2_date_entered_1319909427, hs_v2_date_entered_1158225593,
 hs_v2_date_entered_1158225664, former_deal_stage, COMPANY.name, COMPANY.city, COMPANY.state
FROM DEAL WHERE pipeline = '791216433' AND hs_v2_date_entered_1158225589 IS NOT NULL
-- pull 2: deals with a later stage but no LOI date (5 deals on 2026-11-28); same columns,
-- WHERE pipeline = '791216433' AND hs_v2_date_entered_1158225589 IS NULL
--   AND hs_v2_date_entered_1158225591 IS NOT NULL
```

## Owners

| Person | hubspot_owner_id |
|---|---|
| Ryan Stroker | 522778524 |
| Michael Lipman (Mike) | 81820750 |
| Ben Conte | 404745642 |
| Ron Kolias | 552148675 |
| Gavin O'Hara | 80449183 |
| Keenan Meyer | 95560318 |
| Justin Martina | 98062500 |

## Activities (touches and replies)

Calls, emails and meetings are their own object types (confirmed 2026-11-27, see
`reference/scoreboard-queries.md` for working queries): **`CALL`** (0-48: `hs_call_direction`,
`hs_call_status`, `hs_call_disposition`, `hs_timestamp`, `hubspot_owner_id`), **`EMAIL`**
(0-49, routed through ENGAGEMENT: `hs_email_direction` INCOMING_EMAIL / EMAIL /
FORWARDED_EMAIL, `hs_email_status`, `hs_timestamp`), **`MEETING_EVENT`** (0-47; there is no
plain `MEETING`; `hs_meeting_outcome` is blank on every meeting seen).

Call dispositions (`hs_call_disposition` ids): Connected `f240bbac-87c9-4f6e-bf70-924b57d47db7`,
Verified Contact `734d1a5e-3aee-47cf-97fc-d5abbaafb056`, Left voicemail
`b2cf5968-551e-4856-9783-52b3da59a7d0`, No answer `73a0d17f-1163-4015-bdd5-ec830791da20`,
Texted `96643d3f-e3ca-4ffb-803f-adbbfe5731fb`, Voice message confirmed `04cf9847-df73-4de3-9ba0-5162918c2ed2`,
Wrong number `17b47fee-58de-441e-a44c-c6300d46f273`, Left live message `a4c4c377-d246-4b32-a13b-75a56a4cd0ff`, Busy `9d9162e7-6cf3-4944-bf63-4dff82258764`, Number not in service `a6e08046-02cf-4fff-9dbe-a1c93c8a2b68` (both read 2026-12-14; not connected).
The one map in code is `scripts/pull_history.py` DISP; a new id fails the Rough activity pull's schema until added to both.

**Scripted pulls (systems plan step 4, 2026-12-09).** Pulled files are built by script and validated against
`schemas/pulls/<file>.json` (`scripts/pulls.py`): `lead-hubspot.json` (`scripts/pull_lead_hubspot.py`) and
`rough-activity-hubspot.csv` (`scripts/pull_rough_activity.py`). Query shapes that work: a plain COMPANY select returns
one JSON record per company with internal values and leaves out empty properties; a grouped query returns a Dataset TSV
with values as 'Label (internal)' and the groups as a cross product (rows with count 0), so ids x values must stay under
500; `COMPANY.name IN (...)` matches case-insensitively and can be OR-ed with `COMPANY.hs_object_id IN (...)`.

Engaged date: use `hs_v2_date_entered_salesqualifiedlead` (system, complete). The custom
`engaged_date`, `sourcing_pipeline_outreach_attempted_date` and `first_contacted_date` are
stale (latest outreach-attempted date: Michael 2026-08-06, Ben 2026-11-04, while both emailed
new builders weekly since): never use them for recency; the Call List's "outreach attempted"
must come from logged activity.

SQL quirks: use `COUNT(*)`; `COUNT(*)` returns a sum of ids. At most 2 GROUP BY
dimensions (a third is silently dropped). `ORDER BY <aggregate>` is ignored; no HAVING.
Results cap at 500 rows ("Showing N of M"). `COMPANY.*` / `CONTACT.*` columns fan out (one
email per associated contact and company), so take counts from queries with no association
columns and dedupe row pulls on (activity id, company id).

- **Touch** = outbound call logged, or outbound email sent (status not bounced).
- **Reply** = incoming email, or a call with a connected disposition.
Texts are not logged yet: say "not logged" rather than zero.

## Query sketches (verify names first)

```sql
-- deals that reached Capital Review this month
SELECT hs_object_id, dealname, hubspot_owner_id, hs_v2_date_entered_1322133851
FROM DEAL WHERE pipeline = '791216433' AND hs_v2_date_entered_1322133851 >= '2026-11-01'

-- Engaged builders by owner
SELECT hubspot_owner_id, COUNT(*) FROM COMPANY
WHERE lifecyclestage = 'salesqualifiedlead' GROUP BY hubspot_owner_id

-- companies with an open builder deal (existence check)
SELECT hs_object_id, name FROM COMPANY WHERE associations.DEAL IS NOT NULL
```
