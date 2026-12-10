#!/usr/bin/env python3 -I
"""The Rough as events (systems plan step 6, "retire rough-state.json"; Ryan, 2026-12-09: "b", then "a - you don't need
my approval to finish this out"). The funnel log (data/events/funnel.csv) is the only record of the Rough;
runs/<date>/rough-state.json is a view rebuilt from it, like the apps (step 5), never read as yesterday's record.

Every change to a rep's Rough is one event, stage "rough_record", with the record as JSON in the "detail" column:
  outcome "slot"     one slot (by slot number): who is in it and the facts set at entry (project, arm, seq, ...)
  outcome "exited"   one exit (by its place in the rep's list): the slot as it left, why, and the rep's check answers
  outcome "removed"  one removal by Ryan (by its place in the list)
  outcome "rep"      the rep's own settings (allowed, entry_seq, first_alloc, ...) and the length of each list
A filled slot's progress (touches, plays, day, ...) is not stored: rough.py recomputes it every run from HubSpot.

  record(state, date)    append an event for each record that differs from the log replayed to that date
  replay(date)           {"reps": ...} as of the end of that date (or before it, before=True)
  python3 -I scripts/rough_events.py --check --date D    the view runs/D/rough-state.json matches the log
  python3 -I scripts/rough_events.py --backfill          one time: record every approved rough-state.json in date order
  python3 -I scripts/rough_events.py --test
Stdlib only."""
import argparse, glob, hashlib, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import funnel as FN  # noqa: E402

STAGE = "rough_record"
# set by rough.py slot_progress on every run for a filled slot: a view, not a record
COMPUTED = ("loop_started", "touches", "calls", "emails", "calls_without_disposition", "texts", "last_touch", "day", "plays", "steps_done", "circles", "loop_summary")
LISTS = ("slots", "exited", "removed")


def _record_of(kind, x):
    if kind == "slot" and x.get("status") == "filled":
        return {k: v for k, v in x.items() if k not in COMPUTED}
    return x


def _units(state):
    """{(rep, kind, index): record} for one state."""
    out = {}
    for tag, R in (state.get("reps") or {}).items():
        meta = {k: v for k, v in R.items() if k not in LISTS and k != "suggested"}   # suggestions are a daily view (Pool), never a record
        meta["_len"] = {k: len(R.get(k) or []) for k in LISTS}
        out[(tag, "rep", 0)] = meta
        for kind, lst in (("slot", R.get("slots") or []), ("exited", R.get("exited") or []), ("removed", R.get("removed") or [])):
            for i, x in enumerate(lst):
                out[(tag, kind, i)] = _record_of(kind, x)
    return out


