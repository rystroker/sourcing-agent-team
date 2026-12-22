#!/usr/bin/env python3 -I
"""County recorder notes for the Call Sheets (Ryan, 2026-12-07: "add a section to project details that gives Important
Inside Information about the county recorder process In the county where the filings are being pulled from ... a small
section, In smaller font ... at the bottom of the Call Sheets project detail window ... a grey box"; then "how would you
improve this plan such that it can used across any filing pulled from a given county").

One profile per county, the same template for every county (research/county-process/<state>.json): recorder, who approves,
what each filing step means there and what comes next (plan filed, plan approved, plat in review, plat recorded), the
bonding rule, the recording deadline, plus state rules every county inherits. Every line carries an official https source.
Our-data facts are computed here from the newest full sheet snapshot (code, no model). A county with no profile still
shows its data facts and "County notes not researched yet": never blank, never guessed.

    python3 -I scripts/county_info.py --test        self-test
    python3 -I scripts/county_info.py --coverage    which loaded counties have a profile, and how old
Stdlib only."""
import csv, datetime as dt, glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEENAN = "Keenan's sheet notes (reference/keenan-sheet.md)"
NO_MORTGAGES = set(json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rules", "prioritization.json"),
                                   encoding="utf-8"))["loan_screen"]["counties_without_mortgage_data"])   # the one home (rules); empty since 2026-12-22
FEW_PERMITS = {"Chatham", "Franklin", "York", "Union"}   # same
STALE_DAYS = 90
STEP_LABEL = {"plan_filed": "plan filed, in review", "plan_approved": "plan approved", "plat_in_review": "plat in review",
              "plat_recorded": "plat recorded", "building": "building homes"}
# facts.latest_step() kinds -> profile step keys
FROM_FACTS = {"plan in review": "plan_filed", "plan approved": "plan_approved", "plat in review": "plat_in_review",
              "platted": "plat_recorded", "building": "building"}
_PROFILES = None
_DATA = None


def _ok(n):
    return isinstance(n, dict) and (n.get("text") or "").strip() and str(n.get("source_url", "")).startswith("https://")


def profiles():
    global _PROFILES
    if _PROFILES is None:
        _PROFILES = {"_state": {}}
        for p in sorted(glob.glob(os.path.join(ROOT, "research", "county-process", "*.json"))):
            d = json.load(open(p, encoding="utf-8"))
            for st, rules in (d.get("state_rules") or {}).items():
                _PROFILES["_state"].setdefault(st, []).extend(r for r in rules if _ok(r))
            for name, c in (d.get("counties") or {}).items():
                c = dict(c, researched_on=d.get("researched_on", ""))
                _PROFILES[name.replace(" County", "").strip()] = c
    return _PROFILES


def _snapshot():
    snaps = sorted(d for d in glob.glob(os.path.join(ROOT, "data", "sheet-????-??-??")) if os.path.exists(os.path.join(d, "projects.csv")))
    return os.path.join(snaps[-1], "projects.csv") if snaps else ""


def data_facts():
    """{county: {"filings": n, "plats_waiting": n, "plats_undated": n}} from the newest full snapshot of Keenan's sheet."""
    global _DATA
    if _DATA is None:
        _DATA = {}
        p = _snapshot()
        for r in (csv.DictReader(open(p, newline="", encoding="utf-8")) if p else []):
            c = _DATA.setdefault(r["county"].strip(), {"filings": 0, "plats_waiting": 0, "plats_undated": 0})
            if r["type"].startswith("Project"):
                c["filings"] += 1
            if r["type"].startswith("Project (subdivided)") and r["stage"].startswith("Lots planned"):
                c["plats_waiting"] += 1
                c["plats_undated"] += 0 if (r.get("plat_recorded_on") or "").strip()[:10] else 1
    return _DATA


