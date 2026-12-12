# Reconcile first-deal counts (read-only HubSpot, run 2026-12-12; window 2025-05-01..2026-10-31)

Pipeline 791216433. All queries via query_crm_data. Company ids only, no person data.

## Deals
- Q1 `SELECT DATE_TRUNC(createdate,'MONTH'),COUNT(*) FROM DEAL WHERE pipeline='791216433' AND createdate>='2025-05-01' AND createdate<='2026-10-31' GROUP BY ...` -> total 220. By month: Aug-25 1, Sep 46, Oct 19, Nov 17, Dec 12, Jan-26 12, Feb 11, Mar 16, Apr 0, May 1, Jun 28, Jul 14, Aug 27, Sep 8, Oct 8.
- Q2 same on hs_v2_date_entered_1158225588 (New Submission) -> total 163. Aug-25 1, Sep 24, Oct 22, Nov 17, Dec 12, Jan 10, Feb 9, Mar 17, Jun 6, Jul 10, Aug 19, Sep 8, Oct 8.
- Q3 `SELECT COUNT(*) FROM DEAL WHERE pipeline='791216433'` -> 225 (all time). Q4 createdate < 2025-05-01 -> 0. So every deal was created inside the window (or after); no deal predates it. Bulk create dates: 2025-09-09 15:39 and 2026-06-25 15:14 (imports).
- Q5 deals by Homebuilder-tagged associated company (row count can double count a deal with 2 builders): all-time 172; created in window 169; entered New Submission in window 130.
- Q6 by company sub type (all-time deal-company rows): Homebuilder 172, Asset Originator 80, Institutional Investor 38, Land Developer 19, Not a Target 13, Intermediary 7, MF 1, blank 2 (deals also associate to lenders/investors).
- Q7 distinct companies with any deal (all sub-types): 147. Homebuilder-tagged: 96 all-time; 93 with a deal created in window; 76 with a deal entering New Submission in window.
- Repeat deals (Homebuilder rows, createdate): 169 - 93 = 76 repeat; 93 first (company's first deal; none before window).
- Deal owner, created in window (n=220): Hubler 81, Ben 66, Michael 40, Colbertaldo 10, Jeremy King 9, Audley Clarke 4, Max Weaver 3, Gavin 3, Severin Carlson 2, Kyle Beyer 1, Joseph Donovan 1 -> three reps 187, others 33.
- Deal owner, entered New Submission in window (n=163): Hubler 60, Ben 56, Michael 24, others 23 -> three reps 140.
- Deal owner, Homebuilder-linked created in window (n=169): Hubler 67, Ben 60, Michael 26 (=153), others 16.

## The 93 first-deal Homebuilder companies (first deal created in window)
Per-company first dates pulled with IN-lists of the 96 Homebuilder deal companies (MIN incoming email 86 cos, MIN meeting 76, MIN sent email 89, MIN outbound call 54), compared in a script (scratchpad). "Before the deal" = before the company's first deal create date.
- Engaged on record (incoming email or meeting) before first deal: 79 of 93. None: 14.
- Outbound touch (sent email or outbound call, any owner) before first deal: 83. None: 10 (all 10 also have no engagement before the deal).
- Outbound touch before deal but no prior reply/meeting: 4.
- First-ever outbound touch inside window: 45; before 2025-05-01: 41. First-ever reply/meeting before 2025-05-01: 29.
- Caveat: create dates are import dates (Sep 9 2025, Jun 25 2026), so "before the deal" is loose.

## New builders reached (Homebuilder companies)
- Distinct companies sent an email (SENT) in window: 1,556. Distinct with outbound call in window: 344.
- Distinct with sent email before 2025-05-01: 678. With outbound call before: 1,057.
- Distinct with incoming email in window: 432 (not first-ever).
- First-ever outbound in window needs an id-level set difference (500-row cap); not done. Lower bound from email alone: 1,556 - 678 = 878 (before counting calls).

## Not measured
- First deals by owner of first outbound touch (needs id-level rows). Deal owner split above is the only owner split.
- Exact "first ever outbound in window" count and "first replies in window".
