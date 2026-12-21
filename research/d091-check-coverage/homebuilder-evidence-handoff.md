# For Trevor and Keenan: "is this a homebuilder?" (DECIDED) and "is the site theirs?" (yours)

> **Update, 2026-12-21 (afternoon): Decision 1 is decided by Ryan.** After two expert panels (homebuilder CEOs, data
> research analysts) and the data engineer's review, Ryan said: "Add this as the gate. Then allow all the relevant leads
> (that were stopped before) run again and flow through", then "Go" (D-100). **Decision 2 (site owner) is still yours.**
>
> **The new homebuilder gate (D-100), for every row (lead filing, Call List, Projects & land):**
>
> | Signal (24 months) | Source | Exact definition |
> |---|---|---|
> | Home sales to individuals | Elementix deeds | deed from the builder's entity to a person, lot-size parcel |
> | Home permits in its own name | county permit fields on the Market Data table | site or builder permits on record |
> | Lot takedowns | Elementix deeds | builder entity buys 3+ lots from one seller within 90 days |
> | Construction loans | Elementix mortgages | construction (not land / A&D) loans to the builder's entity |
> | State builder license (later) | NC GC board, FL DBPR, GA | added once the lookup is built |
>
> - **Pass = 2+ signals.** Developer, custom builder and land banker are **labeled, not failed**; Ryan chooses at approval.
>   A website is no longer required.
> - **Data engineer's safeguards:** every signal is a fact row (`data/verify/builder-signals.csv`: builder id, entity id,
>   signal, count, dates, source document, pulled at); LLCs are tied to their builder through shared officers first
>   (unsure = half a signal, flagged); held-out backtest in `evals/homebuilder/` with precision and recall per signal
>   (go-live needs 90%+ of known builders passing and under 5% of known non-builders); each re-gated lead gets one Lead
>   Ledger event; a rules switch reverts to the old test; signals expire after 90 days and are pulled the same night for
>   a new load.
> - **Re-run:** the 148 leads stopped at this gate on 2026-12-21 go through again and flow to the next gates.
> - **Success, reviewed after 2 weeks:** "waiting on homebuilder" under 5 on any morning; reps mark under 5% of released
>   leads "Not a builder". Miss either and it goes back to the panel.
> - Built by the New lead processing thread; the evidence below is what started it.


Ryan, 2026-12-21, asked whether county deed evidence should decide the homebuilder gate: "That's a decision for Trevor and
Keenan." Nothing changes until you decide. Evidence below was gathered read-only in Elementix on 2026-12-21
(`runs/2026-12-21/dryruns/held-research/elementix-9-results.csv`, `runs/2026-12-21/parcel-owners-22.csv`).

## Today's rule

```
web check ──► own website, builds homes ──► pass
          ──► no website found ──► yield sign on the Signal Radar (Ryan judges each one)   ◄── 12 leads sit here
parcel owner ≠ builder ──► flag only, holds nothing (address_check.fail_holds off)        ◄── 9 leads sit here
```

## Decision 1: homebuilder gate when no website is found

| Option | Rule |
|---|---|
| A | Deeds decide: 3+ single-family homes sold to individuals since 2023 = pass; mostly lot sales to builders = pass, labeled "Developer"; investor or unknown = held, with the reason |
| B | As today: a yield sign, a person judges each |
| C | Deeds can pass a builder; a developer stays a yield sign |

What A would do to the 12 waiting leads:

| Result under A | Builder | Deed evidence since 2023 |
|---|---|---|
| Pass (builder) | TLM Properties of NC LLC | 5 homes sold to individuals |
| Pass (builder) | AZ Homes LLC | 5 |
| Pass (builder) | JG Hollins Investment Inc | 13+ |
| Pass (builder) | J Veitch Construction | 7+ |
| Pass (builder) | Moody Built Homes | 5+ |
| Pass (builder) | DAVID LINDSEY HOMES INC | 14+ |
| Pass, "Developer" | REESE CONSTRUCTION, LLC | 17 of 24 deeds are lot sales to builders |
| Pass, "Developer" | ZC Estates LLC | about 12 vacant lots sold, none to individuals |
| Pass, "Developer" | HAT GROUP LLC | airpark lots, no homes |
| Pass, "Developer" | HILLS OF KINGSWOOD 6A LLC | sells vacant lots; no home sale confirmed |
| Held (unknown) | Epcon Communities franchisee (not identified) | no entity to match |
| Held (unknown) | "Unknown; land sold to TPG AG EHC III" | TPG sold the lots to Lennar Carolinas LLC, 2026-08 to 2026-10 |

Limits: deed pages were read first page only (counts marked "+" are minimums); property-type labels on deeds are uneven.

## Decision 2: the parcel at the lead's address is owned by someone else

| Option | Rule |
|---|---|
| A | Held, with the owner kind as the reason (individual / other company / government); returns when the address or builder changes |
| B | As today: a flag, a person judges |
| C | Held only when the owner is an individual or a government (likely a sold home or a taken parcel); another company stays a flag |

The 10 leads checked: 5 owned by individuals (Imagination Homes, Legacy Custom Homes, Ashland Custom Homes, Reese
Construction, Cumberland Homes / A&G Residential, which held its parcel 2021-03 to 2021-10); 1 by another company (Tripp Loyd
Builders: Red Fox Ventures LLC); 1 by the City of Houston (JG Hollins, deeded 2023-04); 2 with no parcel match (TLM
Properties, Hillandale Partners); 1 with no owner on record (ZC Estates). Two matches are street + county only.

## What we need back

One line per decision (A, B or C). The New lead processing thread then puts the rule in `rules/prioritization.json`
(logged), rehearses it on 2026-12-21 data and sends the result to the main trunk.
