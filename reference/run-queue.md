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
- one doc per job: `{kind: merge|release|pick|refresh, key: sorted lead ids (dedupe), status: queued|running|done|blocked,
  requested_at, since, done_at, fired_by, result}`.
- A lock held 60 minutes is dead: the next run takes it and marks the holder `blocked`. Next job order: merge, release,
  pick, refresh (refresh last so it publishes everything before it).

**How a run uses it** (runbook step 0 and the last step):
1. `ArtifactData list` collection `run_queue` with `out_dir`; `python3 -I scripts/run_queue.py --dir <out_dir>/run_queue
   --start --kind <kind> --key <ids> --job <doc id>`; make exactly the `writes` it prints, pinned. A refused pinned write
   = another run won: list again and repeat once.
2. At the end, list again and `--finish --job <id> --status done|blocked --result "<final line>"`; make the writes; if it
   names a next job, `fire_trigger` that job's task with text `Queue job <id>`.

**Chunks** (B, building directly; nothing live changes until chunk 2 merges)
| # | What | Status |
|---|---|---|
| 1 | `scripts/run_queue.py` (start / finish / health, self-test) and this design | built, on branch `claude/ops-audit` |
| 2 | Step 0 and a last step in data-refresh.md, release.md, pick-release.md; the merge desk takes the lock; the Release button refuses a repeat for the same leads while one runs; next-job triggers in `reference/run-queue.json` | built (the Pick button already skips released picks) |
| 3 | Health run: one scheduled task replaces the 6:17 publish check and the "verify" reminders; comment sweep becomes event-driven if the comment wake works in cloud sessions (it was refused for the audit page: "mint_needs_approval"), else it moves into the health run | after 2, trigger changes on Ryan's yes |
| 4 | Chain the morning: the Daily run fires the Source Repoint shadow and the first Data refresh when it finishes | after 3 |
