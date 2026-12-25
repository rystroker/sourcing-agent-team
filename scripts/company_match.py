#!/usr/bin/env python3 -I
"""HubSpot company match with a confidence, and the sales manager's pick below it (D-108; Ryan, 2026-12-23: "yes, the agent
picks when the confidence level its above 85%. Otherwise it gives the sales manager the functionality to choose between the
choices that it presents as the highest likely options"; then "no the sales manager makes a specific all for when matching to
HubSpot - the cutoff for bringing in the manager is 85%"; "build the match picker today, don't wait").

Who needs a match: every lead Ryan approved that is not in the Pool and has no HubSpot company yet, and every lead the
release run held as a possible duplicate ("Ryan: link or new"). Candidates: the company match pull
(runs/<d>/company-match.csv), the registry lookup (data/registry/hubspot-lookup.csv), the read-only HubSpot name search the
run saves to runs/<d>/company-candidates.csv (same columns), the ids a duplicate note names, and the company another gate row
of the same builder already carries. A candidate a person called "different" is removed.

Each candidate gets a score from 0 to 1, the sum of its signals (design-one-step-approval.md section 3), capped at 1:
  registry tie +0.60 (a person chose it, or said "same") · identity +0.40 (its domain is the builder's own website) ·
  exact name +0.35 · core name +0.20 · same state +0.30 · other state -0.40 · active rep owns it +0.15 ·
  activity in 12 months +0.10 · builder's name in its domain +0.25.
The agent links on its own only when the top score is above rules intake.hubspot_gate.company_match.auto_link_min (0.85)
AND an identity signal holds (registry tie or identity: name, state and activity alone cannot tell two same-named builders
apart; Stylecraft, calibration 2026-12-23). Everything else goes to the sales manager's pick: the top 3 candidates with their
facts, plus "Create new". The pick is the decision; nothing here writes to HubSpot.

    python3 -I scripts/company_match.py --date D              writes runs/D/company-picks.json (the Radar's "Pick the HubSpot company")
    python3 -I scripts/company_match.py --date D --apply F    records picks (F: the app db collection company_picks, as JSON)
                                                              and the agent's own links: data/registry/company-picks.csv (one
                                                              writer), a "chosen" row in hubspot-lookup.csv (the release run
                                                              links it) and same / different rows in dupe-verdicts.csv
    python3 -I scripts/company_match.py --test
Stdlib only; no connector call (the run does the read-only search and saves company-candidates.csv)."""
import argparse, collections, csv, datetime as dt, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
REG = os.path.join(ROOT, "data", "registry")
PICKS = os.path.join(REG, "company-picks.csv")
PICK_COLS = ["builder", "choice", "company_name", "score", "shown", "by", "at", "lead_ids"]
LOOK_COLS = ["builder", "company_id", "company_name", "domain", "owner_id", "created", "last_activity", "verdict", "checked_on", "source", "state"]
W = {"registry_tie": 0.60, "identity": 0.40, "exact_name": 0.35, "core_name": 0.20, "same_state": 0.30, "other_state": -0.40,
     "rep_owner": 0.15, "recent_activity": 0.10, "domain_names_builder": 0.25}
WHY = {"registry_tie": "a person chose this record before", "identity": "its website is the builder's own site",
       "exact_name": "same name", "core_name": "same core name (LLC, Homes, Inc. aside)", "same_state": "same state as the project",
       "other_state": "a different state from the project", "rep_owner": "owned by {owner}", "recent_activity": "activity in the last 12 months",
       "domain_names_builder": "the builder's name is in its web address"}
SUFFIX = re.compile(r"\b(llc|inc|co|corp|company|ltd|l l c|homes?|builders?|construction|group|the|of|texas|tx|nc|ga)\b")
STATES = {"north carolina": "NC", "texas": "TX", "georgia": "GA", "florida": "FL", "illinois": "IL", "south carolina": "SC", "tennessee": "TN"}
METRO_STATE = {"Atlanta": "GA", "Austin": "TX", "Charlotte": "NC", "Dallas": "TX", "Houston": "TX", "Raleigh": "NC", "Jacksonville": "FL"}
URL = "https://app.hubspot.com/contacts/20687613/record/0-2/{id}"


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", (s or "").replace("\r", "").lower())).strip()


def core(s):
    return re.sub(r"\s+", " ", SUFFIX.sub(" ", norm(s))).strip()


def st2(v):
    v = (v or "").strip()
    return STATES.get(v.lower(), v.upper()[:2] if len(v) == 2 else "")


def dom(url):
    m = re.match(r"^(?:https?://)?([^/?#]+)", (url or "").strip().lower())
    return re.sub(r"^www\.", "", m.group(1)) if m else ""


