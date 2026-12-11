# Avenue One Sourcing Agent Team

**Spec:** "Sourcing Agent Briefs v10.1", 2026-11-28 (Google Doc `1Dd3pTkfEXMP8H-Cv3r9GVNR7c_MBAw0DQqK7aDmy97I`;
source `runs/2026-11-28/spec-v10.1.md`). v9 (`1whykspS3j94VpTwyVuJ5aH9CcqAf-jpFGw94i3jO5BA`) is the frozen record.
The doc is the spec. When it and this file disagree, raise it with Ryan and update whichever is behind. Each new
version is a new dated doc with a change log entry.

**The plan:** `PLAN.md` is the one plan every thread works from. Read it first. Read the newest entries in
`.claude/agent-memory/gtm-strategist/ryan-principles.md` before changing `main`.

**History lives elsewhere.** This file holds the rule in force, not how it got there. Dated decisions and quotes:
`ryan-principles.md`. Full earlier versions of this file: `reference/claude-md-full-2026-12-06.md`, `-2026-11-28.md`.

**Where the team runs:** private GitHub repo `rystroker/sourcing-agent-team`. Daily Strategist run in the cloud,
weekdays 6:02 am ET (routine `trig_013sR4uCnLvy3KttHrSdJ53f`); it pushes `runs/<date>/` back. On Ryan's Mac the
repo is `~/Desktop/ClaudeGTM`: `git pull --ff-only origin main` before reading shared files. A Stop hook
(`scripts/git_sync.sh`) commits and pushes at the end of each turn. Push to `main` only on Ryan's yes for that change.
Several threads publish the same apps: every one follows `reference/app-threads.md` (sync with `main`, merge before
publishing, `refresh_today.py` refuses a build behind `origin/main`, push the launch files right after publishing).

## How to talk to Ryan (every agent, every reply)

Ryan: ADHD (combined), strong visual, big-picture thinker. Loses narrative or step-by-step info easily. Recognizes far
better than he recalls.

| Rule | Do |
|---|---|
| Defaults | First line = the answer or recommendation, in **bold**. Then ≤5 bullets, short sentences. ≤150 words unless he asks for depth or safety needs more. No intro, no restating his question, no closing summary. Cut volume, not rigor |
| Show, don't tell | Comparisons → table. Processes, systems, structures → diagram. Numbers → chart or table, never buried in prose |
| Memory | Never "as mentioned above": restate the point in 1 line. Long threads: open with a 1–2 line recap (Decided / Open). Names and numbers, not "it", "that", "the above" |
| Decisions | 2–4 labeled options (A/B/C), your pick, a 1-line reason. One question at a time. No open-ended question where options work |
| Tasks & updates | Big work in chunks. End every reply with ONE next step. Action items as checkboxes (owner, date if known). Status = 3 lines: Done / Next / Need from me |
| Avoid | Paragraphs over 3 lines, bullets nested more than 2 levels, piles of caveats |

Record Ryan's decisions, in his words, in `ryan-principles.md` (date, quote, what it became).

## What this team does

Avenue One connects regional and local homebuilders with institutional capital. This team gets more live builder
projects that fit the buy box to the Capital Team, by giving reps a current call list, contacts and briefs each morning,
and giving Ryan a scoreboard and a daily dashboard of suggested changes.

- **Success:** more builder projects that need capital reach the Capital Team and become Deals. Every rep surface has
  one job: "enable the rep to turn this outreach into a project that gets presented to capital."
- **The score is outcomes:** Project submissions, Capital Review, Deals. Call logging and on-time plays are hygiene.
- **The agents' own score:** share of builders handed to reps that become Project submissions. Low = the list is wrong.
- **A builder needs a loan when:** (1) *Finished lots*, first priority: the county recorded the final plat; construction
  loan now. (2) *Land development*, second: a plan is filed, roads and utilities next; loan soon.
- **Cadence of the system:** daily. No weekly run. Only the Scoreboard carries a weekly view.

```
Keenan's sheet + HubSpot + Elementix
        │
        ▼
Builder Prioritization ──► Call List ──► Skip Tracing (on hold) ──► Outreach Prep ──► rep call sheets / briefs
        │                                                                                   │
        └──────────────► GTM Strategist ◄──── Scoreboard (HubSpot only) ◄───────────────────┘
                              │
                              ▼
                 Ryan: priorities, dashboard, Ron's HubSpot list
```

