#!/usr/bin/env python3 -I
"""Keenan's lead tabs -> the triage list on Ryan's Radar (Ryan, 2026-12-06: "Let's add these yet to be detemined leads to
the GTM Radar, prior to them "approved" to show the reps In the allocation tab. lets us that triage the new leads and
determine how to Incorporate them Into the allocation tab").

Reads data/sheet-<snap>/raw/new-leads-*.json and held-leads-*.json (Keenan's tabs, verbatim, 38 columns), and writes
runs/<date>/lead-triage.json (+ .csv): one row per lead with Keenan's grade and reason, the call window in our words, the
best dated milestone, our own checks, and a suggested triage (Approve / Verify / Hold). Nothing reaches Allocation from
here: Ryan triages on the Radar (db collection "triage" in the private app), and approved leads are loaded on his word.

    python3 -I scripts/lead_triage.py --snap 2026-12-06 --date 2026-12-04
Stdlib only."""
import argparse, csv, glob, hashlib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import facts as F  # noqa: E402

MIN_LOTS = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))["lot_band"]["min"]
HEADER = ["county", "jurisdiction", "project", "builder", "builder_confidence", "builder_basis", "stage", "signal_date",
          "signal_date_basis", "first_filed", "builder_land_date", "lots", "new_to_our_list", "target_fit", "contact_1_name",
          "contact_1_title", "contact_1_phones", "contact_1_emails", "contact_2_name", "contact_2_title", "contact_2_phones",
          "contact_2_emails", "source", "elementix_url", "plan_filed_on", "plan_approved_on", "plan_approved_basis",
          "plat_review_on", "plat_recorded_on", "call_window", "in_hubspot", "data_loaded_on", "lead_id", "call_sheet",
          "lead_grade", "lead_grade_reason", "site_address", "plat_pdf_owner"]
METRO = {"Mecklenburg": "Charlotte", "Cabarrus": "Charlotte", "Union": "Charlotte", "Gaston": "Charlotte", "Iredell": "Charlotte",
         "York": "Charlotte", "Lancaster": "Charlotte", "Lincoln": "Charlotte", "Rowan": "Charlotte", "Stanly": "Charlotte",
         "Harris": "Houston", "Montgomery": "Houston", "Fort Bend": "Houston", "Brazoria": "Houston", "Galveston": "Houston",
         "Wake": "Raleigh", "Durham": "Raleigh", "Johnston": "Raleigh", "Harnett": "Raleigh", "Chatham": "Raleigh",
         "Franklin": "Raleigh", "Orange": "Raleigh", "Granville": "Raleigh", "Williamson": "Austin", "Forsyth": "Atlanta"}
# Keenan's call_window -> (our kind, order, plain words). Finished lots come first, land development second (CLAUDE.md).
WINDOW = {
    "plat recorded: in window": ("Finished lots", 1, "Plat recorded, in the window: construction loan now"),
    "plat in review: construction loan coming": ("Finished lots", 2, "Plat in review: construction loan next"),
    "plan approved: AD&C": ("Land development", 3, "Plan approved: AD&C loan now"),
    "plan filed: land development loan coming": ("Land development", 4, "Plan filed: land development loan coming"),
    "plat recorded: before window": ("Finished lots", 5, "Plat recorded, window not open yet"),
    "plat recorded: after window": ("Past", 8, "Plat recorded, past the window"),
}
NOT_A_BUILDER = re.compile(r"nonprofit|habitat for humanity|land partners|land bank|master.plan(ned)? developer", re.I)


def load(snap, kind):
    rows = []
    for p in sorted(glob.glob(os.path.join(ROOT, "data", f"sheet-{snap}", "raw", f"{kind}-*.json"))):
        rows += json.load(open(p, encoding="utf-8"))
    if not rows:
        return []
    head = rows[0]
    if head != HEADER:
        missing = [c for c in HEADER if c not in head]
        raise SystemExit(f"{kind}: header changed (missing {missing}); update HEADER and reference/keenan-sheet.md first")
    return [dict(zip(head, r + [""] * (len(head) - len(r)))) for r in rows[1:] if any(str(c).strip() for c in r)]


def iso(v):
    m = re.match(r"^(\d{4}-\d{2}-\d{2})", (v or "").strip())
    return m.group(1) if m else ""


