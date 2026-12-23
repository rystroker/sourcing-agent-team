#!/usr/bin/env python3
"""Held-leads triage (Ryan, 2026-12-17: "create a tab in Signal Explorer that triages the leads that did not make it
through to the Allocation pool, by grouping similar issues").

Reads the gate engine's result for every project from the Project Ledger (D-067: scripts/ledger_view.py rows, the newest
"qualified" event per project; runs/<d>/gates.json only fills the text) and groups the projects that did not reach the Pool by the gate that holds them, then by the pattern of its reason.
Each group says what would clear it and who can clear it, so a whole group is fixed at once (D-047: no single-builder
calls). Project details (market, lots, filed, rep status) come from the one project table (data/signal-explorer/
projects.csv, D-053), keyed on approve_id; pool.json fills market and lots for a gate row the table lacks.

Presentation and grouping only: no rule is read or changed here; the gate result is the engine's.

  python3 -I scripts/held_groups.py --date 2026-12-17      writes runs/<d>/held-groups.json
  python3 -I scripts/held_groups.py --test
"""
import argparse, collections, csv, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

# Gate labels as the app shows them today (plain names await Ryan's A/B in the main trunk thread)
GATE = [("entity_named", "Entity named"), ("address", "Address"), ("timely", "Timely"), ("homebuilder", "Homebuilder"), ("project", "Project"),
        ("not_financed", "Not financed")]

# Who can clear a group (Ryan's brief, 2026-12-17)
WHO = {"keenan": "Keenan's sheet data", "ryan": "A rule change (Ryan)", "research": "Research a thread can do",
       "none": "Stays held"}

