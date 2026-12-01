# Handoff to Keenan: the mortgage data (draft for Ryan, 2026-12-01, revised)

Status: draft. Ryan sends it or walks Keenan through it; no agent contacts Keenan.

## Bottom line

- **You own the mortgage data.** For every project on the sheet: what loans are on it. How you find them is yours to decide.
- **Why you:** a loan often sits under a different name than the builder on the sheet. That is the Parent-Builder mapping you are already building.
- **This page says what must be true for it to be complete.** It does not say how to do it.

Ryan, 2026-12-01: "the mortage check needs it's own system that Keenan needs to implement / create. there are often multiple names
or entities for which a loan might be outstanding, as a result, this is a more complex routine that needs to be set and optimized.
Keenan is also working on the Parent-Builder mapping so this needs to be handed off to him"

Ryan, 2026-12-01: "I dont want to be prescriptive to keenan about how he's going to check the loans - I want to tell him "what must
be true" in order for it to be complete ... Ineed him to own the data - how he checks the for a loan I up to him."

## What the reps use it for

- **Who to call.** A project whose construction money is already in place is not a call. Ryan's rule: a project comes off the list only when open construction loans on its own lots cover three quarters or more of the lots.
- **What to say.** Any other loan (lot, land, development, a bank line) keeps the builder on the list and gives the rep one line: who funds them today and how.

## What must be true for it to be complete

| # | It is complete when | Why it matters |
|---|---|---|
| 1 | **Every project on the sheet has an answer**, joined by `site_code` + `builder`: loans found, none found, or could not be checked. | A blank cannot be told apart from "no loan" |
| 2 | **The answer covers every name the loan could be under**: the builder, its project LLCs and sister companies, and whoever holds title to the lots. The names checked are listed. | This is the multiple-names problem; it is where the checks miss today |
| 3 | **Each loan is tied to this project's own lots**, not just to the builder or the county. If it cannot be placed, it says so. | A loan on another project is not this project's financing |
| 4 | **Each loan says what kind it is**: construction, lot or land, development, or a bank line. | Only construction loans take a project off the list |
| 5 | **Each loan says whether it is still open.** | A repaid loan is history |
| 6 | **Each loan names the lender, the date and the amount.** | The rep's one line of intel |
| 7 | **The answer says how many of the project's lots the loans cover.** | The three-quarters rule needs the count |
| 8 | **Every answer says how sure it is, and what would settle an unsure one.** | Unsure is flagged for the rep, never hidden |
| 9 | **"None found" says what was looked at.** A county or project that cannot be checked is marked as such, not as clear. | "No loan" is a floor, not proof (research findings L7, L8) |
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

Until a county has data, its builders stay eligible and are flagged "no mortgage data" (Ryan, 2026-12-01).

## What has worked for us (for reference, not a requirement)

- We have had success with Elementix. It is one way, not the way.
- How we used it: match the builder's entity; count and read its mortgages since the filing date; look for mortgages and deeds around the site's map point or at its address; repeat for sister companies.
- On the 12 builders checked on 2026-12-01: 8 cleared, 4 unsure, 0 dropped; about 6 lookups a builder.
- Where it fell short is the table above.
- Our steps in full, if useful: `.claude/agents/builder-prioritization.md`, step 4. Results on file: `runs/2026-12-01/decisions-loan.csv` (82 rows).
- Research behind the rule: `research/FINDINGS.md`, L1 to L12.

## Until your data exists

The agents keep their own check as a stopgap, only for builders whose project is in its call window. Every result is marked provisional (Ryan, 2026-12-01).

## Open for Ryan

- Whether this also covers the standing ask for a per-project loan column on the sheet (`CLAUDE.md`, Open items).
