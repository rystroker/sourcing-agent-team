#!/usr/bin/env python3 -I
"""Daily held research (D-NEW-heldresearch; Ryan, 2026-12-18: "a"): each morning, every held project not yet researched
gets the Elementix search its group calls for, and its builder the web check, within the daily caps in
rules/prioritization.json intake.held_research. This script only writes the batches; an agent works them read only per
reference/held-research-brief.md, and scripts/held_research_merge.py records the results.

Who is queued (from runs/<d>/held-groups.json, i.e. the Project Ledger's held projects, rep-allocated ones left out):
  Elementix   a held project whose group lists "elementix" as a source and that has no Elementix result in any run
              (runs/*/dryruns/held-research/elementix-*-results.csv)
  Web         a held project's builder, when its group lists "web" and the builder has no row in
              data/registry/web-lookups.csv
Order: newest filing first (rules order), then the larger group. Over the cap: the rest wait for tomorrow.

Writes runs/<d>/dryruns/held-research/elementix-N.json, web-N.json and queue.csv. Company and site facts only: no phone,
email or person's name is copied into a batch.

  python3 -I scripts/held_research_queue.py --date 2026-12-18
  python3 -I scripts/held_research_queue.py --test
"""
import argparse, collections, csv, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
STATE = {"Atlanta": "GA", "Austin": "TX", "Charlotte": "NC", "Dallas": "TX", "Houston": "TX", "Raleigh": "NC"}
SITE = ["county", "address", "parcel_apn", "lat", "lon", "builder_entity", "plat_recorded_on", "lots", "homes_permitted", "homes_sold"]


def rules():
    P = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))
    return P["intake"]["held_research"]


def site_facts(date):
    """Site facts by gate id: Keenan's consolidated tab (by lead id and site code) and his Projects & land tab (by site code)."""
    snaps = sorted(d for d in glob.glob(os.path.join(ROOT, "data", "sheet-????-??-??")) if os.path.basename(d)[6:] <= date)
    by_lead, by_site = {}, {}
    for f in ("projects.csv", "consolidated.csv"):   # consolidated read last: it wins where both have the site
        p = next((os.path.join(d, f) for d in reversed(snaps) if os.path.exists(os.path.join(d, f))), "")
        for r in (csv.DictReader(open(p, encoding="utf-8")) if p else []):
            row = {k: (r.get(k) or "").strip() for k in SITE}
            if r.get("site_code"):
                by_site[r["site_code"].strip()] = row
            for i in re.split(r"[;\s]+", r.get("lead_id") or ""):
                if i:
                    by_lead[i] = row
    return by_lead, by_site


def build(date, held, done_ids, done_builders, facts, R, bid=lambda n: n):
    """(elementix projects, web builders) to queue today, capped and ordered."""
    by_lead, by_site = facts
    rows = []
    for s in held.get("sections", []):
        for g in s["groups"]:
            for y in g["rows"]:
                rows.append((y, g))
    rows.sort(key=lambda t: (t[0].get("filed") or "", t[1]["count"]), reverse=True)   # newest filing first, then the larger group
    if R.get("order") == "largest_group_first":
        rows.sort(key=lambda t: (t[1]["count"], t[0].get("filed") or ""), reverse=True)
    E, W, seen_b = [], [], set()
    run = set(R.get("sources_run", []))
    for y, g in rows:
        src = set(g.get("sources") or [])
        if "elementix" in src and "elementix" in run and y["id"] not in done_ids and len(E) < R["elementix_daily_cap"]:
            sc = y["id"][3:].split("|")[0] if y["id"].startswith("pl:") else ""
            f = by_site.get(sc) if sc else by_lead.get(y["id"])
            f = f or {}
            E.append(dict({"id": y["id"], "group": g["label"], "missing": g.get("missing", ""), "builder": y["builder"],
                           "project": y["project"], "market": y["market"], "state": STATE.get(y["market"], ""), "filed": y.get("filed", "")},
                          **{k: f.get(k, "") for k in SITE}))
        b = bid(y["builder"]) if y.get("builder") else ""
        if "web" in src and "web" in run and b and b not in done_builders and b not in seen_b and len(W) < R["web_daily_cap"]:
            seen_b.add(b)
            W.append({"builder": y["builder"], "builder_id": b, "market": y["market"], "group": g["label"], "ids": [y["id"]]})
        elif b in seen_b:
            next(w for w in W if w["builder_id"] == b)["ids"].append(y["id"])
    return E, W