def rules():
    P = json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))
    return ((P.get("intake") or {}).get("hubspot_gate") or {}).get("company_match") or {"auto_link_min": 0.85, "require_identity": True}


def reps():
    try:
        import team as T
        return {str(r.get("owner_id")): (r.get("name") or r.get("tag") or "").split(" ")[0].title() for r in T.reps()}
    except Exception:
        return {"81820750": "Mike", "404745642": "Ben"}


def rd(p):
    return list(csv.DictReader(open(p, encoding="utf-8"))) if os.path.exists(p) else []


def newest(date, name):
    ps = sorted(p for p in glob.glob(os.path.join(ROOT, "runs", "*", name)) if p.split(os.sep)[-2] <= date)
    return ps[-1] if ps else ""


def signals(builder, c, bstate, web, ties, today, owners):
    """{signal: weight} for one candidate company c."""
    s = {}
    if (builder, c["company_id"]) in ties:
        s["registry_tie"] = W["registry_tie"]
    cd = dom(c.get("domain"))
    if cd and cd in web:
        s["identity"] = W["identity"]
    if norm(c.get("company_name")) == norm(builder):
        s["exact_name"] = W["exact_name"]
    elif core(c.get("company_name")) and core(c.get("company_name")) == core(builder):
        s["core_name"] = W["core_name"]
    cs = st2(c.get("state"))
    if bstate and cs:
        s["same_state" if cs == bstate else "other_state"] = W["same_state" if cs == bstate else "other_state"]
    if str(c.get("owner_id") or "") in owners:
        s["rep_owner"] = W["rep_owner"]
    la = (c.get("last_activity") or "")[:10]
    if la.count("-") == 2 and (today - dt.date.fromisoformat(la)).days <= 365:
        s["recent_activity"] = W["recent_activity"]
    bd = core(builder).replace(" ", "")
    if cd and bd and bd in cd.split(".")[0].replace("-", ""):
        s["domain_names_builder"] = W["domain_names_builder"]
    return s


def score(sg):
    return round(max(0.0, min(1.0, sum(sg.values()))), 2)


def decide(cands, R):
    """('auto', top) when the top candidate clears the bar with an identity signal, else ('pick', None)."""
    if not cands:
        return "none", None
    top = cands[0]
    ident = not R.get("require_identity", True) or any(k in top["signals"] for k in ("registry_tie", "identity"))
    if top["score"] > R.get("auto_link_min", 0.85) and ident and (len(cands) == 1 or cands[1]["score"] < top["score"]):
        return "auto", top
    return "pick", None


