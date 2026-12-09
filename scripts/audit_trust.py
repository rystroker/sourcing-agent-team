#!/usr/bin/env python3 -I
"""Trust audit (Ryan, 2026-12-09: "use this feedback to plan a thorough audit given these Issues"; plan
runs/2026-12-09/audit/plan.md). The app trusted a name, an id, an address or a HubSpot stage without checking it.

Same-day pass (Ryan's "go" on improvement 1): checks 1 Identity, 4 Headline project, 5 HubSpot link on every card on
both reps' Call Sheets, read from the built app (runs/<d>/launch/app.html), the Rough record (runs/<d>/rough-state.json),
Keenan's newest full snapshot (data/sheet-*/projects.csv) and the lead triage (runs/<d>/lead-triage.csv).
HubSpot re-match results for cards with no company id are read from runs/<d>/audit/hubspot-rematch.csv if present
(builder,company_id,company_name, filled read-only from HubSpot).

    python3 -I scripts/audit_trust.py --date 2026-12-09        writes runs/<d>/audit/quick.csv and quick.md
    python3 -I scripts/audit_trust.py --test                   known Dec 9 failures must be caught

Read-only: writes only under runs/<d>/audit/. Stdlib only.
"""
import argparse, csv, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STOP = {"llc", "inc", "co", "corp", "company", "homes", "home", "builders", "builder", "building", "construction",
        "custom", "the", "of", "and", "group", "development", "developers", "residential", "properties", "communities",
        "investments", "ltd", "lp", "pllc", "design", "build", "owner", "is", "a", "plat", "nc", "sc", "tx", "ga"}
STATES = {"north carolina", "south carolina", "alabama", "texas", "georgia", "virginia", "florida", "tennessee"}


def core(name):
    s = re.sub(r"\(.*?\)", " ", (name or "").lower())
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    for st in STATES:
        s = s.replace(st, " ")
    return {t for t in s.split() if t not in STOP and len(t) > 1 or t.isdigit()} - {""}


def state_of(name):
    s = (name or "").lower()
    return next((st for st in STATES if f"of {st}" in s), "")


BUILDERISH = re.compile(r"\b(homes?|builders?|building|construction|constructors|communities|residential|homebuilders?)\b", re.I)


def same_party(a, b):
    """match / differ / unsure for two names of a builder or legal entity."""
    if not a or not b:
        return "unsure"
    ca, cb = core(a), core(b)
    if not ca or not cb:
        return "unsure"
    if not (ca & cb):
        # another builder's name (William R Homes, Cityside Homes) is a different party; a land or project LLC
        # (MRP HDFB LLC, HC Rountree LLC) may be the builder's own vehicle, so it needs a person to confirm
        return "differ" if BUILDERISH.search(a) else "llc"
    sa, sb = state_of(a), state_of(b)
    if sa and sb and sa != sb:
        return "unsure"   # e.g. JR Homes of Alabama LLC vs JR Homes of North Carolina LLC: maybe one parent, two companies
    return "match"


def app_data(path):
    s = open(path, encoding="utf-8").read()
    m = re.search(r"const\s+S\s*=\s*(?=\{\"order\")", s)
    return json.JSONDecoder().raw_decode(s, m.end())[0]


def newest_full_snapshot(date):
    snaps = sorted(d for d in glob.glob(os.path.join(ROOT, "data", "sheet-*"))
                   if os.path.exists(os.path.join(d, "projects.csv")) and os.path.basename(d) <= f"sheet-{date}")
    return snaps[-1] if snaps else None


def rd(p):
    return list(csv.DictReader(open(p, encoding="utf-8"))) if p and os.path.exists(p) else []


def dealt_projects(state):
    """builder -> the project the rep was dealt on (Rough slot or exit record)."""
    out = {}
    for rep, v in state.get("reps", {}).items():
        for grp in ("slots", "exited"):
            for x in v.get(grp, []):
                if x.get("builder") and x.get("project"):
                    out.setdefault(x["builder"], {"project": x["project"], "rep": rep, "site_code": x.get("site_code", ""),
                                                   "company_id": x.get("company_id", "")})
    return out


