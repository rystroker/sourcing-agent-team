# Q1 2027 plan vs Rough capacity (KPIs thread, 2026-12-18)

Sources: goal = Justin's 2027 model (Funnel tab, Q1-27 = 20 deals sourced a month) as approved in `rules/weekly-goals.json` `q1_2027`;
engagement rate = HubSpot via `runs/2026-12-18/engagement-rate.json` (Ben 100/407, Mike 65/382 → 165/789 = 20.9%); Loop = 10 business days,
7 touches, 6 sent by the rep (D3 CEO reply is Ryan's), CLAUDE.md "The Rough, the Corral and the Loop".

Method, per rep: new builders/week = engaged goal ÷ engagement rate; slots = new/week × 2 weeks (Loop length; an upper bound, since engaged
builders leave early); rep touches/day = new/week × 6 ÷ 5.

| Case | Engaged/wk goal | Rate | New builders/wk | Slots | Rep touches/day |
|---|---|---|---|---|---|
| Jan–Feb | 15 | 20.9% (today) | 72 | 144 | 86 |
| Jan–Feb | 15 | 33% (goal) | 45 | 91 | 54 |
| Mar | 12 | 20.9% | 57 | 115 | 69 |
| Mar | 12 | 33% | 36 | 73 | 44 |

What each slot option delivers (engaged/wk per rep):

| Slots | New/wk | Touches/day | Engaged/wk at 20.9% | at 33% | vs 15 goal |
|---|---|---|---|---|---|
| 25 (today) | 12.5 | 15 | 2.6 | 4.1 | 17–27% |
| 50 (C) | 25 | 30 | 5.2 | 8.3 | 35–55% |
| 90 (A) | 45 | 54 | 9.4 | 14.9 | 63–99% |
| 144 (B) | 72 | 86 | 15.0 | 23.8 | 100%+ |

Lead supply (team, a month): 574 callable leads at 20.9%, 364 at 33% (= 2 reps × 60 engaged ÷ rate).
Correction: the trunk's earlier 70-slot figure was wrong; 144 (20.9%) / 91 (33%) are right for Jan–Feb.
Open: Ryan's pick on slots (A 90 / B 144 / C 50 now, size from 2 weeks of Loop data).
