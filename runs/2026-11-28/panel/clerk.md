# Panel review: the county / state filings administrator (simulated)

Seat: 30+ years in registers of deeds, county clerks, planning departments, permit offices and
Secretary of State business filings (NC, TX, GA, SC). I read the files named in the brief and nothing else.
Statutes and local practice below are from memory: each one marked "verify" must be checked in the
specific jurisdiction before a rule is changed. No connector was called.

### Place 1: Stage from county records
- Challenges
  - A recorded final plat is not "roads and utilities in". In NC and many TX jurisdictions a final plat can be
    approved and recorded against a bond or other surety (verify per county) while the improvements are unbuilt.
    The sheet admits "paper and finished lots are not told apart", yet `stage_need` plat = 1.0 reads it as "construction loan now". For a bonded plat the next capital need is development money.
  - The real finished-lot dates are not collected: street/utility acceptance, bond reduction or release,
    certificate of completion, NCDOT/county road acceptance. All are public. A permit office will not issue
    vertical permits until they happen, so they are the better clock than the plat recording date.
  - In Texas, unincorporated counties (Harris, Montgomery, Fort Bend, Brazoria outside city limits) generally issue no
    residential building permits (verify). `homes_permitted` is structurally empty there, so "Building homes under
    half permitted" and "no homes started = no permit or sale" cannot be applied to Houston as written. A spec house
    under construction shows nothing until the first closed sale, often 6 to 9 months on. The same is true in York/Union/Chatham/Franklin.
  - "Undated" is an ingest artifact, not a missing public record. Every register records a date and a book/page.
    NC plat book/page numbers run in time order, so an undated plat can be bracketed by its dated neighbours.
    The Mecklenburg Journey Map join "by name is impossible" is wrong: the parcel layer carries map book/page.
  - The undated rows are probably not random. A plat from 2005-2009 whose lots were built from 2016 on is in the sheet
    (lots counted "built or permitted 2016 or later"), and pre-digital indexes are exactly the ones without a date field.
    Zero permits plus an undated plat points to old stock, which fits "11 of 56 pre-2020 plats permitted".
  - `entered_stage_on` = "plat recording date (else first lot deed)" mixes two events. A first lot deed is an acquisition;
    it can precede the plat by years. Also check: approval date vs recording date, corrective or re-recorded plats, replats (new date, same lots).
- Single biggest miss: the system dates the plat, not the date the lots became finished, and treats bonded plats as finished.
- Would change
  - Add `improvements_status` (built / bonded / unknown) from the bond or acceptance record; settle with 20 plats pulled per county, comparing plat date to acceptance date.
  - Fill undated NC plats from map book/page ordering; settle by back-testing on dated plats (error in days).

### Place 2: The loan screen
- Challenges
  - Instrument type decides what a "loan" means and the screen ignores it. A NC deed of trust securing future advances
    must state a maximum principal (verify G.S. 45-67/68), so the same $20M repeated on every collateral parcel is the cross-collateralised line's ceiling.
    P1 is right that it is not "sized to 3 lots". Its dry run then calls it per-lot. A better reading: those lots are collateral in a bank line, which is Ryan's "ask about the line", neither a drop nor per-lot.
  - A deed of trust describing "Lots 1-3, Plat Book X Page Y" cannot be recorded until the plat exists. A loan recorded on or near the plat date is the first moment the lender could take the lots as collateral, so it is an incumbent lender, not odd timing. P2's 120-day-before rule is arbitrary: an A&D loan on the parent tract (metes-and-bounds description) is typically recorded months or years earlier and usually survives the plat (lienholder joinder on the plat in TX). That is the standard finance of finished lots, and the screen cannot see it (`drop_if_recorded_on_or_after entered_stage_on`).
  - "Recorded the day the land was bought for cash" (Scott Lee) is a contradiction: a deed of trust recorded the same day as the deed is a purchase-money loan, not cash.
  - No release/satisfaction check. NC and GA statutes force cancellation within weeks of payoff (verify), TX is looser, and recording lags payoff. An open-looking loan can be paid; a missing loan can be an unrecorded one. Partial releases per lot count homes closed, and are the cleanest "how many lots are left" signal.
  - Missing instruments that indicate financing: UCC-1 blanket liens (filed at the SOS, never at the county), memoranda of option, seller-carry notes, assignments of declarant rights. Regional banks often lend on a blanket UCC plus a per-house deed of trust at start. "No recorded loan" is weak evidence of "unfinanced".
  - Georgia uses security deeds with intangible tax on face amount (capped), so the amount is meaningful there. Texas is non-disclosure on price. NC shows excise stamps. Check D should be state-specific.
  - Box +/-0.012 deg is ~1.2 to 1.3 km; legal-description (subdivision name, lot, block) and parcel ID match are the clerk's keys. Wake has no vendor data but the Wake Register of Deeds index is public and searchable by name.
