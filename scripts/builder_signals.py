#!/usr/bin/env python3 -I
"""Builder signals: the homebuilder test's fact store and its backtest (D-100; Ryan, 2026-12-21: "Add this as the gate").

Signal facts come from read-only Elementix pulls (reference/builder-signals-brief.md), one results file per batch under
evals/homebuilder/pull/. This script only merges, scores and reports; it calls nothing.

    python3 -I scripts/builder_signals.py --merge     batch results -> data/verify/builder-signals.csv (fact rows)
    python3 -I scripts/builder_signals.py --backtest  evals/homebuilder/labels.csv x the facts -> evals/homebuilder/backtest.md
    python3 -I scripts/builder_signals.py --test

A signal counts when its count reaches the rule's minimum (rules intake.builder_evidence.min_count). A match the pull
marked "unsure" is worth unsure_weight of a signal. Pass = signals >= pass_at. Nothing here changes a gate: the gate
engine reads the store only when intake.builder_evidence.mode is "live".
"""
import argparse, csv, glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORE = os.path.join(ROOT, "data", "verify", "builder-signals.csv")
PULL = os.path.join(ROOT, "evals", "homebuilder", "pull")
COLS = ["key", "builder", "state", "entity_id", "entity_name", "match", "signal", "count", "first_date", "last_date",
        "source_url", "pulled_at", "note"]
SIGNALS = ("home_sales", "lot_takedowns", "construction_loans")
# defaults used until rules intake.builder_evidence exists (the backtest reports them; go-live puts them in the rules file)
DEFAULT = {"pass_at": 2, "unsure_weight": 0.5, "min_count": {"home_sales": 3, "lot_takedowns": 1, "construction_loans": 2}}


def rules():
    p = os.path.join(ROOT, "rules", "prioritization.json")
    r = (json.load(open(p, encoding="utf-8")).get("intake") or {}).get("builder_evidence") if os.path.exists(p) else None
    return {**DEFAULT, **(r or {})}


def _int(x):
    try:
        return int(float(str(x).replace("+", "").strip() or 0))
    except ValueError:
        return 0


def read_batches(folder=PULL):
    rows = []
    for p in sorted(glob.glob(os.path.join(folder, "batch-*-results.csv"))):
        for r in csv.DictReader(open(p, encoding="utf-8")):
            rows.append({c: (r.get(c) or "").strip() for c in COLS})
    return rows


def merge(folder=PULL, store=STORE):
    """Every batch row becomes a fact row; a later pull of the same (key, entity, signal) replaces the earlier one."""
    old = list(csv.DictReader(open(store, encoding="utf-8"))) if os.path.exists(store) else []
    by = {(r["key"], r["entity_id"] or r["entity_name"], r["signal"]): r for r in old}
    # a builder re-pulled with a company match drops its earlier "none" row
    for r in read_batches(folder):
        by[(r["key"], r["entity_id"] or r["entity_name"], r["signal"])] = r
    keys_with_match = {r["key"] for r in by.values() if r["signal"] != "none"}
    out = [r for r in by.values() if not (r["signal"] == "none" and r["key"] in keys_with_match)]
    out.sort(key=lambda r: (r["key"], r["entity_name"], r["signal"]))
    os.makedirs(os.path.dirname(store), exist_ok=True)
    with open(store, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS, lineterminator="\n"); w.writeheader(); w.writerows(out)
    return out