def _dump(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def replay(date=None, before=False, events=None):
    """The Rough from the log: the newest record for each (rep, kind, index) dated on or before date (before it, with
    before=True). {"reps": {tag: {...}}}; {} when the log holds no record yet."""
    ev = FN.load() if events is None else events
    last = {}
    for e in ev:   # file order is append order: a later line wins on the same day
        if e.get("stage") != STAGE:
            continue
        if date and (e["ts"] >= date if before else e["ts"] > date):
            continue
        d = json.loads(e["detail"])
        last[(e["rep"], d["kind"], d["i"])] = d["rec"]
    reps = {}
    for (tag, kind, i), rec in last.items():
        if kind == "rep":
            R = reps.setdefault(tag, {})
            R.update({k: v for k, v in rec.items() if k != "_len"})
            R["_len"] = rec["_len"]
    for tag, R in reps.items():
        n = R.pop("_len")
        for lk, kind in (("slots", "slot"), ("exited", "exited"), ("removed", "removed")):
            R[lk] = [json.loads(_dump(last[(tag, kind, i)])) for i in range(n[lk])]
    return {"reps": reps} if reps else {}


def record(state, date, path=FN.LOG, src="rough.py"):
    """Append one event per record that differs from the log as replayed to date. Returns the events written."""
    have = _units(replay(date, events=FN.load(path)))
    new = []
    for (tag, kind, i), rec in sorted(_units(state).items(), key=lambda kv: (kv[0][0], ["rep", "slot", "exited", "removed"].index(kv[0][1]), kv[0][2])):
        if have.get((tag, kind, i)) == json.loads(_dump(rec)):
            continue
        body = _dump({"kind": kind, "i": i, "rec": rec})
        b = rec.get("builder") if kind != "rep" else ""
        e = FN._ev(date, b or "", rec.get("company_id") if kind != "rep" else None, "", STAGE, kind, "", rep=tag, src=src,
                   project=(rec.get("project") or "") if kind != "rep" else "")
        if not b:
            e["builder_id"], e["project_id"] = f"rep:{tag}", f"rep:{tag}"
        e["event_id"] = f"rr:{tag}:{kind}:{i}:{date}:{hashlib.sha1(body.encode()).hexdigest()[:12]}"
        e["detail"] = body
        new.append(e)
    if new:
        FN.append(new, path)
    return new


def view_matches(state, date, events=None):
    """Differences between a rough-state.json view and the log replayed to its date ([] = the same)."""
    got = _units(replay(date, events=events))
    want = {k: json.loads(_dump(v)) for k, v in _units(state).items()}
    bad = []
    for k in sorted(set(got) | set(want)):
        if got.get(k) != want.get(k):
            who = (want.get(k) or got.get(k) or {}).get("builder") or ""
            bad.append(f"{k[0]} {k[1]} {k[2]}{' (' + who + ')' if who else ''}: " +
                       ("not in the funnel log" if k not in got else "in the funnel log only" if k not in want else "differs from the funnel log"))
    return bad


def approved_views():
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "rough-state.json"))):
        try:
            st = json.load(open(p, encoding="utf-8"))
        except ValueError:
            continue
        if st.get("approved"):
            out.append((os.path.basename(os.path.dirname(p)), st, os.path.relpath(p, ROOT)))
    return out


def self_test():
    import tempfile
    p = os.path.join(tempfile.mkdtemp(), "f.csv")
    s1 = {"reps": {"ben": {"allowed": 15, "entry_seq": 1, "slots": [{"slot": 1, "status": "filled", "builder": "A Homes", "arm": "loop",
                                                                       "entered": "2026-12-01", "touches": 3, "plays": [1]}],
                           "exited": [], "removed": []}}}
    assert len(record(s1, "2026-12-01", p)) == 2
    assert record(s1, "2026-12-01", p) == [], "the same state records nothing"
    s1["reps"]["ben"]["slots"][0]["touches"] = 4
    assert record(s1, "2026-12-02", p) == [], "progress is a view, not a record"
    s2 = json.loads(json.dumps(s1))
    s2["reps"]["ben"]["exited"].append(dict(s2["reps"]["ben"]["slots"][0], reason="engaged", left_on="2026-12-03"))
    s2["reps"]["ben"]["slots"][0] = {"slot": 1, "status": "open", "vacated_on": "2026-12-03"}
    assert len(record(s2, "2026-12-03", p)) == 3   # rep lengths, the slot, the exit
    ev = FN.load(p)
    assert replay("2026-12-02", events=ev)["reps"]["ben"]["slots"][0]["builder"] == "A Homes"
    assert replay("2026-12-03", events=ev)["reps"]["ben"]["slots"][0]["status"] == "open"
    assert replay("2026-12-03", before=True, events=ev)["reps"]["ben"]["exited"] == []
    assert view_matches(s2, "2026-12-03", ev) == [] and view_matches(s1, "2026-12-03", ev)
    print("rough_events self-test: 7 passed")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date"); ap.add_argument("--check", action="store_true"); ap.add_argument("--backfill", action="store_true")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return self_test()
    if a.backfill:
        n = 0
        for d, st, src in approved_views():
            n += len(record(st, d, src=src))
        print(f"{n} rough_record events appended to {os.path.relpath(FN.LOG, ROOT)}")
        return 0
    if a.check:
        p = os.path.join(ROOT, "runs", a.date, "rough-state.json")
        st = json.load(open(p, encoding="utf-8"))
        bad = view_matches(st, a.date) if st.get("approved") else []
        print("\n".join(bad) or f"runs/{a.date}/rough-state.json matches the funnel log")
        return 1 if bad else 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
