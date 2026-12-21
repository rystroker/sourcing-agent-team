#!/usr/bin/env python3 -I
"""One run queue, one lock (Ryan, 2026-12-17: "b"; ops audit, systems engineer). No model, no network.

Every run that writes main, the apps or HubSpot (Data refresh, Radar release, Pick release, the main trunk's merge desk)
goes through one lock: GTM app db collection `run_queue`, doc `lock`. The runbook lists the collection with ArtifactData
(out_dir), runs this script on the saved files, and makes exactly the write it prints, pinned with if_version, so two
runs can never both take the lock. Design and doc shapes: reference/run-queue.md.

    python3 -I scripts/run_queue.py --dir <out_dir>/run_queue --start --kind release --key "pi:1,pi:2" --job <id>
    python3 -I scripts/run_queue.py --dir <out_dir>/run_queue --finish --job <id> --status done --result "..."
    python3 -I scripts/run_queue.py --dir <out_dir>/run_queue --health
    python3 -I scripts/run_queue.py --test
"""
import argparse, datetime, glob, json, os, sys

STALE_MIN = 60     # a lock held this long is dead (same as the three runbooks' 60 minutes)
LATE_MIN = 30      # health: a lock held this long is an alert
QUEUED_MIN = 15    # health: a queued job older than this is an alert (2026-12-21: a paid-lookup release sat queued 71 minutes
# because the merge that held the lock ended without firing it; nothing else re-runs a queued job)
ORDER = {"daily": 0, "merge": 1, "release": 2, "pick": 3, "refresh": 4, "format": 5}   # next when several wait: the morning run first,
# refresh then format last (a Format publish after a refresh publishes only what is still new; D-077, 2026-12-18)


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def parse(s):
    try:
        return datetime.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ")
    except Exception:
        return None


def load(d):
    """{doc_id: (data, version)} from an ArtifactData out_dir (one JSON file per doc)."""
    docs = {}
    for f in glob.glob(os.path.join(d, "*.json")) if d and os.path.isdir(d) else []:
        with open(f, encoding="utf-8") as fh:
            raw = json.load(fh)
        data = raw.get("data", raw) if isinstance(raw, dict) else {}
        docs[os.path.splitext(os.path.basename(f))[0]] = (data, raw.get("version") if isinstance(raw, dict) else None)
    return docs


def age(since, now):
    t = parse(since or "")
    return (now - t).total_seconds() / 60 if t else 1e9


def start(docs, kind, key, job, now, fired_by=""):
    """Decide what a run that wants to start does. Returns a dict with `do` and the exact writes to make."""
    lock, ver = docs.get("lock", ({}, None))
    jobs = {k: v for k, (v, _) in docs.items() if k != "lock"}
    dup = [k for k, v in jobs.items() if k != job and v.get("kind") == kind and v.get("key") == key
           and v.get("status") in ("queued", "running") and age(v.get("requested_at") or v.get("since"), now) < STALE_MIN]
    if dup and key:
        return {"do": "DUPLICATE", "of": dup[0], "writes": [], "say": f"Same {kind} already {jobs[dup[0]]['status']} ({dup[0]}); nothing to do."}
    me = {"kind": kind, "key": key, "fired_by": fired_by, "requested_at": iso(now)}
    holder = lock.get("holder")
    if holder and age(lock.get("since"), now) < STALE_MIN:
        return {"do": "QUEUE", "behind": holder,
                "writes": [{"op": "set", "doc_id": job, "data": dict(me, status="queued", behind=holder)}],
                "say": f"Lock held by {holder} ({lock.get('kind')}) since {lock.get('since')}; queued. The holder starts it when done."}
    writes = [{"op": "set" if ver is None else "update", "doc_id": "lock", "if_version": ver,
               "data": {"holder": job, "kind": kind, "since": iso(now), "dead_before": holder or ""}},
              {"op": "set", "doc_id": job, "data": dict(me, status="running", since=iso(now))}]
    if holder:
        writes.append({"op": "update", "doc_id": holder, "if_version": docs.get(holder, ({}, None))[1],
                       "data": {"status": "blocked", "result": f"no result after {STALE_MIN} minutes; lock taken by {job}"}})
    return {"do": "TAKE", "writes": writes,
            "say": "Lock taken" + (f" from dead holder {holder}" if holder else "") + ". If the pinned lock write fails, another run won: re-list and run --start again."}


