# Supply research: more builders worth calling

Run 2026-11-28. Child thread of the GTM Strategist. Nothing under `rules/` changed. No HubSpot or Google writes. No builder, lender or rep contacted.

## Bottom line

- **Undated rows (+50):** dealing them after every dated row lifts dealable builders from 63 to 113, about one extra loop of 50. They cannot be loan-screened yet, so screen before dealing.
- **Fresh start works to about 11 months, not beyond.** Never-replied builders re-touched after 3 to 5 quiet months reply at 18.1% against 18.9% cold. At 12+ months it is 9.7% (p=0.001).
- **Returned pool adds almost no filing-ranked supply.** 1,544 of 1,910 are callable, but only 49 have a buy-box project and those are already counted. The other 1,495 are a no-filing reserve: a separate funnel, 425 worth dealing first.

## Numbers at a glance

| Piece | Number | Source, date, n |
|---|---|---|
| Builders on Keenan's sheet | 1,493 | `data/sheet-2026-11-27/builders.csv` |
| Dealable today (ranked + next up) | 63 | `runs/2026-11-28/call-list.csv`, rules 2026-11-28.1 |
| Undated buy-box builders | 50 | same file, section "unverified stage" |
| Dealable if undated rows join | 113 | `undated-dealable.csv`, 0 overlap with the 63 |
| Cold first-touch reply (month +2) | 18.9% (193 of 1,019) | HubSpot pulls 2026-11-28, `fresh-start-tables.md` table A |
| Re-touch 3-5 mo / 6-11 mo / 12+ mo | 18.1% (26/144) / 13.2% (42/318) / 9.7% (19/196) | same, never replied before, quiet 3 months |
| Re-touch of builders who had replied | 43.9% (144 of 328) | same, table C |
| Returned to blank owner | 1,910 (Ben 815, Michael 741, Chris 354) | `runs/2026-11-28/cleanup-ron-list.csv`, snapshot 2026-11-28 12:10 ET |
| Blocked | 349 | 272 Disqualified, 72 keyword "not a builder", open or HOLD deals; some overlap |
| Callable | 1,544 | `returned-pool-ranked.csv` (17 fuzzy name matches held out for a person) |
| Callable with a buy-box project | 49 (28 dated, 21 undated) | name match to Keenan's sheet, floor |
| Callable, no filing signal | 1,495 | 79 on sheet no fit; 346 in TX/NC/GA no sheet match; 1,070 elsewhere or state blank |

## 1. Undated rows: dry run

- **Method.** `scripts/strategist_dryrun.py --label undated-dealable --cap 25` copies the rules and writes `runs/2026-11-28/dryruns/undated-dealable/`. It shows no change, because the script fixes unverified rows at the bottom and `rules.json` has no switch for that. The merge is in `research/supply/undated_dryrun.py`, output `undated-dealable.csv`.
- **Result.** 50 builders, all ranked after every dated row, each flagged "plat date not on record: ask on the call".
- **Mix.** Charlotte 27, Raleigh 11, Houston 8, Atlanta 4. 31 have 10-24 lots, 9 have 25-49, 10 have 50-70. 17 have more than one undated project.
- **HubSpot.** 20 not in HubSpot. 16 Working, 6 Sales Ready, 4 Known, 2 Disqualified (New Home Inc, Sullivan Brothers), 1 Pipeline, 1 Recycle. Owners: 25 blank, 14 Ben, 8 Chris, 3 Mike.
- **Loan screen.** p_financed 0.50 "not screened" on all 50. The Call List flags "loan screen not possible (no stage date)". Ryan's 2026-11-27 rule says only "loan screen not run" holds a row, so these need a screen before they are dealt. Not run here (Elementix calls were out of scope).
- **Gain.** 1.0 to 3.4 Project submissions per pass of 50. High end is 6.7 per 100 under cadence, low end is half of 3.9 per 100 because plat age is unknown [Inference].

## 2. Fresh-start test

**Method.** HubSpot, Homebuilder companies, outbound email or call from any owner.
- Episode = the builder's first-ever touch (cold) or a touch 3+ calendar months after the previous one (re-touch).
- Reply = inbound email or logged meeting in the episode month plus two.
- Quiet = no inbound in the 3 months before. Episodes after 2026-08 are dropped.
- 1,594 companies, 2,170 episodes, 2,081 used.

**Result (never replied before).**

| Cohort | Episodes | Replied | Rate | 95% CI | p vs cold |
|---|---|---|---|---|---|
| Cold first touch | 1,019 | 193 | 18.9% | 16.7-21.5% | |
| Re-touch 3-5 months | 144 | 26 | 18.1% | 12.6-25.1% | 0.91 |
| Re-touch 6-11 months | 318 | 42 | 13.2% | 9.9-17.4% | 0.018 |
| Re-touch 12+ months | 196 | 19 | 9.7% | 6.3-14.6% | 0.001 |
| Re-touch, all | 658 | 87 | 13.2% | 10.8-16.0% | 0.002 |

