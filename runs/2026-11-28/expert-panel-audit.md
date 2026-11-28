# Expert-panel audit: how the system uses public data (2026-11-28)

For: the GTM Strategist, then Ryan through the daily dashboard. **Nothing in `rules/`, `CLAUDE.md` or any agent file was changed. Every item below is a proposal.**

## How to read this

- The four experts are **simulated perspectives, not real people**: a homebuilder CFO, a regional investment banker who finances builders, a builder CEO, and a county/state filings administrator, each framed as 30+ years in seat. Each ran as its own subagent (Sonnet) from the same brief, could not see the others, and was told to challenge. Raw reviews: `panel/cfo.md`, `panel/banker.md`, `panel/ceo.md`, `panel/clerk.md`; the shared brief is `panel/brief.md`.
- The clerk's statutes are from memory and marked "verify" in the raw file. The panel read the files, not the connectors; no Elementix, HubSpot or Google call was made.
- **Where a panel view conflicts with rep call outcomes or Ryan's principles, the evidence and Ryan's principles win.** Each conflict is named where it occurs. The panel's own caveat, from all four seats: the 10-70 lot builders here often use private money and unrecorded equity, so "financed" and "not financed" may both be mostly invisible to any public record. A false keep costs one rep call; a false drop costs a deal.
- Data I checked myself against the files (2026-11-28, Builders tab of the 2026-11-27 snapshot and `runs/2026-11-28/call-list.csv`) is marked **[checked]**. The Call List was being rebuilt by another session while I wrote, so rank numbers are as of about 12:40 and will drift.

## The six places at a glance

| # | Place | Biggest miss, in the seats' words | Seats that agree |
|---|---|---|---|
| 1 | Stage from county records | A plat is dated, but the sheet cannot say whether the roads are built (bonded plat) or whether the builder or a lot-selling developer owns the lots. | 4 of 4 |
| 2 | Loan screen | It reads the amount and date, not what the instrument is (tract A&D, line ceiling, per-lot, purchase-money) and only looks forward from the filing. | 4 of 4 |
| 3 | Balance-sheet exclusion | A recording-frequency proxy, unvalidated, absolute and invisible, excludes mid-size regionals. | 4 of 4 |
| 4 | Roll-ups and LLC matching | Identity is by name; the stable keys are signer, address, state entity ID. | 4 of 4 |
| 5 | Skip tracing (design only) | The best public contact is the filing itself; two "independent" public sources are one filing event twice. | 4 of 4 |
| 6 | Recency and stage timing | Evidence is 72 Mecklenburg plats pooled across eras; "old with no loan found" may mean stuck, not financed. | 4 of 4 |

---

## Place 1. Stage from county records

Files: `reference/keenan-sheet.md`, `rules/prioritization.json` (tiers, `stage_need`), `research/stage-timing/undated-plats.md`.

**What each expert would challenge**
- **CFO:** the plat is the developer's event; a builder with a takedown contract has no loan until each lot closes. `entered_stage_on` ("plat date, else first lot deed") mixes two events. A phase-2 plat on a site already building ranks last at 0.25.
- **Banker:** "paper and finished lots are not told apart" (the sheet says so itself), yet plat scores 1.0 as "construction loan now". A bonded plat is an A&D draw. Only 6 of 198 Mecklenburg plats are known builder-developed.
- **CEO:** a filed plan is not "land is owned"; the filer is often the seller or an engineer with the builder under a contingent contract. `lots` is the builder's share of the plat, not the plat. Three rows rest on one 2026-10-20 Beazer-to-MRP bulk deed, a capital vehicle's purchase, not a land take-down.
- **Clerk:** "undated" is an ingest gap, not a missing record: NC plat book/page numbers run in time order, so an undated plat can be bracketed by dated neighbours. The finished-lot dates (street acceptance, bond release, certificate of completion) are public and not collected. Plan "first filing" is a submission date, not approval.

**Agreement (signal):** all four say a recorded plat is not proof of finished lots, and the same four say the plat is often not the builder's event. The sheet already admits the first; Ryan already asked Keenan (2026-11-27) to split bonding from platting.

