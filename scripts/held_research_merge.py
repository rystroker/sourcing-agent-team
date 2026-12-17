#!/usr/bin/env python3
"""Merge the held-project research (Ryan, 2026-12-17: "run all 350 Elementix and 131 web searches now") into the stores
the gates read. One writer per store, never by hand:

  Radar leads (pi:, x...)  -> data/verify/facts.csv through verify_queue.py --merge (builder_role; parcel owner, address, lat/long)
  Projects & land (pl:)    -> data/verify/held-findings.csv (gates.overlay_findings: dated lot purchases and first lot deeds)
  web results              -> web_lookup.py --record (one call per builder)

Inputs: runs/<d>/dryruns/held-research/elementix-*-results.csv and web-*-results.csv. Company names, counts and dates only:
an owner typed "individual" is written as "individual", never named; phones and emails are refused.

  python3 -I scripts/held_research_merge.py --date 2026-12-17 [--dry-run]
  python3 -I scripts/held_research_merge.py --test
"""
import argparse, csv, glob, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FINDINGS = os.path.join(ROOT, "data", "verify", "held-findings.csv")
FCOLS = ["id", "group", "owner_name", "owner_type", "builder_role", "homes_sold_since_2023", "lots_bought_since_2023", "lots_owned_now",
         "latest_lot_purchase_on", "first_lot_deed_on", "evidence", "source", "checked_on"]
ROLES = {"homebuilder", "developer", "investor"}
PII = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|\+?\d[\d ().-]{8,}\d")


def clean(v):
    return PII.sub("[removed]", (v or "").strip())


def date10(v):
    v = (v or "").strip()[:10]
    return v if re.match(r"\d{4}-\d{2}-\d{2}$", v) else ""