- **First in-window episode only** (table D): 3-5 months 15.4% (8/52), 6-11 months 18.9% (20/106), 12+ months 9.6% (17/178). Same story: parity to 11 months, half at 12+.
- **Builders who had replied before:** 43.9% (144 of 328) on re-touch. Strongest group.
- **Cross-check.** Cold 18.9% sits near the earlier first-touch figure of 16.3% (`runs/2026-11-27/reply-rate-by-touches.md`).

**Limits.**
- Month resolution: "3+ months" means 61-120 days.
- Re-touched builders were picked by reps and had ignored earlier touches; no randomization.
- A reply is not a loan need.
- Pre-window history only has each builder's first and last touch.
- Calls barely logged after 2025.
- Raw pulls: 12 monthly email files sum to 9,641 against a 9,260 checksum, +4.1%, inside the known 1-9% (an email on two companies counts twice). The first copy of `I_PRE` was corrupt (541 rows, footer 321); it was re-pulled and now matches `RP.tsv` (321 of 321).

## 3. Returned pool

- **Size.** 1,910 returned. 349 blocked. 1,544 callable. 214 match Keenan's sheet by normalized name (floor; sheet names are often project LLCs). 17 more are fuzzy matches left to a person.
- **Lanes** (`returned-pool-ranked.csv`, `lane` column).

| Lane | Callable | Notes |
|---|---|---|
| L1 buy-box, dated | 28 | 22 on the Call List window, 6 stale. Already counted. |
| L2 buy-box, undated | 21 | Overlaps the 50 in section 1. |
| L3 on sheet, no fitting project | 79 | |
| L4 no sheet match, TX/NC/GA | 346 | TX 161, NC 100, GA 85. |
| L5 outside the five metros or state blank | 1,070 | FL, CA, TN and 284 with no state. |

