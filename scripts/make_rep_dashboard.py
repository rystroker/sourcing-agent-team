#!/usr/bin/env python3 -I
"""Write one rep's dashboard page from the single template. Deterministic, no model, stdlib only.

Usage:  python3 -I scripts/make_rep_dashboard.py <rep_key> "<Rep Name>" <hubspot_owner_id> [--date YYYY-MM-DD] [--template PATH] [--out PATH]
Reads:  runs/2026-11-28/rep-dashboard/template.html (the one template; no hand edits to a copy)
Writes: runs/<date>/rep-dashboard/<rep_key>.html   (date defaults to today, US Eastern is the caller's job: pass --date)
Fills:  the config block (rep name, owner id, database paths messages/live/today/hand/comparables/corral/stats = <collection>/<rep_key>),
        the <title> and the banner. Everything else is identical for every rep.
Publishing a copy is a separate, approved step (surfaces.md); the capability declaration is in rep-dashboard/README.md.
"""
import argparse, json, os, re, sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_TEMPLATE = os.path.join(ROOT, "runs", "2026-11-28", "rep-dashboard", "template.html")
COLLECTIONS = ["messages", "live", "today", "hand", "comparables", "corral", "stats"]


def js_json(o):
    return json.dumps(o, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rep_key")
    ap.add_argument("rep_name")
    ap.add_argument("owner_id")
    ap.add_argument("--date", default=date.today().isoformat())
    ap.add_argument("--template", default=DEFAULT_TEMPLATE)
    ap.add_argument("--out", default=None)
    ap.add_argument("--live-data", action="store_true", help="mark the copy as fed by real docs (sampleData false); default keeps sample until docs exist")
    a = ap.parse_args()
    if not re.fullmatch(r"[a-z][a-z0-9_]{1,23}", a.rep_key):
        sys.exit("rep_key must be lower case letters, digits or _ (2-24 chars)")
    if not re.fullmatch(r"\d{5,12}", a.owner_id):
        sys.exit("owner_id must be the numeric HubSpot owner id")
    if not a.rep_name.strip() or re.search(r"[<>\"\\]", a.rep_name):
        sys.exit("rep_name is empty or has a character that is not allowed")
    src = open(a.template, encoding="utf-8").read()
    cfg = {"template": False, "repKey": a.rep_key, "repName": a.rep_name.strip(), "ownerId": a.owner_id,
           "sampleData": not a.live_data, "paths": {c: f"{c}/{a.rep_key}" for c in COLLECTIONS}}
    out, n = re.subn(r"/\*REP_CONFIG\*/.*?/\*END_REP_CONFIG\*/",
                     lambda m: "/*REP_CONFIG*/\nconst CONFIG = " + js_json(cfg) + ";\n/*END_REP_CONFIG*/", src, count=1, flags=re.S)
    if n != 1:
        sys.exit("config markers not found in the template")
    name = a.rep_name.strip()
    out = re.sub(r"<!--TITLE-->.*?<!--/TITLE-->", lambda m: f"{name}'s Dashboard", out, count=1, flags=re.S)
    banner = (f'<div class="draft" id="banner">Draft for Ryan. Sample data. {name} does not see this yet.</div>')
    out = re.sub(r"<!--BANNER-->.*?<!--/BANNER-->", lambda m: banner, out, count=1, flags=re.S)
    if "[Rep name]" in out.split("/*END_REP_CONFIG*/")[0] or "Rep dashboard (template)" in out:
        sys.exit("template placeholder left in the copy")
    dest = a.out or os.path.join(ROOT, "runs", a.date, "rep-dashboard", a.rep_key + ".html")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, "w", encoding="utf-8").write(out)
    print(dest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
