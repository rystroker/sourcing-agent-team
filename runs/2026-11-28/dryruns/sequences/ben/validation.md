# Sequence validation: The Loop – Ben

Rough state date: 2026-11-28. Messages: defaults (no saved messages). Defaults used for: e1a, e1b, e2, e3, vm.

Result: PASS (no errors)

## Errors (apply is refused)
- none

## Warnings
- e1a: bracketed [Rep: ...] comparable placeholder still present (manual email: rep fills or deletes it before sending)
- e1b: bracketed [Rep: ...] comparable placeholder still present (manual email: rep fills or deletes it before sending)
- no --contacts file: no builder has a primary contact, so none can be enrolled

## Checks run
- all required tokens present per message; only known tokens used
- $3Bn tagline in Email 1 (1A and 1B) only
- no rate, term or approval promises
- no internal terms (The Rough, Corral, Loop, Control) in builder-facing text

## Enrollment: 0 ready, 8 blocked

- Robuck Homes: primary contact not on record (skip tracer / Ron's load); rep's connected inbox email not on record (rules hubspot.sequences.sender_emails)
- DSLD Homes: primary contact not on record (skip tracer / Ron's load); rep's connected inbox email not on record (rules hubspot.sequences.sender_emails)
- JSJ Builders: primary contact not on record (skip tracer / Ron's load); rep's connected inbox email not on record (rules hubspot.sequences.sender_emails)
- Hopper Communities: primary contact not on record (skip tracer / Ron's load); rep's connected inbox email not on record (rules hubspot.sequences.sender_emails)
- NEW HOME INC LLC: primary contact not on record (skip tracer / Ron's load); rep's connected inbox email not on record (rules hubspot.sequences.sender_emails)
- Risewell Homes: primary contact not on record (skip tracer / Ron's load); rep's connected inbox email not on record (rules hubspot.sequences.sender_emails)
- Suwanee Preserve: company id not on record; primary contact not on record (skip tracer / Ron's load); rep's connected inbox email not on record (rules hubspot.sequences.sender_emails)
- David Patterson Homes: company id not on record; primary contact not on record (skip tracer / Ron's load); rep's connected inbox email not on record (rules hubspot.sequences.sender_emails)

Nothing was sent or written to HubSpot. Endpoints and fields are UNVERIFIED (see script header).