def score(rows, R=None):
    """{key: {"signals": float, "hit": {signal: weight}, "counts": {signal: n}, "match": best match}} from fact rows."""
    R = R or rules()
    rank = {"company": 4, "exact": 3, "related": 3, "unsure": 1, "none": 0, "": 0}
    out = {}
    for r in rows:
        e = out.setdefault(r["key"], {"signals": 0.0, "hit": {}, "counts": {s: 0 for s in SIGNALS}, "unsure": {s: 0 for s in SIGNALS}, "match": "none"})
        if rank.get(r["match"], 0) > rank.get(e["match"], 0):
            e["match"] = r["match"]
        if r["signal"] not in SIGNALS:
            continue
        (e["unsure"] if r["match"] == "unsure" else e["counts"])[r["signal"]] += _int(r["count"])
    for e in out.values():
        for s in SIGNALS:
            m = R["min_count"].get(s, 1)
            if e["counts"][s] >= m:
                e["hit"][s] = 1.0
            elif e["counts"][s] + e["unsure"][s] >= m:
                e["hit"][s] = R["unsure_weight"]   # an unsure match = part of a signal, flagged
        e["signals"] = sum(e["hit"].values())
        e["pass"] = e["signals"] >= R["pass_at"]
    return out


_EV = {}


def evidence(builder_key, role="", store=STORE):
    """Record evidence that a company builds homes, for the short-term flagged pass (Ryan, 2026-12-21: "a short term
    solution that passes through more leads but with a flag to the reps what's missing"; scope "A": only leads with some
    record evidence). -> text, or "" when there is none. Evidence = min_record_signals stored signals (data/verify/
    builder-signals.csv, the rule's minimum counts), or research that read the company as one of the rule's roles."""
    p = os.path.join(ROOT, "rules", "prioritization.json")
    FP = ((json.load(open(p, encoding="utf-8")).get("intake") or {}).get("builder_evidence") or {}).get("flagged_pass") or {}
    if not FP.get("on"):
        return ""
    if store not in _EV:
        rows = list(csv.DictReader(open(store, encoding="utf-8"))) if os.path.exists(store) else []
        _EV[store] = score(rows, {**DEFAULT, "min_count": FP.get("min_count") or DEFAULT["min_count"]})
    e = _EV[store].get(builder_key)
    bits = []
    if e and e["signals"] >= FP.get("min_record_signals", 1):
        bits.append("county records: " + ", ".join(f"{e['counts'][s] or e['unsure'][s]} {s.replace('_', ' ')}"
                                                      + (" (match unsure)" if e["hit"][s] < 1 else "") for s in SIGNALS if e["hit"].get(s)))
    if (role or "").strip().lower() in FP.get("roles", []):
        bits.append("research reads it as a " + role.strip().lower())
    return "; ".join(bits)


def backtest(store=STORE, labels=None, R=None):
    R = R or rules()
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import facts as F
    labels = labels or os.path.join(ROOT, "evals", "homebuilder", "labels.csv")
    S = score(list(csv.DictReader(open(store, encoding="utf-8"))), R)
    L = [r for r in csv.DictReader(open(labels, encoding="utf-8")) if r.get("label")]
    res = {"builder": [], "not_builder": []}
    for r in L:
        k = F.bkey(r["builder"])
        res[r["label"]].append((r["builder"], S.get(k)))
    out = {}
    for lab, xs in res.items():
        pulled = [(b, e) for b, e in xs if e is not None]
        out[lab] = {"n": len(xs), "pulled": len(pulled), "matched": sum(1 for _, e in pulled if e["match"] != "none"),
                    "pass": sum(1 for _, e in pulled if e["pass"]),
                    "by_signal": {s: sum(1 for _, e in pulled if e["hit"].get(s)) for s in SIGNALS},
                    "one_signal": sum(1 for _, e in pulled if 0 < e["signals"] < R["pass_at"]),
                    "names_pass": sorted(b for b, e in pulled if e["pass"]),
                    "names_fail": sorted(b for b, e in pulled if not e["pass"])}
    return out