- Single biggest miss: the screen never reads what the instrument is (A&D tract DOT, line ceiling, per-lot, purchase-money, memo of option), and the three-check logic substitutes size and timing.
- Would change
  - Classify by instrument and legal description (tract vs lots); settle with 30 hand-pulled DOTs from Garman, McKee, Suwanee.
  - Reject P2 as a drop; make a pre-plat open loan "incumbent lender" intel; test on rep call outcomes.

### Place 3: The balance-sheet exclusion
- Challenges
  - "Mortgages per 100 lots" measures how a builder's lenders record, not who can borrow. A bank revolver secured by UCC leaves nothing in the county index, while a spec builder's per-house DOTs inflate it. Its cutoff is not written anywhere.
  - Borrower name: a deed of trust is indexed under the grantor. If the borrowing LLC is not rolled up (Place 4), a regional builder shows few mortgages "with one of its companies as borrower" and is excluded as balance-sheet. The exclusion then depends on the same roll-up gap it exists to compensate.
  - Cumulative 5,000+ lots "since 2016" is ten years of volume, not run-rate. Use `last_year` and trailing 24 months. A builder with 5,092 lots over a decade and a small current pipeline is out; one with 800 over two years is in.
  - Wake is excluded from the count ("only where we hold mortgage records"): a Wake-heavy builder's ratio is built on a small remainder.
  - 17 builders with 1,000+ lots stay in; that is plausible if they are builder-developers. Newmark and First America may be developer-owners of the plats themselves. Absolute "no exceptions" plus stripping them from the Projects tab means a national's JV or capital-partnered project LLC is never visible.
- Single biggest miss: a filing-volume proxy stands in for financing method, and the proxy fails on name mismatch and county gaps.
- Would change
  - Document the cutoff and show the ratio per excluded builder; settle by checking whether 5 of the 20 "little project debt" builders have recorded DOTs under an unrolled-up LLC.
  - Replace cumulative with trailing-24-month lots; settle by listing excluded builders with no filing since 2024.

### Place 4: Parent roll-ups and LLC matching
- Challenges
  - People named on recorded instruments are not officers: signer, notary, trustee, drafter ("prepared by"), return-to, closing attorney, attorney-in-fact. Rolling up by "officer and signer research" can join unrelated builders through one closing attorney or NC substitute trustee.
  - Entity names are unique only within a state. Across NC/SC/TX/GA the same name is a different entity. The stable key is the state ID (NC SOSID, TX file number, GA control number); name changes by amendment keep it, mergers move assets to the survivor. Does Elementix/the sheet carry it? The system does not say.
  - `hubspot.name_match` strips "homes, group, properties, holdings, partners, development, carolina, houston, custom" so "Carolina Homes", "Houston Custom Homes" or "Parkside Development" vs "Parkside Properties" collapse to an empty or shared core. Core-words-equal at 0.7 invites false matches. The clerk's confirmers are principal office address, manager name, and registered agent, none of which the rule uses. Same fix for LLC vs LP: the Kilimanjaro "LP accepted at 1.0" is a different legal person.
  - Up to three sister LLCs "named for the builder or the project" misses holding entities named for neither (same manager, same address). Project LLCs are often one per section/phase, so a builder may have 15.
  - Status: a project LLC that has filed articles of dissolution/termination or merger, or is administratively dissolved or revoked, means its lots moved. That is a roll-up signal and a "financed elsewhere" signal.
- Single biggest miss: matching uses names alone; no state ID, address, manager or agent confirmation, and no role filter on the people named in instruments.
- Would change
  - Confirm with address + manager + registered agent match, with name only as a candidate; settle on the 60 excluded "parent" rows by hand-checking 25.
  - Add the instrument-role filter (grantor/borrower/manager vs notary/trustee/preparer); settle by counting how many roll-ups hang on one person.