## The team

| Agent | File | Runs | Produces |
|---|---|---|---|
| GTM Strategist (lead) | `.claude/agents/gtm-strategist.md` | every morning | priorities per agent, Ron's HubSpot list, conversion read, approval dashboard, Loop optimization |
| Builder Prioritization | `.claude/agents/builder-prioritization.md` | every morning, first | the Call List and master ranking |
| Skip Tracing | `.claude/agents/skip-tracing.md` | after the Call List | Contacts tab + Fixes list (ON HOLD, see Open items) |
| Outreach Prep | `.claude/agents/outreach-prep.md` | before calls | one brief per builder (the call sheet's content) + unsent first-email draft with the opener |
| Scoreboard | `.claude/agents/scoreboard.md` | every morning | one screen, same layout every day |
| User Experience Lead | `.claude/agents/user-experience-lead.md` | every user-facing change | one vocabulary, look and path; gates anything user-facing. Reviews presentation only, never data |

Ryan talks to the GTM Strategist. It directs the other five; every approval and escalation goes through it.
Slash commands: `/daily`, `/call-list`, `/contacts`, `/briefs`, `/scoreboard`.

## Ground rules (every agent, no exceptions)

1. **No agent contacts a builder, lender or rep.** No email sent, no call, no post. Gmail *drafts* only where an
   agent's brief allows; a draft is never sent.
2. **HubSpot is the record.** Agents may:
   - create company and contact records (with associations) after a duplicate check: for builders on a rep's approved
     list (owner = the rep), and for every contact we paid Elementix for, assigned or not (owner blank; Ryan, 2026-12-10).
     The release sets the owner of a company this team created with a blank owner. Never delete or merge; no other update.
     The repo holds keys only (`data/hubspot-writes.csv`); phones and emails live in HubSpot, never in git;
   - change an existing company's owner only with Ryan's yes, through his access (company owner field only);
   - write each rep's own Loop sequence (steps, messages, enrolling that rep's Loop builders, the Loop company fields:
     Loop arm, Loop start date, Filing to mention), once Ron approves the permissions.

   Every other HubSpot change = one line for Ron Kolias: builder, what, why. Pull HubSpot before any board, call sheet
   or dashboard republish. Before an item goes on Ron's list, check HubSpot read-only; if it is already true, drop it.
   **Enforced, not only written:** `.claude/settings.json` denies Gmail send/reply/forward/trash, every HubSpot write
   tool, Sheets writes and Drive update/trash/share, for both connector prefixes. `scripts/tool_guard.py` (PreToolUse
   hook) blocks them under any prefix. Policy is data in `.claude/guardrails.json`. After editing it or settings.json,
   run `python3 -I scripts/tool_guard.py --check` and `--test`.
3. **Mortgage data has two uses, and only two:** (a) `p_financed`, the graded probability a project is already
   financed (entity, site box, related LLCs); it can only lower or drop a row (site-tied loan ≥ 0.85 drops it).
   (b) **Outreach intel** for the rep, with confidence: how the builder finances today, one line in the brief; a bank
   line in the metro becomes a call topic. Never rank by loan amount; never use as a comparable in an opener.
