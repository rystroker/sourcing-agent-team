#!/usr/bin/env python3 -I
"""Michael Lipman's Monday 2026-11-30 plan, built the way Ben's was (scripts/make_ben_monday_preview.py), then the phone rule.
Stdlib only; never calls HubSpot. Data only (no page).

Reads: research/warm/warm-ranked.csv, research/warm/warm-tag-gap.csv, the no-relationship-weight dry-run call-list.csv,
runs/2026-11-28/loan-status-input-e.csv (batch e loan screen) and the saved contact pulls in
runs/2026-11-28/rep-dashboard/callsheet-pulls-mike/.
Writes runs/2026-11-28/rep-dashboard/mike-monday-plan.csv and mike-waiting-for-phone.csv.

Routing (same as Ben's): Warm = Mike was the previous owner, with a strict project worth calling about; then the Rough =
Mike-owned cold builders, then unowned builders alternating (Mike takes even positions), up to 15. Excluded: warm, other
owners, Disqualified, Recycle, lifecycle 4+ non-warm. Additions for Mike: the two tag-gap builders (Mike-owned, Builder
Deal Pipeline record, typed 'Other Not Target' so the warm study's Homebuilder filter missed them) are Warm by Ryan's
definition. Then rules/prioritization.json rough_entry_requires_phone: a builder is called only with a phone on record for
a HubSpot contact that is not Disqualified. A row marked 'not loan-screened (tier 4)' is held unless batch e screened it."""
import csv, json, os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = os.path.join(R, "runs/2026-11-28"); D = os.path.join(RUN, "rep-dashboard"); P = os.path.join(D, "callsheet-pulls-mike")
rd = lambda p, **k: list(csv.DictReader(open(p, encoding="utf-8", newline=""), **k))
W = rd(os.path.join(R, "research/warm/warm-ranked.csv"))
TG = rd(os.path.join(R, "research/warm/warm-tag-gap.csv"))
CA = rd(os.path.join(RUN, "dryruns/no-relationship-weight/call-list.csv"))
C = sorted([r for r in CA if r["section"] in ("ranked", "next up")], key=lambda r: -float(r["priority_score"]))
lead = {}
for r in CA: lead.setdefault(r["builder"], r)
screened_e = {r["key"] for r in rd(os.path.join(RUN, "loan-status-input-e.csv"))}

# phone-ready companies from the saved pull
raw = json.load(open(os.path.join(P, "contacts_raw.json")))["results"]
cmap = {r["contact_id"]: r["company_id"] for r in rd(os.path.join(P, "contact_company.tsv"), delimiter="\t")}
ready = {}
for c in raw:
    p = c["properties"]
    if p.get("lifecyclestage") == "164524984": continue
    if (p.get("phone") or "").strip() or (p.get("mobilephone") or "").strip():
        ready.setdefault(cmap[str(c["id"])], []).append(c["id"])
# PresPro Custom Homes (56006000259) is the same builder as PRESPRO Homes & Neighborhoods (same domain and phone)
SAME = {"56006000259": "21134433689"}
NOTE = {  # HubSpot checks 2026-11-29 (rough-refill.md and this run)
    "Windstone Crossing Inc": "possible match 28698614529 Windstone Construction is owned by Ben Conte, 0 contacts: Ben's queue, not Mike's",
    "Victory Builders of America": "HubSpot match unsure: Mike-owned 'Victory Builders' 53074102167 (victorybuilt.com, 4 contacts) and 26963481626 (victorybuildersnc.com, 0 contacts) have no contact phone; a third record (29916363872) is Christopher Hubler's",
    "HOMES BY DICKERSON INC": "56009678410 has 0 contacts; the duplicate DICKERSON HOMES LLC (17254208291) is Disqualified, owner Christopher Hubler",
    "Scott Lee Homes": "56015122979 has 0 contacts (company phone only)",
    "GFO Home": "1 contact, Principal Glenn Gehan, email only; company phone +1 469-949-4735 is on the company record, not a contact",
    "Accent Homes": "1 contact, President Frank Morin, hotmail address, no phone; company record is in Indiana (219 area code): match to the Charlotte project doubtful",
    "Partners in Building": "8 contacts (2 CEOs, Controller, Land Manager, others), none with a phone or mobile",
    "Waterford Homes": "1 contact, COO Drew Clough, no phone; company phone +1 770-448-2175 is on the company record only",
}
def phone_ok(cid): return bool(cid) and bool(ready.get(SAME.get(cid, cid)))

wn = {r["builder"].lower() for r in W}; wid = {r["hubspot_company_id"] for r in W if r["hubspot_company_id"]}
tg_ids = {r["company_id"] for r in TG if r["owner"] == "Michael Lipman" and int(r["strict_projects"] or 0) > 0}
iswarm = lambda r: r["builder"].lower() in wn or (r["hubspot_company_id"] and r["hubspot_company_id"] in wid)
held = lambda r: "not loan-screened (tier 4)" in r["flag"] and r["key"] not in screened_e

# 1. Warm for Mike
warm = [dict(builder=r["builder"], cid=r["hubspot_company_id"], lastd=r["last_reply_or_meeting"], route="previous owner Michael Lipman, strict project")
        for r in W if r["previous_owner"] == "Michael Lipman" and int(r["strict_projects_n"] or 0) > 0]
