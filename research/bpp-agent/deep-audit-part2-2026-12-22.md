# Deep audit Part 2: the lead process as run, its failures and their root causes (2026-12-22)

Ryan, 2026-12-22: "Go on Part 2 of the BPP deep audit (still no fixes)." Measured against
`research/bpp-agent/process-spec.md`; lead counts from `scripts/process_audit.py --date 2026-12-22`. Read-only: repo
files, the GTM app db (`data_refreshes`, `loan_requests`), scheduled-task definitions, run session events, HubSpot
(read-only search on 4 builders). No fixes; "what would have to be true" is one line per root cause.

**Independent verification (trunk's fresh agent, 2026-12-22):** 7 of 10 claims confirmed as written, and 5 of 5 random
trace rows matched `gates.json`. Corrected here:
- Grand Homes and Shaddock Homes: no paid lookup was bought. The miss is blank `hubspot_company_ids` in their registry
  rows, while `call-list.csv` already carries the ids.
- RC4 restated: the gates do not read every qualifying project row. "Builder's best project" explains only the Call List.
- Refused pushes: the cause is unknown. The lead tables are not named as the trigger, because b38013b carried
  `leads.csv` and pushed fine.
- consolidated.csv is 670 rows, not 688.
- Of the 134 never-gated records, 7 are sites gated under another builder name (now named).

Files beside this one:

| File | Rows | What |
|---|---|---|
| `not-in-pool-2026-12-22.csv` | 20 | the 18 that passed every gate but are not in the Pool, plus the 2 read-backs not run; root cause per lead |
| `never-gated-2026-12-22.csv` | 134 | records that passed the prioritizer and never got a gate row; window order per record |
| `failures-2026-12-15-to-22.csv` | 31 | every blocked or refused run, hand fix and standing failure, with source, root cause and what alerted |
| `trace-2026-12-22.csv` | 8,361 | Part 1 trace (every record, state and status) |

## 1. Start: the 18 leads that passed every gate but are not in the Pool

| Group | Leads | What actually stops them (evidence) | Root cause |
|---|---|---|---|
| Possible HubSpot duplicate, waiting on Ryan | 4 | JS Development / Envision (since 12-17, release doc 12-17 1:55 PM ET); Marquis Homes & Co, William Ryan Homes Texas x2 (release doc 12-21 9:33 PM ET) | RC5 identity |
| Lead not created after approval | 2 | HAT GROUP, Moody Built Homes: company and contact in HubSpot, approved 12-21 evening, Lead missing | RC6 no owner / limit |
| No company in HubSpot | 1 | SFA Caywood No 2 (approved 12-17); the funnel log also puts it on the Radar ("no website found") the same day | RC6, RC7 |
| No usable contact after the contact lookup | 8 | lookup outcome bad_email 7, no_officer 1 (Hills of Kingswood 6A); Cates and Dickerson are mapped to HubSpot companies with 0 contacts; the others are not in HubSpot by name | RC6 (no owner, no limit) |
| **No usable contact, but HubSpot has one** | 2 builders, 3 leads (Grand Homes x2, Shaddock Homes x1) | HubSpot holds "Grand Homes" (id 45216075059, 14 contacts, owner Ben; the name ends in a carriage return) and "Shaddock Homes" (id 30637509730, 10 contacts). The gate reads "none on file (HubSpot checked first)": `call-list.csv` already carries those ids, but the registry rows (Bcd08fade, B94932147) have blank `hubspot_company_ids`. No paid lookup was bought (lookup ledger "no paid call"; no row in `elementix-unlocks.csv`). Grand Homes owned by Ben should also have been stopped as a worked builder | RC5 identity |
| Plus 2 read-backs never run (counted as "not run") | 2 | Keystone · Mayes Meadows, Plattner · Giordano. The gate says Needs HubSpot (not read back); the funnel log says Needs contact (Keystone, 12-18 / 12-21 / 12-22) and Needs email (Plattner) | RC7 two records |

Needs contact 11 = 8 with no contact anywhere + 3 whose builder HubSpot already holds. Needs HubSpot 7 = 4 + 2 + 1.
Per-lead detail: `not-in-pool-2026-12-22.csv`.

## 2. The 134 records that never reached the gates

- **Mechanism (code, not inference):** the gate engine reads three inputs only:
  - `call-list.csv`, the builder's best row (`gates.ranked_rows`);
  - `data/sheet-<d>/consolidated.csv` (`gates.sheet_rows`, 670 rows), a narrow list, not the full project table
    (`projects.csv` / `candidates.csv`);
  - the Radar leads (`leads.json`).
  73 of the 308 "other project" rows are gated because they appear on that list; the rest are not.
- **Where the 134 sit:** all 134 are "other project" (133) or "stale filing" (1) rows of `candidates.csv`, and **none
  is in any of the three inputs** (checked: 134 of 134).
- **Their builders:** 129 have another project gated, mostly held at timely, but these filings never get a gate row of
  their own. 7 of the 134 sites do have a gate row under a different builder name (multi-builder sites):
  - Brookline Homes · Cramerton Mills (gated as Thomas Construction & Restoration);
  - Brookline Homes · Eagle Park (as Madison Simmons Homes);
  - First America Homes · Granger Pines (as Signorelli Company);
  - ICG Homes · Earp Farm West (as Ken Harvey Homes);
  - NW Lake Wylie · Overlake (as Evans Coghill Homes II);
  - Peachtree Residential · South Shores (as NW Lake Wylie);
  - Terrenos Houston · Lincoln Park (as Savannah Plantation Homes).

  All 7 are held at timely.
- **Window:** 7 are in or near their call window (`facts.window` order 1–2):
  - Hopper Communities: Mountain Park Village, plan approved 12 days ago; BUCKLEY TERRACES, 25 days; Hollis Road Site, in review;
  - JR Homes · Chestnut Hill;
  - WEAVER HOMES · Land 2020;
  - City Choice Homes · Timbergrove Pines;
  - Risewell Homes · Bluffview.
- **The other 125:** order 5 (undated or out of window). The timely gate would likely hold them, but no gate ever ran.

## 3. The process as actually run vs the runbooks

| Step | Runbook says | What actually ran (evidence) | Diff |
|---|---|---|---|
| Load new leads | D-094: any load starts the full chain at once | No load trigger exists (scheduled tasks list). `market_data.py` rebuilds from the frozen workbook copy `data/workbook/2026-12-20`; last load 2026-12-20 (36 records) | not built |
| Morning run | CLAUDE.md: weekdays 6:02 AM ET | Trigger `trig_013sR4uCnLvy3KttHrSdJ53f`: **5:30 AM ET every day**; pushes `runs/<d>` and `data/` to main itself | schedule differs from CLAUDE.md |
| Data refresh | every 2 h, publish, record, push run files then lead tables (D-037), invoke the BPP agent while checks are not run (D-104) | Trigger `trig_01AbJ6UQjejX8V`: 7:37 AM to 5:37 PM ET, weekdays; Sunday via `trig_014Z4Jgsp…` (since 12-20). The task's own prompt says "commit and push to main" and has no Processing step; the agent was never invoked (no session, no report) | Processing never ran; split push merged 12-22 2:10 PM, after today's refusals |
| Gate run + coverage | `leads.py`, `gates.py`, `coverage.py` after every gate run | Ran in the morning run and refreshes; main's `coverage.json` is behind today's gate run because the 7:37 and 1:37 refresh files never reached main | runs, but its record is lost when a push is refused |
| Unrun checks (web, loan, parcel, re-checks) | prose in SKILL / release; D-104 agent | Worked by hand by whichever thread noticed: F23, F24, F25, F26 | no run owns them |
| Release | on Ryan's press; web → loan → paid contact → HubSpot creates → Pool (D-035) | Trigger `trig_01PX8Ri9…` on press; pushed to `release/<d>` branches until 12-18, to main after. 8 release docs since 12-16, all `done`, 9 approved leads still short of the Pool | "done" does not mean every lead reached the Pool |
| `load_approved --merge` | release step only | Needed in every rebuild; the refresh did not run it, so Pool showed 10 / Needs HubSpot 17 until a hand repair (F16) | step missing from the refresh |
| Health check | 7:06, 11:06, 3:06, 6:06 ET weekdays (health.md) | Trigger `trig_014efEL…` fires into the trunk at those times | runs; does not alert on "NOT PUSHED" in a done doc |

## 4. Every failure since 2026-12-15 (31), by root cause

Full register: `failures-2026-12-15-to-22.csv`. Each row names its source: lock doc id or commit.

| Root cause | Failures | Of which blocked or refused runs | Hand fixes | Leads affected today |
|---|---|---|---|---|
| RC1 A run's record (publish ledger) reaches main only by a later push that can fail, and any publisher outside it stops the next run | F05, F08–F10, F17–F22 (10) | 8 | 2 | 0 directly; all apps lag main |
| RC2 Work owned by no run: checks and steps that live only in prose or in another runbook | F02–F04, F16, F23–F25 (7) | 3 | 4 | 3 not run + 11 stale loan checks + 8 Pool leads (F16) |
| RC3 Code or output format merged without a rehearsal on live data | F06, F07, F11, F12, F15 (5) | 5 | 0 | 4 Rough builders nearly dropped (F11) |
| RC4 The gates do not read every qualifying project row (only a narrow consolidated list, call-list best rows and the leads) | F30 (standing) | 0 | 0 | **134 records, 7 in window** |
| RC5 Builder identity by name, through a registry with gaps and unresolved duplicates | F28 (part), F29 | 0 | 0 | 7 (4 duplicates, 3 Grand / Shaddock) |
| RC6 States with no owner and no time limit (needs HubSpot per lead, needs contact, waiting) | F28 (part) | 0 | 0 | 22 (14 waiting + 8 needs contact) + 3 needs HubSpot = 25 |
| RC7 Two records of one fact (lead placement: funnel log vs gate run; Rough: rough-state vs funnel log) | F27 | 1 standing gate block | 0 | 3 leads + 4 Rough builders |
| RC8 Outside sources trusted without a check at entry | F01 HubSpot result shape, F13 Keenan text encoding, F26 Elementix Wake assumption, F31 Keenan feed (4); F17/F20 cloud permission check counted under RC1 | 2 | 1 | 14 Wake leads with a stale NO DATA; every future load (F31) |
| RC9 The chain assumes a weekday morning run | F14 | 1 | 0 | weekend loads wait |

Outside dependencies, named:

| Dependency | Failures | How it failed |
|---|---|---|
| Keenan's lead feed / Market Data load | F13, F31 | text encoding reached the page; no path for a new load since 12-20 |
| Elementix | F26 | a coverage assumption ("Wake has no mortgage records") was written as a rule and never re-tested: 26 checks never run |
| HubSpot | F01, F28 | results in a shape the harvest cannot read; possible duplicates that only Ryan can settle |
| Cloud permission check | F17, F20 (then F18, F19, F21, F22) | denied as "Sensitive Information Leakage", no other reason given; cause unknown. Not deterministic: b38013b (6:39 AM) pushed fine with the same kind of commit, including `data/master-leads/leads.csv` |

### Five whys, top three

- **RC4 (134 never gated).** Why no gate row?
  - Not in any gate input.
  - The inputs are the consolidated list, the Call List's best rows and the leads.
  - The consolidated list is a narrow subset of the project table. The Call List's builder-best rule only explains why
    the Call List adds no other projects.
  - The gate engine reads these lists (D-048 "one path"), not the full project table.
  - **Design flaw:** the gates' project source is not every qualifying project row, but the spec's unit is every project.
- **RC6 (25 stuck, no owner).** Why do they sit?
  - Their state has no next step.
  - Needs contact, waiting and per-lead Needs HubSpot were defined as places to wait, not as work with an owner.
  - The spec records no owner or limit for them (process-spec "Gaps").
  - **Design flaw:** terminal-looking waiting states with no clock and no alert.
- **RC1 (10 failures).** Why did the 9:37 run stop?
  - Main's ledger lacked the 7:37 rows.
  - The 7:37 push was refused.
  - The cloud check judged the commit "Sensitive Information Leakage" (cause unknown; the same kind of commit passed at 6:39 AM).
  - The proof of a publish lives only in git, written after the publish.
  - **Design flaw:** the run's record depends on a later, refusable step, and the next run trusts only that record.

## 5. Every point that can fail or be skipped with no alert today

| # | Point | What happens | Alert today |
|---|---|---|---|
| S1 | Push refused after a publish | main lags the live pages; next refresh stops | none: "NOT PUSHED" sits in a `done` doc |
| S2 | A new load is never gated | records sit in Market Data | none (no load trigger, no morning check) |
| S3 | A builder's other projects | never gated (RC4) | none |
| S4 | Builder's registry row has no HubSpot id | "none on file" though HubSpot has contacts; worked builder not stopped (RC5) | none |
| S5 | A check worked only in prose | stays "not run" | coverage count: warning level "lead"; ladder push after 24 h, read only by the Strategist and health check |
| S6 | The BPP agent not invoked | the check list is never worked | none |
| S7 | Needs HubSpot, per lead | waits for days (since 12-17) | none per lead; only a release doc 30+ min |
| S8 | Needs contact / waiting | no next step | none |
| S9 | Stale loan result in the Pool | a financed project reaches a rep | `rechecks_due` warning; release re-check added 12-22 |
| S10 | Placement disagrees between funnel log and gate run | pages show different groups | none (funnel check covers the Rough only) |
| S11 | Outside publish on an app page | next refresh stops | the next refresh, not the moment it happens |
| S12 | `coverage.json` behind the gate run | the score shown is stale | health check, only when it runs (4 a day) |
| S13 | Weekend / Sunday | chain does not start without a morning run | Sunday prep trigger only |

## 6. Root causes ranked (leads + failures each explains)

| Rank | Root cause | Leads | Failures (runs + hand fixes) | What would have to be true |
|---|---|---|---|---|
| 1 | RC4 the gates do not read every qualifying project row | 134 | 0 | every qualifying project row in the Market Data table gets its own gate row |
| 2 | RC6 waiting states with no owner or limit | 25 | 0 | every non-terminal state has an owner, a time limit and an alert |
| 3 | RC2 work owned by no run | 22 | 7 | every check and step is a scheduled script or agent step with a completion record |
| 4 | RC8 outside sources unchecked at entry | 14 | 4 | each outside source is checked when it is read (shape, coverage, encoding, freshness) |
| 5 | RC1 the run's record depends on a later refusable push | 0 | 10 | a publish and its record are written in the same step, in a place the next run reads |
| 6 | RC5 identity by name through registry gaps | 7 | 0 | every builder resolves to one HubSpot company id before any contact or worked check |
| 7 | RC3 changes merged without a live rehearsal | 0 (4 near-miss) | 5 | every merge is rehearsed on today's live data before it reaches main |
| 8 | RC7 two records of one fact | 3 (+4 Rough) | 1 standing | each fact (placement, Rough slot) has one writer |
| 9 | RC9 weekday-only chain | 0 | 1 | the chain starts on any load, any day |

Counts overlap where a lead has two causes (Grand Homes: RC5, and RC6 once mapped). The not-in-Pool CSV gives each
lead one primary cause.

## Addendum: the 3:37 PM Data refresh (Ryan sent this session, 2026-12-22)

Session `session_0126ACQm9U4oZGUdREmzWRix`. Read from its events: final result, permission denials, subagent prompts.

| Finding | Evidence | Changes |
|---|---|---|
| **The split push (D-037) did not prevent the refusal.** Only the run files were committed (125 staged; Master Leads and Market Data tables left out), and the commit and push were still denied as "Sensitive Information Leakage" | the session's permission denial on its commit-and-push command; final line "push a refused (ledger rows not on main)" | F32. RC1 now 11 failures. Confirms the cause is not the lead tables |
| **The BPP agent was invoked for the first time** (subagent `builder-prioritization`, "BPP processing 2026-12-22", 3:42 PM). It was told to run the check list, with HubSpot read-only | Agent tool call in the session | Corrects §3: "Processing never ran" was true until 3:42 PM. Its outcome is not in the events read; the final line still reports "2 leads held" |
| **A HubSpot pull failed and the run went on.** `company-match/names` exceeded the result size twice; the company-match build then printed "ok … 346 builders; linked 342" | pull subagent report; refresh_today output | F33; new silent point S14 below |
| **The company match covers only "actionable" builders** (Roughs, Allocation leads, the board: 346). Grand Homes and Shaddock Homes are not among them, so HubSpot is never asked about them and their registry rows stay blank | `runs/2026-12-22/raw/company-match/plan.json` builders; `pull_company_match.py` docstring | Sharpens RC5: the contact check reads a registry that the company match never fills for gate-run builders outside that set |

| # | Point | What happens | Alert today |
|---|---|---|---|
| S14 | A scripted HubSpot pull fails (result too large) | the run continues; its build reports ok | none |
| S15 | Every scheduled refresh since 7:37 AM (5 of 5) | 3 published but their push was refused (7:37, 1:37, 3:37); 2 were blocked as a result (9:37, 11:37) | "NOT PUSHED" / "push a refused" text only |

## Addendum: blank Timeline on the Signal Radar

Wording corrected 2026-12-23: there is no "Projects & land" tab. `pl:` leads come from the Signal Explorer (Keenan's Market Data feed).
 (Ryan, 2026-12-23: "the timeline column on the signal radar is blank on more than half of these projects")

| Measure (2026-12-22 data, rows rebuilt as `make_gtm_app.triage_section` builds them) | Rows |
|---|---|
| Radar rows with a gate row | 328 |
| … from Keenan's lead tabs (`pi:`) | 306: Timeline shown on all 306 |
| … from the Signal Explorer (Keenan's Market Data feed; `pl:`) or the Call List (`cl:`), added by `explorer_radar_rows` | 22 |
| … of those, Timeline blank ("—") while the Timely gate **passed with a timing** | **16** |
| … of those 16, labeled "Development" while the gate's reason cites a plat or first permit (should read Construction) | **16** |

Examples:
- `pl:S-48121-02620` First Texas · Sutton Fields East Ph 2: gate "27 days past typical first permit"; Radar "—", Development.
- Also blank: `pl:S-48085-04339` and `pl:S-48121-02416` William Ryan; `pl:S-48085-04278` and `-04246` First Texas;
  `pl:S-48491-00134` GFO Lariat Secs; `pl:land:stewart-estates-ph-2` Moody; `pl:land:aero-country-east-addition…` HAT GROUP;
  Grand Homes x2; Shaddock; Hills of Kingswood 6A; J Veitch; Epcon.
- 4 of the 16 are in the Pool.

Root cause (F34, RC7: two records of one fact):
- The Timely gate computes timing from Keenan's sheet row.
- The Radar's `timeline()` recomputes it from the Radar row's `date` / `date_label`.
- For `pl:` / `cl:` rows, `explorer_radar_rows` fills `date` from the Signal Explorer `filed` field, which is empty for these rows.
- `timeline()` therefore returns no date and defaults the label to "Development". The view never reads the gate's verdict.

What would have to be true: one timing result per lead, written by the gate, read by every view.

Counts: RC7 now 2 failures (F27, F34). Leads affected: 3 + 16 (+4 Rough builders).