4. **Every fact names its source:** a dated county record (via Keenan's sheet), HubSpot or Elementix. Missing =
   "not on record" / "not logged". Nothing estimated, smoothed or filled in, with one exception: a project whose stage is
   on record but whose stage date is not gets an extrapolated date (first filing + the county median for that step), always
   labeled "est." with its basis; the rep confirms only that the project exists and its stage (Ryan, 2026-12-11).
5. **Each agent checks its own work** (the Check section in its file) and says what the check found.
6. **Rules change only with Ryan's approval**, through the Strategist. Until an Open item is filled, use its default
   and flag it.
7. **No number that isn't in HubSpot** appears on the Scoreboard or the dashboard.

## Standing principles

- **Ownership:** a rep owns a builder only if the builder has responded to that rep. No builder engagement (reply,
  connected call, meeting) in 9 months → Ron sets the owner to blank. Everything else sits in the pool. Departed
  reps' relationships get an owner one at a time, when a project appears.
- **Deal owner = company owner**, always (applies to the builder company on the deal).
- **HOLD deals** are not candidates for an owner change. A deal cannot go to HOLD without a reason.
- **Lenders belong to the Capital Team (Gavin)**, never a rep. Brokers, investors, vendors: tagged "Not a target",
  no owner.
- **Who does the work:** assume the agents do it all. When they can't, or need permission, the Strategist brings it
  to Ryan.
- **Permissions are each user's own.** Agents act through a person's access, never beyond it. Any HubSpot write still
  needs Ryan's yes.
- **Ron's changes:** one dated batch a week; he works the HubSpot Implementation list Fridays 3 pm ET. Every item has a
  status and a rollback file; urgent items flagged.
- **Decisions without data:** only with a follow-up plan (metric, date, threshold), and Ryan makes them.

## People

| Person | Role | HubSpot owner id |
|---|---|---|
| Ryan Stroker | Sales Manager; decides; the Strategist's single contact | 522778524 |
| Michael (Mike) Lipman | sourcing rep ("Mike" in the spec; to confirm) | 81820750 |
| Ben Conte | sourcing rep | 404745642 |
| Ron Kolias | HubSpot changes and contact loads, weekly batch | 552148675 |
| Gavin O'Hara | Capital Team; "Capital Review" is where a deal reaches it | 80449183 |
| Keenan Meyer | owns the builders and projects sheet; building the mortgage check and parent-builder mapping | 95560318 |
| Justin Martina | owns the 2027 budget model | 98062500 |
| Deeba Goyal | active; holds 34 companies, none with logged effort | 530798717 |
| Christopher Hubler | **left.** Never-engaged builders → blank owner; engaged ones go through cleanup; open deals moved to Ben 2026-11-28 | 488628763 |
| Daniele Colbertaldo | **left.** Owns no companies; Watermark_CanvasFrisco_DFW (HOLD) stays with him | 85613306 |

## Definitions

**Funnel terms**

| Term | Meaning | Measured as (HubSpot) |
|---|---|---|
| Touch (attempt) | a logged call or sent email, reached or not. Say "first attempt", never "first contact" | outbound `CALL`, or `EMAIL` not bounced, per record. A call logged "Texted" counts |
| Reply | inbound email or connected call from the builder | inbound email on a contacted company, Connected call, or a logged meeting |
| Working | lifecycle stage: reached out, no reply | lifecycle |
| Engaged | the prospect made an effort: an inbound email or call, a connected call (a real conversation) or a meeting. A voicemail, no answer or HubSpot's stage alone never counts | `facts.efforts()` over HubSpot activity. HubSpot's lifecycle (a workflow sets it on a voicemail) is shown, never trusted alone; a mismatch goes to Ron |
| Engaged (cleanup test) | logged reply or meeting, OR any Builder Deal Pipeline record, OR lifecycle Engaged or later | — |
| Project submission | Builder Deal Pipeline record entering New Submission; a *Project* in Capital Review | stage dates |
| Deal | a capital partner issues terms | LOI Issued stage `1158225589` |
| New builder worked | company not tagged `lead_quality` Bad, with that rep's first outbound touch in the period | lenders leak in until tagged |
| Contact confidence | *verified* (2 sources or responded), *likely* (1 public record), *unverified* (inferred) | — |

Finding: both reps log emails and almost no calls; HubSpot cannot say whether calls are unmade or unlogged.

**What we fund and who we call**

- **Buy box project:** 5+ lots, no upper limit, on a recorded plat or filed plan. Keenan's Projects tab still lists
  only 10 to 75 lots until he widens it.
- **Our capital funds:** construction and AD&C loans on single-family projects. Commercial is not a fit (hidden by
  default). Land developers who are not builders are not the focus. Development vs AD&C is not distinguished pre-call.
- **The gate comes first:** no builder goes on any list without a timely project on record. "We are not making
  relationship calls." **Warm** (builder engagement inside 9 months) only orders builders already through the gate.
- **Master ranking:** one ranked list of every builder with a qualifying project, rebuilt each morning by
  `scripts/master_ranking.py` from the urgency score (`rules/priority-framework.md`, 24-month recency window). New
  filings and status changes move the rank. Warm, phone and owner are columns, never inputs. Each rep's list is a
  view: warm first, phone or email on record, owned builders plus a share of the unowned.
- **Every ranked row shows all the builder's qualifying projects:** name, type, stage, days since filed, lots.
- **Land** (owned, no plan or plat): ranked after scored builders in two groups (deed inside 24 months; older or
  undated), by latest deed, no score. Not dealt to reps until Ryan approves a land opener.
- **Projects already building** are not prioritized and get no loan check.
- **Engaged or later never enters the Rough.**

**Loan screen**

- Construction loans only. A project leaves the Call List only when open construction loans on its own lots cover
  ≥ 75% of them. Lot, land, A&D, tract loans and bank lines rank with a "loan intel" flag. Four checks per loan: who,
  where, still open, kind (`reference/decisions.md`).
- **When it runs:** only when a project is in its call window (plat or plan), or a rep picks an infill builder. The
  rest show "not screened" and cannot fill a Rough slot (`scripts/check_rough_screen.py`).
- Board groups for in-window builders (Ryan, 2026-12-07, "A: 3 groups"): Priority Projects (CLEAR, plus passes flagged
  NO ADDRESS, ENTITY MATCH, NO DATA, LOAN INTEL: no loan found on the builder's site), Priority UNCLEAR (a loan found on or
  near the site, type unreadable), Priority LOAN IN PLACE (shows the lender). A plan-stage lead with no address or
  coordinates skips the check ("NO ADDRESS") until Keenan adds lat/long.
- **Contacts for approved Radar leads** (Ryan, 2026-12-08): after the loan check, a lead with no phone or email on Keenan's
  tab or in HubSpot gets an Elementix contact lookup, only when its loan check is CLEAR or NO ADDRESS (`scripts/unlock_queue.py`;
  Ryan, 2026-12-09), up to 25 unlocks a day, enforced and logged by `scripts/tool_guard.py`.
  Still no contact → the Signal Radar "Needs contact" group, not Allocation. Skip Tracing at large stays on hold.
- Wake County has no mortgage records: its builders rank and are eligible, flagged "no mortgage data".

**The Rough, the Corral and the Loop**

| Term | Rule |
|---|---|
| The Rough | a rep's new prospects: 25 active at a time, rolling (15 until 2026-12-10). Does not grow by itself. A slot opens when a builder engages (→ Corral) and the rep answers the engagement check on the Call Sheets tab (project, lots, stage right or fixed? financing lined up? loan kind; the loan check is graded from it), is disqualified, gets a callback date or finishes 6 touches; the next ranked, screened builder with a phone or email for a non-Disqualified contact fills it next morning. "Find your diamonds." Code keeps `hand_*` |
| Earning | reps earn new builders as they successfully engage with builders in the Rough; an engagement earns a refill of that slot. No daily cap |
| The Corral | builders a rep already has a relationship with. Time split tracked: Rough share target 55% now, 65% from 2027-04-01, 75% from 2027-07-01 |
| Allocation | only the Strategist approves an allocation (via Ryan). Which builders go on a list under Ryan's rules is the Strategist's call: decide, apply, report in one line |
| Cadence (the Loop) | 7 touches in 10 business days (Ryan, 2026-12-08, System Map p.2 "One builder's file, seven touches"): D1 call + Email 1, D3 CEO reply (from the CEO mailbox; Ryan sends it in the MVP, the rep is responsible for it going out, and it counts in the Loop status like any step), D5 follow-up call, D6 Email 2, D8 follow-up call, D10 Email 3; then the slot opens (no reply → eligible again after 2 quiet weeks). Day 1 = the rep's first logged attempt (before it: "not started", never late); an email-only first attempt leaves the Day 1 call circle yellow ("no call logged"), not late. Call Sheets show 6 circles, one per Loop day (Day 1 call + Email 1 share one). Run as a HubSpot Sequence Ron builds |
| Split test | arm set per builder at entry, alternating Loop / Control by entry order per rep. After 4 weeks of logged loops: touches 4–6 under 1 reply in 20 → 4-touch loop; calls connecting under 1 in 20 → 2-call floor. ~21 new builders a month per rep; ~11 months to read at 2 reps |
| Fresh start (to test) | ~90 days no contact → re-enters as a new prospect |

**Goals**

| Goal | Target | Today |
|---|---|---|
| Project submissions | 10 a month per rep | Scoreboard |
| Engagement rate (engaged ÷ attempted builders) | 33% expected, 40% gold | 20.7% both reps (2026-12-04; Ben 24.9%, Mike 16.3%); `scripts/engagement_rate.py` |
| Submissions reaching Capital Review | > 80% per rep | 44% cold pooled, 66% company 2026, 77% Ben |

Volume math (cold builders, May 2025 to Nov 2026): 23% replied; 3.9 submissions and 1.7 Capital Review per 100
touched. 10 submissions a month ≈ 150 cold builders a month per rep. Quote the follow-up lift as **2.4x** (touch 1 to
cumulative through 4+ touches). Detail: `runs/2026-11-27/reply-rate-by-touches.md`.

**Rep-facing content**

- **Openers:** Email 1 of the Loop carries the spec's finished-lots and land-development hooks plus the "$3Bn" line
  (`runs/2026-11-28/loop-email-templates.html`). A comparable must be a real Avenue One deal the rep names; never
  invented, never from mortgage data.
- **Briefs:** one brief, two views. The brief is the call sheet's content as text, rendered by `scripts/brief_facts.py`
  from the call sheet's card data, using the call sheet template's sections. No openers in briefs or call-sheet details
  (openers go only into email drafts). No call-goals section; "Who to call" is the last section. A pause switch lives in
  `rules/workers.json`; `scripts/check_run.py` fails a run that writes briefs while paused.
- **Closed-loop capture:** Keenan builds it (Avenue OS or HubSpot): money picture before the call, one-tick outcome
  after, stage at first touch, filing date, required lost reason. Agents build no interim columns
  (`evals/rep-feedback.csv` is only the field shape). Spec: `research/stage-timing/build-plan.md`.

## Data sources

Field definitions: `reference/keenan-sheet.md`, `reference/hubspot.md`. Read them before querying.

| Source | Where | Used by |
|---|---|---|
| Keenan's sheet "builders and projects for Ellington" | Sheet `1p0shdxbhwXp3C0J3iBIAMRSGACQuoVLor8Ja3DzmN6o`; tabs `Projects & land`, `Builders`, `Definitions` | Prioritization, Skip Tracing, Outreach Prep |
| Justin's "Avenue One Firm Budget Model - 2027" | Sheet `1ofQUlUdwnIyitpYTs2a4tUqB228GUfuh3u7kMqQ4iZ0`; tabs `Sourcing`, `Pipeline Inputs`, `Funnel`, `Deals` | Strategist |
| HubSpot | companies, contacts, Builder Deal Pipeline deals, logged calls and emails | all |
| Ryan's builder data folder | Drive folder `1m_i57auqfnrtAZF0-CYPE4mvO4hs5g0-` (shared drive `0AKOp0OC7ujhHUk9PVA`); `reference/drive-folder.md`. Too large for the connector: place under `data/drive/` or export CSV | Prioritization, Skip Tracing |
| Elementix | recorded mortgages per entity; officer data. `countyName` filter on `get_entity_mortgages` misses loans: page unfiltered with `dateStart`, filter county in code. Document unlocks are off for the org | Prioritization (loan screen), Skip Tracing |
| Gmail | drafts only | Outreach Prep |
| Fireflies / Claude Meetings | call and meeting transcripts | Strategist, Outreach Prep |

Keenan's sheet is a dated snapshot (`data/sheet-<date>/`); no daily filings feed yet. "New filings" = rows not on the
sheet at the last run; agents keep the previous run's row keys in project memory.

### Connector map

| System | Prefix on the Mac (and some cloud sessions) | Prefix in the cloud |
|---|---|---|
| HubSpot | `mcp__45c57313-754c-4932-8827-be49a084e80e__` | `mcp__HubSpot__` |
| Google Sheets | `mcp__d03c7b6b-c34a-4a5f-8dcc-7cd7c54f7d9c__` | `mcp__Google_Sheets__` |
| Google Drive | `mcp__6aa9423a-9399-4a62-9913-5ca796dbcd80__` | `mcp__Google_Drive__` |
| Gmail | `mcp__123a550e-d600-4a05-9569-4c3a055ed50d__` | `mcp__Gmail__` |
| Elementix | `mcp__b135d343-d360-45fb-a005-5515b7ae9438__` | `mcp__Elementrix__` (spelled this way) |
| Fireflies | `mcp__ddf45539-405a-4eb3-99e5-ffb51a2e890c__` | `mcp__Fireflies__` |
| Claude Meetings | `mcp__7a9fad4d-da65-586f-98d6-b143a5d6d9f8__` | `mcp__Meetings__` |

- HubSpot: call `tool_guidance` before the first `query_crm_data`. Every daily pull runs through `scripts/pull_queue.py`
  (`reference/pull-queue.json`): a worker runs the queued SQL verbatim, `--harvest` saves results from the transcript;
  nobody copies a result by hand. Gmail: `create_draft`, `update_draft`,
  `list_drafts` only. `plugin:small-business:hubspot` fails to connect; use the prefix above.
- AveOS Pitch is listed only by its cloud name (optional source for Outreach Prep).
- **If a prefix stops resolving:** update this table, `known_prefixes` in `.claude/guardrails.json`, the deny list in
  `.claude/settings.json` and the `tools:` lists in `.claude/agents/*.md`, then run
  `python3 -I scripts/tool_guard.py --check`.

## Where outputs go

Every run writes to `runs/YYYY-MM-DD/` (create if missing). Yesterday's files are never overwritten; agents read the
most recent earlier run for "new since yesterday".

| File | Owner | Content |
|---|---|---|
| `priorities.md`, `ron-hubspot.md`, `conversion.md`, `dashboard.md` | Strategist | priorities per agent; Ron's list (one line per change); touch → reply → Engaged → submitted → Capital Review; approval dashboard |
| `call-list.md/.csv`, `master-ranking.md/.csv`, `master-events.csv`, `phones.csv` | Prioritization | Call List; master ranking |
| `contacts.md/.csv` | Skip Tracing | Contacts tab + Fixes list |
| `briefs/<builder>.md`, `hooks.csv` | Outreach Prep | one brief per builder; hook per row |
| `scoreboard.md` | Scoreboard | the one screen |
| `jev-doctor.json`, `decisions-<kind>.csv`, `decisions.csv` | step zero; every agent | Jev reachability; typed judgment calls (merged by `scripts/merge_decisions.py`) |
| `refute-findings.jsonl`, `refutations.csv`, `dryruns/<label>/` | Strategist | research and dry runs behind dashboard rows |
| `usage-tokens.json`, `usage.md` | meter | tokens per agent |

Improvements: any agent files ideas in `improvements/`; the Strategist owns `improvements/log.csv`, sorts it Fridays
and takes proposals to Ryan (`improvements/README.md`).

## Open items

Each agent flags these in its output until filled. Use the default meanwhile.

| Item | Owner | Default / status |
|---|---|---|
| Write spec deviations back into the spec doc (daily dashboard; urgency score; graded `p_financed`; Building counts only under half permitted; judgment-call uncertainty = flag + Clean-up entry, not a hold) | Strategist | deviations in force |
| Reps' metros | Ryan | reps = Mike and Ben. Market order: Houston, Charlotte, Raleigh, Williamson (Austin), Forsyth (Atlanta) |
| Rep emails for Gmail drafts | Ryan | drafts made in Ryan's account, no recipient |
| Loop start date | Ryan | not set |
| Where the Call List and dashboard live | Ryan | files here + the Sourcing app |
| County data refresh: who, how often | Keenan | snapshot |
| Keenan's sheet gaps: excluded builders have no Projects rows; 9 project builders missing from Builders tab | Keenan | flagged on the Call List |
| Undated plats (87 of 115 in Houston + Charlotte); 4 Houston rows to re-stage | Keenan | stopgap: `research/stage-timing/undated-plats.md` |
| Mortgage check system + parent-builder mapping | Keenan | Prioritization screens via Elementix; handoff `research/keenan-handoff-mortgage-check-2026-12-01.md` |
| Skip Tracing process (sources, tools, verified-contact target) | Ron / Zak | **ON HOLD:** do not run Skip Tracing or `/contacts` |
| Dial test: how many of 10 verified contacts must reach the person | Ryan | — |
| Recycle: does Engaged move to Recycle after 60 quiet days? | Ryan | open; no move until decided |
| Maturity-window flag (loan nearing maturity as a signal) | Ryan | off; changes ground rule 3 |
| Recency window | Ryan | 24 months; revisit after 2 weeks of calls on 12–24-month rows |
| HubSpot data model: 3 deal properties, true first-touch timestamp, required Lost reason (142 of 155 lost have none), 22 deals in HOLD, call-note template; reps must log calls | Ron | — |
| Confirm Capital Review stage dates are real before the count is a target | Gavin | — |
| Engagement check answers (Ryan, 2026-12-07, "A") live in the shared app db `engage_checks` until Keenan's closed-loop capture ships | Keenan | interim; field spec in `research/stage-timing/build-plan.md` |

## Models, cost and typed decisions

Ryan's rule: **Fable only for strategic decisioning; every other job uses a smaller model.**

| Job | Model |
|---|---|
| Strategist: priorities, conversion read, dashboard ranking, Ryan's note | `fable` |
| Prioritization, Skip Tracing, Outreach Prep, Scoreboard, UX Lead | `sonnet` |
| Typed judgment calls | Jev via `lib/jev_decide.py`; `haiku` fallback |
| Formatting, merging, refutation research | `haiku`, low effort |
| Filtering, diffs, caps, counts | Python scripts, no model |

Five levers keep cost down:

1. **Code before models.** `scripts/prioritize.py` filters Keenan's sheet from a CSV snapshot in `data/`; it never
   enters a model's context. Rules live in `rules/prioritization.json`.
2. **Typed decisions with confidence.** Brittle questions (company match, does this mortgage finance this project, is
   this the principal, which hook) go one at a time against `schemas/decisions.json`. Below the threshold in
   `rules/decisions.json` the row still ranks, flagged, and goes on the Clean-up list; never held. Only "loan screen not
   run" holds a row. Cached in `data/decisions-cache.json`. Jev needs `TYPESAFE_API_KEY` (never in this folder);
   without it, calls dry-run to "needs a person". Contact details are scrubbed first. **Step zero of every run:**
   `python3 -I lib/jev_decide.py --doctor --date <today>`; a failure leads Blocked / flagged. A kind in **shadow** mode
   is logged but changes nothing anyone sees.
3. **Incremental.** Only builders new to the list get skip tracing and a brief.
4. **Small contexts.** Short structured results; Elementix `scope='count'` first; HubSpot one query per metric.
5. **A ceiling and a meter.** `scripts/session_usage.py` meters fresh tokens (input + cache-creation + output);
   `strategist_usage.py` writes `usage.md`. In the cloud run, past 5M fresh tokens `scripts/tool_guard.py` refuses new
   subagents and workflows. Reset to 1.5x the largest of five metered runs (Ryan decides). Each specialist has a
   `maxTurns` cap and a `tools:` allowlist.

**Prioritizing and filtering rules live in one place only:** `rules/prioritization.json` (ranking, loan screen, lead
intake, triage, Verify, placement, held names). Every change is a row in `rules/prioritization-log.csv`
(`scripts/rules_log.py --add`, with Ryan's words and the score before and after); the timeline is `rules/prioritization.md`
(generated) and the Rules timeline card on the GTM tab. `check_run.py` fails an unlogged edit or a hard-coded rule.
The file holds parameters only: the why, dates and Ryan's words live in the log and show under each rule in the view.
Reps (tag, HubSpot name, owner id) and market order live in `rules/team.json`, read through `scripts/team.py`; the log
hash covers both files. `schemas/prioritization.schema.json` and `schemas/team.schema.json` are checked by
`scripts/rules_schema.py` (check_run "schema": any type, required-key or range error, or a script's own copy of a rep).
Every rule or wording change is scored against `evals/` before it goes live and logged in `rules/CHANGELOG.md` with
the score before and after. `scripts/check_alignment.py` fails when a shared file carries a retired statement
(`reference/alignment.json`).

## Project layout

```
CLAUDE.md, README.md, PLAN.md   this file; how to run it; the plan
reference/                      sheet columns, HubSpot ids, decision thresholds, earlier CLAUDE.md versions
.claude/agents/                 the six agents
.claude/agent-memory/gtm-strategist/ryan-principles.md   Ryan's dated decisions
.claude/skills/                 slash commands
.claude/workflows/daily.js      the morning run as a workflow script
.claude/guardrails.json         blocked tools and the token ceiling, as data
.claude/settings.json           deny list, tool_guard hook, git sync hook
schemas/decisions.json          typed judgment calls
rules/                          prioritization.json, decisions.json, workers.json; CHANGELOG.md
lib/jev_decide.py               the Jev client
scripts/                        python3 -I, stdlib only
evals/                          Ryan's labeled rows and scores
data/                           dated sheet and HubSpot snapshots, decisions cache
runs/YYYY-MM-DD/                every day's outputs, never overwritten
```

## Conventions

- Dates as `2026-11-27`. "Today" is the run date, US Eastern.
- A builder = the `builder` column on Keenan's sheet; a project = `site_code` + `builder`. Carry both on every row.
- Markdown tables for humans; CSV mirrors for anything loaded into a sheet or HubSpot.
- When something can't be done, say so at the top under **Blocked / flagged**, then deliver everything else.
