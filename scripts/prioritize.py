#!/usr/bin/env python3 -I
"""Builder Prioritization, step 1: filter and rank Keenan's sheet by the rules file.

    python3 -I scripts/prioritize.py [--date 2026-11-27] [--markets Houston,Charlotte]
                                     [--requeue file] [--snapshot data/sheet-YYYY-MM-DD]
                                     [--rules rules/prioritization.json]

Reads the newest data/sheet-<date>/ snapshot (projects.csv, builders.csv), the previous
snapshot if any (for the new-filing diff) and the rules file. Writes
runs/<date>/candidates.csv (every project row in the chosen markets with status, tier,
rank-within-tier, flags, drop reason) and prints tier counts and drop counts by reason.

No HubSpot or Elementix calls here. Those are the agent's two judgment calls, applied
afterwards by scripts/build_call_list.py from runs/<date>/decisions.csv.
Stdlib only.
"""
import argparse, csv, datetime as dt, glob, json, os, re, sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import team as T  # noqa: E402  rules/team.json: market order

# ---------- helpers ----------

def parse_date(s):
    """Return ISO date string or '' if blank; None if non-blank but unparseable."""
    s = (s or "").strip()
    if not s:
        return ""
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%Y-%m-%d %H:%M:%S", "%d-%b-%Y", "%b %d, %Y"):
        try:
            return dt.datetime.strptime(s, fmt).date().isoformat()
        except ValueError:
            pass
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
    return None

def parse_num(s):
    s = (s or "").strip().replace(",", "")
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        return None

def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def snapshots():
    dirs = sorted(glob.glob(os.path.join(ROOT, "data", "sheet-????-??-??")))
    return [d for d in dirs if os.path.exists(os.path.join(d, "projects.csv"))]

def key_of(r):
    return f'{r["site_code"].strip()}|{r["builder"].strip()}'

