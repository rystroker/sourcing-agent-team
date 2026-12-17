#!/usr/bin/env python3
"""The Verify rule, every morning, on every lead on Leads to Triage (Ryan, 2026-12-09: "Is it setup such that any new
filing that Keenan adds to his worksheet, will run the new logic and flow to the suggested approve?" then "a": a one-time
backfill, then only new or changed leads each morning, no cap).

One store of facts per lead: data/verify/facts.csv (the columns scripts/verify_rule.py reads, plus fingerprint and
gathered_on). A lead needs facts when it has none, or when its fingerprint (stage, date, lots, address, builder on
Keenan's tab) changed since they were gathered.

  python3 -I scripts/verify_queue.py --date D --todo            # runs/D/verify/todo.csv: leads that need facts
  python3 -I scripts/verify_queue.py --date D --merge FILE      # add gathered facts to the store (only the file's columns change)
  python3 -I scripts/verify_queue.py --date D --parcel-todo     # runs/D/verify/parcel-todo.csv: leads whose parcel owner to read
The parcel owner (gate 3, the address check) is a fact like the others: the agent reads it from Elementix into
runs/D/parcel-owners.csv (schema schemas/pulls/parcel-owners.csv.json) and merges it here; verify_rule.theirs() decides.
  python3 -I scripts/verify_queue.py --date D --verdicts        # rule over every current lead with facts -> runs/D/verify/verdicts.csv
  python3 -I scripts/verify_queue.py --test
Then scripts/lead_triage.py reads the verdicts (a Verify lead the rule passes moves to Suggest approve).
Stdlib only."""
import argparse, csv, hashlib, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
STORE = os.path.join(ROOT, "data", "verify", "facts.csv")
FACT_COLS = ["id", "builder", "loan_result", "hs_lifecycle", "hs_owner", "hs_engaged", "hs_lost_deal", "hs_owner_left",
             "builder_role", "product", "stage_is_plan_or_plat", "lots_found", "has_contact", "source",
             "lots_checked_on"]   # lots_checked_on: the day the plat / agenda / portal search for a lot count ran (D-049)
PARCEL_COLS = ["parcel_id", "parcel_match", "owner_name", "owner_type", "owner_entity_id", "owner_people", "owner_since", "deed_url",
               "parcel_address", "checked_on", "parcel_lat", "parcel_lon", "parcel_county"]   # gate 3; lat/lon/county for D-059: written by the parcel pull, never with the facts above
AREA_COLS = ["area_bounds", "area_owner", "area_owner_type", "area_loan_result", "area_loan_note", "area_doc_url",
             "area_checked_on"]   # gates 4-5 on a map area for coordinates-only sites (Ryan, 2026-12-17: "use lat/long for loan and parcel checks")
COLS = FACT_COLS + ["fingerprint", "gathered_on"] + PARCEL_COLS + AREA_COLS
AREA_TODO_COLS = ["id", "builder", "project", "county", "state", "lat", "lon", "outline_acres", "bounds", "why"]


def area_bounds(lat, lon, acres=None, min_half_m=150, scale=0.6):
    """A box around the site for Elementix list_transactions `bounds`: half-side = max(150 m, 0.6 x the side of a square
    of the site's outline acres). JSON with north/south/east/west, 6 decimals."""
    import math
    lat, lon = float(lat), float(lon)
    try:
        a = float(acres or 0)
    except ValueError:
        a = 0
    half = max(math.sqrt(a * 4046.86) * scale, min_half_m) if a > 0 else min_half_m
    dlat, dlon = half / 111000.0, half / (111000.0 * math.cos(math.radians(lat)))
    return json.dumps({"north": round(lat + dlat, 6), "south": round(lat - dlat, 6),
                       "east": round(lon + dlon, 6), "west": round(lon - dlon, 6)})


