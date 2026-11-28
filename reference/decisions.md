# Typed decisions: how an agent makes a judgment call

Borrowed from Jev (TypeSafe's "System One" model): a decision is a function call,
unstructured state in, a typed choice with a calibrated confidence out. `lib/jev_decide.py`
is the implementation; the interface is fixed so another model (Haiku structured output)
can replace Jev later without touching the agents.

## The rule of the house: code before models

A question that a rule can answer never goes to Jev. The hook is the row's type and stage;
the verified / likely / unverified label is a count of sources plus a reply flag; whether a
project is in the lot band is arithmetic. Jev gets only the questions where a rule would be
brittle: is this HubSpot company this builder, does this recorded mortgage finance this
project, who is this person, are these two sources really independent, which hook fits an
ambiguous row, does this finding refute this suggestion.

## The interface

```
decide(kind, key, state) -> {choice, p_choice, gated, mode, act, evidence, ...}
```

- `kind` is a key in `rules/decisions.json`; the question and its menu are in
  `lib/jev_decide.py` (`QUESTIONS`). Nothing is parsed from prose.
- `state` is assembled by code from tool results, never a file dump. Phone, mobile, office,
  email, cell and fax fields are stripped before anything leaves the machine. Business
  names and recorded-document facts do go to TypeSafe.
- `gated` is `auto` when the chosen option's probability clears the kind's threshold, else
  `escalate`. `act` is true only when the kind is **live** and gated auto. In **shadow**
  mode the decision is made, cached and logged but nothing acts on it.
- Cached by `kind|key` + input hash in `data/decisions-cache.json`; the gate and mode are
  re-applied from today's rules, never from the cache.
- Logged per kind to `runs/<date>/decisions-<kind>.csv` with one write per row, so agents
  running in parallel never interleave; `scripts/merge_decisions.py` joins them into
  `decisions.csv` and prints the Jev table for `usage.md`.
- No key, a rejected key, or an API error = **dry run**: choice `unsure`, gated `escalate`,
  the error in `evidence`. A batch never aborts; the row goes to a person.

Endpoint: `POST https://api.typesafe.ai/v1/systemone`, `Authorization: Bearer`.
`TYPESAFE_API_KEY` comes from the shell environment (Ryan's `~/.zshenv`), never from this
folder. Cost: input tokens only, about $0.042 per million (2026-11-27); a decision of a few
hundred tokens is well under a hundredth of a cent.

## Step zero: the doctor

`python3 -I lib/jev_decide.py --doctor --date <today>` is the first command of every run
(`/daily`, `/call-list`, the workflow). It pings the API and writes
`runs/<today>/jev-doctor.json` with `ok`, the model, and every kind's mode. If `ok` is
false, every agent puts the error at the top of Blocked / flagged and the Strategist leads
Ryan's note with it. A placeholder key once sent every screened project to "needs a person"
silently (2026-11-27); this is why the check exists.

## The kinds, their gates and who uses them

Thresholds and modes live only in `rules/decisions.json`. This table describes them.

| Kind | Question | Gate | Mode | Used by | Below the gate |
|---|---|---|---|---|---|
| hubspot_match | is this HubSpot company this sheet builder | 0.80 | live | Prioritization, `match_hubspot.py` | Needs a person on the Call List; Ron confirms |
| loan_screen | do recorded mortgages show this project has its loan | 0.85 to drop | live | Prioritization, `loan_screen_input.py` + `build_call_list.py` | keep the row, flag "loan screen unsure" |
| contact_role | principal, finance or other | 0.75 | shadow | Skip Tracing, `contacts_input.py` | role "unsure", person under Needs a person |
| source_independence | are two sources for a detail independent | 0.75 | shadow | Skip Tracing, `contacts_input.py` | the two count as one: "likely", not "verified" |
| hook_choice | which hook for an ambiguous row only | 0.90 | shadow | Outreach Prep, `hooks.py` | neutral opener, brief flagged "hook unsure" |
| refute | does this finding refute this suggestion | 0.70, 2 of 3 votes | shadow | Strategist, `refute.py` | the finding is not a refutation; an empty finding is "unchecked", never a refutation |

A drop is the costly error (a good builder vanishes silently), so dropping needs the
higher bar. A flag is cheap.

A Jev `no_match` on `hubspot_match` rejects the name rule's candidate, not the builder:
HubSpot may hold the builder under another name (seen 2026-11-27). The agent still does
one search by other names before "no match" stands. Only a Jev `match` saves a lookup.

Scoreboard uses no typed decisions: it is counting from HubSpot and ground rule 7 forbids
any number that is not there.

## Shadow mode and leaving it

The four newer kinds run in shadow until Ryan has labeled about 20 rows each:

1. Every day the agents make and log the decisions; nothing a rep or Ron sees changes.
2. `python3 -I scripts/eval_decisions.py --all --seed --date <today>` appends the day's
   unlabeled decisions to the kind's label file (`evals/contacts-labels.csv`,
   `hooks-labels.csv`, `refute-labels.csv`). Ryan fills the `label` column with one of the
   kind's choices.
3. `python3 -I scripts/eval_decisions.py --kind <kind>` prints agreement and the confusion
   pairs. At 20+ labeled rows and an agreement Ryan accepts, the kind's `mode` in
   `rules/decisions.json` becomes `live`, logged in `rules/CHANGELOG.md` with the score.
4. A later change to a threshold or a question is scored the same way before it ships.

`evals/call-list-labels.csv` labels whole Call List rows (call / skip / wait) for
`scripts/eval.py`; it is a different question from the Jev kinds and is not seeded.

## Logging and usage

`runs/<date>/decisions-<kind>.csv` columns: kind, key, choice, p_choice, jev_confidence,
gated, mode, act, threshold, cached, dry_run, model, input_tokens, agent, evidence.
`scripts/merge_decisions.py --date <date>` writes `decisions.csv` and prints a table of
made / cached / auto / escalated / shadow / dry-run / input tokens per kind and per agent;
the Strategist pastes it into `usage.md`. Every script that calls Jev ends with the same
one-line "Decisions:" summary on stderr, which the agent pastes into its output; a dry-run
count above zero is a Blocked / flagged line.

## Loan screen: construction loans only (Ryan, 2026-11-28)

Only open construction loans on this project's lots, covering three quarters or more of them,
take a project off the Call List. The agent records four checks per loan (A who, B where,
C still open, D kind) in `decisions-loan.csv` (`loan_kind`, `still_open`); the build script reads
any other kind, or a repaid loan, as a "loan intel" flag instead of a drop. Rules:
`rules/prioritization.json` `loan_screen.drop_kinds`, `loan_kinds`, `four_checks`, `option_1`.
Evidence and dry run: `runs/2026-11-28/dryruns/confidence-framework.md` (option 1 removes one
builder, Kinger; GFO Home, Garman, McKee and Scott Lee rank with a flag). Elementix caveats:
Harnett and Chatham mortgages often carry no coordinates or address (the site box misses them;
use `get_address_transactions`), and recorded amounts of $20M to $40M on one to three lots are
not loan sizes.