# (gate, regex on the engine's "why", group label, what clears it, who). First match wins; order matters.
PATTERNS = [
    ("entity_named", r"no company named", "No company named on the filing",
     "A lot deed records the buyer (D-054)", "none"),
    ("timely", r"already building: \d+ of \d+ lots already permitted", "Already building: lots permitted",
     "Nothing: projects already building are not prioritized", "none"),
    ("timely", r"already building: \d+ of \d+ lots permitted or sold", "Already building: lots permitted or sold (Keenan's tab)",
     "Nothing: projects already building are not prioritized", "none"),
    ("timely", r"already building", "Already building (stage on record)",
     "Nothing: projects already building are not prioritized", "none"),
    ("timely", r"infill", "Infill: no filing in its window",
     "A new filing for the builder, or a rep picks the infill builder", "none"),
    ("timely", r"not in a window", "Outside the call window (Call List)",
     "A new filing or status change puts it back in the window", "none"),
    ("timely", r"stalled", "Stalled on the county record",
     "A rule that calls stalled projects (they may need capital to restart)", "ryan"),
    ("timely", r"plat \d+ months old, nothing started", "Plat over 12 months old, nothing started",
     "A rule that widens the window for old plats, or a new filing", "ryan"),
    ("timely", r"past the window", "Plat recorded, past the window",
     "A rule that widens the window, or a new filing", "ryan"),
    ("timely", r"plan approved .*over \d+ months ago", "Plan approved over 12 months ago, no plat",
     "The plat on Keenan's sheet, if it recorded", "keenan"),
    ("timely", r"no date on record", "No date on record",
     "A filing or stage date on Keenan's sheet", "keenan"),
    ("timely", r"land, no plan or plat", "Land only: no plan or plat",
     "Ryan approves a land opener", "ryan"),
    ("homebuilder", r"no website found", "No website found (web check)",
     "A website found for the company, or a rule change on the web check", "research"),
    ("homebuilder", r"builder not confirmed", "Builder not confirmed (research done)",
     "The filing changes (D-049)", "none"),
    ("homebuilder", r"says not a homebuilder", "Web says not a homebuilder; Keenan says builder",
     "Keenan confirms the builder on his sheet", "keenan"),
    ("homebuilder", r"may not be a home builder", "May not be a home builder",
     "Research confirms homes built to sell", "research"),
    ("homebuilder", r"builder unverified", "Builder unverified (name-only attach)",
     "Research ties the builder to the site (research/robuck/findings.md)", "research"),
    ("homebuilder", r"builder not on record", "Builder not on record",
     "The builder named on Keenan's sheet", "keenan"),
    ("homebuilder", r"held name", "Held name (rules)",
     "Nothing: a held name stays held", "none"),
    ("project", r"lot count not on record", "Lot count not on record",
     "A lot count on Keenan's sheet (D-050)", "keenan"),
    ("project", r"not a home-building project", "Not a home-building project",
     "Nothing: not single-family homes", "none"),
    ("project", r"not a development filing", "Not a development filing (Forsyth case type)",
     "Nothing: not a development filing (D-044)", "none"),
    ("project", r"\d+ lots(, under| \(buy box)", "Under 5 lots",
     "Nothing: under the 5-lot buy box", "none"),
    ("project", r"project not named", "Project not named",
     "The project named on Keenan's sheet", "keenan"),
]
# Ryan, 2026-12-17 ("a"): the view answers "what data could qualify it". Per group: the missing fact and where it could come
# from. Sources: keenan (Keenan's sheet), county (a county record), elementix (deeds, loans), web (a web search).
# An empty source list = no data would qualify it (folded into one closed row).
# Ryan, 2026-12-17: "Remove the Keenan Adds it to his sheet ... and replace with the actual data that is missing"
SOURCES = {"county": "Look up the county filing", "elementix": "Elementix deed or loan search", "web": "Web search on the builder", "auto": "Runs on its own each morning"}
DATA = {
    "No company named on the filing": ("Who bought the lots or is building them", ["elementix", "county"]),
    "Already building: lots permitted": ("Lots not yet permitted or sold (permit counts run low)", ["county", "elementix"]),
    "Already building: lots permitted or sold (Keenan's tab)": ("Lots not yet permitted or sold (permit counts run low)", ["elementix"]),
    "Already building (stage on record)": ("Lots still unbuilt", ["county"]),
    "Infill: no filing in its window": ("A new filing for this builder inside its window", ["county"]),
    "Outside the call window (Call List)": ("A newer filing or status change", ["county"]),
    "Stalled on the county record": ("Why it stalled and who owns the lots now", ["elementix", "county"]),
    "Plat over 12 months old, nothing started": ("A lot takedown deed or first permit since the plat", ["elementix", "county"]),
    "Plat recorded, past the window": ("A lot takedown deed or first permit since the plat", ["elementix", "county"]),
    "Plan approved over 12 months ago, no plat": ("The plat recording, or whether the plan expired", ["county"]),
    "No date on record": ("A filing date (or the first lot deed date, est.)", ["county", "elementix"]),
    "Land only: no plan or plat": ("A plan or plat filing on the land", ["county"]),
    "No website found (web check)": ("Evidence they build homes to sell", ["web", "elementix"]),
    "Builder not confirmed (research done)": ("Evidence they build homes to sell", ["web", "elementix"]),
    "Web says not a homebuilder; Keenan says builder": ("Which source is right", ["web"]),
    "May not be a home builder": ("Evidence they build homes to sell", ["web"]),
    "Builder unverified (name-only attach)": ("A tie between the builder and the site", ["elementix"]),
    "Builder not on record": ("The builder's name", ["county"]),
    "Lot count not on record": ("The lot count", ["county"]),
    "Project not named": ("The project name", ["county"]),
    "No street address or lat/long": ("The site's street address or lat/long", ["elementix", "county"]),
    "Loan screen not run yet": ("Whether a construction loan already covers the lots", ["auto"]),
    "Held name (rules)": ("", []), "Not a home-building project": ("", []),
    "Not a development filing (Forsyth case type)": ("", []), "Under 5 lots": ("", []),
}
PATTERNS += [
    ("address", r"no location on record", "No street address or lat/long", "Nothing until a location is on record", "research"),
    ("not_financed", r"loan screen not run", "Loan screen not run yet", "The next morning loan screen", "none"),
]
OTHER = ("Other", "Read the reasons in the group", "research")
# Ryan, 2026-12-23: "run every Elementix and web search first" and "why would you tell me a potential resolve is an Elementix
# lookup if that's a resource we have should have already been checked?". The tags above say which searches an issue calls for;
# the view shows only what is still missing AFTER those searches ran: who can fill it (FILL). A lead whose search has not run
# is a check not run (Processing to-do, Job 1 score), never shown as a resolve.
RUN_SOURCES = ("elementix", "web")
FILL = {"county": "A county record (Keenan's sheet)", "keenan": "Keenan confirms it on his sheet"}


