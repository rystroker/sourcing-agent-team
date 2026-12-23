#!/usr/bin/env python3 -I
"""Design support (read-only): score the draft company-match confidence on every builder-company pair a person or an
earlier check already labeled, and report precision at the auto-link threshold (Ryan, 2026-12-23: "the agent picks when
the confidence level its above 85%").

Labels: data/registry/dupe-verdicts.csv (same / different, by Ryan, a rep or a read-only check) and
data/registry/hubspot-lookup.csv verdicts "chosen" (right) and "wrong" (set aside). Features come from the lookup rows
(company name, state, owner, last activity, domain) and the builder's state from the Market Data table.

    python3 -I research/bpp-agent/calibrate_company_match.py
Writes research/bpp-agent/company-match-calibration.csv. Changes nothing else.
"""
import collections, csv, datetime as dt, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import facts as F

REPS = {"81820750", "404745642"}   # rules/team.json owner ids (Mike, Ben)
SUFFIX = re.compile(r"\b(llc|inc|co|corp|company|ltd|l l c|homes?|builders?|construction|group|the)\b")
# Draft weights: each signal and what it adds to the confidence (capped at 1.0). The design table cites these.
W = {"registry_tie": 0.60, "exact_name": 0.35, "core_name": 0.20, "same_state": 0.30, "other_state": -0.40,
     "rep_owner": 0.15, "recent_activity": 0.10, "domain_names_builder": 0.25}
THRESHOLD = 0.85


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", (s or "").replace("\r", "").lower())).strip()


def core(s):
    return re.sub(r"\s+", " ", SUFFIX.sub(" ", norm(s))).strip()


def builder_states():
    out = collections.defaultdict(collections.Counter)
    for r in csv.DictReader(open(os.path.join(ROOT, "data/market-data/market.csv"), encoding="utf-8")):
        st = F.state_of(r.get("metro", ""), r.get("county", ""))
        if st:
            out[norm(r.get("builder"))][st] += 1
    return {k: v.most_common(1)[0][0] for k, v in out.items()}


def signals(builder, row, bstate, today):
    s = {}
    if norm(row.get("company_name")) == norm(builder):
        s["exact_name"] = W["exact_name"]
    elif core(row.get("company_name")) and core(row.get("company_name")) == core(builder):
        s["core_name"] = W["core_name"]
    cs = (row.get("state") or "").strip().upper()[:2]
    if bstate and cs:
        s["same_state" if cs == bstate else "other_state"] = W["same_state" if cs == bstate else "other_state"]
    if (row.get("owner_id") or "").strip() in REPS:
        s["rep_owner"] = W["rep_owner"]
    la = F._d(row.get("last_activity") or "")
    if la and (today - la).days <= 365:
        s["recent_activity"] = W["recent_activity"]
    dom = norm((row.get("domain") or "").split(".")[0]).replace(" ", "")
    if dom and core(builder).replace(" ", "") and core(builder).replace(" ", "") in dom:
        s["domain_names_builder"] = W["domain_names_builder"]
    return s


def main():
    today = dt.date(2026, 12, 23)
    BS = builder_states()
    lk = list(csv.DictReader(open(os.path.join(ROOT, "data/registry/hubspot-lookup.csv"), encoding="utf-8")))
    by = {(r["builder"], r["company_id"]): r for r in lk if r.get("company_id")}
    labels = {}
    for r in csv.DictReader(open(os.path.join(ROOT, "data/registry/dupe-verdicts.csv"), encoding="utf-8")):
        labels[(r["builder"], r["company_id"])] = r["verdict"] == "same"
    for r in lk:
        if r.get("verdict") in ("chosen", "wrong") and r.get("company_id"):
            labels.setdefault((r["builder"], r["company_id"]), r["verdict"] == "chosen")
    rows = []
    for (b, cid), right in labels.items():
        row = by.get((b, cid)) or next((x for x in lk if x["company_id"] == cid), {})
        sg = signals(b, row, BS.get(norm(b), ""), today)
        conf = max(0.0, min(1.0, sum(sg.values())))
        rows.append({"builder": b, "company_id": cid, "company_name": (row.get("company_name") or "").replace("\r", ""),
                     "builder_state": BS.get(norm(b), ""), "company_state": row.get("state", ""), "label": "right" if right else "wrong",
                     "confidence": round(conf, 2), "signals": " + ".join(f"{k} {v:+.2f}" for k, v in sg.items()) or "none",
                     "auto_link": "yes" if conf > THRESHOLD else "no"})
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "company-match-calibration.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(sorted(rows, key=lambda r: -r["confidence"]))
    auto = [r for r in rows if r["auto_link"] == "yes"]
    tp = sum(r["label"] == "right" for r in auto)
    pos = sum(r["label"] == "right" for r in rows)
    print(f"labeled pairs {len(rows)} (right {pos}, wrong {len(rows) - pos})")
    print(f"auto-linked above {THRESHOLD}: {len(auto)}; right {tp}; precision {tp / len(auto):.2f}" if auto else f"auto-linked above {THRESHOLD}: 0")
    print(f"right pairs left for Ryan's pick: {pos - tp}")
    for r in sorted(rows, key=lambda r: -r["confidence"]):
        print(f"  {r['confidence']:.2f} {r['label']:5} {r['builder'][:28]:28} -> {r['company_name'][:30]:30} {r['company_state']:3} | {r['signals']}")


if __name__ == "__main__":
    main()
