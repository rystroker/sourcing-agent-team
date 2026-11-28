# When do we remove a builder because of a bank loan? (decision aid for Ryan)

Nothing here is applied. Today's official list is unchanged. Rules stay at v2026-11-27.8 until you choose.

## The question

A builder comes off the Call List when we are sure its project already has a loan. Being wrong costs different amounts:

| If we are wrong | What it costs |
|---|---|
| We **remove** a builder that still needs capital | The builder is never called. A lost deal we cannot see. |
| We **keep** a builder that is already financed | One rep call, and the rep learns who the lender is. |

Removing is the expensive mistake, so the bar to remove should be higher than the bar to keep.

## Two dials

**Dial 1: how sure are we the loan is on THIS project?** Four yes/no checks, each from a record we looked at:

| Check | Yes means |
|---|---|
| A. Borrower | The loan is to this builder or its sister LLC |
| B. Place | The loan sits on this project's own lots (address, street or site box) |
| C. Timing | Recorded after the filing, and not the same-day cash land purchase |
| D. Size | The amount fits the lots it covers (not a $20M ceiling repeated on every lot) |

Checks passed: 4 = certain, 3 = probable, 2 or less = a lead for the rep, not proof.

**Dial 2: how much of the project does it finance?** Share of the lots covered. Today's rule: 75% or more (your 2026-11-27 call: loans on a few lots are rep intel, "building one loan at a time").

A builder is removed only when **both** dials pass. Everything else ranks with a flag.

## Where the cutoff could sit

| Option | Remove when | Today's effect |
|---|---|---|
| **1. Strict** | 4 of 4 checks and 75%+ of lots | Removes 3: GFO Home, Kinger, Brookline. Garman, McKee, Scott Lee, America Intownhomes return. |
| **2. Middle (recommended)** | 3 or 4 of 4 checks and 75%+ of lots | Removes 4: GFO Home, Kinger, Brookline, Suwanee Preserve. Same four return as in option 1. |
| **3. Loose (what ran today)** | any loan we judged project-level | Removed 9, including Garman, McKee, Scott Lee on 2 or 3 checks and 8% to 35% of lots. |

Options 1 and 2 differ on one row today (Suwanee Preserve). Both fix the three drops you were asked about.

## The rows that decide it

| Builder (market) | A | B | C | D | Checks | Lots covered | Removed today? | Option 1 | Option 2 |
|---|---|---|---|---|---|---|---|---|---|
| GFO Home (Austin) | yes | yes | yes | yes | 4 | 10 of 11 | yes | removed | removed |
| Kinger (Charlotte) | yes | yes | yes | yes | 4 | 31 of 35 | yes | removed | removed |
| Brookline (Charlotte) | yes | yes | yes | yes | 4 | whole tract (39) | yes | removed | removed |
| Suwanee Preserve (Atlanta) | yes | yes | **no**: loan is 10 weeks before the plat | yes | 3 | 17 of 21 | no (Next up #1, unsure) | Next up #3, flagged | **removed** |
| McKee (Raleigh) | yes | yes | yes | **no**: $20M repeats per lot | 3 | 7 of 20 | yes | rank #14, flagged | rank #14, flagged |
| Garman (Raleigh) | yes | yes | **no**: filing-day loan | **no**: $20M repeats | 2 | 3 of 30 | yes | **rank #2**, flagged | **rank #2**, flagged |
| Scott Lee (Raleigh) | yes | yes | **no**: land-purchase day | **no**: $2.7M vs a $560k lot | 2 | 1 of 12 | yes | Next up #13, flagged | Next up #12, flagged |
| Homes by Dickerson (Raleigh) | yes | yes | yes | **no**: $40M on one lot | 3 | 1 of 10 | no (rank #12, unsure) | rank #13, flagged | rank #13, flagged |
| America Intownhomes (Houston) | yes | yes | yes | not on record | 3 | 1 lot | yes | Next up #21 | Next up #20 |

Two more removed rows, BHD Homes and Hopper's 2022 York plat, are stale filings (outside 24 months) and sit at the bottom either way: no effect on today's list.

## What I recommend and why

**Option 2.** It removes only builders where we found the loan on the project, covering most of its lots. It follows your two earlier calls (*A loan match is a confidence, not binary*; *Per-lot loans are intel, not a drop*). The cost: Garman at #2 may turn out to be financed; the rep finds out in one call and reports the lender.

## Files

Dry runs of options 1 and 2 on today's inputs: `dryruns/confidence-opt1/`, `dryruns/confidence-opt2/` (same format as `call-list.md`). Scores come from `decisions-loan.csv` reasons; where a check is judged (Garman's "ceiling", America's "size not on record") the reason text is there to read.