def fill_of(src):
    """Who can fill an issue once our searches found nothing: the county where the issue lists it, else Keenan."""
    out = [s for s in src if s == "county"]
    return out or (["keenan"] if any(s in RUN_SOURCES for s in src) else [])


def searches_run(date):
    """(gate ids with an Elementix result in any run up to date, builder ids with a web lookup on record). A lookup whose
    answer is "unknown" ran: held_research_merge records "no site found" as unknown by rule (a search that found nothing is
    not proof there is no site), so it is "searched, not found", never a search still owed."""
    import glob
    ids = set()
    for f in glob.glob(os.path.join(ROOT, "runs", "*", "dryruns", "held-research", "elementix-*-results.csv")):
        if f.split(os.sep)[-4] <= (date or "9999"):
            for r in csv.DictReader(open(f, encoding="utf-8")):
                ids.update(i.strip() for i in (r.get("id") or "").split(";") if i.strip())
    wp = os.path.join(ROOT, "data", "registry", "web-lookups.csv")
    web = [r for r in csv.DictReader(open(wp, encoding="utf-8")) if (r.get("checked_on") or "") <= (date or "9999")] if os.path.exists(wp) else []
    return ids, {r["builder_id"] for r in web if r.get("builder_id")}


def owed(src, gate_id, builder_id, ran):
    """The searches an issue calls for that have not run on this lead: [] when every one ran."""
    ids, web = ran
    out = []
    if "elementix" in src and not any(i.strip() in ids for i in (gate_id or "").split(";")):   # "pi:1; pi:2" = one project
        out.append("elementix")
    if "web" in src and builder_id and builder_id not in web:
        out.append("web")
    if "auto" in src:
        out.append("auto")
    return out


def classify(gate, why):
    for g, rx, lab, clears, who in PATTERNS:
        if g == gate and re.search(rx, why or "", re.I):
            return lab, clears, who
    return OTHER


def rep_status(t, allocated):
    """Where the project stands with the reps (the table's rep_status; allocated current/past wins)."""
    if allocated == "current":
        return "With a rep now"
    if allocated == "past":
        return "With a rep before"
    s = (t or {}).get("rep_status") or ""
    if s == "Allocated":   # the table's "Allocated" = a rep owns the company in HubSpot, not an allocation on the ledger
        return "Rep owns it in HubSpot"
    return "" if s in ("", "—") else s


