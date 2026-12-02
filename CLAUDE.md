# Avenue One Sourcing Agent Team

Built from **"Sourcing Agent Briefs v10.1"**, 2026-11-28 (Google Doc `1Dd3pTkfEXMP8H-Cv3r9GVNR7c_MBAw0DQqK7aDmy97I`;
source `runs/2026-11-28/spec-v10.1.md`; v10 is Doc `1NIbIYVlqWgRFZioWew6pUhs4iUa5Wx4gIioPmiQ3idU`), which supersedes v9 (Google Doc `1whykspS3j94VpTwyVuJ5aH9CcqAf-jpFGw94i3jO5BA`,
2026-11-27, kept as the frozen record). Ryan, 2026-11-28: "Update the source doc to v10. It can evolve, and
should." The doc is the spec; when this file and the doc disagree, raise it with Ryan and update whichever is
behind. Each new version is a new dated doc with a change log entry.

**The plan (since 2026-12-01).** `PLAN.md` is the single plan every thread works from, approved by Ryan: a process the reps run
today, modules built behind it, one home per fact and one owner per decision. Read it before starting work, and read the newest
entries in `ryan-principles.md` before changing `main`.

**Where the team runs (since 2026-11-28).** This folder is the private GitHub repo
`rystroker/sourcing-agent-team`. The daily Strategist run happens in the cloud, weekdays
6:02 am Eastern, from what is on GitHub (routine `trig_013sR4uCnLvy3KttHrSdJ53f`), and pushes
its `runs/<date>/` back. On this Mac: pull before reading shared files
(`git pull --ff-only origin main`), and every change must be pushed. A Stop hook in
`.claude/settings.json` runs `scripts/git_sync.sh` at the end of each turn to commit and push;
a session started before the hook existed runs `bash scripts/git_sync.sh` by hand.

## What this team does

Avenue One connects regional and local homebuilders with institutional capital.
This team gets more live builder projects that match the capital buy box to the
Capital Team by giving the sourcing reps, every morning, a current call list,
current contacts and current briefs, and by giving the Sales Manager a scoreboard
and a daily dashboard of suggested changes.

**Success (Ryan, 2026-11-28):** more builder projects that need capital reach the Capital Team and become
Deals. Every rep surface has one job: "enable the rep to turn this outreach into a project that gets presented to
capital." The score is outcomes (Project submissions, Capital Review, Deals); call logging and on-time plays are
hygiene and the gate for more builders, never the score. The agents' own scorecard: the share of builders handed
to reps that become Project submissions; if it is low, the list is wrong, not the rep.

A builder needs a loan when:
- **Finished lots (first priority):** the county recorded the final plat, so roads and
  utilities are in. The builder needs a construction loan now.
- **Land development (second priority):** the builder filed a plan and is about to put
  in roads and utilities. They need a loan soon.

The system runs **daily**, including the Strategist's dashboard of suggested changes.
There is no weekly run. Only the Scoreboard carries a weekly view (week to date and the
trailing week) beside its daily numbers.

## The team

| Agent | File | Runs | Produces |
|---|---|---|---|
| GTM Strategist (lead) | `.claude/agents/gtm-strategist.md` | every morning | day's priorities per agent, Ron's HubSpot instruction list, conversion read, daily approval dashboard, Loop optimization (RevOps: timing, touch mix, follow-up jobs, split test; Ryan, 2026-11-30) |
| Builder Prioritization | `.claude/agents/builder-prioritization.md` | every morning, first | the Call List |
| Skip Tracing | `.claude/agents/skip-tracing.md` | right after the Call List | Contacts tab + Fixes list |
| Outreach Prep | `.claude/agents/outreach-prep.md` | before calls start | the intelligence a rep needs to build a relationship, earn the builder's trust and come away with a live project (Ryan, 2026-11-29); one brief per builder with the call sheet's content (2026-12-02), and an unsent first-email draft carrying the opener |
| Scoreboard | `.claude/agents/scoreboard.md` | every morning | one screen, same layout every day |
| User Experience Lead | `.claude/agents/user-experience-lead.md` | on every user-facing change | one vocabulary, look and path across rep, manager and admin surfaces; the gate before anything user-facing ships |

Ryan talks to the **GTM Strategist**. It directs the five other agents. Every approval
and escalation from the other agents comes through it. Slash commands:
`/daily`, `/call-list`, `/contacts`, `/briefs`, `/scoreboard`.

## Ground rules (every agent, no exceptions)

1. **No agent contacts a builder, lender or rep.** Never send an email, never place a
   call, never post. Gmail *drafts* are allowed only where an agent's brief says so,
   and a draft is never sent.
