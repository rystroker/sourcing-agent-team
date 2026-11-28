# Panel review: regional investment banker seat (SIMULATED, not a real person)

Seat: 30+ years arranging A&D, lot-bank, construction and mezzanine for homebuilders and developers.
Read: brief, `rules/prioritization.json`, `reference/keenan-sheet.md`, `rules/priority-framework.md`,
builder-prioritization step 4, `findings-v2.md`, `undated-plats.md`, `confidence-framework.md`,
`proposals.md`, `definitions.csv`, `skip-tracing.md`. No connector was called. Other panelists not read.

### Place 1: Stage from county records
- **A recorded plat is not "finished lots".** In much of TX and NC a final plat records on a performance bond or letter of credit with
  roads still to be built. The sheet says outright that "paper and finished lots are not told apart", yet `stage_need` plat = 1.0 and the CLAUDE.md
  text ("roads and utilities are in") treat them as one. A lender prices a bonded-not-built plat as an A&D draw, not a construction loan. Check: engineer's
  final-acceptance letter, bond release or reduction, certificate of completion.
- **Who owns the plat decides who needs money.** The Drive journey map has builder-developed on only 6 of 198 Mecklenburg plats (Path blank on 103).
  Most plat owners are developers selling lots to builders, so the capital need at plat is a lot takedown or vertical line for a *different* party. The sheet's
  `builder` / `builder_entity` does not say which role the entity plays. This is the question the file `findings-v2.md` calls intel item 4, and it is bigger than the sub-stage question.
- **"No homes started = no permit or sale" lets lot-selling developers through.** Four Houston rows (Chapel Run, Magnolia Springs, Village Sd, Reynolds Landing) are
  already selling lots; those are developers in sell-down, which is the opposite of a capital-need signal. A first deed *out* of the entity in the site box should drop or flag the row, not only the "Building" stage.
- **Undated plats: the lot-deed fallback dates the wrong event.** A first lot deed is the land acquisition, which is when the A&D loan is
  recorded, so it dates the loan, not the plat. Dating plats 2020 to 2023 this way makes them correctly "stale" but for the wrong reason.
- **Building homes at 0.25 undervalues the revolving vertical facility.** A project under half permitted still has remaining lots to start; a per-home line
  is sized to the start pace and is the most repeatable product. Reps will find these builders are the easiest to talk to. Fine to rank last; do not call it "financed".
- **`months_in_stage` for plan rows ("first filing") is an application date, not an approval date.** A plan in review for 14 months is stuck, not urgent.

**Single biggest miss:** the sheet cannot tell a bonded plat from an infrastructure-complete plat, nor a builder-developer from a lot buyer, so "plat recorded = construction loan now" is a hypothesis, not a county fact.

**Would change:**
1. Add a `role` column (owner-developer / lot buyer / unknown) from the plat's owner certificate and first deed direction; settle on the 72 Mecklenburg plats against the 6 known builder-developed.
2. Flag "selling lots out of the box" (any grantor deed in the site box by the entity) as developer-in-sell-down; count how many of the 127 filing rows carry it.

### Place 2: The loan screen
- **A recorded amount is a ceiling, not a draw, and often one deed of trust is cross-collateralized across lots and counties.** First National Bank's $20M repeated in Orange, Wake and
  Forsyth for Garman is one master facility recorded wherever collateral sits. P1 downgrades this to "3 of 30 lots, p 0.35". I read it the other way: a loan or modification recorded on the filing day is
  usually the new site being *added to the collateral pool*. That is evidence this project is inside a line, with room to be checked, not weak evidence.
- **Scott Lee is misread by check D.** $2.7M on a 12-lot site is about $225k per lot, a normal A&D advance. Recorded on the land-purchase day with lot releases later (a house sold 2026-05-18) is the signature of an acquisition and development loan on the tract, indexed to one lot. The record says "cash purchase"; a same-day loan means it was not cash.
- **The screen looks only after the filing date.** A&D money is recorded at land acquisition, 6 to 18 months before a plat; P2's 120-day look-back is too short. For plan rows, the question is whether the tract carries a deed of trust *now*, whatever its date.
- **No release, assignment or modification logic.** Partial releases (lot sales), satisfactions, assignments to funds, and modifications/extensions are the lifecycle. A satisfied A&D means the builder is *free again*; a modification means maturity pressure; an assignment to a private fund means expensive money. None is read, and Elementix exposes satisfactions and assignments.
- **Much real financing is unrecorded.** Mezzanine, preferred equity, JV capital and lot-bank options leave UCC-1s with the Secretary of State and memoranda of option, not deeds of trust. A clean screen is "no recorded debt," never "unfinanced." p_financed prior 0.15 for plats has no empirical basis here.
- **Bounds boxes miss tract and lot loans without coordinates**, and the 0.012-degree box (about 1.3 km) in infill areas catches neighboring sites' loans. Both errors are invisible to the rep.

