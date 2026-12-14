#!/usr/bin/env python3 -I
"""Review status for every project on Signal Explorer's Projects view (Keenan, 2026-12-14: "keep track of the projects
that have already been allocated/assigned/marked as not good ect so we know which ones still need review").

Reads only what the app already records, newest file on or before the run date. Writes nothing.
  runs/<d>/radar-triage.json      Ryan's choice on the Signal Radar (Approve / Hold / Not a fit), by lead id
  runs/<d>/radar-loaded.json      where a released lead went (Allocation, Needs contact, Needs email, kept on the Radar)
  runs/<d>/rough-state.json       each rep's Rough (slots), builders who left it (exited) and Ryan's removals
  runs/<d>/launch/picks.json      Allocation picks: builder -> Mike / Ben / Pass
  data/hubspot/companies-<d>.csv  HubSpot company owner (a rep owns the builder)
  runs/<d>/lead-triage.json       the script's own suggestion (shown as a hint; never counts as a review)

One status per project, the first that applies:
  project level: Ryan's Radar choice and what its release did; the project in a rep's Rough
  builder level: the builder in a rep's Rough or engaged with one; picked or passed in Allocation; removed from a
                 Rough; owned by a rep in HubSpot
  else "Needs review".
A new project of a builder already with a rep counts as Assigned, not Needs review: it goes to that rep
(Keenan, 2026-12-14, "a").

    python3 -I scripts/project_status.py --date 2026-12-14     # counts by status
    python3 -I scripts/project_status.py --test
"""
import argparse, collections, csv, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# group: what the status means for review. "Needs review" is the only group still waiting on someone.
GROUP = {"Not a fit": "Not a fit", "On hold": "On hold", "Passed in Allocation": "Not a fit",
         "Approved, not released": "In progress", "Released: in Allocation": "In progress",
         "Released: needs contact": "In progress", "Approved, kept on the Radar": "In progress",
         "With a rep": "Assigned", "Engaged with a rep": "Assigned", "Builder with a rep": "Assigned",
         "Builder allocated": "Assigned", "Builder owned by a rep": "Assigned",
         "Removed from a Rough": "On hold", "Needs review": "Needs review"}
RADAR_WORD = {"Out": "Not a fit", "Hold": "On hold"}


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def bname(s):
    """Builder name without a trailing "(...)" note, normalized: "W & W Builders (Craig Weinstock)" -> "w w builders"."""
    return norm(re.sub(r"\s*\([^)]*\)\s*$", "", s or ""))


def newest(pattern, date):
    found = sorted(p for p in glob.glob(os.path.join(ROOT, pattern)) if not date or re.search(r"\d{4}-\d{2}-\d{2}", p.replace(ROOT, "")).group(0) <= date)
    return found[-1] if found else None


def jload(p, default):
    try:
        return json.load(open(p, encoding="utf-8")) if p else default
    except (OSError, ValueError):
        return default


def rel(p):
    return os.path.relpath(p, ROOT) if p else ""


