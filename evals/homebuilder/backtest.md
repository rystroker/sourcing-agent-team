# Homebuilder test backtest (D-100)

Rule tested: pass at 2 signals; minimum counts {'home_sales': 3, 'lot_takedowns': 1, 'construction_loans': 2}; an unsure match = 0.5 of a signal.
Signals pulled: home sales to individuals, lot takedowns, construction loans (Elementix, since 2024-12-21). Permits are not in this backtest: the labeled companies are not on the Market Data table.

| Set | Labeled | Pulled | Matched in Elementix | Pass | Pass rate (of pulled) | Go-live bar |
|---|---|---|---|---|---|---|
| Known builders (HubSpot Supply) | 111 | 70 | 44 | 3 | 4% | 90%+ |
| Known non-builders (HubSpot Demand) | 21 | 6 | 2 | 1 | 17% | under 5% |

| Signal | Known builders with it | Known non-builders with it |
|---|---|---|
| home sales | 12 (17%) | 1 (17%) |
| lot takedowns | 5 (7%) | 1 (17%) |
| construction loans | 5 (7%) | 0 (0%) |

Known builders with exactly one signal: 12. Not matched in Elementix at all: 26.

Non-builders that pass: Wickenden Partners.
