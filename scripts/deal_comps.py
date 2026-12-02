#!/usr/bin/env python3 -I
"""Similar Avenue One deals for each call-sheet project, judged as a debt broker would pitch a prospect (Ryan, 2026-12-01).

Reads runs/<date>/comparables/raw/loi-deals-pull.csv (HubSpot, every Builder Deal Pipeline deal that entered LOI Issued)
and runs/<date>/comparables/targets.csv (the call-sheet lead projects); rules in rules/comparables.json.
Size: the target's implied loan = home_price x loan_to_value x lots, against the deal's Requested Loan Amount.
Writes runs/<date>/comparables/call-sheet-comps.csv. Stdlib only.

    python3 -I scripts/deal_comps.py --date 2026-12-01
"""
import argparse, csv, datetime as dt, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATES = {"north carolina": "NC", "south carolina": "SC", "texas": "TX", "georgia": "GA"}


def norm(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def deal_metro(d, R):
    m = (d.get("market") or "").lower()
    for k, v in R["deal_market_to_metro"].items():
        if k in m:
            return v
    suf = re.search(r"_([A-Z]{3})\b", d["dealname"] or "")
    return R["deal_suffix_to_metro"].get(suf.group(1)) if suf else None


def deal_state(d, R):
    s = (d.get("state") or "").strip()
    s = STATES.get(s.lower(), s.upper()[:2]) if s else ""
    if not s:
        met = deal_metro(d, R)
        s = {"Raleigh": "NC", "Charlotte": "NC", "Houston": "TX", "Austin": "TX", "Atlanta": "GA"}.get(met, "")
    return s


def target_city(t):
    a = (t.get("address") or "").upper()
    m = re.search(r"\b([A-Z][A-Z .\-]+?),?\s+(NC|SC|TX)\b", a)
    if m:
        city = re.sub(r"^\d+\s+\S+(\s+(DR|RD|LN|CT|PL|LOOP|ST|AVE|WAY|TRL|NE|NW|SE|SW))*\s+", "", m.group(1)).strip()
        return city.split()[-1] if len(city.split()) > 2 else city
    m = re.search(r"\bin ([A-Z][a-zA-Z\-]+(?: [A-Z][a-zA-Z\-]+)?)[.,]", t.get("h1") or "")
    return m.group(1).upper() if m and "County" not in m.group(1) else ""


def target_state(t):
    return "TX" if t["metro"] in ("Houston", "Austin") else ("SC" if t["county"] in ("York", "Lancaster") else "NC")


def date(s):
    try:
        return dt.date.fromisoformat((s or "")[:10])
    except ValueError:
        return None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--date", required=True); a = ap.parse_args()
    R = json.load(open(os.path.join(ROOT, "rules", "comparables.json"), encoding="utf-8"))
    base = os.path.join(ROOT, "runs", a.date, "comparables")
    deals = [d for d in csv.DictReader(open(os.path.join(base, "raw", "loi-deals-pull.csv"), encoding="utf-8"))
             if d["product_name"] not in R["exclude_products"]]
    targets = list(csv.DictReader(open(os.path.join(base, "targets.csv"), encoding="utf-8")))
    today = dt.date.fromisoformat(a.date)
    out = []
    for t in targets:
        lots = int(float(t["lots"] or 0))
        implied = R["home_price"] * R["loan_to_value"] * lots
        tcity, tstate, tmetro = target_city(t), target_state(t), t["metro"]
        own = norm(t["builder"].split(",")[0].replace(" LLC", "").replace(" INC", ""))[:8]
        cands = []
        for d in deals:
            if own and norm(d["dealname"]).startswith(own[:6]):
                continue  # never the builder's own deal
            dcity, dstate, dmet = (d.get("city") or "").strip().upper(), deal_state(d, R), deal_metro(d, R)
            if tcity and dcity and norm(dcity) == norm(tcity):
                loc, lp = "same city", R["location_points"]["city"]
            elif dmet and dmet == tmetro:
                loc, lp = f"same market ({d.get('market') or dmet})", R["location_points"]["metro"]
            elif dstate and dstate == tstate:
                loc, lp = "same state", R["location_points"]["state"]
            else:
                continue
            reasons, flags = [loc], []
            pp = R["product_fit"][t["type"]].get(d["product_name"], 0)
            if pp >= 10:
                reasons.append("same loan type")
            elif pp:
                reasons.append("related loan type")
            loan = float(d["requested_loan_amount"] or 0)
            sp = 0
            if loan and implied:
                r = loan / implied
                lo, hi, pts = R["size_band"]["in_band"]
                if lo <= r <= hi:
                    sp = pts; reasons.append("similar size")
                elif R["size_band"]["near"][0] <= r <= R["size_band"]["near"][1]:
                    sp = R["size_band"]["near"][2]; reasons.append("near in size")
                else:
                    continue  # a broker would not cite a deal over 3x or under a third of this one
            units = float(d.get("number_of_units") or 0)
            if units and lots:
                ur = units / lots
                if not (R["size_band"]["near"][0] <= ur <= R["size_band"]["near"][1]):
                    continue  # home count too far off to call it similar
                if "similar size" in reasons and not (R["size_band"]["in_band"][0] <= ur <= R["size_band"]["in_band"][1]):
                    reasons[reasons.index("similar size")] = "near in size"
            loi = date(d["hs_v2_date_entered_1158225589_iso"])
            rp = 0
            if loi:
                age = (today - loi).days
                rp = R["recency_points"]["12_months"] if age <= 365 else (R["recency_points"]["24_months"] if age <= 730 else 0)
                if age > 365:
                    flags.append("older")
            stage = d["dealstage_formatted"]
            if stage == "Lost/Dead":
                flags.append("lost after terms")
            elif stage == "HOLD":
                flags.append("on hold")
            score = lp + pp + sp + rp + R["stage_points"].get(stage, 0)
            reached = max(((s, n) for n, s in (("Funded", d["hs_v2_date_entered_1158225593_iso"] or d["hs_v2_date_entered_1319909427_iso"]),
                                                ("Docs", d["hs_v2_date_entered_1158225591_iso"]), ("LOI Issued", d["hs_v2_date_entered_1158225589_iso"])) if s), default=("", ""))
            cands.append({"rep": t["rep"], "builder": t["builder"], "project": t["project"], "target_lots": lots,
                          "implied_loan": round(implied), "target_city": tcity.title(), "deal_id": d["hs_object_id"],
                          "deal_name": d["dealname"], "deal_city": (d.get("city") or "").title(), "deal_state": dstate,
                          "deal_market": d.get("market") or "", "deal_units": d.get("number_of_units") or "",
                          "product": d["product_name"], "loan_amount": round(loan) if loan else "",
                          "current_stage": stage, "loi_date": (d["hs_v2_date_entered_1158225589_iso"] or "")[:10],
                          "furthest": reached[1], "furthest_date": (reached[0] or "")[:10], "location_tier": loc,
                          "score": score, "why": "; ".join(reasons), "flags": "; ".join(flags), "source": "HubSpot deal " + d["hs_object_id"]})
        cands.sort(key=lambda c: -c["score"])
        out += [dict(c, rank=i) for i, c in enumerate(cands[:R["max_per_project"]], 1)]
        if not cands:
            out.append({"rep": t["rep"], "builder": t["builder"], "project": t["project"], "target_lots": lots,
                        "implied_loan": round(implied), "rank": 0, "why": "no LOI-stage deal in the same state"})
    cols = ["rep", "builder", "project", "rank", "target_lots", "implied_loan", "target_city", "deal_id", "deal_name", "deal_city",
            "deal_state", "deal_market", "deal_units", "product", "loan_amount", "current_stage", "loi_date", "furthest",
            "furthest_date", "location_tier", "score", "why", "flags", "source"]
    with open(os.path.join(base, "call-sheet-comps.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(out)
    from collections import Counter
    per = Counter((o["builder"]) for o in out if o.get("rank"))
    use = Counter(o["deal_name"] for o in out if o.get("rank"))
    print(f"{len(targets)} projects: 2 deals {sum(1 for v in per.values() if v == 2)}, 1 deal {sum(1 for v in per.values() if v == 1)}, "
          f"none {len(targets) - len(per)}; most-used deals: {use.most_common(4)}")


if __name__ == "__main__":
    main()