### Place 5: Skip tracing sources (design only)
- Challenges
  - Public records give identity, role and address, almost never phone or email. "Verified phone AND email from two independent public sources" is mostly unreachable; the verified target needs vendor or website data, and it should be said so.
  - Registered agent is a service address (commercial agent, law firm, or the builder's CFO), not a principal. NC organizer is often a paralegal. Rank manager/member > officer > registered agent > organizer, and mark an agent-only hit "likely agent, not decision-maker".
  - What each state shows: TX certificate of formation lists managers; the free officer/manager list is the annual Public Information Report to the Comptroller, not the SOS; SOSDirect is paid. GA lists officers on the annual registration (due Jan-Apr), not members. NC lists company officials. Delaware/Wyoming holding LLCs list nobody. Verify each.
  - Staleness: record the date of the last filed annual report or PIR. A 2019 formation name with no report since is not a verified decision-maker, and a delinquent or revoked status means the person may be gone.
  - Elementix signers and SOS managers are the same filing events re-presented, so "two independent sources" is weak. Independence is real only between a record and a reply, a website, or a call.
  - Browser access to SOS sites may hit paid accounts or bot checks; the agent cannot bypass those, so define the fallback.
- Single biggest miss: the confidence ladder treats Elementix-from-county-documents and SOS filings as independent, and treats agents and organizers as principals.
- Would change
  - Add role precedence and a "last report date" field; settle by running 20 builders and checking how many agent-only hits there are.
  - Split target into "named principal verified" (public) and "phone/email verified" (vendor/website); settle with Ron's tool list.

### Place 6: Recency window and stage timing
- Challenges
  - The plat clock belongs to the subdivider, not the builder. The builder's capital event is its lot takedown, and a builder who buys 15 of 80 lots through options or rolling takedowns has several deeds over 12 to 36 months. The system dates the plat; the better clock is the builder's grantee lot deeds (already in Elementix), and the plat's declarant may not be the builder at all.
  - Plan rows: "first filing" is a submission date, not approval. Resubmittals, withdrawals, denials, expiry and extension of preliminary approvals (NC vested rights; TX Ch. 245; verify) are not in the sheet, so a dead plan looks alive and a revised plan looks "new".
  - Texas plats and plans have a statutory 30-day approve/deny clock (Local Gov't Code 212.009, HB 3167; verify). `plan_review` = "12 to 18 months out" is NC-shaped; in TX review is weeks and the delay sits in construction plans and infrastructure. All timing evidence is Mecklenburg, and Houston scores (0.9 bonding) are borrowed.
  - The permit hazard pools eras: 2020+ plats show 31 of 34 permitted (71% within 6 months), pre-2020 recession-era plats 11 of 56. A fresh plat's relevant hazard is the 71% cohort. The pooled 32% understates how fast a live plat moves, and the "0 of 37 after month 18" is mostly dead stock, not a physical law. 2025-26 plats are right-censored. n=72 across one county.
  - Ingest lag: plat indexes populate days to weeks after recording and Keenan's snapshot is dated; "days since filed" overstates freshness for new rows, so "call now" rows are older than shown.
  - Phased projects: a 60-lot Phase 1 of a 300-lot master plan means the next phase and the master loan are the real conversation. Not on the sheet.
- Single biggest miss: timing is built on pooled Mecklenburg permits from plat date, ignoring who the plat owner is, jurisdiction process and cohort.
- Would change
  - Re-run the hazard separately for 2020+ plats and for builder-owned vs lot-buying builders; settle with the Journey Map's Path column (blank on 103 of 198, so fix that first).
  - Date lot-buyer rows from first grantee lot deed in the plat; settle by comparing both clocks to Ryan's rep outcomes.

## Where my seat's view might be wrong
- I want a legally sufficient reading of each instrument. For a 5-minute call prioritisation a 60% guess is enough, and small regional builders often finance informally (private money, unrecorded equity, handshake lot deals). Over-precision here could cost more than it saves.
- My practice is county-by-county and statute-driven; with 13 plan rows in Houston + Charlotte and 3 to 9 deals per leg, rep call outcomes are better ground truth than any record taxonomy, and my statutes (and their current text) need checking in all five jurisdictions.
- I assume the builder's own LLC is the subject. For a capital-markets intermediary the interesting facts may sit in the developer, the lot seller, or the lender; I may underweight those.