**Check against the data [checked]:** the clerk's claim that unincorporated Texas counties issue no permits does **not** hold in the sheet: Harris has permits on 378 of 403 Houston-metro project rows, Montgomery 172 of 198, Fort Bend 64 of 92. The real gap is Galveston (1 of 38). So "building homes under half permitted" works in Houston; I'm not proposing a fix there. Half of the 50 Unverified-stage rows are Gaston (13) and Cabarrus (12) [checked], the counties with no plat dates.

**Proposed changes**
- **1a. Add a `role` field (owner-developer / lot buyer / unknown) and a "selling lots out of the site box" flag.** Data that settles it: the first grantee lot deed and any grantor deed by the entity in the site box (Elementix deeds, not mortgages; about 2.5 calls per row in the earlier undated-plats run). Dry run: the ranked plat and plat-started rows (12 of 16 today) are re-clocked from the builder's first lot deed; rows whose first deed is to a different entity drop to a "lot buyer: ask about takedown schedule" flag. The four known sell-down Houston rows (Chapel Run, Magnolia Springs, The Village Sd, Reynolds Landing) already sit in Unverified, so they do not move today. **Ground rule 3: no** (deeds only).
- **1b. Add `improvements_status` (built / bonded / unknown) from the bond or acceptance record.** Data: Keenan's bond-date/plat-date split plus 20 NC plats hand-checked against county acceptance dates. Dry run: none until the field exists; the rows at stake are the plat-stage rows (7 ranked today, all markets; the bond question mostly bites in NC and parts of Texas). A bonded plat would score as `plan_bonding` (0.9) not plat (1.0), a 0.1 change in stage need (0.025 of score), so the order barely moves; the value is the call: development money, not a construction loan. **Rule 3: no.**
- **1c. Bracket undated NC plats from book/page order.** Data: back-test on dated Mecklenburg/Union plats (error in days) before using it on Gaston, Cabarrus, Johnston. Dry run: 31 Unverified rows are Gaston, Cabarrus and Johnston today [checked: 13 + 12 + 6]; each gets an estimated date with a `±` flag, or stays unverified if the back-test error is over 60 days. Expect most to land stale (the prior lot-deed fallback put most Houston rows in 2020-2023); the gain is that the few fresh ones stop being invisible. **Rule 3: no.**

---

## Place 2. The loan screen

Files: `rules/priority-framework.md` §3, `.claude/agents/builder-prioritization.md` step 4, `runs/2026-11-28/dryruns/confidence-framework.md` and `proposals.md`.

**What each expert would challenge**
- **CFO:** the screen only looks forward from the filing, but the biggest loan on a platted site is usually the tract A&D loan recorded 12-30 months before the plat; "clean, keep at 0.9" is wrong more often than it looks. A same-day deed of trust on a land purchase is acquisition financing, not "cash". A repeated $20M is a master line: those lots sit in a borrowing base.
- **Banker:** the same $20M is a ceiling, and a loan or modification recorded on the filing day is the site being added to the collateral pool; Scott Lee's $2.7M on 12 lots is about $225k a lot, a normal A&D advance. No release, satisfaction, assignment or modification logic. Unrecorded mezz, JV and lot-bank money is invisible, so a clean screen means "no recorded debt", never "unfinanced".
- **CEO:** the screen never asks what the loan funds. A lot or A&D loan on finished lots does not finance the houses (Suwanee Preserve). After a home sells, per-lot bank loans are mostly the buyer's mortgage.
- **Clerk:** a deed of trust on "Lots 1-3, Plat Book X" cannot exist before the plat, so a loan on or near the plat date is the first moment a lender could take the lots (an incumbent lender, not odd timing). NC future-advance deeds must state a maximum (verify), so a repeated $20M is a ceiling. Georgia amounts are meaningful (intangible tax), Texas does not disclose price, so check D (size) should be state-specific. Match on legal description, not a 1.3 km box.

**Agreement (signal):**
1. All four say P1 and P2 read the evidence the wrong way round or incompletely: a repeated ceiling is a **line, not a per-lot loan**, and the 120-day look-back in P2 is arbitrary.
2. Three say the look-back belongs at the **tract purchase**, not 120 days before the plat.
3. Two (CEO, clerk) say a pre-plat open loan is **intel ("incumbent lender"), not a drop**; two (banker, CFO) say it is evidence the project is inside a line. They agree the row should not vanish.

