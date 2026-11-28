#!/usr/bin/env python3 -I
"""Comparable-deal suggestions for Outreach Prep.

A comparable is a real Avenue One deal from HubSpot's Builder Deal Pipeline (791216433)
that reached LOI Issued or a later stage (terms issued by a capital partner), current or
historic. Later-lost deals qualify only because they reached LOI, and are flagged.
Never mortgage/Elementix data (ground rule 3). Works from saved HubSpot pulls (TSV, one
query per pull); makes no network calls.

  python3 -I scripts/comparables.py --date 2026-11-28 \
      --pull runs/2026-11-28/comparables/raw/loi-deals-pull.tsv \
      --pull runs/2026-11-28/comparables/raw/later-stage-no-loi-pull.tsv \
      [--call-list runs/2026-11-28/call-list.csv] [--sections ranked,"next up"] [--out DIR]

Pull columns are positional (the first City/State pair is the deal's, the second the
associated company's): see COLS. Rows repeat once per associated company; deals are
de-duplicated by deal id.
"""
import argparse, csv, datetime as dt, os, re, sys

COLS = ["city", "state", "amount", "market", "dealname", "zip", "stage", "co_city", "company",
        "id", "product", "co_state", "property_type", "lots", "collateral", "units", "category",
        "former_stage", "loi_sent", "new_submission", "loi", "doc_gathering", "underwriting",
        "funded_closed", "lost", "clear_to_close", "funded_active", "capital_review"]

# stage reached, furthest last; (label, column)
LADDER = [("LOI Issued", "loi"), ("Document Gathering", "doc_gathering"),
          ("Underwriting", "underwriting"), ("Clear to Close", "clear_to_close"),
          ("Funded - Active", "funded_active"), ("Funded - Closed", "funded_closed")]

SUFFIX = {"HOU": "Houston", "ATL": "Atlanta", "CLT": "Charlotte", "RDU": "Raleigh",
          "AUS": "Austin", "DFW": "Dallas", "BNA": "Nashville", "SLC": "Salt Lake City",
          "TPA": "Tampa", "IND": "Indianapolis", "CHS": "Charleston", "CAE": "Columbia",
          "SAV": "Savannah", "GSO": "Greensboro", "GSP": "Raleigh", "ILM": "Wilmington"}
MARKET_NORM = {"Raleigh-Durham": "Raleigh", "Salt Lake City (SLC)": "Salt Lake City"}
METRO_STATE = {"Houston": "TX", "Austin": "TX", "Dallas": "TX", "San Antonio": "TX",
               "Raleigh": "NC", "Charlotte": "NC", "Greensboro": "NC", "Wilmington": "NC",
               "Atlanta": "GA", "Savannah": "GA", "Nashville": "TN", "Tampa": "FL",
               "Charleston": "SC", "Columbia": "SC", "Indianapolis": "IN",
               "Salt Lake City": "UT"}
NOT_PRODUCTS = ("Asset Sale", "Borrowing Base", "DSCR", "Bridge", "JV", "Pref")


def d(s):
    s = (s or "").strip()
    if not s or s == "Unassigned":
        return None
    try:
        return dt.date.fromisoformat(s[:10])
    except ValueError:
        return None


def num(s):
    try:
        return int(float(s))
    except (TypeError, ValueError):
        return None


