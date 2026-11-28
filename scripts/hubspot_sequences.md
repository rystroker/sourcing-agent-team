# hubspot_sequences.py: setup for Ron

Writes only each rep's own Loop sequence (steps and messages from the rep's dashboard), enrolls that rep's Loop builders, and fills the four Loop company fields. It never sends anything: all six steps are tasks, the rep sends. Off by default.

**UNVERIFIED: confirm against developers.hubspot.com before first apply.** Every endpoint and body field in the script (sequence create/update `POST|PUT /automation/sequences/2026-09/serviceaccounts/sequences[/<id>]`, enroll `POST /automation/sequences/2026-09/enrollments` or `/automation/v4/sequences/enrollments`, companies `POST /crm/v3/objects/companies/batch/update`, and the settings and step field names) was written without access to the docs. Also confirm: a service/private app may enroll with a sender email; per-contact "send from" is the rep's connected inbox; step type names; task-queue assignment.

## Setup
1. Ron creates a HubSpot app (private/service app) with scopes: sequences read and write, sequence enrollments write, companies read and write (plus contacts read).
2. Ryan stores its token as the environment secret `HUBSPOT_SEQUENCES_TOKEN` in the Claude cloud environment. Never in a chat or a file; the script reads only that variable and never prints it.
3. Ryan allows `api.hubapi.com` in the environment's network access.
4. Ron creates the company properties; confirm internal names match `rules/prioritization.json` `hubspot.properties` (`loop_arm`, `loop_start_date`, `project_name`, `filing_to_mention`; assumed).
5. Fill `hubspot.sequences.sender_emails` (each rep's connected inbox). Until then enrollment is blocked.
6. Ryan sets `hubspot.sequences_enabled` to true.

## Use
```
python3 -I scripts/hubspot_sequences.py build --rep ben --state runs/<date>/rough-state.json \
  --messages <saved messages json> --contacts <company_id -> contact json> --out-dir runs/<date>/sequences/ben
python3 -I scripts/hubspot_sequences.py diff  ...same...      # prints only what changes vs last applied.json
python3 -I scripts/hubspot_sequences.py apply ...same... --apply --test-one   # first: one rep, one builder
```
Full `apply` is refused until `--test-one` has run for that rep and written `applied.json`. Validation errors (missing token, $3Bn outside Email 1, rate promise, internal term) refuse apply.