def done(date):
    """Ids with an Elementix result in any run up to date; builder ids with a web lookup."""
    ids = set()
    for f in glob.glob(os.path.join(ROOT, "runs", "*", "dryruns", "held-research", "elementix-*-results.csv")):
        if f.split(os.sep)[-4] <= date:
            for r in csv.DictReader(open(f, encoding="utf-8")):
                ids.update(i.strip() for i in (r.get("id") or "").split(";") if i.strip())
    wp = os.path.join(ROOT, "data", "registry", "web-lookups.csv")
    bs = {r["builder_id"] for r in csv.DictReader(open(wp, encoding="utf-8")) if r.get("builder_id")} if os.path.exists(wp) else set()
    return ids, bs


def write(date):
    import held_groups as HG, pool as PL
    R = rules()
    if not R.get("daily"):
        print("held research: off (rules intake.held_research.daily)")
        return [], []
    held = HG.load(date) or {}
    ids, bs = done(date)
    E, W = build(date, held, ids, bs, site_facts(date), R, PL.bid)
    out = os.path.join(ROOT, "runs", date, "dryruns", "held-research")
    os.makedirs(out, exist_ok=True)
    n = R["batch_size"]
    for kind, items in (("elementix", E), ("web", W)):
        for old in glob.glob(os.path.join(out, kind + "-*.json")):   # today's batches are rebuilt; results files are kept
            if not os.path.exists(old[:-5] + "-results.csv"):
                os.remove(old)
        k0 = len(glob.glob(os.path.join(out, kind + "-*-results.csv")))
        for j in range(0, len(items), n):
            json.dump(items[j:j + n], open(os.path.join(out, f"{kind}-{k0 + j // n + 1}.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    with open(os.path.join(out, "queue.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["kind", "id", "builder", "group", "filed"])
        for e in E:
            w.writerow(["elementix", e["id"], e["builder"], e["group"], e["filed"]])
        for x in W:
            w.writerow(["web", ";".join(x["ids"]), x["builder"], x["group"], ""])
    return E, W


def test():
    R = {"elementix_daily_cap": 2, "web_daily_cap": 1, "batch_size": 25, "order": "newest_filed_first", "sources_run": ["elementix", "web"]}
    held = {"sections": [{"groups": [
        {"label": "No company named on the filing", "count": 3, "sources": ["elementix", "county"], "rows": [
            {"id": "pi:1", "builder": "A", "project": "P1", "market": "Houston", "filed": "2026-10-01"},
            {"id": "pi:2", "builder": "B", "project": "P2", "market": "Raleigh", "filed": "2026-12-01"},
            {"id": "pi:3", "builder": "C", "project": "P3", "market": "Austin", "filed": "2026-11-01"}]},
        {"label": "No website found (web check)", "count": 2, "sources": ["web", "elementix"], "rows": [
            {"id": "pi:4", "builder": "D", "project": "P4", "market": "Charlotte", "filed": "2026-09-01"},
            {"id": "pl:S-1|E", "builder": "E", "project": "P5", "market": "Atlanta", "filed": "2026-08-01"}]},
        {"label": "Under 5 lots", "count": 1, "sources": [], "rows": [{"id": "pi:9", "builder": "Z", "project": "P9", "market": "Houston", "filed": "2026-12-09"}]}]}]}
    facts = ({"pi:2": {"address": "1 Main St", "lat": "35.1"}}, {"S-1": {"lat": "34.0"}})
    E, W = build("2026-12-18", held, {"pi:3"}, {"D"}, facts, R)
    ok = 0
    assert [e["id"] for e in E] == ["pi:2", "pi:1"], E   # newest first; pi:3 already researched; cap 2; Under 5 lots never
    ok += 1
    assert E[0]["address"] == "1 Main St" and E[0]["state"] == "NC", E[0]
    ok += 1
    assert [w["builder"] for w in W] == ["E"], W   # D already has a web lookup; cap 1
    ok += 1
    E2, _ = build("2026-12-18", held, set(), set(), facts, dict(R, elementix_daily_cap=10))
    assert "pi:9" not in [e["id"] for e in E2] and next(e for e in E2 if e["id"] == "pl:S-1|E")["lat"] == "34.0", E2
    ok += 1
    print(f"held_research_queue --test: {ok} passed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return test()
    E, W = write(a.date)
    R = rules()
    print(f"held research {a.date}: {len(E)} projects for Elementix (cap {R['elementix_daily_cap']}), {len(W)} builders for the web check "
          f"(cap {R['web_daily_cap']}) -> runs/{a.date}/dryruns/held-research/ (brief: {R['brief']}); then held_research_merge.py --date {a.date}")


if __name__ == "__main__":
    main()