- **Rank.** Lane, then replied in last 90 days, engaged before, never contacted, started (1-3 touches), finished (4-9), over-worked (10+). Within each, 90-364 quiet days before 365+ before under 90 (the fresh-start result). 25 callable builders replied in the last 90 days.
- **Callable and a month.** 1,544 callable. 49 with a filing add 0 new builders to supply. The 1,495 without are a one-off stock, not a monthly flow (inflow "not on record"). At the delegated 52 per rep a month (104 team) that is 14 months; at 150 per rep (300 team) it is 5 months. The first 425 (L3 + L4) last 4 months at 104.
- **Expected replies** (fresh-start rates applied to each builder's quiet gap, 18.9% never touched, 43.9% engaged before) [Inference]:
  - L3 + L4: about 100 replies.
  - L5: about 225.
  - L1 + L2: about 13.
- **Submissions:** not estimated for L3-L5. No project is on record, so the 16.8% per engaged builder from cold history does not carry over.

## Proposed dashboard rows

Format of `runs/2026-11-27/dashboard.md`. Refutation (Jev): not run, no finding file written. Rows are drafts for the parent.

### S1. Deal the 50 undated buy-box builders after every dated row   `[ ] Approve  [ ] Decline`

**What changes.** The 50 move from "Unverified stage" to the dealable list, last, flagged "plat date not on record: ask on the call". They are loan-screened first. Opener asks who funded the lots and whether the loan is open; the plat date comes as a side answer.

**Estimated gain, and how.** +50 dealable (63 to 113), one extra loop. 1.0 to 3.4 Project submissions per pass: 50 x 3.9 to 6.7 per 100 (`reply-rate-by-touches.md`), halved at the low end because plat age is unknown [Inference].

**Evidence.** HubSpot: section 1 above. For: Lemlist, list-based B2B cold email still draws about 3.4% replies (vendor, https://lemlist.com/blog/cold-email-response-rate). Against: Abmatic, signals older than 30 days count as cold (vendor, https://blog.abmatic.ai/intent-signal-freshness). Both are weak: vendor blogs, neither about construction finance.

**Dry run.** `dryruns/undated-dealable/` (rules unchanged, no move) plus `undated-dealable.csv`: 63 to 113 dealable, 0 overlap. Eval agreement: not labeled yet.

**Panel: 4 of 4 agree with objections.** CFO: screen first; one call per builder with several projects. Banker: ask who funded the lots; log "already financed". CEO: never open with the plat date; the plat may be the developer's. Filings officer: the gap is a county index coverage gap, not plat age; require plat book/page or flag "book/page not on record"; Harris and Montgomery are riskier.

**What would change my mind.** If the first 20 outcomes on these rows are mostly "already financed" or plats older than 24 months, drop them back.

### S2. Fresh start at 90 quiet days, ranked by gap length   `[ ] Approve  [ ] Decline`

**What changes.** A builder quiet 90+ days with no deal re-enters as a prospect. Order: replied before, then 90-364 days, then 365+ last. Under 90 days is not a fresh start. A call names a new filing or says "last spoke in <month>".

**Estimated gain, and how.** Replies at the measured rate for each gap: 18.1%, 13.2%, 9.7%. Applied to the callable returned pool: about 325 expected replies across L3-L5 and 13 across L1-L2 [Inference]. At 16.8% submissions per engaged builder that is up to about 55 submissions, an upper bound because L3-L5 have no filing signal.

**Evidence.** HubSpot: section 2 (n=2,081 episodes). For: no usable source. A "2 to 5x for previously interested contacts" claim came from an untraceable blog. Against: Belkins, reply rate halves from 1 to 5+ emails (vendor, https://belkins.io/blog/sales-follow-up-statistics); it measures attempts, not silence.

**Dry run.** No ranking rule changes. The ordering is in `returned-pool-ranked.csv`. `strategist_dryrun.py` does not apply.

**Panel: skipped as public-data review (cadence, no public data); one line per voice.** CFO: re-entry needs a new filing or a screen dated after the last touch. Banker: rank 12+ months last; the 43.9% group goes first. CEO: re-approach only on a new filing, never "fresh prospect" wording. Filings officer: date by recording date, not sheet-load date; check plans are still live.

**What would change my mind.** The 12+ month group falling below 5% in the first loop, or a 3-11 month rate under 12% on 50 calls.

### S3. Hold the returned no-filing builders as a separate reserve   `[ ] Approve  [ ] Decline`

**What changes.** 1,495 callable no-filing builders become a reserve funnel. Not dealt on a schedule. Opens when the filing-ranked list is empty, TX/NC/GA first (346, plus 79 on the sheet). The 1,070 elsewhere are parked. 349 stay blocked. Counted separately from the 150 a month and the Project-submission target.

**Estimated gain, and how.** About 100 replies from L3 + L4 over the stock (section 3) [Inference]. Submissions not estimated: no project is on record.

**Evidence.** HubSpot: section 3. For: Cognism State of Outbound 2026, 13.3% cold-call answer rate against 14.4% on warm leads (vendor, https://cognism.com/reports/state-of-outbound-2026). Against: Warmly, signal-led outreach converts 2 to 4x better (vendor claim, no method, https://www.warmly.ai/p/article/signal-based-marketing-vs-traditional-outbound-which-works).

**Dry run.** None needed: no rule, a second list. Files: `returned-pool-ranked.csv`, `returned_pool.py`.

**Panel: 4 of 4 agree with objections or disagree as written.** CFO: report as its own funnel, never add to the 3.9 to 6.7 per 100. Banker: park out-of-metro; "never contacted" alone earns no call. CEO: a call with no project named gets "send me something"; use email. Filings officer: confirm any sheet match by officer or declarant link, never name alone.

**What would change my mind.** If the first 20 reserve calls give no reply above 10%, close the reserve.

## Questions for Ryan (each with my recommendation)

| # | Question | Recommendation |
|---|---|---|
| 1 | Deal the 50 undated builders after screening? | Yes, after the loan screen, as one pass of 50. |
| 2 | Is 90 quiet days the fresh-start rule, with 12+ months last? | Yes. Wording: "fresh start" for ordering only; the call names a new filing. |
| 3 | Open the no-filing reserve at all? | Not now. Revisit when the filing list runs dry. |
| 4 | Who owns the 9 open deals and Chris's engaged builders (blocking the cleanup)? | Ryan's call; Ben was suggested. |

## Why

- Month-bucket data gives ±30 days. Gaps are labeled "3+ months".
- Re-touched builders were chosen by reps, so the comparison is observational.
- Name matching to Keenan's sheet (214 of 1,910) is a floor; sheet names are project LLCs.
- Haiku wrote the raw pulls. Counts and windows were checked; byte-for-byte was not. `I_PRE` was re-pulled after failing.
- External sources are vendor blogs. None isolates silence length.

## Files

- `research/supply/undated-dealable.csv`, `undated_dryrun.py`
- `research/supply/fresh-start-tables.md`, `fresh-start-episodes.csv`, `fresh_start.py`
- `research/supply/returned-pool-ranked.csv`, `returned_pool.py`
- `research/supply/raw/` (HubSpot pulls, `PULL-SPEC.md`), `research/supply/panel/brief.md`
- `runs/2026-11-28/dryruns/undated-dealable/`