# ---------- main ----------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--markets", default="", help="comma list; empty = all metros in market_order")
    ap.add_argument("--requeue", default="", help="file with one builder per line (tier 2)")
    ap.add_argument("--snapshot", default="")
    ap.add_argument("--rules", default=os.path.join(ROOT, "rules", "prioritization.json"))
    ap.add_argument("--out", default="")
    a = ap.parse_args()

    with open(a.rules, encoding="utf-8") as f:
        rules = json.load(f)

    snaps = snapshots()
    if not snaps:
        sys.exit("no snapshot under data/sheet-YYYY-MM-DD/ with projects.csv; see scripts/pull_sheet.md")
    snap = a.snapshot or snaps[-1]
    prev = None
    earlier = [s for s in snaps if s < snap]
    if earlier:
        prev = earlier[-1]

    projects = read_csv(os.path.join(snap, "projects.csv"))
    # Keenan's rows on a tab no step reads (new tabs) join as Projects & land rows (facts.extra_project_rows)
    import facts as _F
    _have = {((r.get("site_code") or "").strip() or "land:" + (r.get("project") or "").strip().lower(), _F.bkey(r.get("builder") or ""))
             for r in projects}
    _extra = _F.extra_project_rows(snap, _have)
    if _extra:
        print(f"NOTE: {len(_extra)} rows from Keenan's other tabs read as Projects & land rows")
        projects = projects + [{k: r.get(k, "") for k in projects[0].keys()} for r in _extra]
    builders = read_csv(os.path.join(snap, "builders.csv"))
    excluded = {b["builder"].strip(): b["excluded"].strip() for b in builders if b["excluded"].strip()}
    # Ryan 2026-11-29 ("c"): a row whose builder is in doubt never counts toward rank or reaches a rep
    unverified = {u["key"]: f'{u["why"]} ({u["evidence"]})' for u in rules.get("builder_unverified", {}).get("rows", [])}
    builders_known = {b["builder"].strip() for b in builders}

    prev_keys = None
    if prev:
        prev_keys = {key_of(r) for r in read_csv(os.path.join(prev, "projects.csv"))}

    requeue = set()
    if a.requeue:
        with open(a.requeue, encoding="utf-8") as f:
            requeue = {ln.strip() for ln in f if ln.strip() and not ln.startswith("#")}

    market_order = T.MARKET_ORDER   # rules/team.json
    # No market list limits the reps (Ryan, 2026-12-20): every metro on the sheet is in scope; market_order only sorts,
    # and a metro not in it sorts after the listed ones.
    _all_metros = sorted({r["metro"].strip() for r in projects if r["metro"].strip()} - set(market_order))
    _on_sheet = {r["metro"].strip() for r in projects}
    markets = [m.strip() for m in a.markets.split(",") if m.strip()] or \
        [m for m in market_order if m in _on_sheet] + _all_metros
    mrank = {m: i for i, m in enumerate(market_order + _all_metros)}
    lo, hi = rules["lot_band"]["min"], rules["lot_band"]["max"]
    hi = float("inf") if hi is None else hi  # no upper limit (Ryan, 2026-11-30)
    tiers = rules["tiers"]
    wake = set(rules["loan_screen"]["counties_without_mortgage_data"])
    recency = rules.get("recency", {})
    run_date = dt.date.fromisoformat(a.date)
    stale_before = ""
    if recency.get("max_months"):
        m = int(recency["max_months"]); y, mo = run_date.year, run_date.month - m
        while mo <= 0: y -= 1; mo += 12
        stale_before = dt.date(y, mo, min(run_date.day, 28)).isoformat()

    # A market name must be a metro on the sheet. A county name (the 2026-12-01 run passed "Williamson,Forsyth" and
    # silently lost Austin and Atlanta) is mapped to its metro and said so; anything else stops the run.
    metros_ = {r["metro"].strip() for r in projects}
    county_metro_ = {r["county"].strip(): r["metro"].strip() for r in projects}
    fixed_ = []
    for m_ in markets:
        if m_ in metros_:
            fixed_.append(m_)
        elif m_ in county_metro_:
            print(f"NOTE: market '{m_}' is a county; using its metro '{county_metro_[m_]}'")
            fixed_.append(county_metro_[m_])
        else:
            sys.exit(f"unknown market '{m_}': not a metro or county on the sheet (metros: {', '.join(sorted(metros_))})")
    markets = list(dict.fromkeys(fixed_))
    in_scope = [r for r in projects if r["metro"].strip() in markets]
    out_of_scope = len(projects) - len(in_scope)

    # buy-box site codes (for the land parent-tract rule): 10-70 lots, platted/plan, no homes started
    buybox_sites = set()
    for r in in_scope:
        lots = parse_num(r["lots"])
        if lots is not None and lo <= lots <= hi and r["type"].strip() in ("Project (subdivided)", "Project (plan filed)") \
           and r["stage"].strip() == "Lots planned or platted, no homes started" and r["builder"].strip() not in excluded:
            buybox_sites.add(r["site_code"].strip())

    def match_tier(r, lots):
        """Return (tier number, tier label, lot-band-exempt) or (None, None, False)."""
        t, s = r["type"].strip(), r["stage"].strip()
        for tier in tiers:
            if "match" in tier:
                m = tier["match"]
                if t in m.get("type", [t]) and s in m.get("stage", [s]):
                    return tier["tier"], tier["label"], False
            if "match_any" in tier:
                for m in tier["match_any"]:
                    if t in m.get("type", [t]) and s in m.get("stage", [s]):
                        if m.get("tract_of_site_is_buy_box_site"):
                            if r["tract_of_site"].strip() and r["tract_of_site"].strip() in buybox_sites:
                                return tier["tier"], tier["label"], True
                            continue
                        if m.get("max_permitted_share") is not None and lots:
                            hp = parse_num(r["homes_permitted"]) or 0
                            if hp / lots >= float(m["max_permitted_share"]):
                                return "mostly_permitted", None, False
                        return tier["tier"], tier["label"], False
        return None, None, False

    rows = []
    for r in in_scope:
        b = r["builder"].strip()
        lots = parse_num(r["lots"])
        iso = parse_date(r["entered_stage_on"])
        tier, label, exempt = match_tier(r, lots)
        flags, reasons = [], []
        drop = ""
        if key_of(r) in unverified:
            drop = "builder_unverified"; reasons.append(f"builder unverified: {unverified[key_of(r)]}")
        elif b in excluded:
            drop = "excluded"; reasons.append(f"Builders tab excluded: {excluded[b]}")
        elif b not in builders_known:
            flags.append("builder not on Builders tab")
        if not drop and not exempt and (lots is None or lots < lo or lots > hi):
            drop = "outside_lot_band"
            reasons.append("lots blank" if lots is None else f"{int(lots)} lots, band is {lo}-{hi}")
        if not drop and tier == "mostly_permitted":
            drop = "homes_mostly_permitted"; reasons.append(f'{r["homes_permitted"].strip() or 0} of {int(lots)} lots already permitted')
            tier = None
        if not drop and tier is None:
            drop = "stage_not_a_fit"; reasons.append(f'{r["type"].strip()} / {r["stage"].strip()}')
        if not drop and b in requeue:
            tier, label = 2, "re-queued / touch due"; flags.append("re-queued")
        if not drop:
            if iso == "":
                flags.append("unverified stage")
            elif iso is None:
                flags.append("unverified stage"); flags.append(f'date unreadable: {r["entered_stage_on"].strip()}')
            if stale_before and iso and tier in recency.get("applies_to_tiers", [1, 3]) and iso < stale_before:
                flags.append(recency.get("flag", "stale filing"))
            if prev_keys is not None and key_of(r) not in prev_keys:
                flags.append("new"); flags.append("call now")
            if r["county"].strip() in wake:
                flags.append(rules["loan_screen"]["flag_text"])
        rec = dict(r)
        m_ = re.search(r"lead stage:\s*([^;]+)", r["note"])
        sub = m_.group(1).strip() if m_ else ""
        hp_ = parse_num(r["homes_permitted"]) or 0; hs_ = parse_num(r["homes_sold"]) or 0
        started_share = (max(hp_, hs_) / lots) if lots else ""
        rec.update({"substage": sub, "started_share": "" if started_share == "" else round(started_share, 2),
            "key": key_of(r), "entered_date_iso": iso or "", "lots_n": "" if lots is None else int(lots),
            "status": "dropped" if drop else "candidate", "drop_reason": drop,
            "drop_detail": "; ".join(reasons), "tier": tier or "", "tier_label": label or "",
            "flags": "; ".join(flags), "market_rank": mrank.get(r["metro"].strip(), 99),
        })
        rows.append(rec)

    # order candidates: tier, unverified last, new first within tier, market, entered desc, lots desc
    stale_flag = recency.get("flag", "stale filing")
    ranking = rules.get("ranking", {})
    date_first = bool(ranking.get("date_first"))
    filing_tiers = set(ranking.get("filing_tiers", [1, 2, 3]))
    def sort_key(x):
        unverified = 1 if "unverified stage" in x["flags"] else (2 if stale_flag in x["flags"].split("; ") else 0)
        new = 0 if "new" in x["flags"].split("; ") else 1
        d = int((x["entered_date_iso"] or "0000-00-00").replace("-", ""))
        lots = x["lots_n"] if x["lots_n"] != "" else -1
        t = int(x["tier"])
        if date_first:
            # filing-based tiers together, newest filing first; tier, then market, break ties; tier 4 after all filings
            return (unverified, 0 if t in filing_tiers else 1, -d, t, x["market_rank"], -lots)
        return (unverified, t, new, x["market_rank"], -d, -lots)
    cands = [x for x in rows if x["status"] == "candidate"]
    cands.sort(key=sort_key)

    # one row per builder: first in order is the best
    seen = {}
    for x in cands:
        b = x["builder"].strip()
        if b not in seen:
            seen[b] = x; x["is_builder_best"] = "1"; x["other_projects"] = []
        else:
            x["is_builder_best"] = "0"
            seen[b]["other_projects"].append(f'{x["project"].strip()} ({x["site_code"].strip()}, tier {x["tier"]}, {x["lots_n"] or "?"} lots)')
    for x in cands:
        x["other_projects"] = " | ".join(x.get("other_projects", [])) if x["is_builder_best"] == "1" else ""
    for x in rows:
        x.setdefault("is_builder_best", ""); x.setdefault("other_projects", "")

    # sections and rank within tier (builder-best rows only)
    counters = Counter()
    for x in cands:
        if x["is_builder_best"] != "1":
            x["section"] = "other project"; x["rank_in_tier"] = ""; continue
        if "unverified stage" in x["flags"]:
            x["section"] = "unverified stage"
        elif stale_flag in x["flags"].split("; "):
            x["section"] = "stale filing"
        else:
            x["section"] = "ranked"
        counters[(x["section"], x["tier"])] += 1
        x["rank_in_tier"] = counters[(x["section"], x["tier"])]
    for x in rows:
        if x["status"] == "dropped":
            x["section"] = "dropped"; x["rank_in_tier"] = ""

    # why it ranks here (draft; names the record and date)
    def why(x):
        t = x["type"].strip(); d = x["entered_date_iso"]; lots = x["lots_n"]
        cty = x["county"].strip()
        src = f"Keenan's sheet, {cty} County record"
        if x["section"] == "unverified stage":
            return f"{x['stage'].strip()} per {src}, but entered_stage_on is not on record."
        if t == "Project (subdivided)":
            what = f"Plat recorded {d}"
        elif t == "Project (plan filed)":
            what = f"Plan filed {d}"
        else:
            what = f"Deed {d} on a parent tract of buy-box site {x['tract_of_site'].strip()}"
        tail = f"{lots} lots" if lots != "" else "lots not on record"
        hp = parse_num(x["homes_permitted"])
        started = "no homes started" if x["stage"].strip() == "Lots planned or platted, no homes started" \
                  else f"{int(hp) if hp is not None else 'unknown'} homes permitted"
        return f"{what} ({src}), {tail}, {started}."
    for x in rows:
        x["why"] = why(x) if x["status"] == "candidate" else ""

    # write
    out = a.out or os.path.join(ROOT, "runs", a.date, "candidates.csv")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    cols = ["key", "section", "tier", "tier_label", "rank_in_tier", "builder", "metro", "county", "project",
            "site_code", "type", "stage", "entered_stage_on", "entered_date_iso", "lots", "lots_n",
            "homes_permitted", "homes_sold", "acres", "flags", "why", "other_projects", "is_builder_best",
            "status", "drop_reason", "drop_detail", "builder_entity", "parcel_apn", "tract_of_site",
            "address", "lat", "lon", "note", "builder_projects_in_list", "substage", "started_share", "land_use"]
    ordered = cands + [x for x in rows if x["status"] == "dropped"]
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader(); w.writerows(ordered)

    # report
    print(f"snapshot: {os.path.relpath(snap, ROOT)}   previous: {os.path.relpath(prev, ROOT) if prev else 'none (nothing can be new)'}")
    print(f"markets: {', '.join(markets)}   rows in scope: {len(in_scope)}   out of scope: {out_of_scope}")
    print(f"rules: {rules['version']}   requeue list: {len(requeue)} builders")
    bb = [x for x in cands if x["is_builder_best"] == "1"]
    print(f"\ncandidate project rows: {len(cands)}   distinct builders (one row each): {len(bb)}")
    print("builders per tier (ranked / unverified stage / stale):" + (f"  [stale = entered before {stale_before}]" if stale_before else ""))
    for tier in tiers:
        t = tier["tier"]
        r = counters[("ranked", t)]; u = counters[("unverified stage", t)]; st = counters[("stale filing", t)]
        print(f"  tier {t} {tier['label']:<22} {r:>4} ranked  {u:>4} unverified  {st:>4} stale")
    print("flags on builder rows:", dict(Counter(f for x in bb for f in x["flags"].split("; ") if f)))
    print("\ndropped project rows by reason:")
    for k, v in Counter(x["drop_reason"] for x in rows if x["status"] == "dropped").most_common():
        print(f"  {k:<20} {v:>5}")
    print(f"\nwrote {os.path.relpath(out, ROOT)} ({len(ordered)} rows)")

if __name__ == "__main__":
    main()
