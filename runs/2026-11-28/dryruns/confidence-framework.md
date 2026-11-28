# Which loans take a builder off the list? (decision aid for Ryan, version 2)

Nothing here is applied. Today's official list is unchanged; rules stay at v2026-11-27.8 until you choose.
Version 2 replaces the first draft, rebuilt on the four checks below after the CFO / banker / CEO / filings-officer read. Every loan was re-read in Elementix on 2026-11-28 (`loan-status-a/b/c.csv`).

## The four checks (asked of every loan found near a project)

| Check | Question | Why |
|---|---|---|
| **A. Who** | Is the loan to this builder or its sister LLC? Which lender type: private money, bank, bank line? | Private money is a refinance prospect; a bank line is "ask about the line" (your 2026-11-27 call). |
| **B. Where** | Does the record name this project's lots (address, lot, plat)? Or only sit inside the map box? | Box-only is weak; named lots are strong. |
| **C. Still open** | Is there a satisfaction (repaid) on record? | A repaid loan is not financing. Elementix has no status field: "open" means "no satisfaction found". |
| **D. What kind** | Per-house construction loan, lot or land loan, or bank line / master facility? | Only a construction loan finances the build, which is our product. |

## The one decision: which loan kinds count as "financed"?

A builder comes off the list when the loans that pass A, B and C are of a kind you count, AND they cover 75% or more of the lots (your existing rule). Everything else ranks with a flag telling the rep what we found.

| Option | Counts as financed | Removes today |
|---|---|---|
| **1. Construction only (recommended)** | open per-house construction loans (and construction bundles) | Kinger only |
| **2. Construction + lot loans** | the above plus open lot or land loans | Kinger, GFO Home, Suwanee Preserve |
| **3. Any recorded loan (roughly what ran today)** | construction, lot, land and bank lines | Kinger, GFO, McKee, Garman, Scott Lee (plus America Intownhomes and Brookline, which sit outside today's ranked list) |

Why option 1: a lot loan funds the land, not the house; a bank line is a talking point, not proof the project is funded. Removing a builder that still needs capital is the expensive mistake; keeping a financed one costs a call and teaches us the lender.

## What we found, row by row

| Builder (market) | A: who | B: where | C: open? | D: kind | Lots covered | Option 1 | Option 2 | Today |
|---|---|---|---|---|---|---|---|---|
| Kinger (Charlotte) | builder; private money (Lima One, Renovo, Builders Capital) + mortgage banker | named lots | 22 of 24 open | per-house construction + bundles | 31 of 35 | **removed** | removed | removed |
| GFO Home (Austin) | builder; bank (Prosperity) | named, incl. site address | open (recorded 2026-10-16) | **lot loans** (bought the lots the same day) | 10 of 11 | **rank #2**, flagged | removed | removed |
| Suwanee Preserve (Atlanta) | builder; lender type blank | named, 17 lots | $2.1M open (matures 2029); 4 construction loans repaid | **lot loan**, recorded before the plat | 17 of 21 | Next up #4, flagged | removed | Next up #1, flagged |
| McKee (Raleigh) | builder; bank | named single lots | open | **bank line** ($20M repeated per lot) | 1 to 7 of 20 | Next up #3, flagged | Next up #2 | removed |
| Garman (Raleigh) | builder; bank | named street, 3 lots | open | **unsure** ($20M on 3 lots: line or error) | 3 of 30 | **rank #3**, flagged | rank #2 | removed |
| Scott Lee (Raleigh) | builder; bank | one address | open; 12-month term matured 2026-05-15, no satisfaction | land or lot loan (unsure) | 1 of 12 | Next up #23 | Next up #21 | removed |
| Homes by Dickerson (Raleigh) | builder; bank (Regions) | one address, other street | open | **bank line** ($40M on 126 loans) | 1 of 10 | rank #14, flagged | rank #13 | rank #12, flagged |
| Brookline (Charlotte), America Intownhomes (Houston) | builder; bank | named / box-only | open | bank line / land, unsure | 1 to 3 lots named | kept, flagged | kept, flagged | removed |

Brookline (unverified stage) and America Intownhomes (stale) are outside today's ranked list, so they change nothing today. Hopper's 2022 York plat and BHD Homes are stale filings and were not re-read.

## Caveats the checks surfaced

- **Elementix has no loan-status field** and no maturity on most loans. "Open" means "no satisfaction recorded". Suwanee's four repaid HomeTrust loans show what a repaid loan looks like (satisfaction dates 2026-05 to 2026-09).
- **A recorded $20M to $40M is a bank line**, not a loan sized to the lots. Dickerson shows the same $40M on 126 Regions loans in four counties.
- **Where the box fails:** GFO's lots are geocoded 0.04 degrees from the site, Kinger's loans carry no coordinates, Dickerson's loan was found only by address. B should be judged by named lots, not the box.
- **Scott Lee's loan is past its 12-month maturity with no repayment recorded:** a refinance conversation, per the banker.
- Lender type is blank for Suwanee's $2.1M loan.

## Files

Dry runs on today's inputs: `dryruns/confidence-option1/`, `dryruns/confidence-option2/` (same format as `call-list.md`; the dry runs do not carry the "bank line: ask about the line" flag text).