def build(date, gates, table, pool, ran=None):
    T = {r.get("approve_id"): r for r in table if r.get("approve_id")}
    P = {}
    for r in pool.get("rows", []):
        for k in (r.get("lead_id"), "cl:" + (r.get("key") or "")):
            if k:
                P.setdefault(k, r)
    out = {g: collections.OrderedDict() for g, _ in GATE}
    skipped = collections.Counter()
    import research_view as RV   # Ryan, 2026-12-17 ("C"): what the research found, on each held row
    rv = RV.load(date) if date else {"by_id": {}, "by_builder": {}}
    import pool as PL
    ran = ran if ran is not None else (searches_run(date) if date else (set(), set()))
    for r in gates.get("rows", []):
        step = r.get("step") or ""
        t, p = T.get(r["id"]) or {}, P.get(r["id"]) or {}
        alloc = t.get("allocated") or p.get("allocated") or "none"
        if alloc in ("current", "past"):   # Ryan, 2026-12-17: "given the ledger, I don't want to see leads that were already allocated to a rep"
            skipped[alloc] += 1
            skipped["held_allocated"] += step.startswith("held")   # the tab's count = ledger held less these (Ryan, 2026-12-18)
            skipped["held_with_rep" if step.startswith("held: ") else "not_held_with_rep"] += 1
            continue
        row = {"id": r["id"], "builder": r.get("builder") or t.get("builder") or "", "project": r.get("project") or t.get("project") or "",
               "market": ((t.get("metro") or p.get("metro") or "").split(" / ")[0]), "lots": t.get("lots") or p.get("lots") or "",
               "filed": t.get("filed") or "", "stage": t.get("stage") or "", "rep": rep_status(t, alloc), "origin": r.get("origin") or ""}
        if step.startswith("held: "):
            g = step[6:]
            why = (r.get("gates", {}).get(g) or {}).get("why") or (r.get("evidence") or {}).get(g) or ""
            lab, clears, who = classify(g, why)
            miss, src = DATA.get(lab, ("Read the reasons in the group", ["web"]))
            grp = out.setdefault(g, collections.OrderedDict()).setdefault(lab, {"label": lab, "clears": clears, "who": who, "missing": miss, "sources": src,
                                                                               "fill": fill_of(src), "rows": []})
            b_id = t.get("builder_id") or (PL.bid(row["builder"]) if row["builder"] else "")
            found = RV.line(rv, [r["id"]], b_id if rv["by_builder"] else "")
            grp["rows"].append(dict(row, why=why, research=found, owed=owed(src, r["id"], b_id, ran)))
        elif step == "your approval":   # passed every gate: not pushed back, so not in this view (Ryan, 2026-12-17)
            skipped["passed"] += 1
        else:
            skipped["not_held:" + step] += 1
    gl = dict(GATE)
    res = []
    for g in [x for x, _ in GATE] + [x for x in out if x not in gl]:
        groups = sorted(out.get(g, {}).values(), key=lambda x: (-len(x["rows"]), x["label"]))
        if not groups:
            continue
        for x in groups:
            x["count"] = len(x["rows"])
            x["not_run"] = sum(1 for y in x["rows"] if y.get("owed"))   # a search this issue calls for has not run: a check not run
            x["rows"].sort(key=lambda y: (y["market"], y["builder"].lower()))
        res.append({"gate": g, "label": gl.get(g, g), "held": sum(x["count"] for x in groups), "groups": groups})
    by_who = collections.Counter()
    for s in res:
        for x in s["groups"]:
            by_who[x["who"]] += x["count"]
    return {"date": date, "source": "the Project Ledger (data/events/funnel.csv, qualified events; scripts/ledger_view.py); data/signal-explorer/projects.csv",
            "as_of": gates.get("as_of", ""), "rules_hash": gates.get("rules_hash", ""),
            "steps": dict(collections.Counter(r.get("step") or "" for r in gates.get("rows", []))),
            "gates_rows": len(gates.get("rows", [])), "not_in_pool": sum(s["held"] for s in res) + skipped["passed"], "held": sum(s["held"] for s in res if s["gate"] != "approval"),
            "passed": skipped["passed"], "held_allocated": skipped["held_allocated"],
            "held_other": sum(s["held"] for s in res if s["gate"] == "approval"),   # held at the approval step: not on the tab either
            "allocated_left_out": {"with a rep now": skipped["current"], "with a rep before": skipped["past"]},
            # how this view adds up to the Project Ledger's own count (Ryan, 2026-12-18: "Make sure it aligns with the Ledger")
            "ledger": {"projects": len(gates.get("rows", [])), "held": sum(1 for r in gates.get("rows", []) if (r.get("step") or "").startswith("held: ")),
                       "held_with_rep": skipped["held_with_rep"], "shown": sum(s["held"] for s in res),
                       "not_held": {k[9:]: v for k, v in skipped.items() if k.startswith("not_held:")}, "passed": skipped["passed"],
                       "not_held_with_rep": skipped["not_held_with_rep"]},
            "by_who": {WHO[k]: by_who[k] for k in WHO if by_who[k]}, "who_labels": WHO, "source_labels": SOURCES, "fill_labels": FILL,
            "no_data": sum(x["count"] for s in res for x in s["groups"] if not x["sources"]),
            "searches_not_run": sum(x["not_run"] for s in res for x in s["groups"]), "sections": res}