def finish(docs, job, status, result, now):
    """Release the lock and name the next job to fire (fire_trigger with its doc id)."""
    lock, ver = docs.get("lock", ({}, None))
    writes = [{"op": "update", "doc_id": job, "if_version": docs.get(job, ({}, None))[1],
               "data": {"status": status, "result": result, "done_at": iso(now)}}]
    if lock.get("holder") == job:
        writes.append({"op": "update", "doc_id": "lock", "if_version": ver, "data": {"holder": "", "kind": "", "since": iso(now)}})
    waiting = sorted(((ORDER.get(v.get("kind"), 9), v.get("requested_at", ""), k) for k, (v, _) in docs.items()
                      if k not in ("lock", job) and v.get("status") == "queued"))
    nxt = waiting[0][2] if waiting else ""
    out = {"do": "RELEASE", "writes": writes, "next": nxt, "say": "Queue empty."}
    if nxt:
        kind, text = docs[nxt][0].get("kind"), docs[nxt][0].get("fired_by") or f"Queue job {nxt}"
        trig = (targets().get("triggers") or {}).get(kind, "")
        out.update(next_kind=kind, trigger=trig, text=text, must_fire=True,
                   say="REQUIRED before you end (every releaser, the main trunk's merges included): " +
                       (f"fire_trigger {trig} with text: {text}" if trig else
                        f"send_message the main trunk: merge window open ({text})" if kind == "merge" else
                        f"send_message the main trunk: fire the {kind} task (no trigger id in reference/run-queue.json yet) with text: {text}"))
    return out


def targets():
    try:
        with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reference", "run-queue.json"), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def health(docs, now):
    """Alerts for the health run: a stuck lock, a job waiting too long, a job that ended blocked today."""
    out = []
    lock = docs.get("lock", ({}, None))[0]
    if lock.get("holder") and age(lock.get("since"), now) >= LATE_MIN:
        out.append(f"Lock held by {lock['holder']} ({lock.get('kind')}) for {int(age(lock.get('since'), now))} min")
    for k, (v, _) in docs.items():
        if k == "lock":
            continue
        if v.get("status") == "queued" and age(v.get("requested_at"), now) >= QUEUED_MIN:
            trig = (targets().get("triggers") or {}).get(v.get("kind"), "")
            free = not lock.get("holder")
            out.append(f"{k} ({v.get('kind')}) queued {int(age(v.get('requested_at'), now))} min"
                       + (f"; the lock is free, so nothing will start it: fire_trigger {trig} with text: {v.get('fired_by') or 'Queue job ' + k}"
                          if free and trig else "; the lock is free, so nothing will start it: the main trunk fires it" if free else ""))
        if v.get("status") == "blocked" and (v.get("done_at") or v.get("since") or "")[:10] == iso(now)[:10]:
            out.append(f"{k} ({v.get('kind')}) blocked: {v.get('result', '')[:120]}")
    return {"do": "ALERT" if out else "OK", "alerts": out}


