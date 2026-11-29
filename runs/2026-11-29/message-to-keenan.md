# Draft: Ryan to Keenan (2026-11-29, not sent)

Detail behind every line: `research/keenan-asks-2026-11-29.md` (attach it).

---

**Subject:** Your sheet + the sourcing agents: what would help most

Keenan,

The sourcing agents run off your sheet every morning now. It works. Here's what would make it a lot better, top first.

**1. A validation agent.** Before a row hits the sheet: confirm the builder against the county record (applicant, owner or permit holder), confirm it's single-family buildable land, say which date is on the row, and tag each fact with its source and how sure it is.
- Example: the three Houston plans under Robuck Homes (Midline Sec 14 and two others) look like Brookfield's. The planning commission agenda names Brookfield; Robuck has no Texas company.
- Cheap test: the row's county isn't one of the builder's own markets on the Builders tab. That flags 30 rows across 13 builders.

**2. Plat dates (following up on Friday).** 119 of 300 platted rows have no date. Cabarrus, Gaston, Mecklenburg and Johnston are all or nearly all blank; Harris and Montgomery about half. Can you load the plat index for those counties, and tell me why Harris and Montgomery are half?

**3. Who filed the Robuck Houston plans?** P-48201-00253, -00259, -00202. Robuck ranks #3 on one of them, so this one matters now.

Then, when you can:
- Plat recorded date and the builder's first lot deed date, side by side.
- Plan approval date (rows carry the first filing date today).
- Bond date and plat date split (today it's one "Bonding / platting lots" step).
- Loan per project: lender, date, amount.
- Homes sold by year (2024, 2025, 2026).
- Your land-use code mapping. 88 parcels read commercial, common area or road, though the definitions say those are out (Williamson C7 is greenbelt, 24 parcels).

Quick cleanups:
- Re-stage Chapel Run, Magnolia Springs, The Village Sd, Reynolds Landing. They look past "no homes started".
- NEW HOME INC LLC and New Home Inc are one builder.
- 9 project builders are missing from the Builders tab.
- Excluded builders have no project rows, so the exclusion never fires.
- Suwanee Preserve: plat date vs a Feb 2026 lot loan on 17 of 21 lots. Which is right?
- Plat grantor name per site would let us find the loan entities for Robuck, Stoneworks and City Choice.

Last one: who refreshes the sheet, and how often? A daily new-filings feed is the dream.

Attached is the full list with what we already checked ourselves, so you can confirm or correct instead of starting from zero.

Thanks,
Ryan

---

## Check
- Every number is from `research/keenan-asks-2026-11-29.md`, `NOTES-for-build.md` or `CLAUDE.md` (Open items).
- Conflict to know about: the asks file says both "121 of 158" platted no-homes rows and "119 of 300" platted rows on the ranking are undated; CLAUDE.md says 87 of 115 in Houston + Charlotte. Different bases, all from 2026-11-28/29. The draft uses 119 of 300 (the ranking, newest).
- Left out on purpose (in the attachment): permits fewer than sales (minor).