def audit(date, app=None, state=None, projects=None, triage=None, rematch=None):
    run = os.path.join(ROOT, "runs", date)
    S = app if app is not None else app_data(os.path.join(run, "launch", "app.html"))
    st = state if state is not None else json.load(open(os.path.join(run, "rough-state.json")))
    snap = newest_full_snapshot(date)
    P = projects if projects is not None else rd(os.path.join(snap, "projects.csv") if snap else None)
    T = triage if triage is not None else rd(os.path.join(run, "lead-triage.csv")) + \
        [dict(r, plat_owner="") for f in sorted(glob.glob(os.path.join(ROOT, "data", "sheet-*", "new-leads.csv")), reverse=True)
         if os.path.basename(os.path.dirname(f)) <= f"sheet-{date}" for r in rd(f)] + \
        [r for f in sorted(glob.glob(os.path.join(ROOT, "runs", "2026-12-*", "lead-triage.csv")), reverse=True) for r in rd(f)]
    R = rematch if rematch is not None else {r["builder"]: r for r in rd(os.path.join(run, "audit", "hubspot-rematch.csv"))}
    ent = {}
    for r in P:
        ent.setdefault((r.get("project") or "").strip().lower(), []).append(r)
    lead = {}
    for r in T:
        lead.setdefault((r.get("project") or "").strip().lower(), []).append(r)
    dealt = dealt_projects(st)
    rows = []
    for rep, v in S["reps"].items():
        for c in v.get("cards", []):
            b, proj = c.get("builder", ""), c.get("project", "")
            sb = c.get("sheet_builder") or b
            mine = {m.get("builder") for m in v.get("mine", []) if isinstance(m, dict)}
            group = "My Engaged" if (b in mine or c.get("lock")) else "Rough"
            f = {"rep": rep, "builder": b, "group": group, "headline": proj, "lots": c.get("lots", "")}
            # 4 Headline: the project the rep was dealt on stays the headline
            d = dealt.get(b) or dealt.get(sb)
            if group == "My Engaged" and not c.get("lock"):
                d = None   # engaged from HubSpot, never dealt: no headline to hold
            if d and d["project"].strip().lower() != (proj or "").strip().lower():
                f["c4"], f["c4_note"] = "fail", f"dealt on {d['project']}; card leads with {proj}"
            else:
                f["c4"], f["c4_note"] = ("pass", "") if d else (("unsure", "in the Rough with no dealt project on record") if group == "Rough" else ("n/a", ""))
            # 1 Identity: headline + other projects' legal entity vs the builder
            notes, worst = [], "pass"
            names = [proj] + [o.get("name", "") for o in (c.get("others") or []) if isinstance(o, dict)]
            for i, pn in enumerate(n for n in names if n):
                key = pn.strip().lower()
                ents = [r.get("builder_entity", "") for r in ent.get(key, []) if same_party(r.get("builder", ""), sb) != "differ"]
                for e in ents[:1]:
                    sp = same_party(e, sb)
                    if sp == "differ":
                        notes.append(f"{pn}: filed by {e}"); worst = "fail"
                    elif sp == "llc":
                        notes.append(f"{pn}: filed by {e} (confirm it is theirs)"); worst = worst if worst == "fail" else "unsure"
                for L in lead.get(key, [])[:1]:
                    if (L.get("builder_basis") or "").lower().startswith("our data") and not (L.get("plat_owner") or "").strip():
                        notes.append(f"{pn}: builder inferred ({L.get('builder_basis')[:60]}), not from the filing")
                        worst = "fail" if i == 0 else (worst if worst == "fail" else "unsure")
            hsn = c.get("hs_name") or ""
            if hsn and proj:
                for r in ent.get(proj.strip().lower(), [])[:1]:
                    if same_party(r.get("builder_entity", ""), hsn) == "unsure" and state_of(r.get("builder_entity", "")) != state_of(hsn):
                        notes.append(f"HubSpot {hsn} vs filing {r.get('builder_entity')}")
                        worst = worst if worst == "fail" else "unsure"
            f["c1"], f["c1_note"] = worst, "; ".join(notes)
            # 5 HubSpot link
            hid = str(c.get("hsid") or c.get("hubspot_company_id") or "")
            if hid:
                f["c5"], f["c5_note"] = "pass", hid
                if d and d.get("company_id") and str(d["company_id"]) != hid:
                    f["c5"], f["c5_note"] = "fail", f"card {hid}, Rough record {d['company_id']}"
            else:
                m = R.get(b) or R.get(sb)
                f["c5"], f["c5_note"] = ("fail", f"no id on the card; HubSpot has {m['company_name']} {m['company_id']}") if m and m.get("company_id") \
                    else ("fail", "no id on the card; not found in HubSpot")
            if d and not d.get("company_id") and hid:
                f["c5"], f["c5_note"] = "fail", f"Rough record has no id (touches not read); card shows {hid}"
            rows.append(f)
    return rows


