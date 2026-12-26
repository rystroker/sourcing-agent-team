#!/usr/bin/env python3 -I
"""Keenan's "just new project leads" tab, read like the main sheet (Ryan, 2026-12-02: "yes, approve the mapping").

Reads data/sheet-<date>/raw/new-leads-00.json (the tab's values, verbatim, pulled per scripts/pull_sheet.md), maps each
lead's stage onto our call windows, matches its builder to Keenan's Builders tab, and runs the same gates as every
builder (5+ lots, in a call window, not held, reachable, loan check). Writes:
  data/sheet-<date>/new-leads.csv            the tab as CSV (no cell changed)
  runs/<date>/new-leads.csv / new-leads.md   one row per lead: mapped stage, window, gates, outcome

Stage mapping (approved 2026-12-02):
  plat recorded                                                    -> platted lots, window from the plat date
  sewer allocation (PSA) approved, preliminary plat approved,
  site plan approved                                               -> plan approved, window open now
  PSA requested / in review, sketch plan, administrative review,
  resubmittal                                                      -> plan in review, window from the signal date

    python3 -I scripts/new_leads.py --date 2026-12-02
Stdlib only."""
import argparse, csv, datetime as dt, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import facts as F  # noqa: E402
sys.path.insert(0, os.path.join(ROOT, "lib"))
import pii as PII  # noqa: E402

MIN_LOTS = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))["lot_band"]["min"]


def map_stage(stage):
    s = (stage or "").lower()
    if "plat recorded" in s:
        return "plat", "platted lots (plat recorded)"
    if "sketch" in s or "requested" in s or "in review" in s or "administrative review" in s or "resubmittal" in s:
        return "review", "plan in review"
    if "approved" in s:
        return "approved", "plan approved"
    return "unmapped", f"not mapped: '{stage}'"


def iso(d):
    return d if re.match(r"^\d{4}-\d{2}-\d{2}$", (d or "").strip()) else ""



def site_code(l):
    import hashlib
    return "NL-" + hashlib.md5((l.get("county", "") + "|" + l.get("project", "")).encode()).hexdigest()[:8].upper()


GRANDFATHERED = os.path.join(ROOT, "data", "registry", "lead-door-grandfathered.csv")


def grandfathered():
    """{site_code} kept on the project list without a Radar load: the project of a rep's Rough slot on 2026-12-11, the day
    the Radar became the only door (data/registry/lead-door-grandfathered.csv)."""
    if not os.path.exists(GRANDFATHERED):
        return set()
    return {r["site_code"] for r in csv.DictReader(open(GRANDFATHERED, newline="", encoding="utf-8")) if r.get("site_code")}