**Single biggest miss:** the screen asks "is there a loan on these lots after the filing?" when the lender question is "what is the lien position, remaining commitment and maturity on the tract?"

**Would change:**
1. Reclassify same-day or repeated-ceiling loans as "line/collateral addition" and rep intel, and add `satisfaction`, `assignment`, `modification` look-ups; settle on the 9 drop rows in `confidence-framework.md`, reading each document.
2. Widen the look-back to the tract's acquisition (deeds), not 120 days; test on Suwanee Preserve and Garman.

### Place 3: The balance-sheet exclusion
- **The cutoff is in fact written** (`definitions.csv`: 1,000+ lots since 2016 and under 10 recorded mortgages per 100 lots, versus 19 to 32 for smaller builders), but nothing validates it. Low mortgages-per-lot also describes a builder on a blanket revolver recorded once per county. Count measures how a lender *records*, not whether the builder needs capital.
- **1,000 lots in ten years is about 100 lots a year in our counties.** That is a mid-sized regional builder, the Avenue One customer, not a national. Kolter at 1,662 and Stanley Martin at 1,035 are inside the range where a private builder lacks a public-company balance sheet. The 5,000 tier is safe; the 1,035 to 4,845 tier is the guess.
- **Excluded builders vanish from the Projects tab.** No one can audit false exclusions, and "no exceptions" cannot be reversed by a rep who learns a builder's line is full.
- **25 builders are excluded as not builders** (13 land developers, 10 BTR, 2 land banks). Land developers are the A&D borrower, and BTR construction is an institutional product. Whether they sit in scope depends on the product, but the buy box's own "land development" priority says yes.
- **Size is not the test; leverage and liquidity are.** A private regional builder at 3,000 lots may run net worth covenants and be fully drawn. The system cannot see that, so the rep's first question on the call should be the answer.
- **The 17 builders with 1,000+ lots still in** (Newmark 4,528, Clarity 3,424) are not wrong, but they are the most likely to already have a bank line; they should carry the bank-line flag by default.

**Single biggest miss:** using recording frequency as a proxy for self-financing, with no review path.

**Would change:**
1. Keep 5,000+ as absolute; move "large, little project debt" to a flag (still ranked, lower unfinanced weight is NOT proposed; flag only) and count how many of the 20 have 10 to 70 lot rows in the window.
2. Ask Ryan whether the 13 land developers and 10 BTR are out of scope; list their buy-box projects to settle it.

### Place 4: Parent roll-ups and LLC matching
- **The lender's unit is the guarantor, not the brand.** Project LLCs are special-purpose borrowers; credit and relationship sit with the principals. Rolling up by brand name or by officer/signer research is the right idea but the brand is the weaker key. City Choice shows it: the group LLC has 0 mortgages while two LPs share $70M of them. Key on principals, mailing address, registered agent and signers.
- **Three sister LLCs is an arbitrary cap.** A builder with a project LP per subdivision (City Choice: 18 mortgages in one LP) will have more than three; the screen then reads clean when it is not.
- **32 builders are excluded on a name match alone.** "Company of <brand>" with no roll-up evidence is the highest false-positive path: generic brand words (Highland, Heritage, Ashton) collide with local builders. Sample 10 and read each.
- **HubSpot name stripping collapses real differences.** Removing homes/group/properties/holdings/partners/texas/carolina leaves one core word on many names; threshold 0.7 for "core words equal" is where false merges and false "known builder" flags originate. Jev decides the remainder, but the cost is asymmetric only in one direction (flag, not drop).
- **LP vs LLC mismatch (Kilimanjaro) means exact-suffix matching fails.** `match_entity` at 0.9 unique will also miss a project LLC named for the *project*, not the builder, which is the common pattern.
- **Prior loans on a builder's other projects are discarded as "notes."** Who financed their last three projects, whether they were satisfied on time, and whether the lender is a bank or private fund is the best predictor of who they call next. That is permitted rep intel under rule 3(b), but not systematically produced.

**Single biggest miss:** matching and rolling up by name rather than by guarantor or signer.

