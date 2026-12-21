# Homebuilder test backtest (D-100)

Rule tested: pass at 2 signals; minimum counts {'home_sales': 3, 'lot_takedowns': 1, 'construction_loans': 2}; an unsure match = 0.5 of a signal.
Signals pulled: home sales to individuals, lot takedowns, construction loans (Elementix, since 2024-12-21). Permits are not in this backtest: the labeled companies are not on the Market Data table.

| Set | Labeled | Pulled | Matched in Elementix | Pass | Pass rate (of pulled) | Go-live bar |
|---|---|---|---|---|---|---|
| Known builders (HubSpot Supply) | 111 | 111 | 78 | 11 | 10% | 90%+ |
| Known non-builders (HubSpot Demand) | 21 | 21 | 8 | 2 | 10% | under 5% |

| Signal | Known builders with it | Known non-builders with it |
|---|---|---|
| home sales | 25 (23%) | 2 (10%) |
| lot takedowns | 11 (10%) | 3 (14%) |
| construction loans | 14 (13%) | 1 (5%) |

Known builders with exactly one signal: 19. Not matched in Elementix at all: 33.

Non-builders that pass: Invest 5S, Wickenden Partners.