**Conflicts with the Call List session's proposals, and who wins**
- **P1 says** Garman and McKee are per-lot (p_financed 0.35 / 0.47) and return to the list. **Panel says** they are line collateral. Ryan's principle ("a bank line is not 'financed'; it is a question for the rep", 2026-11-27) already gives the same outcome: ranked, no floor, flagged. So the rank stays; the flag wording should say "line collateral: ask about headroom", not "building one loan at a time". Garman is the test case, and it is a **1,706-lot builder** [checked] with First National recorded in three counties; a rep call settles it, and the call outcome beats both the panel and P1.
- **P1 says** Scott Lee returns (1 of 12 lots). **Panel (banker, CFO, clerk) says** a same-day loan is purchase-money, so it is site-tied. Ryan's rule is "a loan match is a confidence about THIS project." Evidence needed is the deed of trust itself. Until read, I would leave Scott Lee dropped and not adopt that part of P1.
- **P2 says** drop Suwanee Preserve (17 of 21 lots under a pre-plat open loan). **Panel (CEO, clerk) says** do not drop; **banker/CFO** say look further back. Ryan's "one loan at a time is intel, not a drop" points the same way. Recommend: flag, not drop.

**Proposed changes**
- **2a. Classify each site-tied loan by instrument, then decide.** Replace check D (size) with a tag: tract A&D / line collateral (repeated ceiling, or one deed on many sites) / per-lot / purchase-money / unknown. Line collateral ranks with the line flag; per-lot and cluster keep today's 75% rule. Data that settles it: read the deeds of trust (`get_document`) for Garman, McKee, Scott Lee and Suwanee, about 12 documents. Dry run: the nine rows in `confidence-framework.md`; only Scott Lee's drop status is in question, the rest change flag text. **Rule 3: inside (a) and (b); no third use.**
- **2b. Look back to the tract purchase; an unreleased tract loan is an "incumbent A&D lender" flag, never a drop (replaces P2).** Data: re-run the screen from the land purchase date on the rows kept and dropped; count "clean" rows that carry an unreleased tract deed of trust. Dry run: Suwanee Preserve stays in Next up with the flag instead of dropping; every other row changes only if it carries such a loan. Cost: one deeds pull plus one mortgages pull per row from the acquisition date. **Rule 3: (a) and (b); no new use.**
- **2c. Read releases, satisfactions and assignments.** A partial release counts lots sold; a satisfied loan stops counting; an assignment to a fund says expensive money. Data: Elementix satisfactions and assignments on the nine dropped rows. Dry run: only rows with a loan that is in fact satisfied would return. **Rule 3: (a), and the lender lifecycle is also (b) intel.**

---

## Place 3. The balance-sheet exclusion

Files: `reference/keenan-sheet.md`, `data/sheet-2026-11-27/definitions.csv`. The cutoff **is** written (correction to my own brief): "1,000 or more new lots since 2016 and fewer than 10 recorded mortgages per 100 lots with one of its companies as borrower. Smaller builders typically record 19 to 32. Counted only in counties where we hold mortgage records." Very large is 5,000+ lots.

**What each expert would challenge**
- **CFO:** 1,035 to 4,845 lots since 2016 is about 100-485 homes a year: a mid-size regional builder, the core buyer of project capital. Mortgage count measures how a lender records, not who can borrow. "No exceptions" plus stripping the project rows hides the cost.
- **Banker:** 25 of the exclusions are land developers, BTR and land banks, which are the A&D borrowers the "land development" priority is meant to reach. Keep 5,000+ absolute; the 1,035-4,845 band is the guess.
- **CEO:** debt-light and public/PE-owned are two different tests used as one. Cumulative 10-year lots is not a run-rate.
- **Clerk:** a deed of trust is indexed under the grantor; if the borrowing LLC is not rolled up (Place 4), a regional builder looks debt-light and is excluded because of the same gap. Use trailing 24 months.

**Agreement (signal):** all four question the proxy and the invisibility; three (CFO, CEO, clerk) want trailing-24-month lots instead of the 2016 total.

