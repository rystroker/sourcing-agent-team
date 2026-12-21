# One run queue, one lock (Ryan, 2026-12-17: "b")

Ops audit (`runs/2026-12-17/ops-audit/`): on 2026-12-17 the Radar release and the Pick release fired the same minute
(1:55 PM ET) and the Pick release blocked; Release was pressed twice for the same leads twice; "verify it published"
reminders checked runs by hand. Fix (systems engineer): every run that writes main, the apps or HubSpot takes one lock,
waits in one queue, and logs to one place. Buttons refuse duplicates. A health run watches the queue.

```
button / schedule / main trunk ──► run_queue.py --start ──► TAKE ──► work ──► run_queue.py --finish ──► fire next queued job
                                         ├─ QUEUE (lock held: job doc "queued"; the holder fires it when done)
                                         └─ DUPLICATE (same kind + same leads already queued or running: nothing to do)
health run (scheduled) ──► run_queue.py --health ──► OK, or one alert line to Ryan and the main trunk
```

**Where:** GTM app db (https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S), collection `run_queue`.
- `lock`: `{holder: <job id or "">, kind, since}`. Written only pinned (`if_version`), so two runs never both hold it.
- one doc per job: `{kind: daily|merge|release|pick|refresh, key: sorted lead ids (dedupe), status: queued|running|done|blocked,
  requested_at, since, done_at, fired_by, result}`.
- A lock held 60 minutes is dead: the next run takes it and marks the holder `blocked`. Next job order: daily, merge, release,
  pick, refresh (refresh last so it publishes everything before it).

**How a run uses it** (runbook step 0 and the last step):
1. `ArtifactData list` collection `run_queue` with `out_dir`; `python3 -I scripts/run_queue.py --dir <out_dir>/run_queue
   --start --kind <kind> --key <ids> --job <doc id>`; make exactly the `writes` it prints, pinned. A refused pinned write
   = another run won: list again and repeat once.
2. At the end, list again and `--finish --job <id> --status done|blocked --result "<final line>"`; make the writes; if it
   names a next job, `fire_trigger` that job's task with text `Queue job <id>`. **This is required of every releaser, the
   main trunk's merges included** (`--finish` prints "REQUIRED before you end"): nothing else starts a queued job. On
   2026-12-21 a paid-lookup release queued behind a merge sat 71 minutes because the merge ended without firing it. The
   health run alerts on a job queued 15+ minutes and, when the lock is free, names the `fire_trigger` to run.

**Chunks** (B, building directly; nothing live changes until chunk 2 merges)
| # | What | Status |
|---|---|---|
| 1 | `scripts/run_queue.py` (start / finish / health, self-test) and this design | built, on branch `claude/ops-audit` |
| 2 | Step 0 and a last step in data-refresh.md, release.md, pick-release.md; the merge desk takes the lock; the Release button refuses a repeat for the same leads while one runs; next-job triggers in `reference/run-queue.json` | built (the Pick button already skips released picks) |
| 3 | Health run (`.claude/skills/daily/health.md`): the hourly comment sweep task becomes "Health check + app comments" at 7:06, 11:06, 3:06, 6:06 ET into the main trunk; the 6:17 AM publish check is disabled; no more "verify" reminders. The comment wake stays off: cloud sessions refuse it without approval ("mint_needs_approval") | built; the main trunk changes the task (only it may edit that task's prompt) |
| 4 | The Daily run takes the lock (kind daily, first in line) and starts whatever queued behind it when it ends, so a late morning run makes the 7:37 Data refresh wait instead of stopping on "waiting for the morning run". The Source Repoint shadow keeps its 6:25 time (it ends Dec 22; its step 2 already stops cleanly if the sheet is not in) | built |
