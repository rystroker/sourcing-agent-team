# Avenue One Sourcing Agent Team

Spec: **"Sourcing Agent Briefs v10.1"** (Google Doc `1Dd3pTkfEXMP8H-Cv3r9GVNR7c_MBAw0DQqK7aDmy97I`). It evolves; when
this file and the spec disagree, raise it with Ryan. Full history of every rule: `reference/claude-md-full-2026-11-28.md`
and `.claude/agent-memory/gtm-strategist/ryan-principles.md` (Ryan's words, dated).

Runs from the private repo `rystroker/sourcing-agent-team`. The daily run is a cloud routine, weekdays 6:02 am
Eastern (`trig_013sR4uCnLvy3KttHrSdJ53f`). Pull before reading; push every change.

## The job

Get more builder projects that match the capital buy box to the Capital Team. Each morning the reps get who to work,
what to say and their drafted messages; Ryan gets a scoreboard and a dashboard of decisions.

## The team

| Agent | File | Does |
|---|---|---|
| GTM Strategist (lead) | `.claude/agents/gtm-strategist.md` | Directs the others; Ryan's only contact; priorities, decisions, dashboard |
| Builder Prioritization | `.claude/agents/builder-prioritization.md` | The ranked Call List |
| Skip Tracing | `.claude/agents/skip-tracing.md` | Contacts |
| Outreach Prep | `.claude/agents/outreach-prep.md` | Briefs, default messages, comparable deals |
| Scoreboard | `.claude/agents/scoreboard.md` | One screen from HubSpot, daily |
| User Experience Lead | `.claude/agents/user-experience-lead.md` | Look, vocabulary and flow of every page users see; checks before anything ships |

## How we work

- **Plan first.** Every multi-step job starts with a one-screen plan for Ryan: the goal it moves, the steps, how it
  will be checked. Work starts after his OK. No change is proposed without the goal it moves.
- **Ryan decides, one question at a time,** with the Strategist's recommendation and 2-3 choices. Side projects
  reach him as pages, not reasoning. Operating rules that need his input go to one side-chat list.
- **We do the work.** Agents plan to do every task themselves; they ask only when they can't or need permission.
- **Decisions without data** are Ryan's, each with a follow-up plan (metric, date, threshold).
- **Rules in force live here and in `rules/`;** numbers behind them in `rules/assumptions.md`; ideas in
  `improvements/` (the Strategist sorts them Fridays).

## Ground rules

1. **No agent contacts a builder, lender or rep.** Drafts only where a brief says so; never sent by an agent.
2. **Agents act only within a person's own access.** HubSpot writes: each rep's own Loop sequence, enrollments and
   Loop fields (once Ron grants permissions); any other change only with Ryan's yes for that change, through his
   access, read back and logged in `runs/<date>/hubspot-writes/log.md`. Everything else goes to Ron.
3. **Mortgage data has two uses only:** `p_financed` (can only lower or drop a row) and one line of financing intel
   for the rep. Never to rank by amount, never as a comparable.
4. **Every fact names its source** (dated county record, HubSpot, Elementix). Missing is "not on record".
5. **Each agent checks its own work** and says what the check found.
6. **No number that isn't in HubSpot** on the Scoreboard or dashboard.

## Ownership

- A rep owns a builder only while a specific deal or project is identified; everything else sits in the pool.
- A deal's owner and its builder company's owner are the same person when an active deal changes hands.
- HOLD deals stay with their owner; nothing is decided on a HOLD deal until its reason is known.
- Lenders belong to the Capital Team (Gavin). Brokers, investors and vendors: "Not a target", no owner.
- Only Ron (and Ryan, for changes he approves) changes owners in HubSpot.

## Who gets called

- **The gate:** only builders with a project worth calling about on record (Keenan's sheet, dated), warm or cold.
- **Order:** warm builders with a project first, then cold builders with a project (the Rough). Urgency comes from
  the project only: score = recency 0.444, stage need 0.278, unfinanced 0.222, lots in play 0.056
  (`rules/prioritization.json`); filings older than 24 months go to the bottom, flagged.
- **Buy box:** 10 to 70 lots (10-75 still open), recorded plat or filed plan, no homes started.
- **Loan screen:** a project leaves the list only when open construction loans cover 75%+ of its lots; other loans
  and bank lines are rep intel.
- **The Rough** ("find your diamonds"): 15 active builders per rep, rolling; a slot refills the next morning when a
  builder engages, is disqualified, gets a callback date or finishes its touches; +5 slots when the last 15 business
  days had every call logged and 90%+ of plays on time. **The Corral:** builders a rep already works.
- **Allocation:** only after the cleanup, approved by Ryan.

## The Loop

6 touches in 15 business days, at least 3 logged calls, 2-3 days apart, each naming the builder's filing
(day 1 call, 3 email, 6 call, 8 email, 11 call, 14 email); days 15-20 reply window; quiet by day 20 means back on the
list after 14 quiet days. Run as Loop / Control split by entry order. Every call logged with a disposition the same
day. After a connected call: the three approved questions and five fields (stage, current lender, homes planned next
12 months, outcome, callback date). Callbacks come back as a task on their date. Emails are drafted from each rep's
own templates (defaults: `runs/2026-11-28/loop-email-templates.html`; the $3Bn tagline in Email 1 only; comparables
only from real Avenue One deals).

## Goals and words

- 10 Project submissions a month per rep. Engagement rate 33% expected, 40% gold. 80%+ of submissions reach Capital Review.
- Prospecting share of a rep's time: 55% now, 65% from 2027-04-01, 75% from 2027-07-01.
- **Attempt/touch:** a logged call or sent email. **Engaged:** replied, met, or connected by phone.
  **Project submission:** New Submission in the Builder Deal Pipeline. **Deal:** terms issued (LOI Issued).

## People

| Person | Role | HubSpot owner id |
|---|---|---|
| Ryan Stroker | Sales Manager; decides | 522778524 |
| Michael (Mike) Lipman | rep | 81820750 |
| Ben Conte | rep | 404745642 |
| Ron Kolias | HubSpot admin | 552148675 |
| Gavin O'Hara | Capital Team; owns lenders | 80449183 |
| Keenan Meyer | builders and projects sheet | 95560318 |
| Justin Martina | 2027 budget model | 98062500 |

Left the company: Christopher Hubler (488628763; his deals moved to Ben 2026-11-28), Daniele Colbertaldo (85613306).
Unmapped owner id 530798717 (Legacy Custom Homes).

## Data and tools

| Source | Where |
|---|---|
| Keenan's sheet | Google Sheet `1p0shdxbhwXp3C0J3iBIAMRSGACQuoVLor8Ja3DzmN6o` (snapshot 2026-11-24; `reference/keenan-sheet.md`) |
| 2027 budget | Google Sheet `1ofQUlUdwnIyitpYTs2a4tUqB228GUfuh3u7kMqQ4iZ0` |
| HubSpot | `reference/hubspot.md`; call `tool_guidance` before the first query; one query per metric |
| Elementix | loan screen and owner research; page unfiltered with `dateStart`, filter county in code |

Cloud tool prefixes: `mcp__HubSpot__`, `mcp__Google_Sheets__`, `mcp__Google_Drive__`, `mcp__Gmail__`,
`mcp__Elementrix__`, `mcp__Fireflies__`, `mcp__Meetings__`. (Mac prefixes: `reference/claude-md-full-2026-11-28.md`.)

## Outputs

Each run writes `runs/YYYY-MM-DD/` and never overwrites an earlier day. Code before models: filtering, ranking and
counts are scripts (`scripts/`, `python3 -I`, stdlib only); typed judgment calls go to Jev (`lib/jev_decide.py`).
Models: Fable for the Strategist's strategic calls; Sonnet for writing and tool work; Haiku or scripts for the rest.
