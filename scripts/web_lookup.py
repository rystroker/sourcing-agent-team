#!/usr/bin/env python3 -I
"""Web presence (gate 2, Real homebuilder; Ryan, 2026-12-11: "go to the website, determine that it's a builder, determine
that it's legitimate, or notify us if there's not a website or it doesn't look legit"; named "Web presence"; D-020 trial
to 2026-12-18). The ONE writer of data/registry/web-lookups.csv: nobody edits the CSV by hand.

A lookup answers three questions, each yes / no / unknown, with the URL it read:
  site_found   the builder's own website (a directory listing is not a website: rules intake.web_presence.not_a_website)
  is_builder   the site shows a homebuilder (builds homes for sale), not a land developer, vendor or nonprofit
  legit        the site looks like a real, operating company
A row is complete when site_found is yes/no and, if yes, is_builder and legit are yes/no. facts.web_status reads it.

    python3 -I scripts/web_lookup.py --queue --date D        -> runs/D/web-lookup-queue.csv (from the built board)
    python3 -I scripts/web_lookup.py --record --builder "X" --site yes --is-builder yes --legit yes --url https://... --by "..."
    python3 -I scripts/web_lookup.py --test
Stdlib only; no connector call. The morning run (step 1a6) does the web searches and records through --record."""
import argparse, csv, datetime as dt, json, os, re, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import facts as F  # noqa: E402

LEDGER = os.path.join(ROOT, "data", "registry", "web-lookups.csv")
COLS = ["builder_id", "builder", "site_found", "is_builder", "legit", "url", "checked_on", "by"]
ANS = ("yes", "no", "unknown")
WEB = F.WEB


def _dom(url):
    m = re.match(r"^(?:https?://)?([^/?#]+)", (url or "").strip().lower())
    return re.sub(r"^www\.", "", m.group(1)) if m else ""


def is_directory(url):
    d = _dom(url)
    return any(d == x or d.endswith("." + x) for x in WEB.get("not_a_website", []))


def load(path=None):
    p = path or LEDGER
    return list(csv.DictReader(open(p, newline="", encoding="utf-8"))) if os.path.exists(p) else []


def complete(r):
    s = (r.get("site_found") or "").lower()
    if s not in ("yes", "no"):
        return False
    return s == "no" or ((r.get("is_builder") or "").lower() in ("yes", "no") and (r.get("legit") or "").lower() in ("yes", "no"))


def problems(row):
    out = []
    for k in ("site_found", "is_builder", "legit"):
        if (row.get(k) or "").lower() not in ANS:
            out.append(f"{k} must be yes, no or unknown")
    if not (row.get("builder") or "").strip():
        out.append("builder is required")
    if (row.get("site_found") or "").lower() == "yes":
        if not (row.get("url") or "").strip():
            out.append("a found site needs its URL")
        elif is_directory(row["url"]):
            out.append(f"{_dom(row['url'])} is a directory listing, not the builder's website (rules not_a_website)")
    if not complete(row):
        out.append("incomplete: site_found yes/no, and for a found site is_builder and legit yes/no")
    return out


def record(builder, site, is_builder, legit, url, by, date=None, path=None):
    p = path or LEDGER
    row = {"builder_id": F.bkey(builder), "builder": builder.strip(), "site_found": site.lower(), "is_builder": is_builder.lower(),
           "legit": legit.lower(), "url": (url or "").strip(), "checked_on": date or dt.date.today().isoformat(), "by": by}
    bad = problems(row)
    if bad:
        raise SystemExit("not recorded: " + "; ".join(bad))
    rows = [r for r in load(p) if r.get("builder_id") != row["builder_id"]] + [row]   # newest lookup per builder
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)
    return row


def due(rows_ledger, bid, today):
    """True when the builder has no complete lookup, or its lookup is older than relook_days."""
    r = next((x for x in rows_ledger if x.get("builder_id") == bid), None)
    if not r or not complete(r):
        return True
    try:
        return (dt.date.fromisoformat(today) - dt.date.fromisoformat(r["checked_on"][:10])).days > int(WEB.get("relook_days", 30))
    except ValueError:
        return True


