#!/usr/bin/env python3
"""The Loop, in one place: read its definition from rules/prioritization.json ("loop") and turn a builder's logged
touches into plays, circles and a summary. Every surface (rough.py, rough_kpi, the call sheets' circles and Project
Status bar, the rep dashboard, the Strategist board, the Scoreboard) reads this result; none recomputes it.

Ryan, 2026-12-10 (New Home Inc: 5 touches on Dec 2 lit circles due Dec 8, 9 and 15): "why is the last stage email
green". A touch now fills a step only once that step's window opens, after the previous live step's day. "The CEO follow
up step is not yet live - so grey that out the second dot and don't count it for the time being": a step with
live=false is shown as "off" and never counts. Then "improve ... from the lens of a systems engineer ... simple
architecture": one definition (data), one function (here), many readers.

Ryan, 2026-12-11: Day 1 is two efforts, a call and Email 1, in either order. The first one logged turns the Day 1 circle
yellow; the second turns it green ("Both must be determined prior to green"). The half still open is "day 1 open": never
late, and it takes the next call or rep email whenever that comes. Every later step counts from the first effort ("the
second sequence stage should always trigger off of the first effort").

Statuses (plays): done on time · done late · overdue · due · upcoming · not started · day 1 open · control · off.
Circles: g done on pace · r missed or late · y Day 1 half done (call or Email 1 still to log) · o not yet · x off (not live).

  python3 -I scripts/loop.py --test
"""
import json, os, sys
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES = os.path.join(ROOT, "rules", "prioritization.json")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import callbacks as cbk          # business-day maths (one home)


def definition(path=RULES):
    return json.load(open(path, encoding="utf-8"))["loop"]


def add_bd(d, n, holidays):
    return cbk.add_business_days(d, n, holidays)


def bd_after(a, b, holidays):
    return cbk.business_days_after(a, b, holidays)


def label(st):
    n = st["name"]
    return f"Day {st['day']} " + (n if n.startswith(("Email", "CEO")) else n.lower())


def assign(arm, touches, today, holidays=frozenset(), loop=None):
    """arm: "loop" or "control". touches: [{"date": date, "kind": "call"|"email", "disposition": str|None, "ceo": bool}]
    (texts already removed). -> {"plays": [...], "circles": [[state, hover], ...], "summary": {...}}"""
    loop = loop or definition()
    steps = loop["arms"]["loop"]["steps"]
    first = min((t["date"] for t in touches), default=None)
    start = first or today
    calls = sorted([t for t in touches if t["kind"] == "call" and t.get("disposition")], key=lambda t: t["date"])
    emails = sorted([t for t in touches if t["kind"] == "email"], key=lambda t: t["date"])
    rep_emails = [t for t in emails if not t.get("ceo")]
    ceo_emails = [t for t in emails if t.get("ceo")]
    used, plays = set(), []
    prev_live_due = {}                     # day -> due date of live steps, to open each window

    def take(pool, opens):
        for t in pool:
            if id(t) not in used and (opens is None or t["date"] > opens):
                used.add(id(t))
                return t["date"]
        return None

    for st in steps:
        due = add_bd(start, st["day"] - 1, holidays)
        earlier = [d for dy, d in prev_live_due.items() if dy < st["day"]]
        opens = max(earlier) if earlier else None          # None: open from the first attempt
        done, status = None, None
        if arm != "loop":
            status = "control"
        elif not st.get("live", True):
            status = "off"
        elif first is None:
            status = "not started"
        elif st["day"] == 1:
            # Day 1's call and Email 1, either order: each takes the first of its kind whenever it is logged; the half
            # still open is never late (Ryan, 2026-12-08 for email first; 2026-12-11 for both orders)
            done = take(calls if st["kind"] == "call" else rep_emails, None)
            status = "done on time" if done else "day 1 open"
        else:
            pool = ceo_emails if st["owner"] == "ceo" else (calls if st["kind"] == "call" else rep_emails)
            done = take(pool, opens)
            status = ("done on time" if done <= due else "done late") if done else \
                     ("due" if due == today else "overdue" if due < today else "upcoming")
        if st.get("live", True):
            prev_live_due[st["day"]] = due
        plays.append({"step": st["step"], "kind": st["kind"], "day": st["day"], "circle": st["circle"], "live": st.get("live", True),
                      "label": label(st), "due": due.isoformat(), "done": done.isoformat() if done else None, "status": status,
                      "days_late": bd_after(due, today, holidays) if status == "overdue" else
                                   (bd_after(due, done, holidays) if status == "done late" else 0)})
    return {"plays": plays, "circles": circles(arm, plays, len(touches), loop), "summary": summary(arm, plays, touches, today, holidays, loop),
            "loop_started": first.isoformat() if first else None,
            "day": bd_after(start, today, holidays) + 1 if first and today >= start else 0}