def population(date):
    """{builder: {"lead_ids": [...], "ids": {company ids named by a duplicate note or another gate row}, "state": "TX", "why": ...}}."""
    out = {}
    gp = os.path.join(ROOT, "runs", date, "gates.json")
    rows = json.load(open(gp, encoding="utf-8")).get("rows", []) if os.path.exists(gp) else []
    tp = newest(date, "radar-triage.json")
    did = lambda k: re.sub(r"[^A-Za-z0-9_.~:@+-]", "_", str(k))[:200]
    approved = {d.get("id") for d in (json.load(open(tp, encoding="utf-8")).get("docs", []) if tp else []) if d.get("decision") == "Approve"}
    by_builder = collections.defaultdict(set)
    for r in rows:
        if r.get("company_id"):
            by_builder[norm(r.get("builder"))].add(str(r["company_id"]))
    import registry as REGY
    look_state = {str(x.get("company_id")): st2(x.get("state")) or (x.get("state") or "") for x in rd(os.path.join(REG, "hubspot-lookup.csv")) if x.get("company_id")}
    # rule approvals count as approved (fixes.auto_pool, D-117): data/registry/auto-approvals.csv
    approved |= {did(r["id"]) for r in rd(os.path.join(REG, "auto-approvals.csv")) if r.get("id")}
    for r in rows:
        if did(r["id"]) in approved and (r.get("step") or "") in ("your approval", "Needs HubSpot"):
            b = r.get("builder") or ""
            bc = r.get("company_id") or REGY.best_company(name=b)
            st_ = METRO_STATE.get((r.get("metro") or "").split(" / ")[0], "")
            if bc and not (st_ and look_state.get(str(bc)) and look_state[str(bc)] != st_):
                continue   # the registry already holds one HubSpot company for this builder: no pick to make (TL Hardin,
                           # 2026-12-25: only its Lead was missing, yet it showed a pick card)
            if bc:   # linked, but to a record in another state (Stylecraft, 2026-12-25: a Texas project linked to a Florida
                     # record with no contacts, while the Texas record was marked wrong by the lookup): the sales manager picks
                e = out.setdefault(b, {"lead_ids": [], "ids": set(), "state": st_, "show_wrong": True,
                                       "why": f"the linked HubSpot company is in {look_state[str(bc)]}; the project is in {st_}"})
                e["lead_ids"].append(r["id"])
                e["ids"] |= {str(bc)}
                continue
            e = out.setdefault(b, {"lead_ids": [], "ids": set(), "state": METRO_STATE.get((r.get("metro") or "").split(" / ")[0], ""),
                                   "why": "approved; no HubSpot company linked yet"})
            e["lead_ids"].append(r["id"])
            e["ids"] |= by_builder.get(norm(b), set())
    lp = newest(date, "radar-loaded.json")
    for r in (json.load(open(lp, encoding="utf-8")).get("rows", []) if lp else []):
        if r.get("where") == "Needs HubSpot" and str(r.get("fix") or "").startswith(("Ryan", "Sales manager")):
            b = r.get("builder") or ""
            e = out.setdefault(b, {"lead_ids": [], "ids": set(), "state": METRO_STATE.get((r.get("metro") or "").split(" / ")[0], ""),
                                   "why": "the release run found a possible duplicate in HubSpot"})
            e["lead_ids"].append(r.get("id") or "")
            e["ids"] |= set(re.findall(r"(?<!contact )\b(\d{10,12})\b", r.get("why") or ""))   # a contact id is not a company
            w_ = re.sub(r"^.*?possible duplicate:\s*", "possible duplicate: ", r.get("why") or "")
            e["why"] = re.sub(r";\s*(?:Ryan|Sales manager)[^;]*$", "", w_).strip() or e["why"]   # the decision is the picker itself
            if not e["state"]:
                e["state"] = "NC" if "raleigh" in (r.get("id") or "").lower() or "Raleigh" in b else ""
    # the write ledger (2026-12-25: Homes by Dickerson, Cates Building, David Lindsey sat at Needs HubSpot with no card): a
    # company or contact create the release failed as a possible duplicate that names another company is the sales manager's
    # pick between that company and the linked one, even when the registry already links one (force_pick)
    last = {}
    for r in rd(os.path.join(ROOT, "data", "hubspot-writes.csv")):
        if (r.get("op") or "") in ("create_company", "create_contact") and (r.get("time_utc") or "")[:10] <= date:
            last[r.get("key")] = r
    gate_of = collections.defaultdict(list)
    for r in rows:
        if (r.get("step") or "") == "Needs HubSpot":
            gate_of[norm(r.get("builder"))].append(r)
    for r in last.values():
        note = r.get("note") or ""
        cids = set(re.findall(r"(?:company|not) (\d{10,12})\b", note))
        b = r.get("builder") or ""
        if r.get("status") != "failed" or "possible duplicate" not in note or not cids or not gate_of.get(norm(b)):
            continue
        g0 = gate_of[norm(b)][0]
        e = out.setdefault(b, {"lead_ids": [], "ids": set(), "state": METRO_STATE.get((g0.get("metro") or "").split(" / ")[0], ""), "why": ""})
        e["lead_ids"] += [g["id"] for g in gate_of[norm(b)]]
        e["ids"] |= cids | ({str(g0["company_id"])} if g0.get("company_id") else set())
        e["force_pick"] = True
        e.setdefault("holds", set()).update(re.findall(r"on company (\d{10,12})\b", note))
        if "shares" in note:
            e.setdefault("shares", set()).update(re.findall(r"\(company (\d{10,12})\)", note))
        e["why"] = ("this builder's contact is already in HubSpot on a different company record" if r.get("op") == "create_contact"
                    else "the release found a possible duplicate in HubSpot" + (": a contact on another company shares this builder's address" if "shares" in note else ""))
    return out


