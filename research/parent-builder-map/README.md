# Parent-builder map: how we map an entity to a builder

Ryan, 2026-12-01: "a - but we must keep a log of what we find and how we are mapping". Keenan has not yet built a
parent-builder process (Ryan, 2026-12-01); until he does, the agents map names themselves and log every finding here.
This log is the starting point we hand Keenan.

## When a name is mapped

A name on Keenan's sheet is held off the ranking and the Rough queue when it is not a builder, or when it is a bare
entity (LLC, LP, Ltd) with no builder word in it and no HubSpot company (Ryan, 2026-12-01: "When not a clear Builder
Name, and if it has an LLC, likely that it's an SPV for a land banking partnership. Filter these out unless we can map
them to a builder."). The held names are listed in `runs/<date>/launch/unmapped-entities.csv`.

## Steps, per name

1. **Elementix entity search** in the project's state, for the sheet name and for each company name on the county
   records (`builder_entity` on Keenan's sheet).
2. **Elementix entity detail:** officers, signers and registered agent; the parent company Elementix rolls the entity
   up to, if any; entities it trades with.
3. **One web search** if Elementix is not conclusive: the entity with the project name and city (state Secretary of
   State record, a builder's community page).
4. **Classify:** `builder` (named, as it would appear in HubSpot), `land_banker`, `developer`, `other`, or `not_found`.
5. **Confidence:** high (two sources agree, or an Elementix parent roll-up plus an officer match), medium (one solid
   source), low (inference).

Contact tools and paid unlocks are not used. Nothing is written to HubSpot from this step.

## What happens next

- `builder`, high or medium confidence: the name goes back on the ranking under the builder's name; the queue and
  rep lists then follow the order of work (live project, loan check, contact, HubSpot).
- `builder`, low confidence: stays held; listed for Keenan to confirm.
- `land_banker`, `developer`, `other`: stays off the queue for good, with the reason.
- `not_found`: stays held.

## Files

| File | What |
|---|---|
| `input-<date>.csv` | the names mapped that day, with market, lead project, lots and the entity names on the county records |
| `log-<date>.csv` | one row per name: class, builder, confidence, evidence, sources, steps taken |

Non-builders named by Ryan or the Strategist without a lookup (2026-12-01): Houston Habitat for Humanity (nonprofit,
Ryan); Newland Communities (master-planned community developer, Strategist).
