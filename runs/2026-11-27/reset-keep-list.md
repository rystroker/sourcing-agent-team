# Reset keep list: builders each rep keeps under the 90-day rule

Run date 2026-11-27. Rule (Ryan, 2026-11-27): a rep keeps a builder only if they connected with it in the last 90 days
(since 2026-08-29). Connected = the builder replied to the rep, or the rep logged a call where they spoke. Everything else
the rep owns comes back to the manager. Nothing has been changed in HubSpot; this is the list for Ryan to review and for Ron to act on.

Population: HubSpot companies tagged Homebuilder that the rep owns. Dates are the builder's latest reply to that rep (UTC date).

## Ben Conte keeps 24 of 839 (815 come back)

| Builder | Last reply | HubSpot company id |
|---|---|---|
| New Peak Construction | 2026-11-25 | 50631438935 |
| Better Path Homes | 2026-11-25 | 39089794081 |
| Dalamar Homes | 2026-11-25 | 22831272813 |
| Jackson Becker Communities | 2026-11-24 | 21134974356 |
| L&L Construction Group | 2026-11-24 | 59071986784 |
| Nova Casa | 2026-11-24 | 60516665646 |
| Riverway Homes | 2026-11-23 | 36311530405 |
| Harpeth Valley Homes | 2026-11-23 | 25107117655 |
| Cotter Properties and Development, LLC | 2026-11-18 | 30306322500 |
| Stoneworks Building Group | 2026-11-16 | 21468796524 |
| Slate Building Group LLC | 2026-11-09 | 56243294524 |
| Southern Impression Homes | 2026-11-05 | 35907423085 |
| Landmark 24 Homes | 2026-11-04 | 54596537861 |
| DLP Capital | 2026-11-04 | 59033800810 |
| LND Homes | 2026-10-23 | 54150679342 |
| Royster Commercial Real Estate | 2026-10-22 | 28279916299 |
| Beauxwright | 2026-10-12 | 21136363804 |
| Benjamin Stout Construction | 2026-09-16 | 29284564405 |
| JSJ Builders | 2026-09-14 | 29214346911 |
| Classica Homes | 2026-09-14 | 56025948970 |
| Estridge Homes | 2026-09-14 | 34488274744 |
| Third Lake Development | 2026-09-08 | 34939675561 |
| Value Build Homes | 2026-09-03 | 53392422028 |
| Itani Development (exception: kept while its two deals are at Clear to Close; Ryan, 2026-11-27) | 2025-03-28 | 31573496140 |

Ben logged no call marked Connected on his own builders in the window, so calls add no one.

## Michael Lipman keeps 15 of 756 (741 come back)

| Builder | Last reply | HubSpot company id |
|---|---|---|
| Executive Construction Homes | 2026-11-26 | 53509263397 |
| Google (tagged Homebuilder; not a builder) | 2026-11-25 | 19109070614 |
| Roofstock (tagged Homebuilder; not a builder) | 2026-11-24 | 9127659191 |
| Edgehill Real Estate Capital | 2026-11-04 | 34478689710 |
| Saussy Burbank | 2026-11-04 | 22270950982 |
| Material Capital Partners | 2026-11-03 | 20621951355 |
| Sutton Capital LLC | 2026-11-02 | 29955999753 |
| Spyre Homes | 2026-10-15 | 58504815397 |
| Flintrock Builders (also a spoken call, 2026-09-21) | 2026-10-07 | 31379989834 |
| Tresidio Homes | 2026-10-06 | 56632046600 |
| Onyx+East | 2026-10-05 | 19206407948 |
| Moda Homes | 2026-09-29 | 20622669075 |
| Pacific Lifestyle Homes | 2026-09-23 | 35668576055 |
| Castlerock Communities | 2026-09-21 | 33065207908 |
| LGI Homes | 2026-09-03 | 17682205445 |

## Christopher Hubler (departed): all 354 come back

His 87 builders that have engaged and his 30 with deals need a named new rep. Not listed here.

## Notes

