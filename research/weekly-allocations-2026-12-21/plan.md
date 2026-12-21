# Plan: changes from the "New Weekly Allocations" call, 2026-12-21

**Goal (Ryan, 10:04 AM ET):** from 2026-01-04, 105 qualified leads a week; Ben and Mike engage 33–40% of them (today 15–20%).
**Source:** Claude Meetings "New Weekly Allocations", 2026-12-21 10:03–10:40 AM ET (Ryan, Ben, Mike, Keenan, Kayla). Quotes below are from the transcript.

```
        LEADS IN                 LEADS WORKED                    LEADS LEARNED FROM
  Data Engineer  ───────►  Systems Engineer  ───────►  GTM Strategist
  105 qualified a week     calls fast, emails ready,     pull-through per metro,
  in batches, every gate   nothing stale on the sheet,   which emails and calls work,
  Keenan · Trevor · Matt   every touch in HubSpot        where capital wants deals
```

## 1. Systems Engineer: the reps' working day (this repo)

| # | Change | Said on the call | Size | Done when |
|---|---|---|---|---|
| S1 | **A Bad lead disappears from the rep's call sheet the moment it is sent** (today it leaves at the next morning run) | Ryan 10:10: "once it's sent, for it to disappear off of your call sheet" | S | Pressing Send hides the card; Undo brings it back; the morning run still removes the slot |
| S2 | **Duplicate HubSpot companies**: one fix for the whole class, not per builder. Weaver (3 records), RiverWILD (3), Baker | Ryan 10:09: "Weaver Homes is not a bad lead; it's a bad HubSpot issue" | M | Each card reads activity from every record of its builder; duplicates go to Ron's merge list (agents never merge) |
| S3 | **Baker Residential's December outreach not on the card**: trace why a logged Dec 1 call and email miss the card (the card links the right company, 60502219407) | Mike 10:10: "I made outreach and called in last week, and for some reason it's not coming through" | S | Root cause named; Baker's card shows the Dec 1 touches; same check run on every card |
| S4 | **Call log outcomes that teach**: add "Wrong number" and "Wrong person" to Log a call | Ryan 10:38: "wrong telephone number, got the wrong person … that's all really valuable stuff" | S | Both outcomes push to HubSpot and count in the Scoreboard's call totals |
| S5 | **Email-template change requests**: reps send wording to Ryan; on his yes it goes into `email_drafts.py`, logged | Decision: lasting changes are Ryan's | S | One-line request path in the app chat; each change logged with Ryan's words |
| S6 | **"CC Ryan" on first emails**: Email 1 drafts show "CC: Ryan" as a reminder | Ryan 10:18: "CC me on all of your first time outgoing" | S | Every Email 1 choice carries the CC line |
| S7 | **Kayla on the repo**: a one-page start guide (clone, Claude Code, branch, message the main thread) | Keenan 10:11: "share the repo with her … clone it locally, use Claude Code, push the changes" | S | Kayla pushes her first branch; Ryan adds her on GitHub (Ryan's step) |

## 2. Data Engineer: 105 qualified leads a week (Keenan, Trevor, Matt own it)

| # | Change | Said on the call | Size | Done when |
|---|---|---|---|---|
| D1 | **New leads flow to the Allocation Pool without Ryan pushing them**: the new ingestion from the Market Data table, end to end | Ryan 10:17: "they were uploaded … it's not yet flowing through" | M | A batch Keenan adds reaches the Pool on the next run with no manual step (5 released this morning by hand) |
| D2 | **Batches, not daily**: a batch log (date, metro, leads in, leads past every gate) | Keenan 10:24: "it'll kind of be coming in batches" | S | Every batch has one row; the GTM tab shows it |
| D3 | **Pull-through per metro**: raw → past gates → engaged, per metro, with the stale noise counted separately | Keenan 10:32: the 900 "was including plats that were filed 3 years ago" | M | One table per metro; it sets where the next metros come from |
| D4 | **Next metros, scored**: permit volume, Avenue One deals nearby, capital-partner appetite | Keenan 10:25 (permits); Mike 10:25 (active deals); Ben 10:34 (partner buy box) | M | A ranked list of the next 13 to reach 20 metros, each with its three scores |
| D5 | **Web-presence and contact gates checked against real data**: how each check runs and whether its input is right | Ryan 10:30: "what's an actual web presence check? And how is the system currently actually checking it?" | M | A short audit per gate: what it reads, error rate on a sample of 20 |

## 3. GTM Strategist: engagement from 15–20% to 33–40%

| # | Change | Said on the call | Size | Done when |
|---|---|---|---|---|
| G1 | **Weekly lead target on the GTM tab**: qualified leads this week vs 105, and engagement vs 33% | Ryan 10:04 and 10:28 | S | One card, from the ledger and HubSpot only (ground rule 7) |
| G2 | **Ryan's next-day nudge on CC'd first emails**: each morning, a Gmail draft in Ryan's account for every first email sent yesterday (never sent by an agent). This is the Loop's Day 3 CEO reply, live | Ryan 10:18: "the next day go through and respond … just another nudge" | M | Drafts waiting each morning; the Loop's CEO circle counts it |
| G3 | **Deals table for emails**: Avenue One's closed and termed deals by metro, so drafts name a real nearby deal | Ryan 10:26: "taking all of the success that we've had and like putting it in a table" | S | Table on file; drafts use it; no invented deal |
| G4 | **Calls first**: the call sheet orders the day by call, then email follow-up; the Scoreboard counts logged calls | Ryan 10:05: "you're making a phone call … doesn't go through, you follow up with your email" | S | Call counts by rep per day on the Scoreboard |
| G5 | **Capital fit by metro**: partner feedback (Kennedy Lewis full on Charlotte risk; Ellington taking Banner to IC) recorded per metro, feeding D4 | Ryan 10:35 | S | One row per partner × metro, dated |

## Order (chunks)

| When | Systems Engineer | Data Engineer | GTM Strategist |
|---|---|---|---|
| Today | S1 hide on send · S3 Baker trace | D1 leads flow to the Pool | G1 target card |
| This week | S2 duplicates · S4 call outcomes · S6 CC line | D2 batch log · D5 gate audit | G2 nudge drafts · G3 deals table |
| By 2026-01-04 | S5 template path · S7 Kayla guide | D3 pull-through · D4 next metros | G4 calls first · G5 capital fit |

## Decisions for Ryan (one at a time, through the main thread)

1. **Next-day nudge (G2):** A = agents draft your nudge in your Gmail each morning from yesterday's first emails, you send; B = you write them yourself. **Pick A**: it is the Loop's Day 3 step, and drafts are never sent by an agent.
2. **Call outcomes (S4):** A = add "Wrong number" and "Wrong person"; B = keep the six outcomes. **Pick A**: you asked for it, and it tells the data team which contacts are bad.
3. **Lead definition (Keenan 10:26):** A = active projects only until the metro pull-through (D3) is known; B = add a second lead type now ("we just closed a deal near you"). **Pick A**: you said fill time with other builders once the real count per metro is known.

Not in scope here: Kayla's pipeline update after the call (Kayla, separate meeting).
