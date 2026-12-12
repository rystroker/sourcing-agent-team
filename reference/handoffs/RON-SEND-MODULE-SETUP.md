# For Ron: HubSpot setup to test "Send and start the Loop" (2026-12-12)

**What this is:** four small HubSpot items so we can test one click that sends Email 1 and starts the Loop.
Test records only (names start `ZZZ-TEST`). No real builder is touched. Ryan said yes to the test on 2026-12-12.

| # | Build | Detail | Why |
|---|---|---|---|
| 1 | Sequence **TEST-B** | Clone "TEST-A-Land Development" (325798224). Make **Email 1 the first step, as an automatic email** (not a task). Then the Day 1 call task; leave the other steps as they are. No fill-in placeholders in Email 1. "Unenroll on reply" on. Owner Ryan | enrolling then sends Email 1 at once |
| 2 | Contact property **Loop send request** | single-line text, empty by default; only Ryan and Ron can edit it for now | the Call Sheet click will set it |
| 3 | Workflow **TEST: Loop send** (contact-based) | Trigger: "Loop send request" is known AND contact first name starts with `ZZZ-TEST`. Action: enroll in sequence TEST-B, sender = Ryan (a specific user, not "contact owner"). Re-enrollment off | HubSpot enrolls and sends; the name check keeps real builders out |
| 4 | Two facts | Do Ben and Mike each hold a Sales Hub seat and a connected personal inbox? What is each one's HubSpot user id? | needed before any rep can send |

**What we test once 1 to 3 exist** (agents read only; Ryan sets the field on a test contact):
- [ ] seconds from setting the field to the email arriving
- [ ] the email's sender, subject and text match the preview; an empty record field does not leave a gap
- [ ] the sent email shows on the contact and the company timeline
- [ ] a reply ends the Loop for that contact
- [ ] setting the field on a contact that is not `ZZZ-TEST` does nothing

Background: `reference/sequence-task-plan.md` (panel round 3), `reference/hubspot-sequence-enroll.md`.