2. **HubSpot is the record.** Agents may create company and contact records (with their associations, and an owner on a new
   record) for builders on a rep's approved list, after a duplicate check (Ryan, 2026-12-01: "A - Agents can already create
   contacts so there is no need for permissioning"); never update, delete or merge. An existing company's owner changes only with Ryan's yes, through his access (Ryan,
   2026-12-01: "I have permissions to set the owner - so you can change the owners for me"); company owner field only.
   Beyond that, agents write to HubSpot only for each rep's own Loop sequence:
   the sequence's steps and messages (from that rep's dashboard), enrolling that rep's Loop
   builders, and the Loop company fields the sequence reads (Loop arm, Loop start date, Filing to
   mention). Ryan, 2026-11-28: "Yes let the system write sequences for each individual user." Ron
   approves the permissions. Every other HubSpot change becomes one line for Ron Kolias: builder,
   what to change, why. Until Ron's permissions are in place, nothing is written.
   **Rules 1 and 2 are enforced, not only written (Ryan, 2026-11-29, "Do all 3"):**
   `.claude/settings.json` denies Gmail send / reply / forward / trash, every HubSpot write tool,
   Sheets writes and Drive update / trash / share, for both connector prefixes; Claude Code
   enforces deny rules in every permission mode, the unattended cloud run included.
   `scripts/tool_guard.py` (a PreToolUse hook) blocks the same tools under any connector prefix.
   The policy is data in `.claude/guardrails.json`; after editing it or settings.json, run
   `python3 -I scripts/tool_guard.py --check` and `--test`. When Ron approves the Loop sequence
   writes, narrow the HubSpot list there to exactly what he approved.
3. **Mortgage data has two uses, and only two (Ryan, 2026-11-27):** (a) `p_financed`, the
   graded probability that a project is already financed, from the three-part Elementix
   screen (entity, site box, related LLCs); it can only lower or drop a row (a site-tied loan
   at or above 0.85 drops it). (b) **Outreach intel for the rep**, with its confidence: how the
   builder finances today (per-lot loans, lender, bank line), carried as one summary line in
   the brief and, where a bank line exists in the metro, made a subject of the call. Mortgage
   data is never used to rank by amount, and never as a comparable in an opener.