**Check against the data [checked]:** 47 builders are excluded on size (27 very large, 20 large-little-debt). 20 of the 27 and 8 of the 20 list Wake among their counties, but the sheet's own definition counts only counties with mortgage records, so Wake is not in the ratio; the CEO's "data hole" worry is smaller than stated. One of the 20 (a LEXINGTON LLC) has no activity since 2024; 19 are active in 2025-26. 15 builders with 1,000+ lots are on today's list **inside** the buy box, 5 of them in the ranked 16 (Garman 1,706, Hopper 1,258, EHT 1,772, Dickerson 1,497, Newmark 4,528): the line between "excluded" and "in" is not obviously where the experts would draw it.

**Proposed changes**
- **3a. Show, don't strip, the 1,035-4,845 band, and publish the ratio.** Keenan restores the 10-70 lot project rows for the 20 "large, little project debt" builders with a flag `large: ratio X, trailing-24-month lots Y`; 5,000+ and confirmed public/PE-owned stay out. Data: the ratio per builder, recomputed on trailing 24 months and counting loans under unrolled-up LLCs. Dry run: today there are zero rows to test because they are stripped (`dropped by script: excluded-builder drops: 0`); once restored, count their qualifying rows in the 24-month window and rank them under the live rules. Needs Ryan's yes: the spec says "no exceptions". **Rule 3: no change**; the ratio is the exclusion's own existing use of mortgage counts, which it should be told to keep or drop.
- **3b. Re-test with trailing-24-month lots** (and last permit/sale date) instead of lots since 2016. Data: `last_year` and permit/sale dates by year in the sheet. Dry run: the 17 in-box builders at 1,000+ lots are re-tested; any with fewer than about 100 starts a year stay in without a flag. **Rule 3: no.**
- **3c. Ask Ryan whether the 13 land developers and 10 BTR owners excluded under "belongs to <parent>" are out of scope.** Data: list their buy-box projects. Dry run: count and rank them. **Rule 3: no.** Also: the 15 in-box builders over 1,000 lots carry the "bank line in metro" flag by default only when a facility is recorded (as today); the banker would flag by size. Not proposed, since it would put a size signal into outreach intel without a record behind it.

---

## Place 4. Parent roll-ups and LLC matching

Files: Sheet `builder` vs `builder_entity`, `rules/prioritization.json` `hubspot.name_match`, loan-screen step C.

**What each expert would challenge**
- **CFO:** a project LLC is a lender requirement (single-purpose entity), not a disguise; the real link is the guarantor. `builder_entity` is "one example" per project and may be the wrong entity of three. The sister-LLC cap of three is arbitrary for a builder with 20-30 project LLCs. Houston LPs with a general-partner LLC collapse under suffix stripping.
- **Banker:** key on principals, mailing address, registered agent and signers. City Choice shows it: the group LLC has 0 mortgages while two LPs share $70M. Prior loans on a builder's other projects (who lent, how it was repaid) are the best predictor of who it calls next, and are rule 3(b) intel not yet produced systematically.
- **CEO:** stripping "homes / group / properties / holdings / texas / carolina" makes "Premier Homes" and "Premier Properties" equal at the 0.7 level; a wrong "known builder: Engaged" flag sends a rep into a call that opens on a relationship that does not exist. Unique 0.9+ similarity fails on phase-numbered sister LLCs.
- **Clerk:** people on instruments are not officers: signer, notary, trustee, preparer, closing attorney. Entity names are unique only within a state; the stable key is the state entity ID. A dissolved or merged project LLC is a roll-up and a "financed elsewhere" signal.

**Agreement (signal):** all four say name-first matching is the weak link; the stable keys are signer/guarantor, address, registered agent and state entity ID. All four flag the 32 "company of <brand>" exclusions as name guesses that cannot be reversed.

**Check against the data [checked]:** the 32 name-match exclusions are mostly clear national brands (K. Hovnanian entities x9, Perry, Ashton, Gehan, Drees). A handful look collision-prone (for example "Legend Homes", "TRUE HOME LLC", "Westin Homes and Properties L.P.", "BMMC EASTWOOD LLC"), and all 32 are small (median about 20 lots). So the real cost is small today; the risk is in the rule.