def window(l):
    w = (l.get("call_window") or "").strip()
    if w in WINDOW:
        return WINDOW[w]
    s = (l.get("stage") or "").lower()   # the 23 rows from Keenan's first version carry no call_window
    if "plat recorded" in s:
        return ("Finished lots", 1, "Plat recorded (window not graded by Keenan)")
    if "plat" in s and ("review" in s or "agenda" in s):
        return WINDOW["plat in review: construction loan coming"]
    if "approved" in s or "implied" in s:
        return WINDOW["plan approved: AD&C"]
    if "filed" in s or "review" in s or "requested" in s or "sketch" in s or "resubmittal" in s:
        return WINDOW["plan filed: land development loan coming"]
    return ("Unmapped", 9, f"Not mapped: '{l.get('stage', '')}'")


def best_date(l, today, order):
    """The dated milestone that matches Keenan's call window (plat recorded, plat review, plan approved, plan filed), else
    his signal date. Other milestone columns can belong to the site's earlier sections. A date after today is scheduled."""
    col = {1: "plat_recorded_on", 5: "plat_recorded_on", 8: "plat_recorded_on", 2: "plat_review_on", 3: "plan_approved_on",
           4: "plan_filed_on"}.get(order, "")
    label = {"plat_recorded_on": "Plat recorded", "plat_review_on": "Plat review", "plan_approved_on": "Plan approved",
             "plan_filed_on": "Plan filed"}
    for c, lab in ((col, label.get(col, "")), ("signal_date", "Signal")):
        d = iso(l.get(c)) if c else ""
        if d:
            return d, (lab if c != "signal_date" else (l.get("stage") or "Signal")) + (" (scheduled)" if d > today else "")
    return "", ""


def lid(l, tab):
    k = (l.get("lead_id") or "").strip()
    return k or "x" + hashlib.md5((tab + "|" + l.get("county", "") + "|" + l.get("project", "") + "|" + l.get("builder", "")).encode()).hexdigest()[:10]


def hubspot_id(v):
    m = re.search(r"/record/0-2/(\d+)", v or "")
    return m.group(1) if m else ""