4. **Every fact names its source:** a dated county record (via Keenan's sheet), HubSpot,
   or Elementix. Missing data is written as "not on record" or "not logged". Nothing is
   estimated, smoothed or filled in.
5. **Each agent checks its own work** (the Check section in its file) before anyone
   sees it, and says in its output what the check found.
6. **Rules change only with Ryan's approval**, through the Strategist. Until an item in
   "Open items" below is filled, use the stated default and flag it in the output.
7. **No number that isn't in HubSpot** appears on the Scoreboard or the dashboard.

## Standing principles (Ryan, 2026-11-28)

- **Ownership:** "No relationships needs to be "owned" unless there is a specific deal or project identified."
  Everything without one sits in the pool. The test in force (Ryan, 2026-11-30, which narrows the line above): a rep owns a builder only if the builder has responded to that rep; no builder
  engagement (a reply, a connected call, a meeting) in 9 months means Ron sets the owner to blank. An owner on a
  HubSpot company means nothing without logged contact history. Departed reps' relationships get an owner one at a time, when a project appears.
- **Who does the work:** "Unless specifically clarified, don't assume any work is being done by one of our
  employees - assume you plan to do it all." Agents plan to do every task themselves; when they cannot, or need
  permission, the Strategist brings it to Ryan to set the path.
- **Permissions are each user's own (Ryan, 2026-11-28):** "You abilities are constrained by each users own
  permissions- which is why you are able to change a sequence for an individual." Agents act through a person's
  access, never beyond it. Owner changes are prepared by the agents and applied by Ron in his weekly batch. Checked
  2026-11-28: Ryan's access can change owners too, and was used, each time with his yes, for Hubler's deals, the lenders
  and the zero-effort blanks (`runs/2026-11-28/hubspot-writes/log.md`). Any HubSpot write still needs Ryan's yes.
- **Decisions without data:** allowed only with a specific plan to follow up and validate (metric, date,
  threshold), and Ryan makes them.
- **Operating rules that need Ryan's input** are gathered into one list for a dedicated side chat.

- **Deal owner = company owner (Ryan, 2026-11-28):** "the deal owner and the company owner should always be the same."
- **HOLD deals (Ryan, 2026-11-28):** a HOLD deal is not a candidate for an owner change, with or without its reason; it stays
  with its current owner unless it comes off HOLD and its owner has left.
- **Lenders belong to the Capital Team (Ryan, 2026-11-28):** "Reps do not cover lenders, Gavin or the Capital team cover
  lenders." A lender company is owned by the Capital Team (Gavin), never a rep. Brokers, investors and vendors are
  tagged "Not a target" and have no owner. A deal's owner and company owner rule applies to the builder company on the deal.
- **Ron's changes come as one dated batch a week**, with a rollback file and the Strategist's checks afterwards; urgent items flagged.

## People

| Person | Role | HubSpot owner id |
|---|---|---|
| Ryan Stroker | Sales Manager; decides; the Strategist's single point of contact | 522778524 |
| Michael (Mike) Lipman | sourcing rep | 81820750 |
| Ben Conte | sourcing rep | 404745642 |
| Ron Kolias | loads contacts and makes HubSpot changes in one weekly batch (owner changes Ryan approves may also go through Ryan's access) | 552148675 |
| Gavin O'Hara | Capital Team; "Capital Review" is where a deal reaches his team | 80449183 |
| Keenan Meyer | owns the builders and projects sheet | 95560318 |
| Justin Martina | owns the 2027 budget model | 98062500 |
| Christopher (Chris) Hubler | former rep, has left. Ryan 2026-11-28: his never-engaged builders go to a blank owner (265); his engaged builders (89) go through the cleanup; his 9 open deals and their companies were moved to Ben on 2026-11-28 (he owns 0 open deals). Earlier note: still owns 87 Engaged builders and 30 with deals in HubSpot, which need a named new rep (see `TASKS.md`) | 488628763 |

Daniele Colbertaldo (HubSpot owner id `85613306`) has left the company (Ryan, 2026-11-28). Checked 2026-11-28: he owns no companies and 10 deals, of which only Watermark_CanvasFrisco_DFW (HOLD) is open. Watermark's HOLD deal stays with its current owner: a HOLD deal is not a candidate for an owner change (Ryan, 2026-11-28).

Assumption to confirm with Ryan: "Mike" in the spec is Michael Lipman (the only Mike
among active HubSpot owners).

HubSpot owner id `530798717` is Deeba Goyal (active; found 2026-11-28 in the zero-effort check; holds 34 companies, none with logged effort).

Owner `488628763` (Signorelli, Ravenna Homes, Mcgee Huntley, RES NC Restoration, Broadstreet
Homes and others) resolves to Christopher Hubler in HubSpot's activity owner list.

## Definitions

- **Touch (also "attempt"; Ryan, 2026-11-28):** a logged call or a sent email, whether or not it reached anyone. "First attempt" is the rep's earliest one on a builder; never call it "first contact". Bounces don't count. *Measured as:* a `CALL`
  with outbound direction or an `EMAIL` with direction EMAIL and status not bounced, counted
  per logged record (HubSpot holds some duplicates on the same day; a touch-day count would
  be stricter). Texts
  have no HubSpot object; the only trace is a call logged with the "Texted" disposition,
  which counts as a touch when present. *Finding 2026-11-27:* both reps log emails and
  almost no calls; HubSpot cannot say whether calls are unmade or unlogged.
- **Reply:** an inbound email, or a connected call, from the builder's contact. *Measured
  as:* an incoming email on a company the sourcing team has contacted (HubSpot cannot tie an
  inbound email to a builder contact), a call with the Connected disposition, or a logged
  meeting (meeting outcome is blank everywhere, so "met" means logged, not held).
- **Working:** HubSpot lifecycle stage. We reached out; no reply yet.
- **Engaged:** HubSpot lifecycle stage, set on a reply, call or meeting. *Measured as:*
  `hs_v2_date_entered_salesqualifiedlead` (the custom `engaged_date` is empty for most).
  Lifecycle is a current state, so "Engaged builders that became submissions" is measured
  as submissions from a company that has an Engaged date. The Engaged list also holds
  non-builders (lenders, law firms, vendors) until someone filters them.
  *Open:* after 60 quiet days, does the builder move to Recycle?
- **Contact confidence:** *verified* (two sources, or they responded), *likely* (one
  public record), *unverified* (inferred).
- **Buy box project (Ryan, 2026-11-30):** 5 lots or more, with no upper limit, on a recorded plat or filed plan.
  "Larger than 75 lots is still in our scope ... drop the project size to a min of 5 homes. The 1493 should be all
  the builders we care about." Supersedes 10 to 70. Keenan's Projects tab still lists only 10 to 75 lots, so the
  wider band has no data behind it until he widens the sheet (asked 2026-11-30).
- **Warm builders first (Ryan, 2026-11-28; supersedes the 2026-11-27 "known builder" rule; narrowed 2026-11-30: warm only
  orders builders that already have a timely project, it is never a reason to be on a list, see the end of this entry):** "Warm
  Engagement is then the Primary focus for the reps, combined with the Rough. In fact, the GTM Strategist
  should prioritize warm engagement, when there are projects that may need capital." A warm builder (engaged
  before: a reply or meeting, any builder deal, or lifecycle Engaged or later) with a project that may need
  capital is worked ahead of the Rough. Rep dashboards show two buckets: Warm (relationships with projects worth
  calling about), then the Rough (prospects). Ranking inside the Warm bucket uses the same urgency score.
  **The gate comes first (Ryan, 2026-11-28):** "we're first focusing on calling builders that we have data that
  they have a project worth calling about - regardless of whether they are warm or cold". No builder enters
  either bucket without a project worth calling about on record; warm only orders builders inside that set.
  Ryan, 2026-11-30: "we are not making "relationship" calls - we are only prioritizing prospects who are timely."
  On rep pages "warm" means builder engagement inside 9 months.
- **Master ranking (Ryan, 2026-11-29):** "a master ranking created dynamically on a daily basis as a function of new
  filings and statuses of projects builders are working on." One ranked list of every builder with a qualifying project,
  rebuilt each morning by `scripts/master_ranking.py` from the approved urgency score; new filings and status changes
  (plan to plat recorded, homes started, sold out) move the rank. Warm, phone and owner are columns on it, never inputs.
  Each rep's list is a view of it: warm first, a phone or an email on record (Ryan, 2026-11-30), their owned builders plus their share of the unowned.
  **Land (Ryan, 2026-11-29: "we need to adjust this to show land as well"):** land a builder owns with no plan or plat yet is on the
  ranking as two groups after the scored ones (latest deed inside 24 months; older or undated), ordered by latest deed, with no
  score. Land a ranked builder owns is listed beneath it. Land is for triage: it is not dealt to reps until Ryan approves a land
  opener, and land calls do not count toward submission goals until the Capital Team confirms they fund it.
- **What our capital funds (Ryan, 2026-11-29):** "our capital has the ability to do an A, D & C loan. However we only focus on
  single-family projects, not commercial." Construction loans and AD&C loans (land, development and construction in one loan) on
  single-family projects. Commercial is not a fit; commercial parcels are hidden by default on the master ranking page.
  Ryan, 2026-12-01: "we also want to find builders who need land development loans"; whether a builder wants a development loan
  or an AD&C loan is "not relevant to distinguish" before the call. "Land developers (who are not builders) seek land loans only.
  That is not our primary focus."
- **Project submission and Deal (Ryan, 2026-11-28):** a *Project submission* is a Builder Deal
  Pipeline record entering New Submission; it is a *Project* in Capital Review. It becomes a
  *Deal* only when a capital partner (a lender or Avenue One's own origination capital) issues
  terms, which is the LOI Issued stage (`1158225589`). HubSpot's object and stage names stay as
  they are; agents say "Project submissions" and "Projects delivered to the Capital Team".
- **Engaged, for the builder-book cleanup (Ryan, 2026-11-28):** a builder has engaged if it has
  a logged reply or meeting, OR any Builder Deal Pipeline record, OR lifecycle 4 - Engaged or
  later. Only builders with none of the three return to a blank owner.
- **The Rough (Ryan, 2026-11-28):** the builders a rep is working as new prospects: 15 active at a time, rolling. When one leaves (engages and moves to the Corral, is disqualified, gets a callback date, or finishes its 6 touches), the next ranked builder fills the slot the next morning. The Rough does not grow: "+5 when earned" is retired (Ryan, 2026-12-01). A builder takes a slot only with a phone on record for a contact who is not Disqualified (Ryan, 2026-11-29: "no, they are not yet ready to be called"), or an email on record for one (Ryan, 2026-11-30: "if so, they go on the list"); the rest wait for Ron's skip trace. New builders are earned (Ryan, 2026-12-01): "reps earn new builders as they successfully engage w new builders in the rough." An engagement earns a refill of that slot; the Rough stays at 15 (Ryan, 2026-12-01). Kick-off: Ryan's own 19 picks (email of 2026-11-30: Ben 9, Mike 10). The rolling refill is on since 2026-12-01 (Ryan: "switch on the rolling refill"; `rules/rough-approved.json`): open slots fill each morning from screened builders with a project in its call window. Allocated via the Strategist. Tagline for reps: "Find your diamonds." User-facing name only; code and rules keep `hand_*`.
- **Engagement rate goals (Ryan, 2026-11-28):** engaged builders / attempted builders: **33% is the expectation, 40% the gold standard** (today 23%, May 2025 to Nov 2026).
- **Submission quality goal (Ryan, 2026-11-28):** above 80% of Project submissions reach Capital Review ("New Submission to Capital pull through should be above 80%"), per rep, shown against history: 44% pooled on cold builders, 66% company-wide in 2026, 77% for Ben's deals (20 of 26, HubSpot query by owner, March to Nov 2026).
- **The Corral (2026-11-28):** the builders a rep already has a relationship with and keeps working, beside their Rough. Time split is tracked: share of each rep's activity on the Rough (new diamonds) vs the Corral, against the prospecting share (55% now, 65% from 2027-04-01, 75% from 2027-07-01).
- **Allocation (Ryan, 2026-11-28):** only the GTM Strategist approves an allocation of builders
  to reps, via the Sales Manager. No hands are dealt until the owned-accounts cleanup is done and
  the Strategist has set the loop size. Superseded for the launch (Ryan, 2026-11-29, "yes to 1 and 2"): reps got lists on
  Monday 2026-11-30 regardless of the cleanup. Which builders are on a list under Ryan's rules is the Strategist's call:
  decide, apply, report in one line (Ryan, 2026-11-30).
- **Loan screen (Ryan, 2026-11-28, "construction loans only"):** a project leaves the Call List
  only when open construction loans on its own lots cover three quarters or more of them; lot,
  land, A&D and tract loans and bank lines rank with a "loan intel" flag. Four checks per loan:
  who, where, still open, kind (`reference/decisions.md`). **When it runs (Ryan, 2026-12-01):** "there's no reason to run a
  screen unless we've identified a project that indicates they might need financing." A builder is screened when its project is
  in its call window (plat or plan), or when a rep picks an infill builder; the rest stay listed as "not screened" and cannot
  fill a Rough slot (`loan_screen.trigger`; `scripts/check_rough_screen.py`).
- **Every ranked row shows the builder's specific projects (Ryan, 2026-11-27):** the full
  set of qualifying projects with name, type, stage, days since filed and lots, not only
  the lead project. Ranking is judged on that set.
- **Cadence (APPROVED by Ryan, 2026-11-28, Option A; supersedes the provisionally approved
  4-in-10 cadence, dashboard rows B and B2; "Re: Decision on Loop Length, go with A"):** 6 touches
  in 15 business days, at least 3 of them phone calls logged in HubSpot with a disposition,
  spaced 2 to 3 business days apart, each tied to the builder's own filing. Suggested pattern
  (a suggestion, not a rule): Day 1 call, Day 3 email, Day 6 call, Day 8 email, Day 11 call,
  Day 14 email. After the 6th touch or a reply the builder is closed (replied, disqualified
  with a reason, or loop finished); no reply means re-queue after 14 quiet days (unchanged).
  The Rough is rolling (Ryan, 2026-11-28): "no new hand until the loop is finished" is retired.
  The split test arm is set per builder at entry, alternating Loop / Control by entry order per rep; the loop
  arm uses these terms. Exit conditions after four weeks of logged loops: touches 4 to 6
  together under 1 reply in 20 means a 4-touch loop; logged calls connecting under 1 in 20
  means a 2-call floor. The Rough is 15 builders per rep (Ryan, 2026-11-28) and does not grow (Ryan, 2026-12-01);
  with a 15-business-day loop that is about 21 new builders a month per rep, and the split test
  takes about 11 months to read at 2 reps (`strategist-notes.md`, 2026-11-29; the earlier 35 and 6 were for a hand of 25). The loop will be run in HubSpot as a Sequence built by
  Ron Kolias (Ryan approved "Yes to building a HubSpot sequence", 2026-11-28); agents write to HubSpot
  only as ground rule 2 allows (each rep's own Loop sequence). Start date not yet set (Strategist suggested Monday 2026-11-30).
  *Measured as:* 6 touches with at least 3 calls in 15 calendar-business days; "tied to
  the filing" cannot be measured (a HubSpot touch carries no link to a filing).
- **New builder worked:** a company, not tagged `lead_quality` Bad, with its first logged
  outbound touch by that rep in the period. HubSpot has no builder flag on activity, so
  lenders and internal records can leak in until tagged.
- **Fresh start (to be tested):** about 90 days with no contact, the builder re-enters as
  a new prospect.

## Data sources

Full field definitions are in `reference/keenan-sheet.md` and `reference/hubspot.md`.
Read those before querying.

| Source | Where | Used by |
|---|---|---|
| Keenan's sheet "builders and projects for Ellington" | Google Sheet `1p0shdxbhwXp3C0J3iBIAMRSGACQuoVLor8Ja3DzmN6o`, tabs `Projects & land`, `Builders`, `Definitions` | Prioritization, Skip Tracing, Outreach Prep |
| Justin's "Avenue One Firm Budget Model - 2027" | Google Sheet `1ofQUlUdwnIyitpYTs2a4tUqB228GUfuh3u7kMqQ4iZ0`, tabs `Sourcing`, `Pipeline Inputs`, `Funnel`, `Deals` | Strategist |
| HubSpot | companies (lifecycle stage, owner), contacts, deals in the Builder Deal Pipeline, logged calls and emails | all |
| Ryan's builder data folder on Drive | folder `1m_i57auqfnrtAZF0-CYPE4mvO4hs5g0-` on shared drive `0AKOp0OC7ujhHUk9PVA`; see `reference/drive-folder.md`. Files are too large for the Drive connector; place them locally under `data/drive/` or re-export as CSV | Prioritization (parcel-level loan screen for plan rows), Skip Tracing (parent roll-ups) |
| Elementix | recorded mortgages per project entity; officer data for skip tracing. The `countyName` filter on `get_entity_mortgages` returned nothing for entities that do have loans in that county (seen 2026-11-27); page unfiltered with `dateStart` instead and filter by county in code | Prioritization (loan screen only), Skip Tracing |
| Gmail | drafts only | Outreach Prep |
| Fireflies / Claude Meetings | call and meeting transcripts, if the rep records | Strategist, Outreach Prep (history) |

Keenan's sheet is a **snapshot dated 24 Nov 2026**. There is no daily filings feed yet.
Until there is, "new filings" means "rows that were not on the sheet at the last run".
Agents keep the previous run's row keys in their project memory to tell new rows apart.

### Connector map

The same connectors carry different tool names on this Mac and in the cloud. Use the
column for where you are running (a cloud run's working folder is
`/home/user/sourcing-agent-team`). Cloud names were confirmed by the smoke test on
2026-11-28 (`runs/cloud-smoke-test-2026-11-28.md`).

| System | Tool prefix on this Mac | Tool prefix in the cloud |
|---|---|---|
| HubSpot | `mcp__45c57313-754c-4932-8827-be49a084e80e__` | `mcp__HubSpot__` |
| Google Sheets | `mcp__d03c7b6b-c34a-4a5f-8dcc-7cd7c54f7d9c__` | `mcp__Google_Sheets__` |
| Google Drive | `mcp__6aa9423a-9399-4a62-9913-5ca796dbcd80__` | `mcp__Google_Drive__` |
| Gmail | `mcp__123a550e-d600-4a05-9569-4c3a055ed50d__` | `mcp__Gmail__` |
| Elementix | `mcp__b135d343-d360-45fb-a005-5515b7ae9438__` | `mcp__Elementrix__` (spelled this way) |
| Fireflies | `mcp__ddf45539-405a-4eb3-99e5-ffb51a2e890c__` | `mcp__Fireflies__` |
| Claude Meetings | `mcp__7a9fad4d-da65-586f-98d6-b143a5d6d9f8__` | `mcp__Meetings__` |

HubSpot: call `tool_guidance` before the first `query_crm_data`. Gmail: drafts only
(`create_draft`, `update_draft`, `list_drafts`).

If a prefix stops resolving, the connector was reconnected; update this table, `known_prefixes`
in `.claude/guardrails.json`, the deny list in `.claude/settings.json` and the `tools:` lists in
`.claude/agents/*.md`, then run `python3 -I scripts/tool_guard.py --check`. (The hook still blocks
the write tools under a new prefix; the agents' tool lists would silently lose the connector.)
Found 2026-11-29: a cloud session started from another session also used the Mac-style ids, so a
cloud run is not guaranteed the friendly names; the deny list and tool lists carry both forms.
AveOS Pitch is listed only by its cloud name, so Outreach Prep has no AveOS where the ids are used
(it is an optional source).
The `plugin:small-business:hubspot` server fails to connect; use the HubSpot prefix above.

## Where outputs go

Every run writes to `runs/YYYY-MM-DD/` in this folder (create it if missing):

```
runs/2026-11-27/
  priorities.md        Strategist: the day's priorities, one section per agent
  ron-hubspot.md       Strategist: Ron's instruction list, one line per change
  conversion.md        Strategist: touch → reply → Engaged → submitted → Capital Review
  call-list.md         Builder Prioritization: the Call List (also as call-list.csv)
  master-ranking.md    Builder Prioritization: every builder with a qualifying project, ranked daily from filings
                       and project status (also master-ranking.csv, master-events.csv, phones.csv)
  contacts.md          Skip Tracing: Contacts tab (also contacts.csv) + Fixes list
  briefs/<builder>.md  Outreach Prep: one brief per builder (mirrored as a Gmail draft)
  scoreboard.md        Scoreboard: the one screen
  dashboard.md         Strategist: the approval dashboard (daily)
  jev-doctor.json      step zero: is Jev reachable; every kind's mode
  decisions-<kind>.csv every typed judgment call, one log per kind (parallel-safe)
  decisions.csv        the merged log (scripts/merge_decisions.py)
  refute-findings.jsonl research findings behind dashboard rows (in)
  usage-tokens.json    token record the usage script reads
  dryruns/<label>/     rule dry runs behind dashboard rows
  hooks.csv            Outreach Prep: hook per Call List row, how it was chosen
  refutations.csv      Strategist: refuted count and status per dashboard suggestion
  usage.md             tokens spent per agent this run
```

Improvements: `improvements/` (Ryan, 2026-11-28). Any agent files ideas in its own inbox; the GTM
Strategist owns `improvements/log.csv`, sorts it every Friday, takes proposals to Ryan, and records
outcomes and check-date results (`improvements/README.md`).

Yesterday's files are never overwritten; the trend has to be real. Agents read the
most recent earlier run to compute "new since yesterday".

Default until Ryan decides otherwise: outputs live here as files. Once Ryan picks a
home (a tab on Keenan's sheet, a new "Sourcing daily" sheet, or OM), the agents also
write there.

## Open items (Ryan to fill)

Each agent flags these in its output until they are filled in here.

- **Spec deviations to write back into the spec doc** (all decided by Ryan on 2026-11-27):
  (1) the dashboard is daily, not Monday; (2) ranking is by an urgency-first priority score
  with a 24-month recency window (`rules/priority-framework.md`), not tier-then-date;
  (3) the loan screen is a graded `p_financed`, not a binary drop; (4) Building homes
  counts only while under half the lots are permitted; (5) known builders are flagged,
  never dropped (superseded in part 2026-11-28: warm builders are worked first; see Definitions); (6) judgment-call uncertainty is a flag plus a Clean-up
  entry, not a hold.

- **Reps and markets:** which reps the Strategist manages (Mike and Ben?) and their
  metros. Default market order: Houston, Charlotte, then Raleigh, Williamson (Austin),
  Forsyth (Atlanta).
- **Rep emails** for the briefs' Gmail drafts. Until filled, drafts are created with no
  recipient in the connected account. (Drafts cannot be created *in the rep's own
  account* from here; they are created in Ryan's.)
- **Cadence:** approved 2026-11-28 (Option A, 6 touches in 15 business days, at least 3 calls;
  supersedes 4-in-10; see Definitions). Ron builds it as a HubSpot Sequence. Start date to set.
- **Volume target (measured 2026-11-27, `runs/2026-11-27/reply-rate-by-touches.md`):**
  Justin's budget sets 10 deals sourced (New Submission) a month per rep. On cold builders,
  May 2025 to Nov 2026, three reps pooled: 23% replied, 3.9 submissions and 1.7 Capital
  Review per 100 builders touched. Chaining the per-touch reply rates, a completed 4-touch
  cadence gives about 40% replied, 6.7 submissions and 2.9 Capital Review per 100: a lift
  over today's blended rate of about 1.5x (Ben) to 1.7x (pooled), not the 2 to 3x assumed
  earlier. (From touch 1 alone the pooled lift is 2.4x, the ratio vendors publish: 1.4x to
  2.5x; `runs/2026-11-27/outreach-benchmark-check.md`.) So 10 submissions
  a month needs about 150 cold builders a month per rep (about 7 a day); Ben's own history
  says 168. These rates cover cold builders only; builders already in a relationship produce
  many deals and are excluded. Capital Review share of submissions: 44% pooled on cold
  builders; 77% for all of Ben's deals since the stage existed (20 of 26, March to Nov
  2026, HubSpot query by owner); 66% company-wide in 2026. Quote the follow-up lift as 2.4x (touch 1 to
  the cumulative rate through 4 or more touches); the 1.5x to 1.7x above is against the blended rate and is not quoted. The Strategist's dashboard row A
  carried the proposal (a hand of 25 per loop), superseded 2026-11-28 by the Rough of 15.
  **Approved 2026-11-28: 10 Project submissions a month per rep** (Ryan's term; see
  Definitions). Hand size and the daily cap are delegated to the GTM Strategist (Ryan, "Yes,
  delegate", 2026-11-28): today a Rough of 15 per rep (Ryan, 2026-11-28; it does not grow, Ryan 2026-12-01). The daily cap on new builders is retired (Ryan,
  2026-12-01; `rules/prioritization.json` `daily_cap.cap_retired`): the open Rough slots are the only limit. Ryan, 2026-12-01: "reps earn new builders as they
  successfully engage w new builders in the rough."
- **Where the Call List and dashboard live.**
- **County data refresh:** who refreshes Keenan's sheet and how often.
- **Keenan's sheet gaps (for Keenan):** builders with a non-blank `excluded` have no rows
  on the Projects tab at all, so the exclusion join never fires; nine project builders are
  missing from the Builders tab (flagged on the Call List).
  **Undated plats (Ryan to send to Keenan):** 87 of 115 plats in Houston + Charlotte have no
  date, a county coverage gap in the plat index (Cabarrus 33/33, Gaston 29/29, Mecklenburg
  6/6, Johnston 20/21, Harris 11/17, Montgomery 7/13 undated; Iredell, Union, York,
  Galveston, Williamson fully dated). Ask: load the Register of Deeds plat index for those
  counties and explain the Harris / Montgomery half coverage. Stopgap and detail in
  `research/stage-timing/undated-plats.md`. Four Houston rows (Chapel Run, Magnolia Springs,
  The Village Sd, Reynolds Landing) look past "no homes started": Keenan to re-stage.
- **Per-project loan column:** Keenan to add lender, date and amount per project. Until
  then Prioritization screens each candidate project through Elementix itself.
  Wake County has no mortgage records; its projects cannot be screened. Ryan, 2026-12-01: "add the wake county builders to
  the rough, just make sure that they are flagged that we don't have mortgage data." They rank and are eligible, each flagged
  "no mortgage data". **The mortgage check is Keenan's to build (Ryan, 2026-12-01):** "the mortage check needs it's own system
  that Keenan needs to implement / create. there are often multiple names or entities for which a loan might be outstanding ...
  Keenan is also working on the Parent-Builder mapping so this needs to be handed off to him." Handoff:
  `research/keenan-handoff-mortgage-check-2026-12-01.md`.
- **Briefs: paused 2026-12-01, resumed 2026-12-02 (Ryan: "1", approving the combined brief).** "pause sending the Briefs until we've refined the templates, which include some of
  the requests that we were going to ask Keenan to do (ex includes projects addresses, other lenders the builder has borrowed
  from etc)." Outreach Prep does not run in the morning: no brief, no Gmail draft. The pause is data in `rules/workers.json`;
  `scripts/check_run.py` fails a run that writes briefs while it is on. Resumes when Ryan approves the refined template.
  **One brief, two views (Ryan, 2026-12-02):** "The two should be the same content and framing. combine the two of them
  and align them." The brief is the call sheet's content as text, rendered by `scripts/brief_facts.py` from the call
  sheet's card data; its sections are the call sheet template's own rows, so the two cannot drift. "the openers
  will be used to draft the emails, but do not want them in the briefss or the details section of the call sheets."
- **Skip tracing: ON HOLD (Ryan, 2026-11-27).** The agent will be built, but the process
  (sources, tools, verified-contact target) is Ron's or Zak's to define first. Do not run
  Skip Tracing or `/contacts` until the process is in this file. Ryan asked Ron on 11/24
  and 11/26; no reply yet.
- **Dial test:** how many of 10 verified contacts must reach the named person.
- **Openers, hooks and tagline:** approved for the primary email by Ryan, 2026-11-28 ("The primary
  email should be suggested to the rep and should include the template we established before, and it
  should include the $3bn line"): the spec's finished-lots and land-development hooks plus the "$3Bn"
  tagline, in Email 1 of the Loop (`runs/2026-11-28/loop-email-templates.html`). A comparable must be a
  real Avenue One deal the rep names; never invented, never from mortgage data. Reps adapt the defaults
  in their own HubSpot templates.
- **Recycle rule:** does Engaged move to Recycle after 60 quiet days?
- **Closed-loop capture (locked by Ryan, 2026-11-27):** Keenan builds it in Avenue OS or
  HubSpot: the money picture before the call, a one-tick outcome after it (needed capital /
  had a lender / timing off / wrong person / dead) plus stage at first touch, filing date and
  a required lost reason. Agents build no interim columns; `evals/rep-feedback.csv` is only
  the field shape `scripts/eval.py` will read. The call-goals section ("Get on this call to submit") is
  removed from the call sheet and the brief (Ryan, 2026-12-02: "remove the section"); "Who to call" is the last section. Spec: `research/stage-timing/build-plan.md`. The reset cutoff and the clock were
  retired with the 2026-11-27 reset plan; the loop is the approved cadence.
- **Lot band:** settled 2026-11-30: 5 lots or more, no upper limit (see Definitions).
- **Maturity-window flag:** Elementix mortgages carry `maturityDate` / `loanTermMonths`; using
  a loan nearing maturity as a signal is a change to ground rule 3 and needs Ryan's yes.
- **For Ron (HubSpot data model, from the Scoreboard and stage research):** three deal
  properties (county stage at first touch, county filing date, loan-need or closing date); a
  true first-touch timestamp; a required Lost reason (142 of 155 lost deals have none);
  22 open deals sit in HOLD; a call-note template with the rep-feedback fields if HubSpot
  becomes the feedback home. Also: reps must log calls, or the cadence rule is unmeasurable.
- **For Gavin:** confirm Capital Review stage dates are real before the count is a target
  (two of this month's three are dated the 1st and are now Lost/Dead or HOLD).
- **Recency window:** stays 24 months. Revisit after the first two weeks of calls on 12-to-
  24-month rows; shorten if the capital is found already placed; re-run once Keenan dates the
  undated plats.
- **Bank facilities in the loan screen:** settled 2026-11-28 by "construction loans only": a
  bank line never counts as financed; it is a "loan intel" talking point.

## Models, cost and typed decisions

Ryan's rule: **Fable only for strategic decisioning; every other job uses a smaller model.**

| Job | Model | Why |
|---|---|---|
| GTM Strategist: priorities, conversion read, dashboard ranking, Ryan's note | `fable` | strategic judgment |
| Builder Prioritization, Skip Tracing, Outreach Prep, Scoreboard, User Experience Lead | `sonnet` | writing and tool-heavy work (Builder Prioritization pinned 2026-11-29; it was `inherit`, so it ran on the session's model, Fable in the cloud run) |
| Typed judgment calls (see below) | Jev via `lib/jev_decide.py`; `haiku` fallback | cheapest, calibrated, typed |
| Formatting, merging, refutation research | `haiku`, low effort | mechanical |
| Routine filtering, diffs, caps, counts | Python scripts, no model | deterministic and free |

Five levers keep cost down, in order of impact:

1. **Code before models.** Keenan's sheet is filtered by `scripts/prioritize.py` from a CSV
   snapshot in `data/`; it never enters a model's context. Rules live in
   `rules/prioritization.json`, not in prose.
2. **Typed decisions with confidence.** Where a rule would be brittle (does this HubSpot
   company match this sheet builder; does this recorded mortgage finance this project; is
   this person the principal; which hook applies), an agent makes one decision at a time
   against a fixed schema in `schemas/decisions.json` and returns a choice plus a
   confidence. Below the threshold in `rules/decisions.json` the row still ranks, with a flag,
   and goes on the Clean-up list as intel for Ron, Keenan or the rep; it is never silently
   clean and never held. Only "loan screen not run" holds a row (Ryan, 2026-11-27). Decisions are cached by key in
   `data/decisions-cache.json` so the same input is never re-decided. These calls go to
   TypeSafe's Jev through `lib/jev_decide.py` when `TYPESAFE_API_KEY` is set (never put the
   key in this folder); without a key, or with a bad one, they dry-run to "needs a person".
   Contact details are scrubbed before any call; builder and document facts do leave the
   machine. **Step zero of every run** is `python3 -I lib/jev_decide.py --doctor --date
   <today>`; if it fails, it leads Blocked / flagged everywhere. A kind in **shadow** mode
   (new kinds until Ryan labels ~20 rows) is decided and logged but changes nothing a rep or
   Ron sees. Code answers what a rule can answer; Jev gets only the brittle questions
   (`reference/decisions.md`).
3. **Incremental.** Only builders new to the list get skip tracing and a brief. Agent
   memory holds what was found, dropped and dead.
4. **Small contexts.** Agents return short structured results, not file dumps; Elementix
   calls use `scope='count'` first; HubSpot is one query per metric, never per record.
5. **A ceiling and a meter (2026-11-29).** Meter: `scripts/session_usage.py` reads the session's
   own transcript and counts every agent, the Strategist included; `strategist_usage.py` adds it
   to `runs/<date>/usage.md`. "Fresh tokens" = input + cache-creation + output (cache reads shown
   apart); it matched a subagent's reported count within 3%. Ceiling: in the unattended cloud run,
   once the session passes 5M fresh tokens, `scripts/tool_guard.py` refuses new subagents and
   workflows, and the Strategist finishes with what it has and flags it. 5M was set before any full
   run was metered; on 2026-12-04, after five metered runs, reset it to 1.5x the largest (Ryan
   decides). Each specialist has a `maxTurns` cap and a `tools:` allowlist in its agent file.

Every rule or wording change is scored against the labeled set in `evals/` before it goes
live, and logged in `rules/CHANGELOG.md` with the score before and after.

## Project layout

```
CLAUDE.md, README.md          this file; how to run it
reference/                    sheet columns, HubSpot ids, decision thresholds
.claude/agents/               the six agents
.claude/agent-memory/gtm-strategist/ryan-principles.md   Ryan's dated ranking principles; the Strategist's inherited judgment
.claude/skills/               slash commands
.claude/workflows/daily.js    the morning run as a deterministic workflow script
.claude/guardrails.json       blocked connector tools and the run's token ceiling, as data
.claude/settings.json         deny list (from guardrails.json), the tool_guard hook, the git sync hook
schemas/decisions.json        the typed judgment calls
rules/prioritization.json     ranking rules as data; CHANGELOG.md beside it
rules/decisions.json          every typed decision's gate and mode (live / shadow)
lib/jev_decide.py             the Jev client: doctor, decide, batch, per-kind logs
scripts/                      prioritize.py, match_hubspot.py, contacts_input.py, hooks.py,
                              refute.py, merge_decisions.py, eval.py, eval_decisions.py,
                              tool_guard.py (the hook), session_usage.py (the meter)
                              (python3 -I, stdlib only)
evals/                        Ryan's labeled rows and the scores; one label file per Jev kind
data/                         dated sheet snapshots, decisions cache (not committed)
runs/YYYY-MM-DD/              every day's outputs, never overwritten
```

## Conventions

- Dates are written `2026-11-27`. "Today" is the run date, in US Eastern time.
- A builder is identified by the `builder` column on Keenan's sheet; a project by
  `site_code` + `builder`. Carry both on every row so rows can be joined across agents.
- Markdown tables for anything a human reads; CSV mirrors for anything that will be
  loaded into a sheet or HubSpot.
- When something cannot be done (connector down, data missing, approval missing), say
  so at the top of the output under **Blocked / flagged**, then deliver everything else.