for r in TG:
    if r["company_id"] in tg_ids:
        warm.append(dict(builder=r["sheet_builder"], cid=r["company_id"], lastd="", route="Mike-owned, Builder Deal Pipeline record (" + r["deals"] + "); tag gap, missed by the warm study's Homebuilder filter"))
for w in warm: w["L"] = lead[w["builder"]]
warm.sort(key=lambda w: -float(w["L"]["priority_score"]))

# 2. Rough for Mike
elig = [r for r in C if not iswarm(r) and r["hubspot_company_id"] not in tg_ids
        and r["HubSpot stage"] not in ("Disqualified", "Recycle") and r["HubSpot stage"][:1] not in "456"]
mike = [r for r in elig if r["owner"] == "Michael Lipman"]
unowned = [r for r in elig if r["owner"] == ""]
alt = [r for i, r in enumerate(unowned) if (i + 1) % 2 == 0]  # Mike takes even positions
pos = {id(r): unowned.index(r) + 1 for r in unowned}
# Prespro Homes (unowned position 20) is PresPro, already Mike's Warm
cands = mike + alt
rough, waiting = [], []
for r in cands:
    route = "owned by Mike in HubSpot" if r["owner"] == "Michael Lipman" else f"unowned, position {pos[id(r)]} (Mike takes even)"
    if r["hubspot_company_id"] in SAME: waiting.append((r, route, "same builder as PRESPRO Homes & Neighborhoods (Mike's Warm); listed there")); continue
    if not phone_ok(r["hubspot_company_id"]):
        why = NOTE.get(r["builder"]) or ("no HubSpot company (checked by name, domain and contacts in rough-refill.md, 2026-11-29)" if not r["hubspot_company_id"] else "no contact with a phone on record")
        waiting.append((r, route, why)); continue
    if held(r): waiting.append((r, route, "held: loan screen not run")); continue
    if len(rough) < 15: rough.append((r, route))
order = {id(r): i for i, r in enumerate(C)}
rough.sort(key=lambda x: order[id(x[0])])

def why_rough(r):
    p = [f"{r['type']} {r['entered_stage_on']} ({r['days since filed']}d), {r['lots']} lots, {r['stage'].lower()}"]
    if r["qualifying_plats_n"] and int(r["qualifying_plats_n"]) > 1: p.append(f"{r['qualifying_plats_n']} qualifying projects")
    p.append(f"HubSpot: {r['HubSpot stage']}" + (", owned by Mike" if r["owner"] == "Michael Lipman" else ", no owner"))
    return "; ".join(p)
def lastt(r):
    m = re.match(r"last touch (\d{4}-\d{2}-\d{2})", r["next-touch date"])
    return f"{m.group(1)} (kind not on record)" if m else "not on record"

rows = []
for w in warm:
    L = w["L"]; ok = phone_ok(w["cid"])
    rows.append(dict(bucket="Warm", builder=w["builder"], project=L["project"], type=L["type"], filed=L["entered_stage_on"] or "not on record",
        days=L["days since filed"], lots=L["lots"], market=L["market"], why=why_rough(L).replace(", owned by Mike", "") + (f"; last reply/meeting {w['lastd']}" if w["lastd"] else ""),
        last=(f"{w['lastd']} (reply or meeting; HubSpot does not say which)" if w["lastd"] else "see last_reply"), cid=w["cid"], owner="Michael Lipman",
        score=L["priority_score"], route=w["route"], phone=ok))
for r, route in rough:
    rows.append(dict(bucket="Rough", builder=r["builder"], project=r["project"], type=r["type"], filed=r["entered_stage_on"], days=r["days since filed"],
        lots=r["lots"], market=r["market"], why=why_rough(r), last=lastt(r), cid=r["hubspot_company_id"], owner=r["owner"] or "no owner",
        score=r["priority_score"], route=route, phone=True))
called = [x for x in rows if x["phone"]]
for i, x in enumerate(called, 1): x["n"] = i
with open(os.path.join(D, "mike-monday-plan.csv"), "w", newline="", encoding="utf-8") as f:
    w_ = csv.writer(f); w_.writerow(["order", "bucket", "builder", "project", "type", "filed", "days_since_filed", "lots", "market", "why_call_today", "last_contact", "loop_step", "hubspot_company_id", "current_owner", "priority_score", "routing"])
    for x in called: w_.writerow([x["n"], x["bucket"], x["builder"], x["project"], x["type"], x["filed"], x["days"], x["lots"], x["market"], x["why"], x["last"], "Day 1: call", x["cid"], x["owner"], x["score"], x["route"]])
with open(os.path.join(D, "mike-waiting-for-phone.csv"), "w", newline="", encoding="utf-8") as f:
    w_ = csv.writer(f); w_.writerow(["bucket", "builder", "lead_project", "priority_score", "hubspot_company_id", "routing", "reason"])
    for x in rows:
        if not x["phone"]: w_.writerow(["Warm", x["builder"], x["project"], x["score"], x["cid"], x["route"], "no contact with a phone on record"])
    for r, route, why in waiting: w_.writerow(["Rough", r["builder"], r["project"], r["priority_score"], r["hubspot_company_id"], route, why])
print("warm", sum(x["bucket"] == "Warm" for x in called), "rough", sum(x["bucket"] == "Rough" for x in called), "waiting", len(waiting) + sum(not x["phone"] for x in rows))
for x in called: print(x["n"], x["bucket"], x["builder"], x["score"], x["route"])
print("waiting:", [(r["builder"], why) for r, _, why in waiting])