- For Ron: Google and Roofstock carry the Homebuilder tag and are not builders.
- Open deals: see the next section.
- Queries: `SELECT COMPANY.name, COMPANY.hs_object_id, MAX(hs_timestamp) FROM EMAIL WHERE hs_email_direction = 'INCOMING_EMAIL'
  AND hubspot_owner_id = '{REP}' AND COMPANY.hubspot_owner_id = '{REP}' AND COMPANY.company_sub_type = 'Homebuilder'
  AND hs_timestamp >= '2026-08-29' GROUP BY COMPANY.name, COMPANY.hs_object_id`; calls as in `builder-assignment-strategy.md`.

## Builders with an open deal and no connection in 90 days (checked 2026-11-27)

Ryan: "it doesn't make sense that there's a deal a no connection within the past 90 days." Of the 18 Homebuilder-tagged
builders Ben and Mike own that have an open deal in the Builder Deal Pipeline, 9 are on the keep lists and 9 are not.
What is behind each of the 9 (11 deals):

| Builder (owner) | Deal and stage | What HubSpot shows | Why there is no connection on record |
|---|---|---|---|
| Itani Development (Ben) | 2 deals, Clear to Close since 2026-11-16 | 9 replies and 8 sent emails on each deal since 26 Oct, all with the lender, i Fund Cities. Builder's own last reply: 2025-03-28 | The deal is being worked through the lender; nothing with the builder is logged |
| Watermark (Ben) | HOLD since 2026-06-25; deal owner Daniele Colbertaldo | Builder replied on 2026-09-04, to Daniele | Connected, but with the deal owner, not the company owner |
| Stiles Development (Ben) | Submitted 2026-08-27, HOLD since 2026-10-15 | No email, call or meeting has ever been logged with the builder's contact | Never logged |
| Skanda Developers (Ben) | Submitted 2026-09-28, HOLD since 2026-11-16 | No email, call or meeting has ever been logged with the builder's contact | Never logged |
| Kristopher Homes (Ben) | HOLD since 2026-10-06 | Last reply 2026-05-11 | Parked deal |
| Owais Developments (Ben) | HOLD since 2026-06-30 | Last reply 2026-06-03 | Parked deal |
| Oak and Willow Builders (Ben) | HOLD since 2026-06-30 (submitted Oct 2025) | Last reply 2025-11-20; last spoken call 2026-02-18; voicemail 2026-09-01 | Parked deal |
| HDI (Mike) | 2 deals, HOLD since late June 2026 | Last reply 2026-08-26, 93 days ago | Parked deal; three days outside the window |
| Stanley Martin (Ben) | Funded - Active since 2026-07-01; deal owner Chris Hubler | Last reply 2026-07-23; Chris emailed 2026-10-14 | Funded, and handled by Chris, who has left |

Decision (Ryan, 2026-11-27): each of these 11 deals is to be decided or closed, and until then they are treated as not live.
The 9 builders therefore stay off the keep lists and come back at the reset. Two of them have deals that are moving
(Itani at Clear to Close, Stanley Martin funded). Ryan's answer on Itani: keep it with Ben until the two deals close.
Stanley Martin needs a new owner because Chris has left.

So: 7 of the 9 have deals parked on HOLD, which HubSpot counts as open. Only two have a deal that is moving (Itani, Stanley
Martin), and for those the contact is real but sits with the lender or with another person. Two builders had a deal
submitted with no logged contact at all.

Queries: open deals `SELECT hs_object_id, dealname, dealstage, hubspot_owner_id, createdate, notes_last_contacted, COMPANY.name,
COMPANY.hs_object_id, COMPANY.hubspot_owner_id, COMPANY.company_sub_type FROM DEAL WHERE pipeline = '791216433' AND dealstage IN
(<the eight non-closed stage ids, HOLD included>) AND COMPANY.hubspot_owner_id IN (...)`; per company, incoming emails, sent emails,
meetings and calls grouped by `COMPANY.name, hubspot_owner_id` with `MAX(hs_timestamp)`; per deal, emails grouped by
`DEAL.dealname, hs_email_direction` and `DEAL.dealname, COMPANY.name`; deal contacts from `CONTACT WHERE DEAL.hs_object_id IN (...)`.