def info(county, step=""):
    """The grey box for one filing: {county, state, recorder, recorder_url, step, step_label, lead, notes, data,
    researched_on, researched}. step is a profile key (plan_filed ... building) or a facts.latest_step() kind."""
    k = (county or "").replace(" County", "").strip()
    if not k:
        return None
    step = FROM_FACTS.get(step, step)
    P = profiles()
    c = P.get(k) or {}
    lead = (c.get("steps") or {}).get(step)
    notes = []
    for f in ("approver", "bonding", "deadline"):
        if _ok(c.get(f)):
            notes.append({"text": c[f]["text"].strip(), "source": c[f]["source_url"]})
    if c:
        notes += [{"text": r["text"].strip(), "source": r["source_url"]} for r in P["_state"].get(c.get("state", ""), [])[:1]]
    data = []
    df = data_facts().get(k)
    if df and df["filings"]:
        line = f"Our list holds {df['filings']} filings from this county"
        if df["plats_waiting"]:
            line += f"; {df['plats_undated']} of {df['plats_waiting']} recorded plats with no homes yet have no plat date on our sheet"
        data.append({"text": line + ".", "source": "Keenan's sheet, snapshot " + os.path.basename(os.path.dirname(_snapshot()))[6:]})
    if k in NO_MORTGAGES:
        data.append({"text": "Our data has no recorded mortgages here: the loan screen cannot run, so ask how they fund.", "source": KEENAN})
    if k in FEW_PERMITS:
        data.append({"text": "The county publishes few building permits: our stage is read from home sales, so it can lag.", "source": KEENAN})
    return {"county": k, "state": c.get("state", ""), "recorder": c.get("recorder", ""),
            "recorder_url": c.get("recorder_url", "") if str(c.get("recorder_url", "")).startswith("https://") else "",
            "step": step, "step_label": STEP_LABEL.get(step, ""),
            "lead": {"text": lead["text"].strip(), "source": lead["source_url"]} if _ok(lead) else None,
            "notes": notes[:2], "data": data, "researched_on": c.get("researched_on", ""), "researched": bool(c)}


def coverage(counties, today):
    """[(county, problem)] for counties with no profile or a profile older than STALE_DAYS."""
    out, P = [], profiles()
    for k in sorted({(c or "").replace(" County", "").strip() for c in counties} - {""}):
        c = P.get(k)
        if not c:
            out.append((k, "no county profile yet"))
        elif c.get("researched_on") and (today - dt.date.fromisoformat(c["researched_on"])).days > STALE_DAYS:
            out.append((k, f"county profile is from {c['researched_on']} (over {STALE_DAYS} days)"))
    return out


def _test():
    global _PROFILES, _DATA
    _PROFILES = {"_state": {"NC": [{"text": "S", "source_url": "https://s"}]},
                 "Wake": {"state": "NC", "recorder": "Wake County Register of Deeds", "researched_on": "2026-12-07",
                          "approver": {"text": "A", "source_url": "https://a"}, "bonding": {"text": "B", "source_url": "http://bad"},
                          "steps": {"plat_in_review": {"text": "R", "source_url": "https://r"}}}}
    _DATA = {"Wake": {"filings": 10, "plats_waiting": 4, "plats_undated": 1}}
    NO_MORTGAGES.add("Wake")   # the note still works for any county the rules list (none since 2026-12-22)
    w = info("Wake County", "plat in review")
    assert w["lead"]["text"] == "R" and w["step_label"] == "plat in review", w
    assert [n["text"] for n in w["notes"]] == ["A", "S"], w["notes"]          # http source dropped; state rule inherited
    assert len(w["data"]) == 2 and w["researched"], w["data"]
    u = info("Union", "platted")
    assert not u["researched"] and u["lead"] is None and u["data"][0]["text"].startswith("The county publishes few"), u
    assert info("") is None
    assert coverage(["Wake", "Union"], dt.date(2026, 12, 7)) == [("Union", "no county profile yet")]
    assert coverage(["Wake"], dt.date(2027, 6, 1))[0][1].startswith("county profile is from")
    _PROFILES = _DATA = None
    print("county_info self-test: PASS")


if __name__ == "__main__":
    if "--test" in sys.argv:
        _test()
    elif "--coverage" in sys.argv:
        loaded = sorted(data_facts())
        for k, why in coverage(loaded, dt.date.today()) or [("all", "covered")]:
            print(f"{k}: {why}")
    else:
        print(json.dumps(info(sys.argv[1] if len(sys.argv) > 1 else "Wake", sys.argv[2] if len(sys.argv) > 2 else "plat_recorded"), indent=1))