def split(rows, date):
    """(facts rows for verify_queue --merge, held-findings rows) from the Elementix result rows."""
    facts, finds = [], []
    for r in rows:
        if (r.get("found") or "").strip().lower() != "yes":
            continue
        i = (r.get("id") or "").strip()
        ot = (r.get("owner_type") or "").strip().lower()
        owner = "individual" if ot in ("individual", "person") else clean(r.get("owner_name"))
        role = (r.get("builder_role") or "").strip().lower()
        try:
            sold = int(float((r.get("homes_sold_since_2023") or "0").strip() or 0))
        except ValueError:
            sold = 0
        if role == "homebuilder" and sold < 3:
            role = ""   # the brief's test: 3+ homes sold to individuals since 2023 on record; a deed count alone is not enough
        site_level = not re.search(r"entity-wide|not site|builder-entity level|entity level", r.get("evidence") or "", re.I)
        owner_group = (r.get("group") or "").startswith(("No company named", "No street address"))
        if i.startswith("pl:") or i.startswith("cl:"):
            finds.append({"id": i, "group": r.get("group", ""), "owner_name": owner, "owner_type": ot, "builder_role": role if role in ROLES else "",
                          "homes_sold_since_2023": r.get("homes_sold_since_2023", ""), "lots_bought_since_2023": r.get("lots_bought_since_2023", ""),
                          "lots_owned_now": r.get("lots_owned_now", ""), "latest_lot_purchase_on": date10(r.get("latest_lot_purchase_on")) if site_level else "",
                          "first_lot_deed_on": date10(r.get("first_lot_deed_on")) if site_level else "", "evidence": clean(r.get("evidence"))[:160],
                          "source": "Elementix, checked " + date, "checked_on": date})
            continue
        f = {"id": i}
        if role in ROLES:
            f["builder_role"] = role
        if owner_group and owner and ot not in ("", "individual", "person"):   # a site owner, never a builder-entity match
            f.update(owner_name=owner, owner_type=ot, parcel_match="exact" if (r.get("address_found") or "").strip() else "area")
        if owner_group and (r.get("address_found") or "").strip():
            f["parcel_address"] = clean(r.get("address_found"))
        if owner_group and (r.get("lat_found") or "").strip() and (r.get("lon_found") or "").strip():
            f.update(parcel_lat=r["lat_found"].strip(), parcel_lon=r["lon_found"].strip())
        if len(f) > 1:
            facts.append(f)
    return facts, finds


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return test()
    d = os.path.join(ROOT, "runs", a.date, "dryruns", "held-research")
    rows = [r for p in sorted(glob.glob(os.path.join(d, "elementix-*-results.csv"))) for r in csv.DictReader(open(p, encoding="utf-8"))]
    facts, finds = split(rows, a.date)
    web = [r for p in sorted(glob.glob(os.path.join(d, "web-*-results.csv"))) for r in csv.DictReader(open(p, encoding="utf-8"))]
    print(f"{len(rows)} Elementix rows ({sum(1 for r in rows if (r.get('found') or '').lower() == 'yes')} found): "
          f"{len(facts)} lead fact rows, {len(finds)} project findings; {len(web)} web results")
    if a.dry_run:
        return 0
    if facts:
        fp = os.path.join(d, "facts-merge.csv")
        cols = ["id"] + sorted({k for f in facts for k in f} - {"id"})
        with open(fp, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(facts)
        subprocess.run([sys.executable, "-I", os.path.join(ROOT, "scripts", "verify_queue.py"), "--date", a.date, "--merge", fp], check=True)
    old = {r["id"]: r for r in csv.DictReader(open(FINDINGS, encoding="utf-8"))} if os.path.exists(FINDINGS) else {}
    old.update({f["id"]: f for f in finds})
    os.makedirs(os.path.dirname(FINDINGS), exist_ok=True)
    with open(FINDINGS, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FCOLS, extrasaction="ignore"); w.writeheader(); w.writerows(old.values())
    print(f"{len(finds)} project findings -> {os.path.relpath(FINDINGS, ROOT)} ({len(old)} rows)")
    n, bad = 0, []
    for r in web:
        b = (r.get("builder") or "").strip()
        if not b:
            continue
        v = lambda k: (r.get(k) or "unknown").strip().lower() if (r.get(k) or "").strip().lower() in ("yes", "no", "unknown") else "unknown"
        p = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "scripts", "web_lookup.py"), "--record", "--date", a.date, "--builder", b,
                        # a failed search is not proof there is no site (brief): "no" is recorded as "unknown"
                        "--site", "unknown" if v("site") == "no" else v("site"), "--is-builder", v("is_builder"), "--legit", v("legit"), "--url", (r.get("url") or "").strip(),
                        "--by", "held research web sonnet " + a.date], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        if p.returncode:
            bad.append(b + ": " + (p.stderr.strip().splitlines() or ["refused"])[-1][:100])
            continue
        n += 1
    print(f"{n} web lookups recorded; {len(bad)} refused" + "".join("\n  " + x for x in bad))
    return 0


def test():
    rows = [{"id": "pi:1", "group": "No company named on the filing", "found": "yes", "owner_name": "ACME HOMES LLC", "owner_type": "builder", "builder_role": "homebuilder", "homes_sold_since_2023": "7", "address_found": "1 Main St"},
            {"id": "pi:9", "found": "yes", "builder_role": "homebuilder", "homes_sold_since_2023": ""},
            {"id": "pi:2", "found": "yes", "owner_name": "Jane Roe", "owner_type": "individual"},
            {"id": "pl:S-1|Elm", "found": "yes", "latest_lot_purchase_on": "2026-11-02", "evidence": "call 704-555-0101 or [email:b.com:fb98d44ad7501a95]"},
            {"id": "pl:S-2|Elm", "found": "yes", "latest_lot_purchase_on": "2026-11-02", "evidence": "Entity-wide (not site): acquired 7"},
            {"id": "pi:3", "found": "no", "owner_name": "X LLC", "owner_type": "builder"}]
    f, g = split(rows, "2026-12-17")
    ok = [x["id"] for x in f] == ["pi:1"] and f[0]["builder_role"] == "homebuilder" and f[0]["owner_name"] == "ACME HOMES LLC"
    ok &= len(g) == 2 and g[1]["latest_lot_purchase_on"] == "" and g[0]["latest_lot_purchase_on"] == "2026-11-02" and "555" not in g[0]["evidence"] and "@" not in g[0]["evidence"]
    print("held_research_merge --test:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main() or 0)
