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

## Finding at the last step: the Rough card does not carry the approved project
`load_picks` gives a released builder the project from the master ranking (`rough.load_candidates`), not the lead Ryan approved, so the gate engine's decision is lost at the last step.
- **Pinnacle Homes USA** sits in Ben's Rough with **Bluffton Park** (S-37025-00085), a stale filing with its plat recorded 2017-09-28. The approved lead was **Providence Road Subdivision** (Pool).
- **Silver Hill Homes** sits in Ben's Rough with **Yellowstone Farm** (S-13117-00159; the master ranking marks it "stale filing; not loan-screened"). The gate engine holds that lead (pi:1451165) at project, because its county case BLV261617 is a home-business licence (D-044).
- `check_rough_screen.py` reports 0 findings, so the screen check does not catch either case.
