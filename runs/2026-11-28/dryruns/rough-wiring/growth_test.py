"""Unit check of the growth rule (synthetic plays; nothing real)."""
import os, sys
from datetime import date
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../.."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import rough
def rep(done_all=True, miss_call=False, late=0):
    start = date(2026, 11, 30)
    plays = []
    for i, (step, kind, day, due) in enumerate(rough.play_schedule(start)):
        done = due if done_all else None
        if late and i < late: done = rough.add_bd(due, 2)
        if miss_call and kind == "call" and step == 3: done = None
        plays.append({"step": step, "kind": kind, "due": due.isoformat(), "done": done.isoformat() if done else None})
    slots = [{"status": "filled", "arm": "loop", "plays": plays}]
    return {"allowed": 15, "first_alloc": "2026-11-30", "last_growth": None, "slots": slots, "exited": []}
today = date(2026, 12, 21)    # first check day: window = 2026-11-30 .. 2026-12-18
for label, r in (("all on time", rep()), ("a call never logged", rep(miss_call=True)), ("2 of 6 late (67%)", rep(late=2)), ("1 of 6 late (83%)", rep(late=1))):
    g = rough.growth_check(r, today, True, 115, "test")
    print(f"{label:22} due={g['plays_due']} -> {g['verdict']}")
r = rep(); print("too early:", rough.growth_check(r, date(2026, 12, 18), True, 115, "t")["verdict"])
r = rep(); r["allowed"] = 115; print("at ceiling:", rough.growth_check(r, today, True, 115, "t")["verdict"])