def area_todo(date, S, recheck_days=90):
    """(row, why) for leads whose Address gate reads coordinates only or address not at site and that reach the loan gate
    (not held before it), with no map-area read yet, an older one, or a different box."""
    import datetime as dt
    G = json.load(open(os.path.join(ROOT, "runs", date, "gates.json"), encoding="utf-8"))["rows"]
    cons = os.path.join(ROOT, "data", "sheet-" + date, "consolidated.csv")
    if not os.path.exists(cons):
        cons = sorted(p for p in __import__("glob").glob(os.path.join(ROOT, "data", "sheet-*", "consolidated.csv")) if p.split(os.sep)[-2] <= "sheet-" + date)[-1]
    C = list(csv.DictReader(open(cons, encoding="utf-8")))
    byid = {r["lead_id"]: r for r in C if r.get("lead_id")}
    bysite = {(r.get("site_code", ""), (r.get("builder") or "").lower()): r for r in C}
    before = ("held: entity_named", "held: address", "held: timely", "held: homebuilder", "held: project", "held: allocated")
    out = []
    for g in G:
        aw = ((g.get("gates") or {}).get("address") or {}).get("why", "").lower()
        if not ("coordinates only" in aw or "address not at site" in aw) or g["step"].startswith(before):
            continue
        c = byid.get(g["id"]) or next((byid[p.strip()] for p in g["id"].split(";") if p.strip() in byid), None)
        if c is None and g["id"].startswith(("cl:", "pl:")):
            s_, _, b_ = g["id"][3:].partition("|")
            c = bysite.get((s_, b_.lower()))
        if not c or not (c.get("lat") or "").strip():
            continue
        box = area_bounds(c["lat"], c["lon"], c.get("outline_acres"))
        s = S.get(g["id"]) or {}
        if s.get("area_checked_on") and s.get("area_bounds") == box and \
                (dt.date.fromisoformat(date) - dt.date.fromisoformat(s["area_checked_on"])).days <= recheck_days:
            continue
        why = "not read yet" if not s.get("area_checked_on") else ("site moved" if s.get("area_bounds") != box else "recheck")
        out.append(({"id": g["id"], "builder": g.get("builder", ""), "project": g.get("project", ""), "county": c.get("county", ""),
                     "state": "", "lat": c["lat"], "lon": c["lon"], "outline_acres": c.get("outline_acres", ""), "bounds": box,
                     "metro": c.get("metro", "")}, why))
    return out
PARCEL_TODO_COLS = ["id", "builder", "project", "county", "state", "address", "why"]
TODO_COLS = ["id", "builder", "project", "county", "metro", "stage", "date", "lots", "address", "builder_confidence",
             "builder_basis", "target_fit", "phone", "email", "hubspot_id", "suggest", "why"]


def fingerprint(r):
    # the filing as Keenan's sheet has it: a lot count our research filled in (lots_source, D-045) is not a filing change
    r = dict(r, lots="") if str(r.get("lots_source") or "").startswith("our") else r
    s = "|".join(str(r.get(k) or "").strip().lower() for k in ("builder", "stage", "date", "lots", "address"))
    return hashlib.md5(s.encode()).hexdigest()[:12]


def leads(date, placed=False):
    """Current triage leads (not yet placed on Allocation or back on the Radar for a contact); placed=True keeps every
    triage lead, so a placed lead's rule verdict is re-decided each run and an approval the gate withdraws is withdrawn."""
    p = os.path.join(ROOT, "runs", date, "lead-triage.json")
    rows = json.load(open(p, encoding="utf-8"))["rows"]
    return [r for r in rows if placed or r.get("placed") not in ("Allocation", "Needs contact", "Needs email")]


def store():
    if not os.path.exists(STORE):
        return {}
    return {r["id"]: r for r in csv.DictReader(open(STORE, encoding="utf-8"))}


def save(S):
    os.makedirs(os.path.dirname(STORE), exist_ok=True)
    w = csv.DictWriter(open(STORE, "w", newline="", encoding="utf-8"), fieldnames=COLS, extrasaction="ignore")
    w.writeheader()
    w.writerows(sorted(S.values(), key=lambda r: r["id"]))


def todo(L, S):
    out = []
    for r in L:
        s = S.get(r["id"])
        if not s or not s.get("gathered_on"):
            out.append((r, "no facts yet"))
        elif s.get("fingerprint") and s["fingerprint"] != fingerprint(r):
            out.append((r, f"changed since {s.get('gathered_on', '')}"))
    return out


def parcel_todo(rows, S, today, recheck_days):
    """(lead, why) for open leads (not held) whose parcel owner has not been read, was read for another address, or is
    older than recheck_days. Leads with no usable address are returned with why "no usable address" (recorded, not read).
    Order: the Pool, rule-approved, Needs contact, then the rest by window order."""
    import datetime as dt, verify_rule as VR
    out = []
    for r in rows:
        if r.get("suggest") == "Hold":
            continue
        s, addr = S.get(r["id"]) or {}, (r.get("address") or "").strip()
        if not VR.usable_address(addr):
            if s.get("parcel_match") != "no address" or s.get("parcel_address", "") != addr:
                out.append((r, "no usable address"))
            continue
        if not s.get("checked_on"):
            out.append((r, "not read yet"))
        elif s.get("parcel_address", "") != addr:
            out.append((r, "address changed"))
        elif (dt.date.fromisoformat(today) - dt.date.fromisoformat(s["checked_on"])).days > recheck_days:
            out.append((r, f"read on {s['checked_on']}, over {recheck_days} days ago"))
    rank = lambda r: (0 if r.get("placed") == "Allocation" else 1 if r.get("suggest") == "Approve" else 2 if r.get("placed") == "Needs contact" else 3,
                      int(r.get("order") or 9), r.get("builder", ""))
    return sorted(out, key=lambda x: rank(x[0]))


