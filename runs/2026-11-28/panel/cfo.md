# Panel review: simulated homebuilder CFO (30+ years, regional and mid-size production and custom builders)

Simulated expert, not a real person. Read: brief, `reference/keenan-sheet.md`, `rules/prioritization.json`, `rules/priority-framework.md`, `findings-v2.md`, `undated-plats.md`, `builder-prioritization.md`, `confidence-framework.md`, `proposals.md`, `definitions.csv`, `skip-tracing.md`, and the first part of `ryan-principles.md`. No connector was called.

---

### Place 1: Stage from county records
- **A plat is the developer's event, not the builder's.** On 10-70 lot sections (especially Houston master-planned sections, and any plat the builder bought lots on) the builder usually has an option or takedown contract and no loan until each takedown. The capital trigger is the lot closing (the sheet's own data: loans at lot deed, 91% within 14 days). `entered_stage_on` = "plat recording date, else first lot deed" mixes two different events in one column.
- **"Plat recorded = roads and utilities are in" is false where plats record on a bond.** NC counties (Mecklenburg, Cabarrus, Gaston, the very ones with undated plats) and some TX jurisdictions allow recording against surety. A bonded plat is paper lots: the need is A&D / completion money, not a construction loan. `stage_need` 1.0 for plat assumes finished. Keenan's bond-date/plat-date split is the fix; until then every NC plat's "finished" is unknown.
- **"Plan filed" is not "land is owned".** `priority-framework.md` says "land is owned". Many plan filings are made by the seller/developer, or by a builder under a contingent contract. Then no A&D loan exists until entitlements and land close; the "need" is a land purchase, a different product and a different date.
- **"No homes started = no permit or sale" misses model homes, pre-permit site work, slabs, and portal gaps.** The permit coverage is stated as "a floor (2,876 lots not searched)" and Chatham/Franklin/York/Union publish no permits. Reading stage from sales lags the real start by months.
- **Later phases are invisible.** A phase 2 or 3 plat on a site that already has homes is the real recurring capital event for a builder-developer. `site_code` is shared and the tab is one row per builder per site; a phase-2 filing on a "Building homes" site ranks at 0.25 need, last.
- **"Stalled" is dropped outright** (`stage_not_a_fit`). A stalled project with finished lots is either distressed (a recap or JV candidate) or dead. We cannot tell which without a look at the builder's sales pace.

**Single biggest miss:** the system dates the need from the county filing; a builder's need is dated by lot takedown (or, for builder-developers, by development completion), which the sheet does not carry.

**Would change:**
1. Add "who owned the lots at the plat date" (builder-developer vs lot buyer) using the first lot deed grantor in Elementix; settle by how many ranked plats' first deed is from a different entity (the 20 Houston undated rows already show this).
2. Treat a plat with a bond record and no completion/acceptance record as plan_bonding stage, not plat; settle with Keenan's bond-date column on 20 Charlotte rows.

---

### Place 2: The loan screen
- **The screen only looks forward from the filing; the largest loan on a platted site usually pre-dates it.** The acquisition-and-development loan is recorded when the land closes, 12-30 months before the plat, against the whole tract, and is released lot by lot. `drop_if_recorded_on_or_after: entered_stage_on` cannot see it, so "clean, keep at 0.9" is wrong more often than it looks. Look back to the land purchase deed and check for an unreleased tract deed of trust.
- **P2's 120-day look-back is far too short for the same reason**, though it is directionally right.
- **A deed of trust recorded the same day as a land purchase is acquisition financing, not "cash".** Scott Lee: $2.7M United Community Bank on 12 lots is about $225k a lot, a plausible A&D/lot loan for the project. The write-up scores it "no" on timing and "no" on size (against a $560k lot); I would read it as a site-tied acquisition loan.
- **The $20M repeated across counties is a master line, not noise.** A bank recording its facility ceiling on every collateral lot means those lots are in a borrowing base at roughly 65-85% advance. That builder is financed on those lots; the real question is line headroom, concentration limits, spec caps and land sublimits. P1 returns Garman at rank 2 with p_financed 0.35, which overstates the opening. Keep it ranked if Ryan insists, but label it "line-financed: ask about headroom".
- **Box matching is wrong in both directions.** ±0.012 degrees (about 1.3 km) captures neighbouring sections of the same builder in a master-planned community (false site tie) and misses loans recorded by legal description with no coordinates (false clean). The right key is the legal description on the instrument (subdivision, section, block, lot).
- **The 75% coverage test mostly measures building progress.** Per-lot loans are recorded as each house starts, so an unstarted project sits near 0% however committed the lender is. A lender's commitment is recorded in full only when it is a project loan, and that is the clean drop. The question to ask is "is there a commitment covering the unstarted lots", which per-lot data cannot answer.
- **Unrecorded structures are not discussed:** mezz/preferred equity, JV equity, seller notes (recorded, but the lender is an individual), and land-bank sale-leasebacks (a deed to the bank, not a mortgage). A deed to a land banker looks like "financed buyer of a site parcel" but means the builder owns no lots and is paying 12-18% for them.

**Single biggest miss:** a clean screen is scored 0.9 "keep" although the screen cannot see the tract A&D loan, no-coordinate instruments, or any unrecorded capital.

**Would change:**
1. Run the screen from the land purchase date for the 25 dropped and kept rows; settle by the count of "clean" rows that carry an unreleased tract deed of trust.
2. Match on the instrument's legal description (`get_document`) for any loan the box finds; settle by the false-tie rate on master-planned Houston sections.

---

### Place 3: The balance-sheet exclusion
- **The size cut is too low for the stated reason.** lots_all is cumulative since 2016, so 1,035 lots is about 100 homes a year and 4,845 about 485 a year. That is a mid-size regional builder, not a balance-sheet builder. A 200-500 closings a year builder has a $50-150M bank line, hits leverage covenants and concentration limits, and is the natural user of off-balance-sheet project or JV capital. "Very large: 5,000+" also covers builders I would still call regional.
- **"How rarely they record mortgages against their own projects" is a poor proxy for balance-sheet funding.** A builder with a borrowing-base line may record a blanket deed of trust once, or per lot, or not at all; a builder that records often is not therefore needy. Few recorded mortgages could also mean cash-rich or private-equity-funded. The test cannot distinguish them.
- **Both directions of error exist.** Smith Douglas (as I understand it, now public) is out at 3,384; Newmark at 4,528 is in. Stanley Martin (as I understand it, owned by a Japanese parent) is out at 1,035 lots in these counties; a national with a small footprint in the loaded counties can sit well under the cutoff. lots_all counts only "our counties", so the denominator is not the builder.
- **Cumulative lots hide the current run-rate.** A builder that built 1,200 lots in 2016-2021 and now closes 60 a year is judged on the past.
- **"No exceptions" plus stripping from the Projects tab means nobody can see the cost.** There is no way to count how many 10-70 lot projects the 47 excluded builders hold, or whether any are known customers in HubSpot.
- **No other test is used.** Public filings, a rating, a PE or strategic parent, and a UCC all-asset lien are the real tests, and each is a one-line lookup.

**Single biggest miss:** the exclusion is absolute and invisible, so the mid-size regional builders that are the core buyer of institutional project capital are excluded on a proxy nobody has validated.

**Would change:**
1. Keep excluded builders' project rows in the sheet with a flag, and restrict exclusion to confirmed public / rated / strategic-parent; settle by counting rows and by 10 rep calls to "large, little project debt" builders.
2. Replace lots_all (cumulative) with closings in the last 36 months and judge the 17 builders at 1,000+ lots on that.

---

### Place 4: Parent roll-ups and LLC matching
- **Project LLCs are a lender requirement (single-purpose entity), not a disguise.** The real link is the guarantor: the principals sign completion and repayment guaranties. A roll-up by name or by manager is the weak form; the guarantor's person-level mortgage network is the strong form.
- **`builder_entity` is "one example" per project (the Definitions say so).** A project often has a land-owner LLC, a builder LLC, and a lender-required SPE. If the example is the wrong one, the entity screen runs on the wrong entity. Step C's cap of three sister LLCs is arbitrary for a builder with 20-30 project LLCs over ten years.
- **Excluding 32 builders as "company of <brand> (name match; not rolled up)" is a name guess made absolute.** Common builder names (Signature, Legacy, Heritage, Premier, Hunter, Prestige and the like) are shared by unrelated firms in different metros. A name collision removes a local builder permanently and invisibly.
- **The 28 "belongs to <parent>, a <kind>" rows depend on the kind.** A captive builder owned by a land developer is a different case from a PE-backed roll-up; the kind is not on the sheet.
- **HubSpot matching strips the words that distinguish firms.** "Construction", "constructors", "properties", "holdings", "development", "partners" are removed as generic, but "XYZ Construction" (a general contractor) and "XYZ Homes" are different companies, as are the land and operating entities. Matching on name alone is the wrong key; domain, SOS principal and office address are stronger.
- **Houston uses LPs with a general-partner LLC,** and the matcher strips LP/LLC suffixes, so the GP entity and the LP collapse or fail to match. Robuck, rank 1, has no resolvable Elementix entity under its record name (`findings-v2.md` section 6).
- **`match_entity` at 0.9+ unique similarity rejects the project LP/LLC created for the project** (often no instrument yet), so a brand-new filing is the case most likely to return "entity not found".

**Single biggest miss:** identity is established by name similarity; it should be established by principals (guarantor), address and domain.

**Would change:**
1. Audit the 32 "name match" exclusions against principal overlap before they stay out; settle by how many are the same principals as the brand.
2. Add domain and SOS principal as the HubSpot match key and score name last; settle by the Jev-escalated match count and the false "known builder" flags.

---

### Place 5: Skip tracing sources (design only)
- **"Whoever handles financing" is usually the owner, the controller, or the owner's spouse.** Below about $100M revenue there is rarely a finance title. Add search terms: Controller, CFO, Director of Land, VP Land, VP Finance, Treasurer, office manager.
- **Deed-of-trust signers are a good source but need care.** Signers are often the owner, but also attorneys-in-fact, closing agents, or a spouse signing for a trust. Registered agents (law firms, CSC) are never decision makers. The contact_role call covers part of this; say it explicitly.
- **Source 0 is missing: the filing itself.** The plat/plan/permit application carries the owner or applicant contact for that project, dated and project-specific. It is stronger evidence than a scraped profile, and it proves the person is tied to this filing.
- **"Two independent sources" is rarely met for a mobile number.** Data vendors share upstream sources, and the public record gives business addresses, not mobiles. "Verified" by two sources overstates; "responded" is the only real verification. The dial test (open) is the right measure; make it the headline metric instead of the verified count.
- **Browser access to state LLC filings will hit CAPTCHAs and fees** (TX SOSDirect is paid and account-based). The Comptroller Public Information Report (TX), and annual reports (NC, GA) list officers. A design that hits a CAPTCHA must stop; say what it uses instead.
- **Texting and mobile numbers carry compliance risk** (TCPA and state do-not-call, texts needing prior consent). I have no legal view, but "Texted" counts as a touch in `CLAUDE.md`; get counsel before any text becomes a cadence step.
- **Home addresses on deeds are personal data.** Keep to business addresses.

**Single biggest miss:** the target is a verified phone and email for a named role, but the best evidence of a person's authority (the application they signed for this project) is not in the source list.

**Would change:**
1. Add the plat/plan/permit applicant contact as source 0 on every Call List row; settle by how many of 20 rows have an applicant contact and whether the reps reach that person.
2. Define the headline metric as "named person reached on the first dial" in the dial test, with the title list above.

---

### Place 6: Recency window and stage timing
- **The timing evidence is 72 Mecklenburg plats, mostly a boom-era cohort.** Plats from 2020 onward are "a selected cohort (31 of 34 permitted)". Houston's section-by-section, takedown-based market and 2026's slower absorption will differ. Both the 12-month age saturation and the 0-after-18-months result need a Houston check and a 2024-2026 cohort before they drive weights.
- **Permit hazard is the start of homes, not the capital decision.** The builder picks a lender 90-180 days before closing (a bank takes 90-120 days to underwrite a new project loan), which is at land closing, preliminary plat approval or bonding. The plat is already late for most. That is consistent with plan_bonding at 0.9, and I would test it above plat.
- **The sales cycle (about 300 days) is longer than the capital window (3-7 months).** On a fresh plat, Avenue One reaches the loan decision after the builder has usually placed it elsewhere. The value of the call is the next project and the relationship; the list is graded as if it were this project. The cycle numbers have n of 9 and 15 with back-filled dates, so nothing here is proven.
- **The weights make recency nearly flat.** Recency is 0.40 over 730 days, so 100 days is about 0.055. The relationship swing between Customer (1.0) and an unknown builder (0.5) is 0.05, about 90 days. Within the first year the order is set by priors and relationship more than by the filing date, although the evidence is front-loaded (32% start in 6 months).
- **A plat that is unpermitted at 12-24 months and has no recorded loan is the hardest and the most interesting row.** It is either capital-constrained (our customer) or demand-constrained (not). The system reads "idle and old" as "financed elsewhere", which contradicts what its own hazard table shows (57% never start). The builder's recent sales pace on other projects would tell them apart.
- **Plan age is dated from the first filing,** and plans are resubmitted and amended; the clock should follow the latest approval.

**Single biggest miss:** the score applies a gentle linear decay to a need that is concentrated in the first 90-180 days and decided earlier than the plat.

**Would change:**
1. Replace the linear recency with a front-loaded curve, and run the reps' outcomes by filing-age bucket (0-90, 90-180, 180-365, 365-730 days) through `evals/rep-feedback.csv`; this settles the curve and whether the stale tail is worth any calls.
2. Split stale no-loan rows by the builder's last 12 months of sales pace elsewhere (needs the Builders tab permits/sales by year) into "capital-constrained" and "demand-constrained".

---

## Where my seat's view might be wrong
- **My builders were bigger and better banked.** Production builders have a relationship bank, a borrowing base and a CFO. Many of these 10-70 lot regional and local builders have an owner with a personal guarantee, private lenders, and seller notes, and shop each loan. For them a recorded loan is more often the whole story, and my "line headroom" framing may not fit.
- **I assume lenders underwrite builders, not projects.** An institutional project lender underwrites the project (lots, costs, absorption) with an equity check. The builder's line may matter less to a project-level product than it did to my banks.
- **I see the intermediary as a lender.** Avenue One is an origination intermediary whose scarce resource is rep time. A false keep costs one call; a false drop costs a deal. My preference to look further back and wider (A&D loans, size cut) adds data work that may not pay for a daily list of 16 rows.