def norm(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def load_deals(paths):
    deals = {}
    for p in paths:
        with open(p, newline="") as f:
            for row in csv.reader(f, delimiter="\t"):
                if len(row) != len(COLS) or row[0].startswith("City"):
                    continue
                r = dict(zip(COLS, row))
                x = deals.setdefault(r["id"], {**r, "companies": set(), "source_file": os.path.basename(p)})
                x["companies"].add(r["company"])
    return list(deals.values())


def prep(r, today):
    dn = r["dealname"]
    suf = dn.rsplit("_", 1)[-1].split()[0].upper() if "_" in dn else ""
    metro = MARKET_NORM.get(r["market"], r["market"])
    if suf in SUFFIX:
        metro = SUFFIX[suf]
    if metro in ("Unassigned", "Multi"):
        metro = None
    state = METRO_STATE.get(metro) or (r["state"] if len(r["state"]) == 2 else None)
    # product
    pn = r["product"]
    col = r["collateral"]
    if any(k in pn for k in NOT_PRODUCTS):
        product = None
    elif pn.startswith("Construction"):
        product = "finished lots"
    elif "A&D" in pn or "AD&C" in pn:
        product = "land development"
    else:
        product = None
    if "Finished Homes" in col and "Finished Lots" not in col:
        product = None  # vertical-only / sale of finished homes: not a lot-stage product
    product_exact = ("Finished Lots" in col) if product == "finished lots" else ("Entitled Land" in col)
    # lots
    lots, lots_src = num(r["lots"]), "Number of Lots"
    if lots is None:
        lots, lots_src = num(r["units"]), "Unit Count"
    # stage reached and date
    reached = None
    for label, c in LADDER:
        if d(r[c]):
            reached = label
    reached_date = d(r["loi"])
    date_note = ""
    if not reached_date:
        later = [d(r[c]) for _, c in LADDER if d(r[c])]
        reached_date = min(later) if later else None
        date_note = "LOI date not recorded; earliest later-stage date used"
    stage_now = re.sub(r"\s*\(\d+\)", "", r["stage"])
    flags = []
    if stage_now.startswith("Lost"):
        flags.append("later lost (reached LOI Issued)")
    if stage_now.startswith("HOLD"):
        flags.append("now on HOLD")
    if date_note:
        flags.append(date_note)
    if lots_src == "Unit Count":
        flags.append("lot count from Unit Count")
    months = None
    if reached_date:
        months = (today - reached_date).days / 30.44
        if months > 12:
            flags.append("older (>12 months)")
    ptype = r["property_type"]
    ptype = "single-family" if ptype == "Single Family (SFR)" else "townhome" if ptype == "Townhomes" else ""
    return {**r, "metro": metro, "state_n": state, "product_class": product, "product_exact": product_exact,
            "lots_n": lots, "lots_src": lots_src, "reached": reached or "LOI Issued", "reached_date": reached_date,
            "months": months, "stage_now": stage_now, "flags": flags, "ptype": ptype,
            "lost": stage_now.startswith("Lost"), "funded": stage_now.startswith("Funded")}


def same_builder(builder, deal):
    b = norm(builder)
    b = re.sub(r"(homes|llc|inc|construction|development|builders|communities|co)$", "", b)
    if len(b) < 4:
        return False
    names = [deal["dealname"]] + list(deal["companies"])
    return any(b[:8] in norm(n) for n in names)


def score(t, dl):
    """Return (score, reasons) or None when the deal is not a comparable."""
    if not dl["product_class"] or dl["product_class"] != t["product"]:
        return None
    L, n = t["lots"], dl["lots_n"]
    if not L or not n or not dl["reached_date"]:
        return None
    ratio = n / L
    if 0.5 <= ratio <= 2:
        lot_pts, lot_txt = 3, "lots in band (%d vs %d)" % (n, L)
    elif 1 / 3 <= ratio <= 3:
        lot_pts, lot_txt = 1.5, "lots near (%d vs %d)" % (n, L)
    else:
        return None
    if dl["metro"] and dl["metro"] == t["metro"]:
        mk_pts, mk_txt = 3, "same metro (%s)" % t["metro"]
    elif dl["state_n"] and dl["state_n"] == METRO_STATE.get(t["metro"]):
        mk_pts, mk_txt = 1, "same state, different metro (%s)" % dl["metro"]
    else:
        return None
    m = dl["months"]
    rec_pts, rec_txt = (2, "terms %.0f month(s) ago" % m) if m <= 6 else (1.5, "terms %.0f month(s) ago" % m) if m <= 12 else (0.5, "terms %.0f months ago (older)" % m)
    prod_pts = 3 if dl["product_exact"] else 2
    prod_txt = "product: %s%s" % (t["product"], "" if dl["product_exact"] else " (collateral not tagged finished lots)" if t["product"] == "finished lots" else " (collateral not tagged entitled land)")
    pts = lot_pts + mk_pts + rec_pts + prod_pts + (0.5 if dl["funded"] else 0) - (1 if dl["lost"] else 0)
    return pts, [prod_txt, mk_txt, lot_txt, rec_txt]


def season(dte):
    return {12: "winter", 1: "winter", 2: "winter", 3: "spring", 4: "spring", 5: "spring",
            6: "summer", 7: "summer", 8: "summer"}.get(dte.month, "fall")


def when(dte, today):
    days = (today - dte).days
    if days <= 120:
        return "terms issued this %s" % season(dte)
    if days <= 365:
        return "terms issued in %s" % dte.strftime("%B")
    return "terms issued in %s %d" % (season(dte), dte.year)


def sentence(t, dl, today):
    lots = "%d-lot" % dl["lots_n"]
    prod = "finished-lot" if dl["product_class"] == "finished lots" else "land development"
    desc = " ".join(x for x in [lots, prod, dl["ptype"], "project"] if x)
    place = dl["metro"] or "the region"
    art = "an" if desc[0] == "8" or desc.startswith(("11-", "18-")) else "a"
    core = "%s %s in %s, %s" % (art, desc, place, when(dl["reached_date"], today))
    older = dl["months"] > 12
    if dl["lost"] or "now on HOLD" in dl["flags"]:
        lead = "We recently got terms in front of a builder on a project similar to yours: "
    elif older:
        lead = "We've structured a deal with a project similar to yours: "
    else:
        lead = "We just structured a deal with a project similar to yours: "
    return lead + core + "."


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--pull", action="append", required=True)
    ap.add_argument("--call-list", default=None)
    ap.add_argument("--sections", default="ranked,next up")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    today = dt.date.fromisoformat(a.date)
    out = a.out or "runs/%s/comparables" % a.date
    os.makedirs(out, exist_ok=True)
    cl = a.call_list or "runs/%s/call-list.csv" % a.date
    secs = [s.strip() for s in a.sections.split(",")]
    deals = [prep(r, today) for r in load_deals(a.pull)]
    rows_out, builders = [], []
    with open(cl, newline="") as f:
        for r in csv.DictReader(f):
            if r["section"] in secs:
                builders.append(r)
    for b in builders:
        t = {"lots": num(b["lots"]), "metro": b["metro"],
             "product": "finished lots" if b["type"] == "plat recorded" else "land development" if b["type"] == "plan filed" else None}
        cands = []
        for dl in deals:
            if same_builder(b["builder"], dl):
                continue
            s = score(t, dl) if t["product"] else None
            if s:
                cands.append((s[0], dl["reached_date"], dl, s[1]))
        cands.sort(key=lambda c: (-c[0], -c[1].toordinal()))
        picks = cands[:2]
        base = {"rank": b["rank"], "section": b["section"], "builder": b["builder"], "site_code": b["site_code"],
                "project": b["project"], "metro": b["metro"], "type": b["type"], "lots": b["lots"]}
        if not picks:
            rows_out.append({**base, "n": 0, "deal_id": "", "deal_name": "", "stage_reached": "", "date_entered": "",
                             "deal_market": "", "deal_lots": "", "product": "", "current_stage": "", "score": "",
                             "match_reasons": "", "flags": "", "email_sentence": "no real match: delete the comparable sentence",
                             "source": ""})
        for i, (sc, _, dl, why) in enumerate(picks, 1):
            rows_out.append({**base, "n": i, "deal_id": dl["id"], "deal_name": dl["dealname"],
                             "stage_reached": dl["reached"], "date_entered": dl["reached_date"].isoformat(),
                             "deal_market": dl["metro"] or "", "deal_lots": dl["lots_n"], "product": dl["product_class"],
                             "current_stage": dl["stage_now"], "score": "%.1f" % sc, "match_reasons": "; ".join(why),
                             "flags": "; ".join(dl["flags"]), "email_sentence": sentence(t, dl, today),
                             "source": "HubSpot deal %s, Builder Deal Pipeline, %s entered %s (pull: %s)" % (
                                 dl["id"], dl["reached"], dl["reached_date"].isoformat(), dl["source_file"])})
    fields = list(rows_out[0].keys())
    with open(os.path.join(out, "comparables.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows_out)
    # coverage
    cov = {}
    for b in builders:
        hit = any(r["builder"] == b["builder"] and r["site_code"] == b["site_code"] and r["n"] == 1 for r in rows_out)
        c = cov.setdefault(b["metro"], [0, 0])
        c[0] += 1
        c[1] += hit
    tot = sum(v[0] for v in cov.values())
    got = sum(v[1] for v in cov.values())
    L = ["# Comparable deals: dry run %s" % a.date, "",
         "Deals considered: %d unique Builder Deal Pipeline deals that reached LOI Issued or later (HubSpot pulls in `raw/`)." % len(deals),
         "Builders: %d (%s). With at least one match: **%d** (%.0f%%)." % (tot, ", ".join(secs), got, 100 * got / max(tot, 1)),
         "", "| Market | Builders | With a match |", "|---|---|---|"]
    for m, (n, g) in sorted(cov.items(), key=lambda kv: -kv[1][0]):
        L.append("| %s | %d | %d |" % (m, n, g))
    L += ["", "## Suggestions", ""]
    for r in rows_out:
        if r["n"] in (0, 1):
            L.append("### %s. %s: %s (%s, %s lots, %s)" % (r["rank"] or "-", r["builder"], r["project"], r["metro"], r["lots"], r["type"]))
        if r["n"] == 0:
            L.append("- %s" % r["email_sentence"])
        else:
            L.append("- **%d.** %s" % (r["n"], r["email_sentence"]))
            L.append("  - deal %s `%s`, reached %s on %s (now %s), %s, %s lots, score %s" % (
                r["deal_id"], r["deal_name"], r["stage_reached"], r["date_entered"], r["current_stage"], r["deal_market"], r["deal_lots"], r["score"]))
            L.append("  - why: %s%s" % (r["match_reasons"], ("; flags: " + r["flags"]) if r["flags"] else ""))
            L.append("  - source: %s" % r["source"])
    open(os.path.join(out, "comparables.md"), "w").write("\n".join(L) + "\n")
    print("builders %d, matched %d, deals %d -> %s" % (tot, got, len(deals), out))


if __name__ == "__main__":
    main()