**Proposed changes**
- **4a. Confirm a match by principal/address/state ID, with name only as the candidate.** Data: hand-check 20 HubSpot builders whose answer is certain, plus the four unmatched Houston plan builders (Robuck, City Choice, Stoneworks, Hopper). Dry run: count of "known builder" flags and "entity not found" rows that change; Robuck is ranked #1 today with an unresolved entity, so it is the visible test. **Rule 3: no.**
- **4b. Lift the cap of three sister LLCs by walking the principals' entity list** (`get_person_entities`) and filter by instrument role (borrower/grantor, not notary/trustee/preparer). Data: re-screen the 16 ranked rows. Dry run: rows whose clean keep at 0.9 flips to unsure or a flag. **Rule 3: (a) only.**
- **4c. Audit 10 of the 32 name-match exclusions** by principal overlap. Data: 10 hand reads. Dry run: the 4 or 5 collision-prone names; each released builder is then ranked under the live rules. **Rule 3: no.**

---

## Place 5. Skip tracing sources (design only; the agent is on hold, nothing was run)

Files: `.claude/agents/skip-tracing.md`.

**What each expert would challenge**
- **CFO:** "whoever handles financing" is usually the owner, the controller or the spouse; add Controller, VP Land, Director of Land to the search. TX SOSDirect is paid, and browser access to state sites will hit bot checks, so say what the fallback is (the TX Comptroller Public Information Report; NC and GA annual reports). Texting a skip-traced mobile is a compliance question (counsel's call), and "Texted" counts as a touch in `CLAUDE.md`.
- **Banker:** two sources agreeing on a name verify the person, not the phone. A recorded plat's owner certificate and the plan/permit application list the signing principal, often with a phone or email, and are not on the source list.
- **CEO:** the best public path is the last 12-month deed-of-trust signer, the permit applicant, the engineer and the closing attorney of record; a call about "your Cedar Ridge plat" gets past the front desk, a cold mobile does not.
- **Clerk:** public records give identity and address, almost never phone or email, so "verified phone and email from two public sources" is mostly unreachable. Registered agent and NC organizer are not decision-makers. Elementix signers and SOS managers are the same filing events re-presented, so they are one source. Record the date of the last annual report.

**Agreement (signal):** all four: agents are not principals; public records give names, not channels; the "two independent sources" test is rarely met for a phone; the filing itself is the best source and is missing.

**Proposed changes** (no Call List rows move: the agent is on hold)
- **5a. Add the filing as source 0** (plat owner certificate, plan/permit applicant, engineer and closing attorney of record) and a role precedence manager/member > officer > registered agent > organizer, with a last-report-date field. Data: apply to the 20 current Call List builders once the hold lifts; measure hit rate. **Rule 3: no.**
- **5b. Split "verified" into two:** *named principal verified* (two independent public records, with Elementix signers and SOS counted as one source) and *channel verified* (answered, replied, or bounce-free send). Make "named person reached on first dial" the headline metric of the dial test. Data: Ron's tool list and the dial test. **Rule 3: no.**
- **5c. Write down the fallback when a state site blocks the browser, and send the texting question to counsel before any text becomes a cadence step.** **Rule 3: no.**

---

## Place 6. Recency window and stage timing

Files: `rules/prioritization.json` (recency, age horizons, `stage_need`), `research/stage-timing/findings-v2.md`.

**What each expert would challenge**
- **CFO:** the permit hazard is the start of homes, not the capital decision; a builder picks a lender 90-180 days before closing, so the plat is already late. The linear 730-day recency is nearly flat where the need is front-loaded: 100 days is about 0.055 of score, close to the 0.05 swing between a Customer and an unknown builder.
- **Banker:** "bonding at 0.9 reads backwards": a bond needs a bank behind it, so development money is already placed. A plat 20 months old with no permits can be an A&D maturity cliff (24-36 months), a refinancing prospect the window sends to "stale, bottom".
- **CEO:** age raises `p_financed` with nothing observed (up to +0.5 for a plat); "stuck without a lender" is as likely. The curve has no years-of-inventory term.
- **Clerk:** the evidence is pooled Mecklenburg: 2020+ plats were 31 of 34 permitted (71% within 6 months) against 11 of 56 for older stock, so a live plat moves faster than the pooled 32% and the 0-of-37 after month 18 is mostly dead stock. Texas plat review has a 30-day statutory clock (verify), so `plan_review` "12-18 months out" is NC-shaped.

**Agreement (signal):** all four say the timing evidence is one county, pooled across eras, and that "old with no loan found" has two readings. That agrees with Ryan's own caveat that the 24-month window "stays until outreach says otherwise" (2026-11-27); I treat it as a measurement request, not a rule change. **Conflict:** Ryan's "something from 2018 has the lowest chance of NOT having a capital solution" stands as the principle; the panel is asking how fast the curve falls, not whether it does. **Seats split:** banker says bonding at 0.9 is backwards; CFO and CEO say plat 1.0 above bonding 0.9 is backwards. Only 13 plan rows exist, so I propose no change.

**Dry run (new, `panel/recency-shadow.md`, `scripts/panel_recency_shadow.py`):** a front-loaded curve (half-life 180 days: 0.71 at day 90, 0.50 at 180, 0.25 at 365) in place of the linear one **does not change who is in the top 16** (45 loan-screened rows re-ordered; my rebuild reproduces 13 of 16 live positions). It reorders within it: Windstone Crossing 6 to 3, Hopper 5 to 7, City Choice 11 to 13. So the curve shape is not where the effect is.

**Proposed changes**
- **6a. Measure before changing:** split rep outcomes by filing-age bucket (0-90, 90-180, 180-365, 365-730 days) and by loan found / not found, and re-run the hazard separately for 2020+ plats and owner-developer vs lot-buyer plats. Data: `evals/rep-feedback.csv` once the closed loop exists, and the Journey Map `Path` column (blank on 103 of 198 plats, so fix that first). Dry run: none; the first 40 logged calls on 12-to-24-month rows answer it, as Ryan already scheduled. **Rule 3: no.**
- **6b. Keep the linear curve.** Evidence above: the front-loaded shadow moves no builder into or out of the top 16. Revisit only if 6a shows the need is concentrated in the first 180 days. **Rule 3: no.**
- **6c. Maturity flag from recorded A&D deeds of trust (a 24-36 month loan on a 12-24 month plat is a refinance prospect).** Data: pull A&D deeds for 30 stale plats and compare maturity to the plat date. **Rule 3: a third use of mortgage data; needs Ryan's yes**. It is already an open item ("Maturity-window flag") in `CLAUDE.md`.

---

## All proposals, ranked by expected effect on finding builders who still need capital

Ranking is mine: it weighs how many real builders the change would surface or protect, the number of seats that agree, and how soon the data exists. **The top three are marked.**

| Rank | ID | Change | Seats | Rows that would move (dry run) | Rule 3 | Cost to settle |
|---|---|---|---|---|---|---|
| **1** | 2a+2b | **Read the instrument, not the amount; look back to the tract; a pre-plat or line loan is a flag, not a drop (replaces P1's per-lot reading and P2).** Decides the only way a builder is removed. | 4 | Garman/McKee flag text; Scott Lee stays dropped until read; Suwanee Preserve stays in Next up (P2 would drop it) | inside (a)/(b) | ~12 documents, then deeds from the acquisition date for the 25 screened rows |
| **2** | 3a (+3b) | **Show, don't strip, the 20 "large, little project debt" builders (1,035-4,845 lots); publish the ratio; use trailing-24-month lots.** The largest pool of builders the system cannot see. | 4 | Unknown until Keenan restores their rows (0 today); 19 of 20 active in 2025-26 | no | Keenan restores rows; Ryan's yes on "no exceptions" |
| **3** | 1a | **Add `role` (owner-developer vs lot buyer) and a sell-down flag; clock lot buyers from their first lot deed.** Prevents calls to the wrong party at the wrong time. | 4 | The ranked plat/plat-started rows (12 of 16); 4 known sell-down rows are already Unverified | no | ~2.5 Elementix deed calls per row; 20 Houston rows |
| 4 | 1c | Bracket undated NC plats from book/page order | 1 (clerk) | up to 31 Unverified rows (Gaston 13, Cabarrus 12, Johnston 6) | no | back-test on dated plats |
| 5 | 4b | Lift the three-sister-LLC cap; walk principals' entities | 3 | rows whose 0.9 keep flips | (a) | re-screen the 16 ranked |
| 6 | 1b | `improvements_status` (built / bonded) | 4 | up to 7 ranked plat rows rescored 1.0 to 0.9; call content changes more than rank | no | Keenan's bond date + 20 NC plats |
| 7 | 4a | Confirm matches by principal/address/state ID | 4 | "known builder" and "entity not found" flags; Robuck #1 is the visible test | no | 20 certain HubSpot builders |
| 8 | 2c | Read releases, satisfactions, assignments | 2 | only rows with a loan actually satisfied | (a)/(b) | 9 dropped rows |
| 9 | 6a | Outcomes by filing-age bucket and loan found/not; cohort-split hazard | 4 | none today; 40 logged calls | no | closed loop (Keenan) |
| 10 | 3c | Ask Ryan: land developers and BTR (23) in or out of scope | 1 | unknown until listed | no | list their buy-box projects |
| 11 | 4c | Audit 10 of the 32 name-match exclusions | 4 | 4-5 collision-prone names, all small | no | 10 hand reads |
| 12 | 5a | Filing as source 0; role precedence | 4 | none (agent on hold) | no | 20 builders once un-held |
| 13 | 5b | Split "verified" into principal vs channel | 4 | none | no | dial test |
| 14 | 6c | Maturity flag from A&D loans | 1 (banker) | stale rows 12-24 months | **third use, needs Ryan** | 30 plats |
| 15 | 5c | Fallback when SOS blocks; counsel on texting | 2 | none | no | none |
| 16 | 6b | Keep the linear recency curve (no change) | 1 (CFO against) | none, shown by dry run | no | done |

Not ranked, one seat only: years of inventory as a visible tie-break (CEO; it is urgency, not amount, but Ryan has set amount aside, so it is his call); Texas 30-day plat review clock (clerk, verify); phase-2 filings (CFO, clerk).

---

## Making this a standing step

**Rule.** Any proposal that changes how a rule reads **public data** (county stage, mortgage or loan evidence, builder identity or roll-up, skip-trace sources, recency or timing, the buy-box exclusions) gets a panel review before it reaches Ryan's dashboard, and the dashboard row carries the result.

**How it runs** (the Strategist orchestrates; Ryan does nothing new):
1. Brief: the proposal, its dry run, the files that define the rule and Ryan's principles. One shared brief file.
2. Four subagents on Sonnet, one per seat, in parallel, independent, "challenge, do not agree", one place only, about 350 words each.
3. Merge by a Haiku pass or a script: per seat the objection; where two or more agree; any conflict with `ryan-principles.md` or rep outcomes (evidence and principles win; say so).
4. The dashboard row gets one extra line: "Panel: N of 4 agree / objections: ... / conflicts: ...". Nothing is applied by the panel.

**Cost.** This audit: four reviews of six places, about 130-140k subagent tokens each, about 550k in all, for a whole-system pass. A single-proposal review reads one place and a short brief: about 25-40k tokens per seat, so about 100-160k for the panel, plus a Haiku merge of a few thousand. These per-review figures are my estimate from this run, not a measurement: the Strategist should log the real tokens in `usage.md` for the first three reviews and replace them. Ryan's model rule holds: none of this is strategic decisioning, so Sonnet and Haiku only. Elapsed time: about 3 minutes.

**When to skip** (every skip is logged in the dashboard row so Ryan can see it):
- The change touches no public data (cap size, cadence, flag wording, weights between non-public components).
- It restores a rule Ryan already approved verbatim, or applies his dated principle with no new reading of a record.
- The change is purely a data fix Keenan or Ron already own (a column added, a name corrected) with no rule change.
- A repeat of a reviewed proposal with unchanged inputs inside 14 days (the earlier review stands).

**When to always run it:** a new drop rule; any new use of Elementix fields; a change to the exclusion or roll-up; a new source for skip tracing; any change that would make a builder invisible (a drop or an exclusion).

**Where its limit is.** The panel is four simulated views from memory. It proposes what to measure; call outcomes and Ryan's principles decide. A panel objection with no data to settle it is a flag, not a block. The statutes the clerk cites need a person to verify before a rule depends on them.

Wording for the Strategist's agent file: `NOTES-for-build.md`, section "From the expert-panel session (2026-11-28)".
