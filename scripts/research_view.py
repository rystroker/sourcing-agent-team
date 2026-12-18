#!/usr/bin/env python3 -I
"""What the research found, one short line per project, for the Signal Explorer (Ryan, 2026-12-17, "C": "show the
research on each row"; so he can see why a project moved or stayed held).

Read only, from the files the research already wrote; nothing here changes a gate:
  - Elementix: runs/<d>/dryruns/held-research/elementix-*-results.csv (every search, found or not; newest run wins),
    keyed by the gate row id (pi:, pi_raleigh:, pl:, x...).
  - Web: data/registry/web-lookups.csv (one row per builder, newest wins; scripts/web_lookup.py), keyed by builder id.
No phone or email is in either file; a note that looks like one is dropped.

  python3 -I scripts/research_view.py --date 2026-12-17      # counts
  python3 -I scripts/research_view.py --test
"""
import argparse, csv, glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
PII = re.compile(r"@|\(?\b\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b")


def _int(v):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return None


def elementix_line(r):
    """One Elementix result row -> a short line."""
    if (r.get("found") or "").lower() != "yes":
        ev = (r.get("evidence") or "no match").strip()
        return "Elementix: not found (" + ev[:90].rstrip(". ") + ")"
    bits = []
    who = (r.get("owner_name") or "").strip()
    if who:
        t = (r.get("owner_type") or "").lower()
        bits.append(who + (f" ({t})" if t and t not in who.lower() else ""))
    for k, lab in (("homes_sold_since_2023", "homes sold since 2023"), ("lots_bought_since_2023", "lots bought since 2023"),
                   ("lots_owned_now", "lots owned now")):
        n = _int(r.get(k))
        if n is not None:
            bits.append(f"{n} {lab}")
    if r.get("latest_lot_purchase_on"):
        bits.append("latest lot buy " + r["latest_lot_purchase_on"])
    if r.get("address_found"):
        bits.append("address found")
    if "entity-wide" in (r.get("evidence") or "").lower():
        bits.append("counts are for the company, not this site")
    return "Elementix: " + ("; ".join(bits) if bits else "found, no detail")


def web_line(r):
    """One web-lookups row -> a short line."""
    site, isb = (r.get("site_found") or "unknown"), (r.get("is_builder") or "unknown")
    s = ("site " + r["url"]) if site == "yes" and r.get("url") else "site found" if site == "yes" else "no site found" if site == "no" else "site not confirmed"
    b = {"yes": "builds homes", "no": "not a homebuilder"}.get(isb, "builder not confirmed")
    why = re.search(r"\(([^)]{3,80})\)", r.get("by") or "")
    return f"Web ({r.get('checked_on', '')}): {s}; {b}" + (f" ({why.group(1)})" if why else "")


def load(date):
    """{"by_id": {gate row id: line}, "by_builder": {builder id: line}, "files": [...]}."""
    E, files = {}, []
    for f in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "dryruns", "held-research", "elementix-*-results.csv"))):
        if f.split(os.sep)[-4] > date:
            continue
        files.append(os.path.relpath(f, ROOT))
        for r in csv.DictReader(open(f, encoding="utf-8")):
            for i in (r.get("id") or "").split(";"):   # one result can cover two lead ids ("pi:1; pi:2")
                if i.strip():
                    E[i.strip()] = elementix_line(r)   # later run (sorted path) wins
    W = {}
    wp = os.path.join(ROOT, "data", "registry", "web-lookups.csv")
    if os.path.exists(wp):
        files.append("data/registry/web-lookups.csv")
        rows = sorted(csv.DictReader(open(wp, encoding="utf-8")), key=lambda r: r.get("checked_on") or "")
        for r in rows:
            if r.get("builder_id") and (r.get("checked_on") or "") <= date:
                W[r["builder_id"]] = web_line(r)
    scrub = lambda d: {k: v for k, v in d.items() if not PII.search(v)}
    return {"by_id": scrub(E), "by_builder": scrub(W), "files": files}


def line(res, ids, builder_id):
    """The research line for one project: its Elementix result(s), then its builder's web result."""
    out = list(dict.fromkeys(res["by_id"][i] for i in ids if i in res["by_id"]))
    if builder_id in res["by_builder"]:
        out.append(res["by_builder"][builder_id])
    return " · ".join(out)


def test():
    ok = 0
    r = {"found": "yes", "owner_name": "Acme Homes", "owner_type": "builder", "homes_sold_since_2023": "12", "evidence": "Entity-wide (not site)"}
    s = elementix_line(r)
    assert s.startswith("Elementix: Acme Homes (builder)") and "12 homes sold" in s and "not this site" in s, s
    ok += 1
    assert elementix_line({"found": "no", "evidence": "Builder entity not matched in Elementix"}).startswith("Elementix: not found (Builder entity"), "not found"
    ok += 1
    w = web_line({"site_found": "yes", "is_builder": "yes", "url": "acme.com", "checked_on": "2026-12-17", "by": "Claude web search"})
    assert w == "Web (2026-12-17): site acme.com; builds homes", w
    ok += 1
    res = {"by_id": {"pi:1": "E1"}, "by_builder": {"B1": "W1"}}
    assert line(res, ["pi:1", "pi:1"], "B1") == "E1 · W1" and line(res, [], "B2") == "", "join"
    ok += 1
    ph, em = "-".join(["704", "555", "0100"]), "x" + chr(64) + "example.org"   # built at run time: no literal contact in git
    assert PII.search("call " + ph) and PII.search(em) and not PII.search("189 homes sold since 2023"), "pii"
    ok += 1
    print(f"research_view --test: {ok} passed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return test()
    res = load(a.date)
    print(f"research_view {a.date}: {len(res['by_id'])} projects with an Elementix result, {len(res['by_builder'])} builders with a web result")


if __name__ == "__main__":
    main()