def merge(S, rows, by, date):
    """Only the columns the file carries change. Verify facts reset the fingerprint and gathered_on; parcel columns keep
    their own checked_on (default: the run date)."""
    n = 0
    for f in rows:
        r = by.get(f.get("id"))
        if r is None:
            continue
        cur = dict(S.get(f["id"]) or {"id": f["id"], "builder": r.get("builder", "")})
        given = [c for c in f if c in COLS and c != "id"]
        cur.update({c: f.get(c) or "" for c in given})
        if any(c in FACT_COLS and c not in ("id", "builder") for c in given):
            cur.update({"fingerprint": fingerprint(r), "gathered_on": date})
        if any(c in PARCEL_COLS for c in given) and not cur.get("checked_on"):
            cur["checked_on"] = date
        if any(c in AREA_COLS for c in given) and not cur.get("area_checked_on"):
            cur["area_checked_on"] = date
        S[f["id"]] = cur
        n += 1
    return n


def flat(v):
    return "; ".join(map(str, v)) if isinstance(v, list) else ("" if v is None else v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--todo", action="store_true")
    ap.add_argument("--merge")
    ap.add_argument("--verdicts", action="store_true")
    ap.add_argument("--parcel-todo", action="store_true")
    ap.add_argument("--area-todo", action="store_true", help="runs/D/verify/area-todo.csv: coordinates-only sites for the map-area loan and parcel read")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return self_test()
    L = leads(a.date)
    by = {r["id"]: r for r in L}
    S = store()
    if a.merge:
        allr = {r["id"]: r for r in leads(a.date, placed=True)}
        got = list(csv.DictReader(open(a.merge, encoding="utf-8")))
        n = merge(S, got, allr, a.date)
        save(S)
        if any(c in PARCEL_COLS for c in (got[0] if got else {})):
            import verify_rule as VR, registry as RG
            tied = 0
            for f in got:   # a parcel owner the gate ties to the builder joins the builder's record: its next filing ties at once
                r, fs = allr.get(f["id"]), S.get(f["id"]) or {}
                if r and fs.get("owner_entity_id"):
                    t = VR.tie_inputs(r, fs, a.date)
                    if t["builder_id"] and VR.owner_tie_ok(VR.theirs(r, fs, t)) and RG.tie(t["builder_id"], fs["owner_entity_id"], "parcel:" + f["id"]):
                        tied += 1
            print(f"{tied} parcel owners tied to their builder in data/registry/builders.csv")
        print(f"merged {n} fact rows into {os.path.relpath(STORE, ROOT)} ({len(S)} leads with facts)")
    if a.todo:
        T = todo(L, S)
        os.makedirs(os.path.join(ROOT, "runs", a.date, "verify"), exist_ok=True)
        p = os.path.join(ROOT, "runs", a.date, "verify", "todo.csv")
        w = csv.DictWriter(open(p, "w", newline="", encoding="utf-8"), fieldnames=TODO_COLS, extrasaction="ignore")
        w.writeheader()
        for r, why in T:
            w.writerow({**{k: flat(r.get(k)) for k in TODO_COLS}, "why": why})
        print(f"{len(T)} of {len(L)} triage leads need facts -> {os.path.relpath(p, ROOT)}")
    if a.parcel_todo:
        import facts as F, verify_rule as VR
        T = parcel_todo(leads(a.date, placed=True), S, a.date, VR.AC["recheck_days"])
        no_addr = [r for r, why in T if why == "no usable address"]
        merge(S, [{"id": r["id"], "parcel_match": "no address", "parcel_address": (r.get("address") or "").strip(), "checked_on": a.date,
                   **{c: "" for c in ("parcel_id", "owner_name", "owner_type", "owner_entity_id", "owner_people", "owner_since", "deed_url")}}
                  for r in no_addr], {r["id"]: r for r in no_addr}, a.date)
        save(S)
        T = [(r, why) for r, why in T if why != "no usable address"]
        p = os.path.join(ROOT, "runs", a.date, "verify", "parcel-todo.csv")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        w = csv.DictWriter(open(p, "w", newline="", encoding="utf-8"), fieldnames=PARCEL_TODO_COLS, extrasaction="ignore")
        w.writeheader()
        for r, why in T:
            w.writerow({**{k: flat(r.get(k)) for k in PARCEL_TODO_COLS}, "state": F.state_of(r.get("metro", ""), r.get("county", "")), "why": why})
        print(f"{len(T)} leads to read the parcel owner for -> {os.path.relpath(p, ROOT)}; {len(no_addr)} with no usable address recorded (NO_SITE)")
    if a.area_todo:
        import facts as F
        T = area_todo(a.date, S)
        p = os.path.join(ROOT, "runs", a.date, "verify", "area-todo.csv")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        w = csv.DictWriter(open(p, "w", newline="", encoding="utf-8"), fieldnames=AREA_TODO_COLS, extrasaction="ignore")
        w.writeheader()
        for r, why in T:
            w.writerow({**r, "state": F.state_of(r.get("metro", ""), r.get("county", "")), "why": why})
        print(f"{len(T)} coordinates-only sites for the map-area read -> {os.path.relpath(p, ROOT)}")
    if a.verdicts:
        d = os.path.join(ROOT, "runs", a.date, "verify")
        os.makedirs(d, exist_ok=True)
        fp = os.path.join(d, "facts-today.csv")
        w = csv.DictWriter(open(fp, "w", newline="", encoding="utf-8"), fieldnames=FACT_COLS, extrasaction="ignore")
        w.writeheader()
        have = [S[r["id"]] for r in leads(a.date, placed=True) if S.get(r["id"], {}).get("gathered_on")]
        w.writerows(have)
        subprocess.run([sys.executable, "-I", os.path.join(ROOT, "scripts", "verify_rule.py"), "--facts", fp, "--date", a.date,
                        "--out", os.path.join(d, "verdicts.csv")], check=True, stdout=subprocess.DEVNULL)
        print(f"verdicts for {len(have)} of {len(L)} triage leads -> runs/{a.date}/verify/verdicts.csv "
              f"({len(L) - len(have)} still need facts)")


def self_test():
    r = {"id": "x", "builder": "B", "stage": "Plan filed", "date": "2026-12-01", "lots": "10", "address": "1 Main"}
    S = {"x": {"id": "x", "fingerprint": fingerprint(r), "gathered_on": "2026-12-09"}}
    assert todo([r], S) == []
    assert todo([r], {})[0][1] == "no facts yet"
    assert todo([dict(r, stage="Plat recorded")], S)[0][1].startswith("changed")
    assert todo([r], {"x": {"id": "x", "checked_on": "2026-12-10"}})[0][1] == "no facts yet", "parcel facts alone are not Verify facts"
    S2 = {}
    merge(S2, [{"id": "x", "parcel_match": "exact", "owner_name": "B LLC"}], {"x": r}, "2026-12-10")
    assert S2["x"]["checked_on"] == "2026-12-10" and not S2["x"].get("gathered_on"), "a parcel merge leaves the Verify facts alone"
    merge(S2, [{"id": "x", "builder_role": "homebuilder"}], {"x": r}, "2026-12-11")
    assert S2["x"]["owner_name"] == "B LLC" and S2["x"]["gathered_on"] == "2026-12-11", "a facts merge leaves the parcel alone"
    o = {"suggest": "Verify", "order": 1}
    T = parcel_todo([dict(o, id="a", address="1 Main St"), dict(o, id="b", address="near 2 Main St"), dict(o, id="c", address="3 Main St", suggest="Hold"),
                     dict(o, id="d", address="4 Main St", placed="Allocation")],
                    {"a": {"checked_on": "2026-08-01", "parcel_address": "1 Main St"}}, "2026-12-10", 90)
    assert [(x["id"], w) for x, w in T] == [("d", "not read yet"), ("a", "read on 2026-08-01, over 90 days ago"), ("b", "no usable address")]
    b = json.loads(area_bounds(35.0, -80.0))
    assert abs((b["north"] - b["south"]) * 111000 - 300) < 2, b   # no outline: a 300 m box
    b2 = json.loads(area_bounds(35.0, -80.0, 100))
    assert (b2["north"] - b2["south"]) > (b["north"] - b["south"]), "a larger outline makes a larger box"
    S3 = {}
    merge(S3, [{"id": "x", "area_owner": "KEY COG HOLDINGS NC II LLC", "area_loan_result": "CLEAR"}], {"x": r}, "2026-12-17")
    assert S3["x"]["area_checked_on"] == "2026-12-17" and not S3["x"].get("gathered_on"), "an area merge keeps its own date"
    print("verify_queue self-test: 10 passed")


if __name__ == "__main__":
    main()