def emit(snap, rd, leads, out):
    """Writes the leads' contacts (runs/<d>/new-leads-contacts.csv, read by the Radar and the cards) and clears lead rows
    (site codes NL-...) from the day's copy of Keenan's sheet. Ryan, 2026-12-11: "leads should NOT make It to the call
    list without first going through the signal radar door": only scripts/load_approved.py (approved on the Radar, loan
    check done, a contact on record) adds a lead to projects.csv, run right after this. Until 2026-12-11 this step added
    every lead (51 of 83 that day had never passed the Radar). Kept: grandfathered() rows. Idempotent."""
    pp = os.path.join(snap, "projects.csv")
    rows = list(csv.DictReader(open(pp, newline="", encoding="utf-8")))
    cols = list(rows[0].keys())
    metro = {}
    for r in rows:
        metro.setdefault(r["county"], {}).setdefault(r["metro"], 0)
        metro[r["county"]][r["metro"]] += 1
    rows = [r for r in rows if not r.get("site_code", "").startswith("NL-")]
    keep = grandfathered()
    contacts = []
    for l, o in zip(leads, out):
        kind, _ = map_stage(l.get("stage"))
        if kind == "unmapped":
            continue
        b = o["builder_matched"] if not o["builder_matched"].startswith("new builder") else re.sub(r"\s*\(.*?\)\s*", " ", l.get("builder", "")).strip()
        # Keenan's tab names the builder behind the entity (builder_confidence, builder_basis), which is what the held-name
        # rule waits for (Ryan, 2026-12-01: "Filter these out unless we can map them to a builder"). A confirmed builder is
        # shown without its legal suffix, so it is not held as a bare LLC; the entity stays in builder_entity.
        if (l.get("builder_confidence") or "").strip().lower() == "confirmed":
            b = re.sub(r"[,\s]+\b(llc|l\.l\.c\.?|inc\.?|lp|ltd)\b\.?$", "", b, flags=re.I).strip() or b
        date = iso(l.get("signal_date"))
        sub = {"review": "Plans in review", "approved": "Plan approved"}.get(kind, "")
        row = {c: "" for c in cols}
        row.update({"type": "Project (plan filed)" if kind in ("review", "approved") else "Project (subdivided)",
                    "metro": max(metro.get(l.get("county", ""), {"": 1}).items(), key=lambda kv: kv[1])[0],
                    "county": l.get("county", ""), "project": l.get("project", ""), "builder": b, "builder_entity": l.get("builder", ""),
                    "stage": "Lots planned or platted, no homes started", "entered_stage_on": date,
                    "plat_recorded_on": date if kind == "plat" else "", "plat_source": "lead upload (new project leads)" if kind == "plat" else "",
                    "lots": l.get("lots", "") if (l.get("lots") or "").strip().isdigit() else "", "homes_permitted": "0", "homes_sold": "0",
                    "site_code": site_code(l), "address": l.get("project", ""),
                    "note": (f"lead stage: {sub}; " if sub else "") + f"from the new project leads on the lead upload: {l.get('stage', '')} ({l.get('signal_date_basis', '')}); source {l.get('source', '')}"})
        if row["site_code"] in keep:
            rows.append(row)
        contacts.append({"builder": b, "site_code": row["site_code"], "project": l.get("project", ""),
                         **{k: l.get(k, "") for k in ("contact_1_name", "contact_1_title", "contact_1_phones", "contact_1_emails",
                                                      "contact_2_name", "contact_2_title", "contact_2_phones", "contact_2_emails",
                                                      "builder_confidence", "builder_basis", "elementix_url")}})
    with open(pp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
    with open(os.path.join(rd, "new-leads-contacts.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(contacts[0])); w.writeheader(); w.writerows(contacts)
    print(f"{len(contacts)} leads read; lead rows cleared from {pp} ({len(keep)} grandfathered kept); the Radar loader "
          f"(scripts/load_approved.py) adds the approved ones; contacts in {rd}/new-leads-contacts.csv")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", required=True)
    ap.add_argument("--emit", action="store_true", help="write the leads' contacts file and clear lead rows from the day's projects.csv (the Radar loader adds the approved ones; Ryan, 2026-12-11)")
    a = ap.parse_args()
    today = dt.date.fromisoformat(a.date)
    snap = os.path.join(ROOT, "data", f"sheet-{a.date}")
    vals = json.load(open(PII.full_path(os.path.join(snap, "raw", "new-leads-00.json")), encoding="utf-8"))   # private full copy when the repo file holds tokens
    head, rows = vals[0], [r + [""] * (len(vals[0]) - len(r)) for r in vals[1:] if any(c.strip() for c in r)]
    with open(os.path.join(snap, "new-leads.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(head); w.writerows(rows)
    leads = [dict(zip(head, r)) for r in rows]

    builders = {}
    bp = os.path.join(snap, "builders.csv")
    if os.path.exists(bp):
        for r in csv.DictReader(open(bp, newline="", encoding="utf-8")):
            builders.setdefault(F.bkey(r.get("builder", "")), r.get("builder", ""))   # one identity (scripts/registry.py)
    held = F.held_names()
    rough = {F.bkey(s["builder"], s.get("company_id")): tag for tag, slots in F.rough_members(a.date).items() for s in slots}

    out = []
    for n, l in enumerate(leads, 1):
        kind, mapped = map_stage(l.get("stage"))
        bk = F.bkey(l.get("builder"))
        match = builders.get(bk, "")
        try:
            lots = int(float(l.get("lots") or ""))
        except ValueError:
            lots = None
        date = iso(l.get("signal_date"))
        row = {"type": "plan filed" if kind in ("review", "approved") else "plat recorded",
               "stage": "Lots planned or platted, no homes started", "entered_date_iso": date, "lots_n": lots or "",
               "substage": "Plans in review" if kind == "review" else ("Plan approved" if kind == "approved" else "")}
        g, k, verdict = F.place(row, today) if kind != "unmapped" else (5, (9, 0), mapped)
        phone = any(l.get(c, "").strip() for c in ("contact_1_phones", "contact_2_phones"))
        email = any(l.get(c, "").strip() for c in ("contact_1_emails", "contact_2_emails"))
        in_rough = rough.get(bk, "")
        why = []
        if lots is None:
            why.append("lot count not on record")
        elif lots < MIN_LOTS:
            why.append(f"{lots} lots, under {MIN_LOTS}")
        if g not in F.IN_WINDOW:
            why.append(f"not in a call window ({verdict})")
        if F.bkey(match or l.get("builder")) in held:
            why.append("held name")
        if not (phone or email):
            why.append("no phone or email")
        if why:
            outcome = "out: " + "; ".join(why)
        elif in_rough:
            outcome = f"already in {in_rough}'s Rough: added as a project (slot moves to it if more timely)"
        else:
            outcome = "would fill a slot after its loan check (" + ("email only" if not phone else "phone on record") + ")"
        out.append({"n": n, "county": l.get("county", ""), "project": l.get("project", ""), "builder_on_tab": l.get("builder", ""),
                    "builder_matched": match or "new builder (not on the Builders tab)", "stage_on_tab": l.get("stage", ""),
                    "mapped_to": mapped, "signal_date": l.get("signal_date", ""), "lots": l.get("lots", ""),
                    "window": verdict, "in_window": "yes" if g in F.IN_WINDOW else "no", "phone": "yes" if phone else "no",
                    "email": "yes" if email else "no", "outcome": outcome})
    rd = os.path.join(ROOT, "runs", a.date)
    os.makedirs(rd, exist_ok=True)
    if a.emit:
        emit(snap, rd, leads, out)
    with open(os.path.join(rd, "new-leads.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    fill = [o for o in out if o["outcome"].startswith("would fill")]
    inr = [o for o in out if o["outcome"].startswith("already in")]
    L = [f"# New leads from the lead upload, {a.date} (dry run: nothing dealt)", "",
         f"{len(out)} leads. Would fill a slot after the loan check: {len(fill)} leads from {len({o['builder_on_tab'] for o in fill})} builders "
         f"(one slot per builder). Already in a Rough: {len(inr)}. Out: {len(out) - len(fill) - len(inr)}.", "",
         "| # | Builder | Project | Lots | Tab stage -> mapped | Signal date | Window | Outcome |", "|---|---|---|---|---|---|---|---|"]
    for o in sorted(out, key=lambda o: (not o["outcome"].startswith("would"), not o["outcome"].startswith("already"), o["n"])):
        L.append(f"| {o['n']} | {o['builder_matched'] if not o['builder_matched'].startswith('new') else o['builder_on_tab'] + ' (new)'} | {o['project']} | {o['lots']} | "
                 f"{o['stage_on_tab']} -> {o['mapped_to']} | {o['signal_date']} | {o['window']} | {o['outcome']} |")
    open(os.path.join(rd, "new-leads.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(L[2])


if __name__ == "__main__":
    main()