def report(bt, R):
    pct = lambda a, b: f"{100 * a / b:.0f}%" if b else "n/a"
    b, n = bt["builder"], bt["not_builder"]
    L = ["# Homebuilder test backtest (D-100)", "",
         f"Rule tested: pass at {R['pass_at']} signals; minimum counts {R['min_count']}; an unsure match = {R['unsure_weight']} of a signal.",
         "Signals pulled: home sales to individuals, lot takedowns, construction loans (Elementix, since 2024-12-21). "
         "Permits are not in this backtest: the labeled companies are not on the Market Data table.", "",
         "| Set | Labeled | Pulled | Matched in Elementix | Pass | Pass rate (of pulled) | Go-live bar |", "|---|---|---|---|---|---|---|",
         f"| Known builders (HubSpot Supply) | {b['n']} | {b['pulled']} | {b['matched']} | {b['pass']} | {pct(b['pass'], b['pulled'])} | 90%+ |",
         f"| Known non-builders (HubSpot Demand) | {n['n']} | {n['pulled']} | {n['matched']} | {n['pass']} | {pct(n['pass'], n['pulled'])} | under 5% |", "",
         "| Signal | Known builders with it | Known non-builders with it |", "|---|---|---|"]
    for s in SIGNALS:
        L.append(f"| {s.replace('_', ' ')} | {b['by_signal'][s]} ({pct(b['by_signal'][s], b['pulled'])}) | {n['by_signal'][s]} ({pct(n['by_signal'][s], n['pulled'])}) |")
    L += ["", f"Known builders with exactly one signal: {b['one_signal']}. Not matched in Elementix at all: {b['pulled'] - b['matched']}.", "",
          "Non-builders that pass: " + (", ".join(n["names_pass"]) or "none") + ".", ""]
    return "\n".join(L)


def self_test():
    R = dict(DEFAULT)
    rows = [{"key": "a", "match": "company", "signal": "home_sales", "count": "40"}, {"key": "a", "match": "company", "signal": "construction_loans", "count": "9"},
            {"key": "b", "match": "exact", "signal": "home_sales", "count": "2"}, {"key": "b", "match": "exact", "signal": "lot_takedowns", "count": "1"},
            {"key": "c", "match": "unsure", "signal": "home_sales", "count": "9"}, {"key": "c", "match": "exact", "signal": "lot_takedowns", "count": "1"},
            {"key": "d", "match": "none", "signal": "none", "count": ""},
            {"key": "e", "match": "unsure", "signal": "home_sales", "count": "9"}, {"key": "e", "match": "unsure", "signal": "construction_loans", "count": "5+"}]
    S = score([{**{c: "" for c in COLS}, **r} for r in rows], R)
    assert S["a"]["pass"] and S["a"]["signals"] == 2.0, "two signals from a company match pass"
    assert not S["b"]["pass"] and S["b"]["signals"] == 1.0, "2 home sales is under the minimum: one signal only"
    assert not S["c"]["pass"] and S["c"]["signals"] == 1.5, "an unsure match is half a signal: 1.5 does not pass"
    assert not S["d"]["pass"] and S["d"]["match"] == "none", "no match: no signal"
    assert not S["e"]["pass"] and S["e"]["signals"] == 1.0, "two unsure signals make one, not a pass"
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        st = os.path.join(d, "s.csv")
        with open(st, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=COLS); w.writeheader()
            w.writerows([{**{c: "" for c in COLS}, **r} for r in rows])
        on = ((json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8")).get("intake") or {})
              .get("builder_evidence") or {}).get("flagged_pass", {}).get("on")
        if on:
            assert "40 home sales" in evidence("a", store=st) and evidence("d", store=st) == "", "evidence text; none when nothing found"
            assert evidence("b", store=st).startswith("county records: 1 lot takedowns"), "one signal is evidence"
            assert evidence("d", role="Developer", store=st) == "research reads it as a developer" and evidence("d", role="investor", store=st) == ""
    print("builder_signals self-test: 8 passed")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--merge", action="store_true"); ap.add_argument("--backtest", action="store_true"); ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return self_test()
    if a.merge:
        out = merge()
        print(f"builder signals: {len(out)} fact rows for {len({r['key'] for r in out})} builders -> {os.path.relpath(STORE, ROOT)}")
    if a.backtest:
        R = rules(); bt = backtest(R=R); txt = report(bt, R)
        p = os.path.join(ROOT, "evals", "homebuilder", "backtest.md")
        open(p, "w", encoding="utf-8").write(txt)
        print(txt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