def load_sources(date):
    """Everything the status reads, as plain dicts, so the rules below can be tested without files."""
    tri_p = newest("runs/*/radar-triage.json", date)
    lod_p = newest("runs/*/radar-loaded.json", date)
    rgh_p = newest("runs/*/rough-state.json", date)
    pck_p = newest("runs/*/launch/picks.json", date)
    sug_p = newest("runs/*/lead-triage.json", date)
    hub_p = newest("data/hubspot/companies-*.csv", date)
    reps = {}
    try:
        import team as T
        reps = {str(k): v for k, v in T.tag_by_owner().items()}
    except Exception:
        pass
    owners = {}
    if hub_p:
        with open(hub_p, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                o = (r.get("hubspot_owner_id") or "").strip()
                if o in reps:
                    owners[r["hs_object_id"]] = (reps[o], norm(r.get("name")))
    return {
        "radar": {d["id"]: d for d in jload(tri_p, {}).get("docs", []) if d.get("id")},
        "loaded": {d["id"]: d for d in jload(lod_p, {}).get("rows", []) if d.get("id")},
        "rough": jload(rgh_p, {}).get("reps", {}),
        "picks": jload(pck_p, {}).get("docs", []),
        "suggest": {d["id"]: d for d in jload(sug_p, {}).get("rows", []) if d.get("id")},
        "owners": owners,
        "src": {"radar": rel(tri_p), "loaded": rel(lod_p), "rough": rel(rgh_p), "picks": rel(pck_p), "hubspot": rel(hub_p)},
    }


def index(S):
    """Lookups by lead id / site code and by builder name."""
    rough_site, rough_b, exited_b, removed_b = {}, {}, {}, {}
    for tag, v in (S["rough"] or {}).items():
        rep = (v.get("name") or tag).split()[0]
        for s in v.get("slots") or []:
            site = (s.get("key") or "").split("|")[0]
            for k in {site, s.get("site_code") or ""} - {""}:
                rough_site[(k, bname(s.get("builder")))] = (rep, s)
            rough_b.setdefault(bname(s.get("builder")), (rep, s))
        for s in v.get("exited") or []:
            if "engaged" in (s.get("reason") or ""):
                exited_b.setdefault(bname(s.get("builder")), (rep, s))
        for s in v.get("removed") or []:
            removed_b.setdefault(bname(s.get("builder")), (rep, s))
    picks = {}
    for d in sorted(S["picks"], key=lambda d: d.get("at") or ""):
        if d.get("pick"):
            picks[bname(d.get("builder"))] = d
        else:
            picks.pop(bname(d.get("builder")), None)   # a cleared pick undoes the earlier one
    owners_b = {}
    for cid, (rep, n) in S["owners"].items():
        owners_b.setdefault(bname(n), (rep, cid))
    return rough_site, rough_b, exited_b, removed_b, picks, owners_b


def hubspot_id(row):
    m = re.search(r"/record/0-2/(\d+)", row.get("in_hubspot") or "")
    return m.group(1) if m else ""


def status(row, S, IX):
    """(status, detail) for one Projects row."""
    rough_site, rough_b, exited_b, removed_b, picks, owners_b = IX
    lid, site, b = row.get("lead_id") or "", row.get("site_code") or "", bname(row.get("builder"))
    d = S["radar"].get(lid)
    if d:
        when = (d.get("at") or "")[:10]
        if d.get("decision") in RADAR_WORD:
            return RADAR_WORD[d["decision"]], f"Ryan on the Signal Radar, {when}"
        if d.get("decision") == "Approve":
            L = S["loaded"].get(lid)
            if not L:
                return "Approved, not released", f"Ryan approved on the Signal Radar, {when}; not released yet"
            w = L.get("where") or ""
            why = f"; {L['why']}" if L.get("why") else ""
            if w == "Allocation":
                return "Released: in Allocation", f"approved {when}, released{why}"
            if w.startswith("Needs"):
                return "Released: needs contact", f"approved {when}, released: {w.lower()}{why}"
            return "Approved, kept on the Radar", f"approved {when}, kept on the Radar{why}"
    for k in (lid, site):
        if k and (k, b) in rough_site:
            rep, s = rough_site[(k, b)]
            return "With a rep", f"in {rep}'s Rough since {s.get('entered') or 'not on record'}"
    if b and b in rough_b:
        rep, s = rough_b[b]
        return "Builder with a rep", f"builder in {rep}'s Rough since {s.get('entered') or 'not on record'} (project there: {s.get('project') or 'not on record'})"
    if b and b in exited_b:
        rep, s = exited_b[b]
        return "Engaged with a rep", f"builder engaged with {rep} ({s.get('left_on') or s.get('event_date') or 'date not on record'}): in {rep}'s Corral"
    if b and b in picks:
        p = picks[b]
        if p["pick"] == "Pass":
            return "Passed in Allocation", f"passed in Allocation {(p.get('at') or '')[:10]}" + (f": {p['skip_reason']}" if p.get("skip_reason") else "")
        return "Builder allocated", f"builder allocated to {p['pick']} {(p.get('at') or '')[:10]}"
    if b and b in removed_b:
        rep, s = removed_b[b]
        return "Removed from a Rough", f"removed from {rep}'s Rough by {s.get('by') or 'not on record'} {s.get('removed_on') or ''}".strip()
    hid = hubspot_id(row)
    o = S["owners"].get(hid) if hid else None
    if o or (b and b in owners_b):
        rep = o[0] if o else owners_b[b][0]
        return "Builder owned by a rep", f"HubSpot company owner: {rep.capitalize()}"
    g = S["suggest"].get(lid)
    hint = f"; the script suggests {g.get('triage') or g.get('suggest') or ''}".rstrip() if g and (g.get("triage") or g.get("suggest")) else ""
    return "Needs review", "no choice on record" + hint


def apply(rows, date):
    """Adds review_status, review_group and review_detail to each row in place. Returns counts and the sources read."""
    S = load_sources(date)
    IX = index(S)
    c = collections.Counter()
    for r in rows:
        s, d = status(r, S, IX)
        r["review_status"], r["review_group"], r["review_detail"] = s, GROUP[s], d
        c[GROUP[s]] += 1
    return dict(c), S["src"]


def self_test():
    S = {"radar": {"pi:1": {"id": "pi:1", "decision": "Out", "at": "2026-12-09T10:00"},
                   "pi:2": {"id": "pi:2", "decision": "Approve", "at": "2026-12-09T10:00"},
                   "pi:3": {"id": "pi:3", "decision": "Approve", "at": "2026-12-09T10:00"}},
         "loaded": {"pi:3": {"id": "pi:3", "where": "Needs email", "why": "phone only"}},
         "rough": {"ben": {"name": "Ben Conte", "slots": [{"builder": "Acme Homes", "key": "S-1|Acme Homes", "project": "A", "entered": "2026-12-07"}],
                           "exited": [{"builder": "JR Homes", "reason": "engaged: moves to the Corral", "left_on": "2026-12-11"}],
                           "removed": [{"builder": "Gone LLC", "by": "Ryan Stroker", "removed_on": "2026-12-03"}]}},
         "picks": [{"builder": "Pass Co", "pick": "Pass", "at": "2026-12-03"}, {"builder": "Undo Co", "pick": "Mike", "at": "2026-12-03"},
                   {"builder": "Undo Co", "pick": "", "at": "2026-12-04"}],
         "suggest": {}, "owners": {"99": ("mike", "owned homes")}, "src": {}}
    IX = index(S)
    t = lambda **r: status(r, S, IX)[0]
    assert t(lead_id="pi:1") == "Not a fit"
    assert t(lead_id="pi:2") == "Approved, not released"
    assert t(lead_id="pi:3") == "Released: needs contact"
    assert t(site_code="S-1", builder="Acme Homes") == "With a rep"
    assert t(site_code="S-9", builder="ACME HOMES (John)") == "Builder with a rep"
    assert t(builder="JR Homes") == "Engaged with a rep"
    assert t(builder="Gone LLC") == "Removed from a Rough"
    assert t(builder="Pass Co") == "Passed in Allocation"
    assert t(builder="Undo Co") == "Needs review"
    assert t(builder="Owned Homes") == "Builder owned by a rep"
    assert t(builder="x", in_hubspot="yes: https://app.hubspot.com/contacts/1/record/0-2/99") == "Builder owned by a rep"
    assert t(builder="Nobody") == "Needs review"
    assert set(GROUP.values()) == {"Not a fit", "On hold", "In progress", "Assigned", "Needs review"}
    print("project_status: ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        self_test()
        raise SystemExit
    snaps = sorted(p for p in glob.glob(os.path.join(ROOT, "data", "sheet-????-??-??", "consolidated.csv")) if not a.date or p.split(os.sep)[-2] <= f"sheet-{a.date}")
    rows = list(csv.DictReader(open(snaps[-1], encoding="utf-8")))
    c, src = apply(rows, a.date)
    print(json.dumps({"rows": len(rows), "groups": c, "statuses": collections.Counter(r["review_status"] for r in rows), "sources": src}, indent=1, default=dict))