def build(date, today=None):
    today = today or dt.date.fromisoformat(date)
    R, owners = rules(), reps()
    pop = population(date)
    done = {norm(r["builder"]) for r in rd(PICKS)}
    info = collections.defaultdict(dict)   # company id -> best known facts
    rows = []
    cand_files = sorted(x for x in glob.glob(os.path.join(ROOT, "runs", "*", "company-candidates.csv")) if x.split(os.sep)[-2] <= date)
    for p in [newest(date, "company-match.csv"), os.path.join(REG, "hubspot-lookup.csv")] + cand_files:
        for r in rd(p) if p else []:
            if r.get("company_id"):
                info[r["company_id"]].update({k: v for k, v in r.items() if v and k != "builder"})
                rows.append(r)
    diff = {(r["builder"], r["company_id"]) for r in rd(os.path.join(REG, "dupe-verdicts.csv")) if r.get("verdict") == "different"}
    person_diff = set(diff)
    diff |= {(r["builder"], r["company_id"]) for r in rd(os.path.join(REG, "hubspot-lookup.csv")) if r.get("verdict") == "wrong"}
    ties = {(r["builder"], r["company_id"]) for r in rd(os.path.join(REG, "dupe-verdicts.csv")) if r.get("verdict") == "same"}
    ties |= {(r["builder"], r["company_id"]) for r in rd(os.path.join(REG, "hubspot-lookup.csv")) if r.get("verdict") == "chosen"}
    webs = collections.defaultdict(set)
    for r in rd(os.path.join(REG, "web-lookups.csv")):
        if r.get("site_found") == "yes" and r.get("url"):
            webs[norm(r["builder"])].add(dom(r["url"]))
    picks, auto = [], []
    for b, e in sorted(pop.items()):
        if norm(b) in done:
            continue
        ids = set(e["ids"]) | {r["company_id"] for r in rows if norm(r.get("builder")) == norm(b) or core(r.get("builder")) == core(b) and core(b)}
        cands = []
        for cid in ids:
            if (b, cid) in diff and not (e.get("show_wrong") and (b, cid) not in person_diff):
                continue   # a record a person called different is never shown; one only the lookup marked wrong is, on a state mismatch
            c = dict(info.get(cid) or {}, company_id=cid)
            c.setdefault("company_name", "HubSpot company " + cid)
            sg = signals(b, c, e["state"], webs.get(norm(b), set()), ties, today, owners)
            facts = [WHY[k].format(owner=owners.get(str(c.get("owner_id")), "a rep")) for k in sg]
            if cid in e.get("holds", ()):
                facts.insert(0, "this builder's contact is already on this record")
            if cid in e.get("shares", ()):
                facts.insert(0, "a contact on this record shares this builder's address")
            cands.append({"company_id": cid, "name": (c.get("company_name") or "").replace("\r", ""), "domain": c.get("domain", ""),
                          "state": st2(c.get("state")) or (c.get("state") or ""), "owner": owners.get(str(c.get("owner_id") or ""), "no rep" if not c.get("owner_id") else "other owner"),
                          "last_activity": (c.get("last_activity") or "")[:10], "score": score(sg), "signals": sorted(sg), "facts": facts,
                          "url": URL.format(id=cid)})
        cands.sort(key=lambda x: (-x["score"], x["name"]))
        how, top = decide(cands, R)
        if e.get("force_pick") and how == "auto":
            how = "pick"   # the release already failed on this builder's duplicate: a person picks, the agent does not link
        item = {"builder": b, "lead_ids": sorted(set(x for x in e["lead_ids"] if x)), "state": e["state"], "why": e["why"], "candidates": cands[:3]}
        if how == "auto":
            auto.append(dict(item, company_id=top["company_id"], score=top["score"]))
        elif how == "pick":
            picks.append(item)
    return {"date": date, "auto_link_min": R.get("auto_link_min", 0.85), "require_identity": R.get("require_identity", True),
            "picks": picks, "auto": auto, "built_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}


def apply(date, picks_file, res=None):
    """Records Ryan's picks (the app db collection company_picks) and the agent's own links. Returns lines."""
    res = res or build(date)
    shown = {x["builder"]: x for x in res["picks"] + res["auto"]}
    docs = json.load(open(picks_file, encoding="utf-8")) if picks_file and os.path.exists(picks_file) else []
    docs = docs.get("docs", docs) if isinstance(docs, dict) else docs
    have = {norm(r["builder"]) for r in rd(PICKS)}
    new_p, new_l, new_v, lines = [], [], [], []
    todo = [(d.get("builder"), str(d.get("choice") or ""), "Ryan (company pick, Signal Radar)", d.get("at") or "") for d in docs if d.get("builder") and d.get("choice")]
    todo += [(a["builder"], a["company_id"], f"agent (score {a['score']})", res["built_at"]) for a in res["auto"]]
    for b, choice, by, at in todo:
        if norm(b) in have:
            continue
        have.add(norm(b))
        x = shown.get(b) or {"candidates": [], "lead_ids": []}
        ids = [c["company_id"] for c in x["candidates"]]
        name = next((c["name"] for c in x["candidates"] if c["company_id"] == choice), "")
        sc = next((c["score"] for c in x["candidates"] if c["company_id"] == choice), "")
        new_p.append({"builder": b, "choice": choice, "company_name": name, "score": sc, "shown": ";".join(ids), "by": by, "at": at,
                      "lead_ids": ";".join(x.get("lead_ids", []))})
        if choice == "new":
            new_l.append({"builder": b, "verdict": "none", "checked_on": date, "source": f"not this team's match: create new ({by}, {at[:10]})"})
            new_v += [{"builder": b, "company_id": c, "verdict": "different", "by": by, "date": date, "note": "company pick: create new"} for c in ids]
            lines.append(f"{b}: create a new company ({by})")
        else:
            c = next((c for c in x["candidates"] if c["company_id"] == choice), {"company_id": choice})
            new_l.append({"builder": b, "company_id": choice, "company_name": c.get("name", ""), "domain": c.get("domain", ""), "verdict": "chosen",
                          "checked_on": date, "source": f"company pick ({by}, {at[:10]})", "state": c.get("state", "")})
            new_v.append({"builder": b, "company_id": choice, "verdict": "same", "by": by, "date": date, "note": "company pick"})
            new_v += [{"builder": b, "company_id": o, "verdict": "different", "by": by, "date": date, "note": "company pick: another record chosen"}
                      for o in ids if o != choice]
            lines.append(f"{b}: link {name or choice} ({by})")
    for path, cols, add in ((PICKS, PICK_COLS, new_p), (os.path.join(REG, "hubspot-lookup.csv"), LOOK_COLS, new_l),
                            (os.path.join(REG, "dupe-verdicts.csv"), ["builder", "company_id", "verdict", "by", "date", "note"], new_v)):
        if not add:
            continue
        fresh = not os.path.exists(path)
        with open(path, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
            if fresh:
                w.writeheader()
            w.writerows({k: r.get(k, "") for k in cols} for r in add)
    return lines


def test():
    ok = True
    def t(name, cond):
        nonlocal ok
        ok &= bool(cond)
        print(("PASS " if cond else "FAIL ") + name)
    today, owners = dt.date(2026, 12, 23), {"404745642": "Ben"}
    wr = {"company_id": "1", "company_name": "William Ryan Homes", "domain": "williamryanhomes.com", "state": "IL", "owner_id": "404745642", "last_activity": "2025-10-08"}
    sg = signals("William Ryan Homes Texas, Inc.", wr, "TX", set(), set(), today, owners)
    t("core name, other state, rep owner, name in domain", set(sg) == {"core_name", "other_state", "rep_owner", "domain_names_builder"})
    t("William Ryan (IL record, TX project) goes to the pick", decide([{"score": score(sg), "signals": sorted(sg)}], {"auto_link_min": 0.85}) == ("pick", None))
    sty = {"company_id": "2", "company_name": "Stylecraft", "state": "TX", "owner_id": "404745642", "last_activity": "2026-12-01"}
    s2 = signals("Stylecraft", sty, "TX", set(), set(), today, owners)
    t("Stylecraft: 0.9 on name, state, owner, activity but no identity -> pick", score(s2) > 0.85 and decide([{"score": score(s2), "signals": sorted(s2)}], {"auto_link_min": 0.85}) == ("pick", None))
    s3 = signals("Grand Homes", {"company_id": "3", "company_name": "Grand Homes\r", "domain": "grandhomes.com", "state": "TX"}, "TX", {"grandhomes.com"}, set(), today, owners)
    t("identity + name + state -> auto", decide([{"score": score(s3), "signals": sorted(s3)}], {"auto_link_min": 0.85})[0] == "auto")
    t("a tie between two top candidates is never auto", decide([{"score": 1.0, "signals": ["identity"]}, {"score": 1.0, "signals": []}], {"auto_link_min": 0.85}) == ("pick", None))
    t("North Carolina -> NC; IL stays IL", st2("North Carolina") == "NC" and st2("IL") == "IL")
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--apply", nargs="?", const="", default=None, help="record picks (app db company_picks as JSON) and the agent's own links")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        sys.exit(0 if test() else 1)
    res = build(a.date)
    if a.apply is not None:
        for x in apply(a.date, a.apply, res):
            print("  recorded:", x)
        res = build(a.date)
    out = os.path.join(ROOT, "runs", a.date, "company-picks.json")
    json.dump(res, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"company match {a.date}: {len(res['picks'])} for the sales manager's pick (top score at or under {res['auto_link_min']}, or no identity signal), "
          f"{len(res['auto'])} the agent links -> runs/{a.date}/company-picks.json")
    for x in res["picks"]:
        print(f"  PICK {x['builder']}: " + "; ".join(f"{c['name']} {c['score']}" for c in x["candidates"]) + " · or create new")


if __name__ == "__main__":
    main()
