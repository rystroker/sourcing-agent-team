# D-040 pilot close-out (2026-12-16)

Ryan released 5 leads through the gate engine. He closed the test with Pinnacle alone ("a", main trunk), then said: "I want to close out the test and run the rest of the pipeline through the Radar".

| Lead | Gate it reached | Fix it led to |
|---|---|---|
| Pinnacle Homes USA (Providence Road) | Pool (HubSpot company 39090660132, Lead 615236986120), allocated to Ben 3:13 PM ET; **in Ben's Rough** (entered 2026-12-16; refresh published GTM v163 / Reps v213 at 3:29 PM ET) | The path works end to end, but see the finding below |
| SR Homes (pi:1454240) | Release buy box: no lot count. The county case is a home-business licence (BLV261925) | D-043 lots required for Ready; D-044 Forsyth BLV, VA and ARC dropped at intake |
| Silver Hill Homes (pi:1451165) | Same as SR Homes (BLV261617) | D-043, D-044 |
| Habitech (pi_raleigh:484100) | Release buy box: no lot count anywhere (Raleigh open data blank) | D-043; an approved lead with no lot count is held at project |
| Envision (pi_raleigh:484340) | Same as Habitech | D-043 |

The pilot also exposed:
- **D-045:** builder confirmed required for Ready. Our lot counts fill Keenan's blanks: 9 leads, including Risewell (82) and Gracepoint (54), which the release had stopped for "no lots".
- **D-046:** Verify rule retired. 15 leads had been approved by a rule, not a click; 8 of them were heading to HubSpot. Only Ryan's click approves now.

Engine today (shadow): 8 Ready, 92 Waiting on data, 215 Held, 1 Pool. There were 0 unexplained diffs against the old path; the 13 diffs are all approval suggestions, and all are explained.

## Finding at the last step (fixed on main by the main trunk, 80f5c339)
- **Pinnacle:** `load_picks` matched picks by builder name, so Pinnacle took its first call-list row, Bluffton Park (a 2017 plat). It now loads the exact board row Ryan picked. Ben's slot is corrected to **Providence Road** (NL-B32E8157, 39 lots), and the correction is recorded in the funnel log.
- **Question for Ryan, not a defect: Silver Hill Homes / Yellowstone Farm in Ben's Rough.** It is the Priority row Ryan picked on the Pool (a call-list project, not the held BLV lead pi:1451165). Picks skip the refill's loan-screen gate by design, and the master ranking marks this row "stale filing; not loan-screened".