def triage_row(l, tab, today, held, rough):
    kind, order, words = window(l)
    try:
        lots = int(float(l.get("lots") or ""))
    except ValueError:
        lots = None
    d, dlabel = best_date(l, today, order)
    phone = any((l.get(c) or "").strip() for c in ("contact_1_phones", "contact_2_phones"))
    email = any((l.get(c) or "").strip() for c in ("contact_1_emails", "contact_2_emails"))
    hs = hubspot_id(l.get("in_hubspot"))
    b = (l.get("builder") or "").strip()
    checks = []
    if lots is None:
        checks.append("lot count not on record")
    elif lots < MIN_LOTS:
        checks.append(f"{lots} lots, under {MIN_LOTS}")
    if kind in ("Past", "Unmapped"):
        checks.append(words)
    if NOT_A_BUILDER.search(b + " " + (l.get("target_fit") or "")):
        checks.append("may not be a home builder")
    if F.is_held(b, held):
        checks.append("held name")
    if not (phone or email) and not hs:
        checks.append("no contact on record")
    grade = (l.get("lead_grade") or "").strip()
    blocking = [c for c in checks if c not in ("lot count not on record", "no contact on record")]
    if tab == "held" or grade == "hold":
        sug = "Hold"
    elif blocking:
        sug = "Hold"
    elif grade == "good" and not [c for c in checks if c != "no contact on record"]:
        sug = "Approve"   # Ryan, 2026-12-07 ("A"): a missing phone or email alone does not hold a good lead back
    else:
        sug = "Verify"
    norm = F.norm(re.sub(r"\(.*?\)", " ", b))
    return {
        "id": lid(l, tab), "tab": "new" if tab == "new" else "held", "builder": b, "project": (l.get("project") or "").strip(),
        "county": l.get("county", ""), "metro": METRO.get(l.get("county", ""), l.get("county", "")),
        "kind": kind, "order": order, "window": words, "keenan_window": l.get("call_window", ""), "stage": l.get("stage", ""),
        "date": d, "date_label": dlabel, "lots": lots if lots is not None else "", "grade": grade or "not graded",
        "grade_reason": l.get("lead_grade_reason", ""), "builder_confidence": l.get("builder_confidence", ""),
        "builder_basis": l.get("builder_basis", ""), "new_to_list": l.get("new_to_our_list", ""), "target_fit": l.get("target_fit", ""),
        "hubspot_id": hs, "hubspot_url": f"https://app.hubspot.com/contacts/20687613/record/0-2/{hs}" if hs else "",
        "on_call_sheet": l.get("call_sheet", ""), "in_rough": rough.get(norm, ""), "phone": phone, "email": email,
        "address": l.get("site_address", ""), "plat_owner": l.get("plat_pdf_owner", ""), "source": l.get("source", ""),
        "loaded_on": iso(l.get("data_loaded_on")), "checks": checks, "suggest": sug,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--snap", required=True, help="the sheet snapshot date (data/sheet-<snap>/raw)")
    ap.add_argument("--date", required=True, help="the run date (runs/<date>/)")
    a = ap.parse_args()
    held = F.held_names()
    # loan check results for leads, once Ryan has asked for them (Ryan, 2026-12-06: "Do not run a loan check yet. Allow the
    # Sales Manager to Initiate that step"): runs/<d>/lead-loan-checks*.csv (id, result, lender, checked_on, note), newest wins
    loans = {}
    for p_ in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "lead-loan-checks*.csv"))):
        if p_.split(os.sep)[-2] <= a.date:
            for r in csv.DictReader(open(p_, newline="", encoding="utf-8")):
                loans[r["id"]] = r
    rough = {F.norm(s["builder"]): tag for tag, slots in F.rough_members(a.date).items() for s in slots}
    out = [triage_row(l, "new", a.snap, held, rough) for l in load(a.snap, "new-leads")]
    out += [triage_row(l, "held", a.snap, held, rough) for l in load(a.snap, "held-leads")]
    for r in out:
        x = loans.get(r["id"], {})
        r["loan"] = x.get("result", "") or "Not run"
        r["loan_note"] = "; ".join(v for v in (x.get("lender", ""), x.get("checked_on", "") and "checked " + x["checked_on"]) if v)
        r["loan_detail"] = x.get("note", "")   # the four checks, shown under "More"
    # where each approved lead is (scripts/load_approved.py; Ryan, 2026-12-07: approved leads that clear the loan check go to
    # Allocation, the rest stay on the Radar)
    placed = {}
    lp_ = [p_ for p_ in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "radar-loaded.json"))) if p_.split(os.sep)[-2] <= a.date]
    if lp_:
        placed = {x["id"]: x for x in json.load(open(lp_[-1], encoding="utf-8"))["rows"]}
    for r in out:
        x = placed.get(r["id"], {})
        r["placed"] = x.get("where", "")
        r["placed_why"] = x.get("why", "")
        if x.get("loan") and x.get("loan") != "Not run":
            r["loan"] = x["loan"]   # the status code (CLEAR, NO ADDRESS, ENTITY MATCH, LOAN UNCLEAR, LOAN IN PLACE)
        a_ = (r.get("address") or "").strip()
        r["site_known"] = bool(re.search(r"-?\d+\.\d+,\s*-?\d+\.\d+", a_)) or (bool(a_) and not a_.lower().startswith("no "))
    seen = {}
    for r in out:   # the same lead id twice keeps the first (Keenan's tab order)
        seen.setdefault(r["id"], r)
    out = sorted(seen.values(), key=lambda r: ({"Approve": 0, "Verify": 1, "Hold": 2}[r["suggest"]], r["order"], r["date"] and -int(r["date"].replace("-", "")) or 0))
    rd = os.path.join(ROOT, "runs", a.date)
    os.makedirs(rd, exist_ok=True)
    meta = {"snap": a.snap, "date": a.date, "source": f"Keenan's sheet, lead tabs, snapshot data/sheet-{a.snap}",
            "counts": {k: sum(1 for r in out if r["suggest"] == k) for k in ("Approve", "Verify", "Hold")}, "rows": out}
    json.dump(meta, open(os.path.join(rd, "lead-triage.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    cols = [k for k in out[0] if k != "checks"] + ["checks"]
    with open(os.path.join(rd, "lead-triage.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows({**r, "checks": "; ".join(r["checks"])} for r in out)
    c = meta["counts"]
    print(f"{len(out)} leads: suggest Approve {c['Approve']}, Verify {c['Verify']}, Hold {c['Hold']}; runs/{a.date}/lead-triage.json")


if __name__ == "__main__":
    main()