def write(date):
    """Build runs/<date>/held-groups.json from that day's gates.json, Signal Explorer table and pool.json; the result, or None."""
    d = os.path.join(ROOT, "runs", date)
    gp = os.path.join(d, "gates.json")
    if not os.path.exists(gp):
        return None
    import ledger_view as LV   # D-067: the verdict is the ledger's
    rows = LV.rows(date, json.load(open(gp, encoding="utf-8")).get("rows", []))
    as_of, rh = LV.stamp(date)
    gates = {"rows": rows, "as_of": as_of, "rules_hash": rh}
    tp = os.path.join(d, "signal-explorer.csv")
    tp = tp if os.path.exists(tp) else os.path.join(ROOT, "data", "signal-explorer", "projects.csv")
    table = list(csv.DictReader(open(tp, encoding="utf-8"))) if os.path.exists(tp) else []
    pp = os.path.join(d, "pool.json")
    pool = json.load(open(pp, encoding="utf-8")) if os.path.exists(pp) else {}
    res = build(date, gates, table, pool)
    json.dump(res, open(os.path.join(d, "held-groups.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    LV.record(date, "Held view", {"projects": res["gates_rows"], "steps": res["steps"], "rules_hash": rh, "as_of": as_of})
    return res


def load(date):
    """The day's held groups, rebuilt whenever its inputs (gates.json, the table, pool.json) are newer than the file, so
    every app build shows the current gate results (the morning run and each refresh), never a stale copy."""
    d = os.path.join(ROOT, "runs", date)
    p = os.path.join(d, "held-groups.json")
    ins = [os.path.join(d, f) for f in ("gates.json", "signal-explorer.csv", "pool.json") if os.path.exists(os.path.join(d, f))]
    led = os.path.join(ROOT, "data", "events", "funnel.csv")   # the ledger the verdicts come from (D-067)
    ins += [led] if ins and os.path.exists(led) else []
    import glob   # and the research shown on each row (research_view)
    ins += glob.glob(os.path.join(ROOT, "runs", "*", "dryruns", "held-research", "elementix-*-results.csv")) if ins else []
    wl = os.path.join(ROOT, "data", "registry", "web-lookups.csv")
    ins += [wl] if ins and os.path.exists(wl) else []
    if ins and (not os.path.exists(p) or max(os.path.getmtime(x) for x in ins) > os.path.getmtime(p)):
        return write(date)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return test()
    res = write(a.date)
    print("held-groups (allocated left out: %s): %d held at a gate (%d passed every gate, not shown) = %d of %d not in the Pool, %d groups -> runs/%s/held-groups.json"
          % (res["allocated_left_out"], res["held"], res["passed"], res["not_in_pool"], res["gates_rows"], sum(len(s["groups"]) for s in res["sections"]), a.date))
    for s in res["sections"]:
        print("  %-13s %4d  %s" % (s["label"], s["held"], "; ".join("%s %d" % (x["label"], x["count"]) for x in s["groups"][:4])))
    other = sum(x["count"] for s in res["sections"] for x in s["groups"] if x["label"] == "Other")
    if other:
        print("  NOTE: %d held rows matched no pattern (group 'Other'); add a pattern" % other)


def test():
    g = {"rows": [
        {"id": "a", "builder": "A", "project": "P1", "step": "held: timely", "gates": {"timely": {"why": "already building: 3 of 5 lots already permitted"}}},
        {"id": "b", "builder": "B", "project": "P2", "step": "held: project", "gates": {"project": {"why": "lot count not on record (search done)"}}},
        {"id": "c", "builder": "C", "project": "P3", "step": "held: project", "gates": {"project": {"why": "something new"}}},
        {"id": "d", "builder": "D", "project": "P4", "step": "your approval", "gates": {}},
        {"id": "e", "builder": "E", "project": "P5", "step": "your approval", "gates": {}},
        {"id": "f", "builder": "F", "project": "P6", "step": "Pool", "gates": {}}]}
    t = [{"approve_id": "a", "metro": "Houston / Harris", "lots": "5", "rep_status": "Touched", "allocated": "none"},
         {"approve_id": "e", "allocated": "current"}]
    r = build("2026-01-01", g, t, {"rows": [{"lead_id": "b", "metro": "Raleigh", "lots": ""}]})
    S = {s["gate"]: s for s in r["sections"]}
    ok = r["not_in_pool"] == 4 and r["held"] == 3 and r["passed"] == 1 and r["allocated_left_out"]["with a rep now"] == 1 and [s["gate"] for s in r["sections"]] == ["timely", "project"]
    ok &= S["timely"]["groups"][0]["sources"] == ["county", "elementix"] and all(k in DATA for k, *_ in [(p[2],) for p in PATTERNS])
    ok &= S["timely"]["groups"][0]["who"] == "none" and S["timely"]["groups"][0]["rows"][0]["market"] == "Houston"
    ok &= S["timely"]["groups"][0]["rows"][0]["rep"] == "Touched"
    ok &= {x["label"] for x in S["project"]["groups"]} == {"Lot count not on record", "Other"}
    ok &= S["project"]["groups"][0]["rows"][0]["market"] in ("Raleigh", "")
    g["rows"].append({"id": "h", "builder": "H", "project": "P7", "step": "held: timely", "gates": {"timely": {"why": "past the window"}}})
    t.append({"approve_id": "h", "allocated": "past"})
    r2 = build("2026-01-01", g, t, {"rows": []})   # an allocated held project is left out and counted, so tab + left out = ledger held
    ok &= r2["held"] == 3 and r2["held_allocated"] == 1 and r2["held"] + r2["held_allocated"] + r2["held_other"] == sum(1 for x in g["rows"] if x["step"].startswith("held"))
    # searches: an issue's Elementix/web search that ran is not a resolve; one that has not run is a check not run
    ok &= fill_of(["county", "elementix"]) == ["county"] and fill_of(["web", "elementix"]) == ["keenan"] and fill_of(["auto"]) == [] and fill_of([]) == []
    ok &= owed(["elementix", "county"], "a", "B", ({"a"}, set())) == [] and owed(["web"], "a", "B", (set(), set())) == ["web"]
    ok &= owed(["web"], "a", "", (set(), set())) == [] and owed(["auto"], "a", "B", (set(), set())) == ["auto"]
    ok &= owed(["elementix"], "pi:1; pi:2", "B", ({"pi:2"}, set())) == []
    r3 = build("2026-01-01", g, t, {"rows": []}, ran=({"a"}, set()))
    S3 = {s["gate"]: s for s in r3["sections"]}
    ok &= S3["timely"]["groups"][0]["fill"] == ["county"] and r3["fill_labels"] == FILL
    ok &= [y["owed"] for y in S3["timely"]["groups"][0]["rows"]] == [[]] and S3["timely"]["groups"][0]["not_run"] == 0
    print("held_groups --test:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main() or 0)