def test():
    now = datetime.datetime(2026, 12, 17, 19, 0, 0)
    t = lambda m: iso(now - datetime.timedelta(minutes=m))
    ok = []
    ok.append(start({}, "refresh", "", "j1", now)["do"] == "TAKE")
    held = {"lock": ({"holder": "j1", "kind": "refresh", "since": t(5)}, 3), "j1": ({"kind": "refresh", "status": "running", "since": t(5)}, 2)}
    ok.append(start(held, "release", "a,b", "j2", now)["do"] == "QUEUE")
    q = dict(held, j2=({"kind": "release", "key": "a,b", "status": "queued", "requested_at": t(1)}, 1))
    ok.append(start(q, "release", "a,b", "j3", now)["do"] == "DUPLICATE")          # Release pressed twice
    ok.append(start(q, "release", "a,c", "j3", now)["do"] == "QUEUE")              # different leads: queue
    dead = {"lock": ({"holder": "j1", "kind": "refresh", "since": t(75)}, 3), "j1": ({"kind": "refresh", "status": "running", "since": t(75)}, 2)}
    r = start(dead, "pick", "x", "j4", now)
    ok.append(r["do"] == "TAKE" and any(w["doc_id"] == "j1" and w["data"]["status"] == "blocked" for w in r["writes"]))
    ok.append(r["writes"][0]["if_version"] == 3)                                    # the lock write is pinned
    q2 = dict(q, j5=({"kind": "merge", "status": "queued", "requested_at": t(0)}, 1))
    f = finish(q2, "j1", "done", "GTM v172", now)
    ok.append(f["next"] == "j5" and f["writes"][1]["data"]["holder"] == "")        # merges go before releases
    f2 = finish(dict(held, j6=({"kind": "release", "status": "queued", "requested_at": t(2), "fired_by": "Release doc r1"}, 1)), "j1", "done", "", now)
    ok.append(f2["text"] == "Release doc r1" and f2["trigger"].startswith("trig_"))   # the next run gets its own task text
    ok.append(health(dead, now)["do"] == "ALERT" and health({}, now)["do"] == "OK")
    morning = {"lock": ({"holder": "daily:2026-12-17", "kind": "daily", "since": t(10)}, 4)}
    ok.append(start(morning, "refresh", "", "refresh:r1", now)["do"] == "QUEUE")    # the 7:37 refresh waits for a late morning run
    ok.append(start(held, "format", "", "format:f1", now)["do"] == "QUEUE")          # a Format publish waits behind a refresh
    f3 = finish(dict(held, j7=({"kind": "format", "status": "queued", "requested_at": t(1), "fired_by": "Format publish — fired by trunk"}, 1),
                     j8=({"kind": "refresh", "status": "queued", "requested_at": t(0)}, 1)), "j1", "done", "", now)
    ok.append(f3["next"] == "j8")                                                     # a queued refresh goes before a format
    ok.append(f2.get("must_fire") is True and f2["say"].startswith("REQUIRED before you end"))   # the releaser is told to fire it
    # 2026-12-21: a release queued behind a merge that ended without firing it sat 71 minutes; alert at 15, name the fix
    stuck = {"lock": ({"holder": "", "kind": "", "since": t(60)}, 5), "j9": ({"kind": "release", "status": "queued", "requested_at": t(20), "fired_by": "Release doc r9"}, 1)}
    h = health(stuck, now)
    ok.append(h["do"] == "ALERT" and "queued 20 min" in h["alerts"][0] and "the lock is free" in h["alerts"][0] and "Release doc r9" in h["alerts"][0])
    ok.append(health({"lock": ({"holder": "", "since": t(60)}, 5), "j9": ({"kind": "release", "status": "queued", "requested_at": t(10)}, 1)}, now)["do"] == "OK")
    print(f"run_queue self-test: {sum(ok)} of {len(ok)} passed")
    return 0 if all(ok) else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--start", action="store_true"); g.add_argument("--finish", action="store_true")
    g.add_argument("--health", action="store_true"); g.add_argument("--test", action="store_true")
    ap.add_argument("--kind", choices=sorted(ORDER)); ap.add_argument("--key", default="")
    ap.add_argument("--job"); ap.add_argument("--status", default="done"); ap.add_argument("--result", default="")
    ap.add_argument("--fired-by", default="")
    a = ap.parse_args()
    if a.test:
        return test()
    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0, tzinfo=None)
    docs = load(a.dir)
    if a.start:
        out = start(docs, a.kind, ",".join(sorted(x for x in a.key.split(",") if x)), a.job, now, a.fired_by)
    elif a.finish:
        out = finish(docs, a.job, a.status, a.result, now)
    else:
        out = health(docs, now)
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