SEV = {"c4": "Critical", "c1": "Critical", "c5": "High"}


def write(date, rows):
    out = os.path.join(ROOT, "runs", date, "audit")
    os.makedirs(out, exist_ok=True)
    cols = ["rep", "group", "builder", "headline", "lots", "c1", "c1_note", "c4", "c4_note", "c5", "c5_note"]
    with open(os.path.join(out, "quick.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    n = lambda k, v: sum(1 for r in rows if r[k] == v)
    L = [f"# Trust audit, same-day pass ({date})", "",
         "Checks 1 Identity, 4 Headline project, 5 HubSpot link, on every card on both Call Sheets. Read-only.", "",
         "| Check | Pass | Fail | Unsure |", "|---|---|---|---|"]
    for k, lab in (("c1", "1 Identity"), ("c4", "4 Headline project"), ("c5", "5 HubSpot link")):
        L.append(f"| {lab} | {n(k,'pass')} | {n(k,'fail')} | {n(k,'unsure')} |")
    L += ["", "## Problems", "", "| Rep | Builder | Group | Check | Severity | Finding |", "|---|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: (r["rep"], r["builder"])):
        for k, lab in (("c1", "Identity"), ("c4", "Headline"), ("c5", "HubSpot link")):
            if r[k] in ("fail", "unsure"):
                sev = SEV[k] if r[k] == "fail" else "Check"
                L.append(f"| {r['rep'].title()} | {r['builder']} | {r['group']} | {lab} | {sev} | {r[k+'_note']} |")
    open(os.path.join(out, "quick.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    return out


def self_test():
    app = {"reps": {"ben": {"cards": [
        {"builder": "JR Homes", "project": "Chateau Estates", "bucket": "Rough", "lock": True, "hsid": "31650454351",
         "hs_name": "JR Homes of Alabama LLC", "others": [{"name": "McKee Road Subdivision"}, {"name": "Lakefront Woods"}]},
        {"builder": "TruForge Homes", "project": "Olympia & Wright at Wilkinson", "bucket": "Rough", "hsid": "", "others": []},
        {"builder": "Riverway Homes", "project": "Estates at Knoll Street replat no 1", "bucket": "Rough", "hsid": "36311530405", "others": []},
        {"builder": "Good Builder", "project": "Good Place", "bucket": "Rough", "hsid": "1", "others": []}]}}}
    state = {"reps": {"ben": {"slots": [
        {"builder": "JR Homes", "project": "McKee Road Subdivision", "company_id": "31650454351"},
        {"builder": "TruForge Homes", "project": "Olympia & Wright at Wilkinson", "company_id": ""},
        {"builder": "Riverway Homes", "project": "Estates at Knoll Street replat no 1", "company_id": "36311530405"},
        {"builder": "Good Builder", "project": "Good Place", "company_id": "1"}], "exited": []}}}
    projects = [{"project": "Chateau Estates", "builder": "JR Homes", "builder_entity": "JR HOMES OF NORTH CAROLINA LLC (owner is the builder)"},
                {"project": "Lakefront Woods", "builder": "JR Homes", "builder_entity": "William R Homes"},
                {"project": "Good Place", "builder": "Good Builder", "builder_entity": "Good Builder LLC"}]
    triage = [{"project": "Estates at Knoll Street replat no 1", "builder_basis": "Our data: parcel owner on other plan; parcel owner on plat", "plat_owner": ""}]
    rows = {r["builder"]: r for r in audit("2026-12-09", app, state, projects, triage, {"TruForge Homes": {"company_id": "62139887013", "company_name": "TruForge Homes"}})}
    ok = [rows["JR Homes"]["c4"] == "fail", rows["JR Homes"]["c1"] == "fail" and "Lakefront" in rows["JR Homes"]["c1_note"],
          rows["TruForge Homes"]["c5"] == "fail" and "62139887013" in rows["TruForge Homes"]["c5_note"],
          rows["Riverway Homes"]["c1"] == "fail", all(rows["Good Builder"][k] == "pass" for k in ("c1", "c4", "c5"))]
    print("self-test:", "PASS" if all(ok) else f"FAIL {ok}")
    return 0 if all(ok) else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        sys.exit(self_test())
    rows = audit(a.date)
    print(write(a.date, rows))
    for k in ("c1", "c4", "c5"):
        print(k, {v: sum(1 for r in rows if r[k] == v) for v in ("pass", "fail", "unsure")})