**Would change:**
1. Add a principal-based key (names on deeds and deeds of trust, mailing address) and test whether it recovers the 4 unmatched Houston plan builders (Robuck, City Choice, Stoneworks, Hopper).
2. Read 10 of the 32 name-match exclusions; report the false-positive rate.

### Place 5: Skip tracing sources (design only)
- **Two sources agreeing on a name verify the person, not the phone.** SOS filings and county signers confirm who; neither gives a mobile or direct email. "Verified phone AND email" via two data brokers is one upstream source twice.
- **The plat and the plan application are free, dated contact records.** A recorded plat carries the owner's certificate with the signing principal and a notary; planning applications list applicant, owner and engineer, often with phone and email. Neither is in the source list. For plan rows the applicant contact is right on the public filing.
- **The financing person is rarely a person.** At a 10-70 lot builder it is the owner, a spouse/partner or an outside CFO; "finance" role as a separate contact will often come back empty. The lender's real "second contact" is the engineer, land broker or title officer who is on the file.
- **Signers on recorded documents are the guarantors and so the right decision-makers, but also title officers, attorneys-in-fact and notaries.** A name on 40 deeds is more likely staff than principal; `contact_role` needs the document type (borrower's signature on a deed of trust versus an acknowledgment).
- **Registered agents are lawyers or CT Corp.** TX LLC filings list governing persons only when filed; NC lists managers/organizers (often the formation attorney). Do not rate the agent likely.
- **Reachability is the test, not completeness.** The dial test is the right idea; set it before any broker spend.

**Single biggest miss:** no source that comes directly from the county filing (plat owner certificate, plan application applicant).

**Would change:**
1. Add plat owner certificate and planning-portal applicant as sources 2a/2b; test on 20 current call-list builders for hit rate of named principal plus phone or email.
2. Redefine verified as "principal confirmed by 2 independent records AND a channel (phone or email) confirmed by reply or bounce-free send".

### Place 6: Recency window and stage timing
- **Need is not at the plat; the decision is earlier.** A&D is committed against approved preliminary plan and engineering; lot takedown financing is chosen at contract. Your own cycle (engaged to deal about 185 days plus deal to funded about 112, n tiny) is about 300 days, so a plat-time touch arrives *after* the lender is chosen. Ryan's recency principle is right for urgency; wrong as a proxy for when we can still win.
- **Plan_bonding at 0.9 reads backwards.** A performance bond or letter of credit needs a bank behind it. Bonding means development financing usually already exists, and the open need is the vertical line.
- **The 24-month, linear window mixes two events.** The permit hazard (0 of 37 after month 18) says unstarted plats beyond 18 months are stuck. They can also be the maturity cliff: A&D loans run 24 to 36 months with extensions, and a plat 20 months old with no permits is a *refinancing* or extension prospect. The window makes them "stale, bottom."
- **The hazard is permit hazard on Mecklenburg, not loan hazard.** 72 plats, the 2020+ cohort 31 of 34 permitted versus 11 of 56 pre-2020: that is two populations. Applying 365 days to Houston, Wake and Forsyth plats extrapolates; Houston MUD sequences differ.
- **Plat to takedown median 31.7 weeks is for lot buyers, not owner-developers.** The same rule is applied to both.
- **Lender cycle times are a fact that bounds the window:** 60 to 90 days from a complete package, so a touch inside 3 months of a permit is already late.

**Single biggest miss:** the window ranks by days since filing, not by months until the loan's decision point.

**Would change:**
1. Shadow-rank plan rows by "approved but not bonded" ahead of plat-recorded and measure rep replies on 20 calls (the dashboard test).
2. Pull recorded A&D deeds of trust for 30 stale (12 to 24 month) plats and compare maturity to the plat date; if most mature within 6 months, add a maturity flag (this is a third use of mortgage data under rule 3 and would need Ryan's yes).

## Where my seat's view might be wrong
- I think like a bank or institutional lender with covenants and a borrowing base. Many 10-70 lot builders here fund with private money, JV equity and land bankers that leave few recorded traces; my "read the lien position" habit may over-engineer a screen whose cost of error is one rep call.
- My timing model (A&D at entitlement, vertical per home) is from larger developer clients and mid-market lenders. A small builder buying 10 to 30 finished lots a year may never take an A&D loan at all, and the 31.7-week takedown fact would then be the right clock.
- My recording-practice assumptions (blanket deeds of trust across counties, ceiling amounts) come from certain states and eras. Georgia intangible tax and Texas/NC conventions affect the recorded amount; I have not checked that for these counties and Elementix's amount fields may not mean what I assume.