def _one(p):
    act = p["label"]
    if p["status"] == "off":
        return ["x", f"{act}: not live yet"]
    if p["done"]:
        return ["r", f"{act}: done late {p['done']} (due {p['due']})"] if p["status"] == "done late" else ["g", f"{act}: done {p['done']}"]
    if p["status"] == "overdue":
        return ["r", f"{act}: missed (due {p['due']})"]
    if p["status"] == "not started":
        return ["o", f"{act}: not started"]
    return ["o", f"{act}: due {p['due']}"]


def circles(arm, plays, n_touches, loop=None):
    """One circle per circle number; Day 1's call and Email 1 share one."""
    if arm == "control":
        n_c = max(p["circle"] for p in plays)
        return [["g" if i < n_touches else "o", f"Attempt {i + 1} logged" if i < n_touches else f"Attempt {i + 1}: your own cadence", "touch"] for i in range(n_c)]
    out = []
    for c in sorted({p["circle"] for p in plays}):
        ps = [p for p in plays if p["circle"] == c]
        out.append(_circle(ps))
        out[-1].append("+".join(p["kind"] for p in ps))          # what the circle stands for: "call", "email", "call+email"
    return out


def _circle(ps):
    """One circle's [state, hover] from its plays (one, or Day 1's call + Email 1)."""
    if len(ps) == 1:
        return _one(ps[0])
    a, b = ps[0], ps[1]                                     # Day 1: the call and Email 1
    if a["status"] == "not started":
        return ["o", "Day 1 call + Email 1: not started"]
    if a["done"] and b["done"]:
        return ["g", f"Day 1: call {a['done']} + Email 1 {b['done']}"]
    if b["done"]:
        return ["y", f"Day 1: Email 1 sent {b['done']} · no call logged"]
    if a["done"]:
        return ["y", f"Day 1: call {a['done']} · Email 1 not sent"]
    return _one(a)


def summary(arm, plays, touches, today, holidays, loop=None):
    loop = loop or definition()
    live = [p for p in plays if p["live"]]
    done = [p for p in live if p["done"]]
    over = [p for p in live if p["status"] == "overdue"]
    half = next((p for p in live if p["status"] == "day 1 open"), None)      # Day 1's other half: do it now, never late
    nxt = half or next((p for p in live if p["status"] in ("due", "upcoming")), None)
    n = len(touches)
    if arm == "control":
        ctl = loop["arms"]["control"]
        first = min((t["date"] for t in touches), default=None)
        closed = bool(first) and bd_after(first, today, holidays) + 1 > ctl["window_bd"]
        return {"live_steps": ctl["max_touches"], "steps_done": min(n, ctl["max_touches"]), "overdue": 0, "days_late": 0,
                "group": "notstarted" if n == 0 else "later", "next_label": "Your own cadence", "next_due": "",
                "finished": n >= ctl["max_touches"], "window_closed": closed}
    if not touches or any(p["status"] == "not started" for p in live):
        group, nl, nd = "notstarted", "Day 1 call · starts with your first attempt", ""
    elif over:
        group, nl, nd = "overdue", over[0]["label"], over[0]["due"]
    elif nxt and (nxt["status"] in ("due", "day 1 open") or nxt["due"] == today.isoformat()):
        group, nl, nd = "today", nxt["label"], nxt["due"]
    else:
        group, nl, nd = "later", (nxt or {}).get("label", ""), (nxt or {}).get("due", "")
    return {"live_steps": len(live), "steps_done": len(done), "overdue": len(over),
            "days_late": max((p["days_late"] for p in over), default=0), "group": group, "next_label": nl, "next_due": nd,
            "finished": bool(live) and len(done) == len(live), "window_closed": False}


