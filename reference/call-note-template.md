# Call-note template (for Ron to install in HubSpot)

Drafted 2026-12-10 for Ron's list item 14 ("a call-note template, and a reminder that reps log every call").
The fields follow the Loop (`rules/prioritization.json` "loop") and the Quick check on the Call Sheets tab, so a logged
call feeds the Loop status and the engagement check without retyping.

## What Ron sets in HubSpot

| HubSpot field | Setting |
|---|---|
| Call outcome (`hs_call_disposition`) | Required. Values: Connected · Left voicemail · No answer · Wrong number · Texted |
| Call direction | Required (Outbound / Inbound). Today's undirected calls (e.g. Mike's 2026-12-09 Ascot call) don't count toward the Loop |
| Associated company | Required (Ron's item 6). A call on a contact with no company never reaches the Loop |
| Call notes | Prefilled with the template below |

## The template (call notes body)

```
Loop day: D1 / D5 / D8 / other
Spoke with: <name, title>            (blank if not connected)
Project discussed: <project name>, <lots> lots, stage <right / fixed to: ...>
Financing lined up?: yes / no / not asked
If yes, kind: construction / AD&C / land / bank line / other
Next step: <what> by <date>
Callback date: <YYYY-MM-DD or none>
```

## Rules the reps follow
- Log every call the same day, connected or not. A voicemail is a touch, not an engagement.
- Connected + "Financing lined up?" answered = the Quick check answered (the slot can open).
- Never put a phone number or email in the notes; they live on the contact record.
