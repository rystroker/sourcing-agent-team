**Recommendation: approve all. Four items need your yes (9, 10, 12 and the fix-plan go); the other three I decide under rules already in force.**

| # | Item | Recommendation | Why (one line) | Your yes? |
|---|---|---|---|---|
| 7 | Auto-approve clean leads | **Not now.** Move to Later; write no rule yet | You approve every lead today and it isn't slowing anything; build it once the scorecard (#11) shows what "clean" should mean | No: nothing changes (D-048: approval = your click) |
| 8 | 8:00 AM digest, 4 facts per lead | **4 facts on the existing Ready list, best first. No separate digest or push.** Facts: project + stage, Timeline, loan, contact | Same screen you use now, easier to read; a digest adds a page and a push you didn't ask for | No: presentation only (UX Lead gates it) |
| 9 | Approve = deal to a rep | **Yes.** Your Approve also places the lead in a Rough: the owning rep first, else the rep with more open slots. Each lead shows the rep before you tap, and you can switch it | It removes your second step (picking from the Pool), the same complaint as the Release button. 43 open slots vs 15 in the Pool, so there's always a slot | **Yes needed:** changes CLAUDE.md "Allocation", D-102 (slots fill from your releases) and D-028 (your tap = the owner yes) |
| 10 | Reject with a reason | **Yes, reason optional.** Reject replaces Hold. One tap for a reason (too late, not a builder, wrong size, already financed, already ours, bad data), or skip | Reasons tell us which gate to tighten (Job 2) at near-zero cost to you | **Yes needed:** changes your Radar buttons |
| 11 | Approval scorecard | **Yes, report only.** After 2 weeks, per weekly batch of approvals: share engaged, share marked Bad lead, share untouched. In the Job 1 report; no alert | It's how we learn whether approvals are right, and what auto-approve (#7) would need | No: reporting under D-104 and CLAUDE.md "the agents' own score" |
| 12 | Company-match auto-link | **Auto-link only with an identity match** (a record someone already chose, or the same website domain or company officer) **and** above your 0.85, from day 1. Everything else goes to your pick from the top 3. Weekly check: any wrong auto-link turns auto-linking off until fixed | Name and state alone linked Stylecraft to the wrong company in testing (1 of 2 wrong); the identity match prevents that without waiting for 50 labels | **Yes needed:** narrows your decision 2 |
| Go | Fix plan (10 fixes) | **Go, in the work order:** daily Job 1 scores and the Processing step first; then gate every project and full company match; then timing and one writer; then one-step approval | Measurement first, so every later fix is proven by the numbers | **Yes needed** |

Panel notes:
- **Strategist:** 9 and 10 cut your work; 7 waits for data.
- **Data engineer:** 12 is the only safe auto-link on today's labels; 11 needs nothing new.
- **Systems engineer:** 9 adds Rough writes through the existing one door (`rough.py`, run-queue lock), rehearsed on a worktree; 8 avoids a new page.

**Next step:** reply "approve all" or name the item to change.
