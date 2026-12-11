# Runbook: enroll a contact in a HubSpot sequence from Claude

**Status:** worked once, 2026-12-11, for Ryan with a test contact. Every line is marked **Verified** (seen in that run)
or **Unverified** (docs or inference). Re-test the Unverified lines before relying on them for a rep.

**Rules that apply:** no enrollment without Ryan's yes naming the contact and the sequence. Every step in a sequence is a
manual task; no agent sends anything. Log every write in `data/hubspot-writes.csv`. Emails and phones never go in git.

## The path that works

```
Claude session ──(service key, injected by the environment)──► HubSpot sequences API ──► enrollment ──► tasks for the user
        │
        └──(HubSpot connector, read-only)──► read back the contact, tasks and logged calls / emails
```

| Job | Tool | State |
|---|---|---|
| Build or edit a sequence | HubSpot UI (a person) | Verified: TEST-A was built in the UI. API create/edit: Unverified, docs conflict |
| Enroll a contact | Sequences API, service key | **Verified** |
| Read sequences and enrollment | Sequences API, service key | **Verified** |
| Read tasks, contacts, engagements | HubSpot connector (`search_crm_objects`) | **Verified** |
| Create test company / contact / lead | HubSpot connector (`manage_crm_objects`), guard allows these creates | **Verified** |
| Enroll through the HubSpot connector | not possible: the connector has no sequence tool | **Verified** |
| Complete a sequence task | HubSpot connector (`manage_crm_objects` update, `hs_task_status` = COMPLETED only; guard allows exactly this) | **Verified** |
| Unenroll | no API endpoint in the docs; a person unenrolls in the UI | Unverified |

## One-time setup (already done for the `sourcing-agent-team` cloud environment)

1. In HubSpot: Development → Keys → **Service Keys** → create a key. It needs sequences read, sequence enrollments
   write and contacts read. **Verified** that the current key has these three; it has no company, lead or owner scopes.
2. Give the key to Claude only through the secure credential form (Claude asks for host `api.hubapi.com`). It is stored
   as a network secret on the environment and sent as `Authorization: Bearer`. Never paste a key in chat or a file.
3. Keys that do NOT work (all tried 2026-12-11): a Personal Access Key (developer CLI key; HubSpot answers "token
   expired 1970"), a client secret, an old API key (HubSpot answers "credentials not found").

## What each user needs before they can be enrolled-for

| Need | How to check | State |
|---|---|---|
| A Sales Hub (or Service Hub) Professional / Enterprise seat | HubSpot → Settings → Users & Teams → Seats | Unverified per rep; Ryan's works |
| A personal inbox connected to HubSpot | Settings → General → Email | Unverified per rep; Ryan's works |
| Their HubSpot **userId** (not the owner id in `rules/team.json`) | the `userId` on a sequence they own, from the list call below | Ryan = 60177859 (Verified). 65979190 owns the two "The Loop" sequences (whose: Unverified). Ben, Mike: not known |
| Access to the sequence | a private sequence is readable only with its owner's `userId`; share it or clone it per rep | Verified for Ryan. Enrolling as one user into another user's sequence: Unverified |

Tasks land on the enrolling user (Verified: task owner = Ryan). Whether this key can enroll with a rep's `userId` and
the rep's inbox as sender ("on behalf of") is **Unverified**: test it with one rep and a test contact first.

## Steps for one enrollment

1. **Yes from Ryan** for this contact and this sequence.
2. **Find the contact id** with the connector (`search_crm_objects`, CONTACT, by email). The contact needs an email.
   A contact can be in one sequence at a time (docs; Unverified).
3. **Read the sequence** (read-only) and check its steps match the Loop:
   `GET https://api.hubapi.com/automation/v4/sequences/<sequenceId>?userId=<userId>`
   List a user's sequences: `GET /automation/v4/sequences?limit=10&userId=<userId>`.
   Delays (`delayMillis`) are relative to the previous step, not to day 1.
4. **Enroll** (the only write):
   `POST https://api.hubapi.com/automation/v4/sequences/enrollments?userId=<userId>`
   body `{"sequenceId": "<id>", "contactId": "<id>", "senderEmail": "<the user's connected inbox>"}`
   Send no Authorization header; the environment adds it. A 200 returns the enrollment id.
5. **Read back:** `GET /automation/v4/sequences/enrollments/contact/<contactId>` (sequence name, enrolled by), then the
   contact's tasks with the connector (TASK associated with the contact: subject, type, due, owner).
6. **Log** one row in `data/hubspot-writes.csv`: enrollment id, sequence id, contact id, Ryan's words. For a test use
   status `test` and an op starting `test_` so the board and call-sheet scripts skip the row.

## What the first run showed (TEST-A-Land Development, 325798224)

| Observation | Meaning |
|---|---|
| 8 steps: call, email, CEO to-do, call, email, call, email, finish; delays 0, 0, 1, 1, 3, 2, 2 days; business days on | days 1, 1, 2, 3, 6, 8, 10: the timing Ryan decided |
| After enrolling, both Day 1 tasks were created within 5 seconds (call 22:22:06Z, Email 1 22:22:10Z; both due 7:00 pm ET the same day; owner = enroller). The first read-back saw only the call: the search lags by some seconds | zero-delay steps are created together. Whether the Day 2 step waits for the Day 1 tasks to be completed is still **Unverified** |
| The system set the Day 1 call task to COMPLETED (connector, `hs_task_status` only). No CALL engagement appeared on the contact | completing a task does not log a call; the Loop circles (logged calls and emails) would not move from a completion alone |
| No email went out | every step is a manual task |
| Creating a company needs `company_sub_type`; a contact needs `a1_team`; a lead needs a contact or company | the account's required fields |
| An email already on any contact (even as a secondary email) blocks a new contact with it | remove it there first, or use another address |

## Test records (never delete; excluded by name)

Company ZZZ-TEST BUILDER COMPANY 62509832755 · contact ZZZ-TEST BUILDER A 269742126255 · lead 614298776232 ·
enrollment 3986568109. Any name starting `ZZZ-TEST` is an internal test record and stays out of every count.

## Still to test (Stage 2 of `reference/handoffs/HUBSPOT-SEQUENCE-INTEGRATION.md`)

- [x] Completing a task by status logs no CALL (2026-12-11). Still to test: completing an EMAIL task; a call made from inside the task
- [ ] Does the Day 2 task appear on its date whether or not the Day 1 tasks are completed? Due dates vs `loop.py`, weekends, holidays
- [ ] A skipped or overdue task: does the sequence continue?
- [ ] Unenroll on reply (contact, and the whole company)
- [ ] Enrolling the same contact twice; a contact with no email
- [ ] Enroll for a rep (rep's `userId` + rep's inbox) with this key
- [ ] `scripts/hubspot_sequences.py`: wrong endpoints, assumes a private-app token variable, writes absolute days. Fix before any use
- [ ] The tool guard does not cover direct API calls; add a rule (only enrollments, only on Ryan's yes)