def _test():
    D = date
    loop = definition()
    ev = lambda d, kind="email", ceo=False, disp="Left voicemail": {"date": d, "kind": kind, "disposition": disp if kind == "call" else None, "ceo": ceo}
    ok = {}
    # New Home Inc: 2 calls + 3 emails, all on Wed Dec 2; today Thu Dec 10 (Day 7)
    burst = [ev(D(2026, 12, 2), "call"), ev(D(2026, 12, 2), "call"), ev(D(2026, 12, 2)), ev(D(2026, 12, 2)), ev(D(2026, 12, 2))]
    r = assign("loop", burst, D(2026, 12, 10), loop=loop)
    st = {p["step"]: p["status"] for p in r["plays"]}
    ok["burst fills Day 1 only"] = st == {1: "done on time", 2: "done on time", 3: "off", 4: "overdue", 5: "overdue", 6: "upcoming", 7: "upcoming"}
    ok["burst circles"] = [c[0] for c in r["circles"]] == ["g", "x", "r", "r", "o", "o"]
    ok["off never counts"] = r["summary"]["live_steps"] == 6 and r["summary"]["steps_done"] == 2 and r["summary"]["group"] == "overdue"
    # a clean Loop: Day 1 call+email Mon Dec 7, call Fri 11, email Mon 14, call Wed 16, email Fri 18 (6 live touches)
    clean = [ev(D(2026, 12, 7), "call"), ev(D(2026, 12, 7)), ev(D(2026, 12, 11), "call"), ev(D(2026, 12, 14)),
             ev(D(2026, 12, 16), "call"), ev(D(2026, 12, 18))]
    r = assign("loop", clean, D(2026, 12, 21), loop=loop)
    ok["clean loop finishes on 6"] = r["summary"]["finished"] and r["summary"]["overdue"] == 0 and \
        [c[0] for c in r["circles"]] == ["g", "x", "g", "g", "g", "g"]
    # a Ryan email while the CEO step is off fills nothing, and never fills a rep step
    r = assign("loop", [ev(D(2026, 12, 7), "call"), ev(D(2026, 12, 7)), ev(D(2026, 12, 9), ceo=True)], D(2026, 12, 10), loop=loop)
    ok["ceo email ignored while off"] = all(p["done"] is None for p in r["plays"] if p["step"] > 2)
    # CEO step live again: Ryan's email fills it, a rep email does not
    on = json.loads(json.dumps(loop)); on["arms"]["loop"]["steps"][2]["live"] = True
    r = assign("loop", [ev(D(2026, 12, 7), "call"), ev(D(2026, 12, 7)), ev(D(2026, 12, 8)), ev(D(2026, 12, 9), ceo=True)], D(2026, 12, 10), loop=on)
    p = {x["step"]: x for x in r["plays"]}
    ok["ceo step when live"] = p[3]["done"] == "2026-12-09" and p[5]["done"] is None   # a Day 2 rep email is too early for Email 2
    # Day 1, either order (Ryan, 2026-12-11): the first effort is yellow, the second makes it green, the open half is never late
    r = assign("loop", [ev(D(2026, 12, 7))], D(2026, 12, 9), loop=loop)
    ok["email first is yellow"] = r["circles"][0][0] == "y" and r["summary"]["overdue"] == 0 and r["summary"]["next_label"] == r["plays"][0]["label"]
    r = assign("loop", [ev(D(2026, 12, 7), "call")], D(2026, 12, 9), loop=loop)
    ok["call first is yellow"] = r["circles"][0][0] == "y" and r["summary"]["overdue"] == 0 and r["summary"]["next_label"] == r["plays"][1]["label"]
    r = assign("loop", [ev(D(2026, 12, 7)), ev(D(2026, 12, 9), "call")], D(2026, 12, 9), loop=loop)
    ok["email then call is green"] = r["circles"][0][0] == "g" and {p["step"]: p for p in r["plays"]}[4]["done"] is None
    r = assign("loop", [ev(D(2026, 12, 7), "call"), ev(D(2026, 12, 8))], D(2026, 12, 9), loop=loop)
    ok["call then email is green"] = r["circles"][0][0] == "g" and {p["step"]: p for p in r["plays"]}[5]["done"] is None
    # later steps count from the first effort, whichever it was and whenever Day 1 is finished
    a = assign("loop", [ev(D(2026, 12, 7))], D(2026, 12, 9), loop=loop)["plays"]
    b = assign("loop", [ev(D(2026, 12, 7), "call"), ev(D(2026, 12, 9))], D(2026, 12, 9), loop=loop)["plays"]
    ok["later steps count from the first effort"] = [p["due"] for p in a] == [p["due"] for p in b] and a[3]["due"] == add_bd(D(2026, 12, 7), a[3]["day"] - 1, frozenset()).isoformat()
    # not started; control arm
    ok["not started"] = assign("loop", [], D(2026, 12, 10), loop=loop)["summary"]["group"] == "notstarted"
    r = assign("control", [ev(D(2026, 12, 7), "call")], D(2026, 12, 10), loop=loop)
    ok["control"] = r["summary"]["group"] == "later" and [c[0] for c in r["circles"]][:2] == ["g", "o"]
    bad = [k for k, v in ok.items() if not v]
    print("loop self-test:", "PASS" if not bad else "FAIL " + ", ".join(bad))
    return 0 if not bad else 1


if __name__ == "__main__":
    if "--test" in sys.argv:
        sys.exit(_test())
    print(__doc__)
