# Mortgage data for the builder sheet: what must be true

For Keenan, from Ryan. 2026-12-01.

## Summary

- **You own the mortgage data.** For every project on the sheet: what loans are on it. How you find them is yours to decide.
- **Why you:** a loan often sits under a different name than the builder on the sheet. That is the Parent-Builder mapping you are already building.
- **This page says what must be true for it to be complete.** It does not say how to do it.

## What must be true for it to be complete

| # | It is complete when | Why it matters |
|---|---|---|
| 1 | **Every project on the sheet has an answer**, joined by `site_code` + `builder`: loans found, none found, or could not be checked. | A blank cannot be told apart from "no loan" |
| 2 | **The answer covers every name the loan could be under**: the builder, its project LLCs and sister companies, and whoever holds title to the lots. The names checked are listed. | This is the multiple-names problem; it is where the checks miss today |
| 3 | **Each loan is tied to this project's own lots or land**, or says it cannot be placed. | A loan on another project is not this project's financing |
| 4 | **Where it can be known, each loan says what it is for**: construction, lot or land, development, or a bank line. We are not sure the records carry this. If they do not, the answer says "type not on record" and gives what does point to it (amount against lot price, timing against the land purchase, the lender). | Our rule turns on construction loans; if type cannot be known, we need to hear that and change the rule |
| 5 | **Each loan says whether it is still open.** | A repaid loan is history |
| 6 | **Each loan names the lender, the date and the amount.** | The rep's one line of intel |
| 7 | **The answer says how many of the project's lots the loans cover.** | The three-quarters rule needs the count |
| 8 | **Every answer says how sure it is, and what would settle an unsure one.** | Unsure is flagged for the rep, never hidden |
| 9 | **"None found" says what was looked at.** A county or project that cannot be checked is marked as such, not as clear. | "No loan" is a floor, not proof: most tract loans carry no street address, and large builders borrow off the record |
| 10 | **Every answer carries its source and the date it was checked**, and it stays current as new filings arrive. | A project is called inside a 90-day window; a stale answer misses it |
| 11 | **Plans count as much as plats.** A builder with a filed plan gets the same answer. | We also look for builders who need development money |

## Cases a complete answer gets right

These are real rows where today's check fell short. They work as a test set.

| Case | Row | What a complete answer shows |
|---|---|---|
| The loan is under the buyer's name, not the name on the sheet | RiverWILD, Sommerset Pond (Johnston): sheet entity Strickland Hinton LLC sold the land; a $2.0M loan sits under RiverWILD Homes LLC | The loan, under the right name |
| No company matches the builder's name | JR Homes, McKee Road Subdivision (Mecklenburg) | The legal name and its loans, or "could not be checked" with the reason |
| A plan with no map point, address or parcel | Ben Stout and Weaver Homes (Harnett), America Intownhomes (Harris) | Whether a same-county loan is on this site or not |
| Many loans on one plat, kind not stated | Stonemanor, Sur (Harris): 8 Transamerica loans on a 9-lot plat, read as lot loans at 0.75 | Kind, and the number of distinct lots covered |
| A loan on the site by a borrower we did not know to look for | Triple A (Chatham), Newmark (Montgomery) | Any loan on the lots, whoever borrowed |
| A county with no mortgage records | Wake: 13 builders on the list | "No data", until coverage exists or we know it cannot be had |

Until a county has data, its builders stay on the reps' lists, flagged "no mortgage data".
