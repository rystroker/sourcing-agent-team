#!/usr/bin/env python3 -I
"""The allocation board's picks and the call sheets must always agree (Ryan, 2026-12-02: "those two always need to be
aligned"). Compares runs/<date>/launch/allocation.html (each rep's picks) with runs/<date>/call-sheets/shared.html (each
rep's cards): same builders per rep, and the same project and headline per builder. Exit 1 and one line per difference.
Usage: python3 -I scripts/check_picks.py --date <today>"""
import argparse, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import facts as F  # noqa: E402  F.bkey: board and call sheet meet on builder_id, not spelling (2026-12-09)


def data(p, var):
    s = open(p, encoding="utf-8").read()
    m = re.search(r"const " + var + r"\s*=\s*", s)
    return json.JSONDecoder().raw_decode(s[m.end():])[0]


ap = argparse.ArgumentParser(); ap.add_argument("--date", required=True); a = ap.parse_args()
board = {F.bkey(c["sheet_builder"]): c for c in data(os.path.join(ROOT, "runs", a.date, "launch", "allocation.html"), "D") if c.get("kept")}
S = data(os.path.join(ROOT, "runs", a.date, "call-sheets", "shared.html"), "S")
out = []
for key, rep in S["reps"].items():
    first = rep["first"]
    # My Projects are not board picks, except an engaged builder still holding its locked Rough slot (Ryan, 2026-12-08)
    cards = {F.bkey(c["sheet_builder"]): c for c in rep["cards"] if not c.get("my") or c.get("lock")}
    picks = {b for b, c in board.items() if c["kept"] == first}
    nm = lambda b: (board.get(b) or cards.get(b) or {}).get("sheet_builder", b)
    out += [f"{first}: on the call sheet, not a pick on the board: {nm(b)}" for b in sorted(set(cards) - picks)]
    out += [f"{first}: a pick on the board, not on the call sheet: {nm(b)}" for b in sorted(picks - set(cards))]
    for b in sorted(set(cards) & picks):
        if cards[b].get("my"):
            continue   # an engaged builder's card shows its newest project (My Engaged), not the board's slot project
        for f in ("project", "h1"):
            if cards[b].get(f) != board[b].get(f):
                out.append(f"{first}: {nm(b)}: {f} differs (board '{board[b].get(f)}', call sheet '{cards[b].get(f)}')")
n = {r["first"]: len(r["cards"]) for r in S["reps"].values()}
print("picks and call sheets: " + ("aligned" if not out else f"{len(out)} difference(s)") + " (" + ", ".join(f"{k} {v}" for k, v in n.items()) + ")")
for l in out:
    print("  " + l)
sys.exit(1 if out else 0)