def queue(cards, today, ledger=None):
    """cards: board rows (sheet_builder, group_label, kept, web, known). -> [{builder, web, why}] for Priority builders not
    allocated, not known to us, with no company email (web != yes), whose lookup is missing, incomplete or old."""
    L = load() if ledger is None else ledger
    out, seen = [], set()
    for c in cards:
        b = c.get("sheet_builder") or c.get("builder") or ""
        if not b or b in seen or c.get("kept") or c.get("known") or not (str(c.get("group_label", "")).startswith("Priority") or c.get("band") == 1.7):
            continue
        if c.get("web_email") == "yes" and not c.get("web_held"):
            continue
        if due(L, F.bkey(b), today):
            seen.add(b)
            out.append({"builder": b, "web": c.get("web_email", c.get("web", "")), "why": "no lookup yet" if not any(
                x.get("builder_id") == F.bkey(b) for x in L) else "lookup incomplete or older than %s days" % WEB.get("relook_days", 30)})
    return out[: int(WEB.get("daily_cap", 20)) * 5]


def self_test():
    d = tempfile.mkdtemp()
    p = os.path.join(d, "w.csv")
    assert problems({"builder": "A", "site_found": "yes", "is_builder": "yes", "legit": "yes", "url": "https://www.angi.com/x"})
    assert problems({"builder": "A", "site_found": "yes", "is_builder": "", "legit": "yes", "url": "https://a.com"})
    record("Example Builder Co", "yes", "yes", "yes", "https://examplebuilder.com", "test", "2026-12-11", p)
    record("Example Builder Co", "no", "unknown", "unknown", "", "test", "2026-12-12", p)   # newest replaces
    L = load(p)
    assert len(L) == 1 and L[0]["site_found"] == "no" and complete(L[0])
    assert not due(L, F.bkey("Example Builder Co"), "2026-12-20") and due(L, F.bkey("Example Builder Co"), "2027-02-01")
    q = queue([{"sheet_builder": "Example Builder Co", "group_label": "Priority Projects", "web_email": "no"},
               {"sheet_builder": "Known Co", "group_label": "Priority Projects", "web_email": "no", "known": True},
               {"sheet_builder": "New Co", "group_label": "Priority Projects", "web_email": "no"}], "2026-12-13", L)
    assert [x["builder"] for x in q] == ["New Co"], q
    try:
        record("X", "yes", "yes", "yes", "https://www.houzz.com/pro/x", "test", "2026-12-11", p)
        raise AssertionError("a directory was accepted as a website")
    except SystemExit:
        pass
    print("web_lookup self-test: PASS")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--queue", action="store_true")
    ap.add_argument("--record", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--builder", default="")
    ap.add_argument("--site", default="")
    ap.add_argument("--is-builder", dest="is_builder", default="unknown")
    ap.add_argument("--legit", default="unknown")
    ap.add_argument("--url", default="")
    ap.add_argument("--by", default="Claude web search")
    a = ap.parse_args()
    if a.test:
        return self_test()
    if a.record:
        r = record(a.builder, a.site, a.is_builder, a.legit, a.url, a.by, a.date)
        print(f"recorded {r['builder']}: site {r['site_found']}, builder {r['is_builder']}, legit {r['legit']}")
        return 0
    if a.queue:
        q = os.path.join(ROOT, "runs", a.date, "web-lookup-queue.csv")
        rows = list(csv.DictReader(open(q, encoding="utf-8"))) if os.path.exists(q) else []
        print(f"{len(rows)} builder(s) to look up (cap {WEB.get('daily_cap', 20)} a day); runs/{a.date}/web-lookup-queue.csv")
        for r in rows:
            print(f"  {r['builder']} · {r.get('why', '')}")
        return 0
    ap.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
