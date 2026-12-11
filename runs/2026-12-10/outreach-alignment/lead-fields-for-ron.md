# Lead fields for Ron: one Lead = one project (expert panel applied, Dec 11)

Draft 2026-12-10 for Ryan to send. Checked in HubSpot today: the Lead object has **no custom fields yet**. The deal
already has Number of Lots, Street, City, State, Zip Code and Market, so the Lead uses the **same internal names**
and a workflow can copy them to the deal at New Submission.

Ask: create these as Lead properties in a group "Project". MVP = the 16 marked yes, needed for today's test lead.
Full list with examples: `lead-fields-for-ron.csv`.

| Group | Field (internal name) | Type | MVP | On the deal today |
|---|---|---|---|---|
| Identity | AO project key (`ao_project_key`) | text, unique | yes | add |
| Identity | Project name (`project_name`) | text | yes | add |
| Identity | Site code (`site_code`) | text | yes | add |
| Identity | Parcel APN (`parcel_apn`) | text | yes | add |
| Location | Street (`street`) | text | yes | exists |
| Location | City (`city`) | text | yes | exists |
| Location | County (`county`) | text | yes | add |
| Location | State (`state`) | text | yes | exists |
| Location | Zip code (`zip_code`) | text | | exists |
| Location | Market (`market`) | dropdown, deal's options | yes | exists |
| Location | Latitude, Longitude | number | | add |
| Project | Number of lots (`number_of_lots`) | number | yes | exists |
| Project | Acres (`acres`) | number | | add |
| Project | Project type (`project_type`) | dropdown: Finished lots / Land development / Builder land | yes | add |
| Project | Project stage (`project_stage`) | dropdown | | add |
| Project | Homes permitted (`homes_permitted`) | number | | add |
| Signal | Signal type (`signal_type`) | dropdown: Plat recorded / Plan filed / Plan approved / Lot purchase deed / Loan paid off | yes | add |
| Signal | Signal date (`signal_date`) | date | yes | add |
| Signal | Signal source (`signal_source`) | text | yes | add |
| Qualification | Loan check at Pool (`loan_check`) | dropdown: CLEAR / NO ADDRESS / NO DATA / LOAN INTEL / UNCLEAR / LOAN IN PLACE | yes | add |
| Qualification | Parcel owner match (`parcel_owner_match`) | dropdown: Pass / Unknown / Fail | | add |
| Qualification | Pool date (`pool_date`): the day it entered the Allocation Pool | date | yes | add |
| Qualification | Pooled by (`pooled_by`) | dropdown: Auto / Ryan | | add |
| Loop | Loop arm (`loop_arm`) | dropdown: Loop / Control | | add |
| Later | Plat party (`plat_party`) | dropdown: Builder / Developer | | add |
| Later | Financing note (`financing_note`) | text: lender + loan kind | | add |

**Built-in Lead fields we use as-is:** Lead Name (naming rule to decide tomorrow), Lead Owner (blank in the Pool; the rep once Ryan assigns it), Lead Type
(New business; Re-attempting for a builder's repeat project), Lead stage.

**Two changes to built-in fields:**
- Disqualification Reason: add Already financed, Not their project, Not a builder, Too late (building), No capital need, Wrong contact, No response.
- No phone or email on the Lead: they stay on the contact.
