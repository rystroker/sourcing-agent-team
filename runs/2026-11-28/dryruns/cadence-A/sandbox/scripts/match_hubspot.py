#!/usr/bin/env python3 -I
"""Judgment call (a), scripted part: match each candidate builder to a HubSpot company by name.

    python3 -I scripts/match_hubspot.py --date 2026-11-27 [--companies data/hubspot/companies-<date>.csv]
                                        [--deals data/hubspot/builder-deals-<date>.csv] [--all-tiers]

Reads runs/<date>/candidates.csv (builder-best rows in sections ranked / unverified stage),
the HubSpot company and builder-deal dumps, the rules file and data/decisions-cache.json.
Writes runs/<date>/decisions-hubspot.csv: one row per builder with decision match / no match /
unsure and a confidence from rules.hubspot.name_match. Rows below min confidence are printed
for the agent to adjudicate (edit decision/confidence/hubspot_company_id in the CSV, add
"adjudicated by agent" to reason), or better run scripts/adjudicate_hubspot.py, which fills the company
fields and the drop from the dumps and sets adjudicated=yes. A row with adjudicated=yes survives a re-run
of this script. All tiers are matched by default (script fix 2026-11-28; --tier123-only restores the old
default; --all-tiers is accepted and does nothing).
No HubSpot calls here; stdlib only.
"""
import argparse, csv, datetime as dt, glob, json, os, re, sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
import jev_decide  # typed hubspot_match decisions for the below-floor rows (rules/decisions.json)

JEV_TO_DECISION = {"match": "match", "no_match": "no match", "unsure": "unsure"}

def norm(s, rules):
    s = s.lower().replace("&", " and ")
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    toks = s.split()
    suf = set(rules["strip_suffixes"])
    while toks and toks[-1] in suf:
        toks.pop()
    return " ".join(toks)

def core(s, rules):
    g = set(rules["generic_words"])
    return " ".join(t for t in norm(s, rules).split() if t not in g)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--companies", default="")
    ap.add_argument("--deals", default="")
    ap.add_argument("--all-tiers", action="store_true", help="no-op: all tiers are the default")
    ap.add_argument("--tier123-only", action="store_true", help="match tiers 1-3 only (the pre-2026-11-28 default)")
    ap.add_argument("--rules", default=os.path.join(ROOT, "rules", "prioritization.json"))
    ap.add_argument("--no-jev", action="store_true", help="skip the Jev pass; every below-floor row goes to the agent")
    ap.add_argument("--no-cache", action="store_true", help="ignore the agent's earlier adjudications in data/decisions-cache.json and re-match every row")
    a = ap.parse_args()
    rules = json.load(open(a.rules, encoding="utf-8"))
    hs = rules["hubspot"]; nm = hs["name_match"]

    comp_path = a.companies or sorted(glob.glob(os.path.join(ROOT, "data", "hubspot", "companies-*.csv")))[-1]
    deal_path = a.deals or (sorted(glob.glob(os.path.join(ROOT, "data", "hubspot", "builder-deals-*.csv"))) or [""])[-1]
    companies = list(csv.DictReader(open(comp_path, newline="", encoding="utf-8")))
    deals = list(csv.DictReader(open(deal_path, newline="", encoding="utf-8"))) if deal_path else []
    open_deals = defaultdict(list)
    for d in deals:
        if d["dealstage"] not in hs["closed_deal_stages"] and d.get("company_id"):
            open_deals[d["company_id"]].append(f'{d["dealname"]} (stage {d["dealstage"]})')

    by_norm = defaultdict(list); by_core = defaultdict(list)
    for c in companies:
        n = norm(c["name"], nm); by_norm[n].append(c)
        k = core(c["name"], nm)
        if k: by_core[k].append(c)

    cache_path = os.path.join(ROOT, "data", "decisions-cache.json")
    cache = {} if a.no_cache else (json.load(open(cache_path, encoding="utf-8")) if os.path.exists(cache_path) else {})

    cands = list(csv.DictReader(open(os.path.join(ROOT, "runs", a.date, "candidates.csv"), newline="", encoding="utf-8")))
    rows = [x for x in cands if x["is_builder_best"] == "1" and x["section"] in ("ranked", "unverified stage")
            and (not a.tier123_only or x["tier"] in ("1", "2", "3"))]

    out, unsure, cached = [], [], 0
    for x in rows:
        b = x["builder"].strip()
        c = cache.get(b, {}).get("hubspot")
        if c:
            rec = dict(c); rec["key"] = x["key"]; rec["builder"] = b; rec["reason"] = c["reason"] + " [from cache]"
            out.append(rec); cached += 1; continue
        n = norm(b, nm); ne = norm(x["builder_entity"], nm)
        decision, conf, hit, how = "no match", nm["no_candidate"], None, "no HubSpot company with this name or entity name"
        if by_norm.get(n):
            hit, decision, conf, how = by_norm[n][0], "match", nm["exact_normalized"], "company name equals builder name"
            if len(by_norm[n]) > 1: conf, how = 0.75, f"{len(by_norm[n])} HubSpot companies share this name"
        elif ne and by_norm.get(ne):
            hit, decision, conf, how = by_norm[ne][0], "match", nm["entity_name_exact"], "company name equals builder_entity"
        else:
            k = core(b, nm); ke = core(x["builder_entity"], nm)
            cands_k = by_core.get(k, []) if k else []
            if not cands_k and ke: cands_k = by_core.get(ke, [])
            if cands_k:
                hit, decision, conf = cands_k[0], "unsure", nm["core_words_equal"]
                how = "same core words as " + " / ".join(" ".join(c["name"].split()) for c in cands_k[:3])
            else:
                # one contains the other on core words (3+ chars)
                kt = set(k.split()) if k else set()
                if kt and any(len(t) >= 4 for t in kt):
                    sub = [c for kk, cs in by_core.items() for c in cs
                           if (kt <= set(kk.split()) or set(kk.split()) <= kt) and any(len(t) >= 4 for t in (kt & set(kk.split())))][:3]
                    if sub:
                        hit, decision, conf = sub[0], "unsure", nm["one_contains_other"]
                        how = "name overlaps " + " / ".join(" ".join(c["name"].split()) for c in sub)
        stage = hit["lifecyclestage"] if hit else ""
        drop = ""
        if hit and decision == "match":
            if stage in hs["engaged_or_later"]: drop = "hubspot_engaged_or_later"
            elif open_deals.get(hit["hs_object_id"]): drop = "hubspot_open_deal"
        rec = {
            "key": x["key"], "builder": b, "tier": x["tier"],
            "hubspot_company_id": hit["hs_object_id"] if hit else "",
            "hubspot_name": " ".join(hit["name"].split()) if hit else "",
            "lifecyclestage": stage, "lifecycle_label": hs["lifecycle_labels"].get(stage, stage) if stage else "",
            "owner": hs["owners"].get(hit["hubspot_owner_id"], hit["hubspot_owner_id"]) if hit else "",
            "notes_last_contacted": hit.get("notes_last_contacted", "") if hit else "",
            "open_deals": " | ".join(open_deals.get(hit["hs_object_id"], [])) if hit else "",
            "decision": decision, "confidence": conf, "drop": drop, "reason": how,
            "source": f"HubSpot, checked {a.date}",
            "_x": x, "_hit": hit,  # for the Jev pass; not written (extrasaction=ignore)
        }
        out.append(rec)
        if conf < hs["match_min_confidence"]: unsure.append(rec)

    # Judgment call (a), typed: every below-floor row WITH a candidate goes to Jev first. Only what
    # Jev escalates (or says is unsure) is left for the agent to adjudicate. Rows with no candidate
    # at all have nothing to compare and go straight to the agent.
    residual, rejected, jev_outs = [], [], []
    for r in unsure:
        x, hit = r.pop("_x"), r.pop("_hit")
        if a.no_jev or not hit:
            residual.append(r); continue
        state = {"builder": {"name": r["builder"], "entity": x.get("builder_entity", ""), "metro": x.get("metro", ""),
                             "county": x.get("county", ""), "project": x.get("project", "")},
                 "candidate": {"name": r["hubspot_name"], "domain": hit.get("domain", ""), "city": hit.get("city", ""),
                               "state": hit.get("state", ""), "lifecycle": r["lifecycle_label"], "owner": r["owner"]},
                 "name_rule": r["reason"]}
        j = jev_decide.decide("hubspot_match", f"{r['key']}|{r['hubspot_company_id']}", state, date=a.date,
                              agent="builder-prioritization")
        jev_outs.append(j)
        tag = f"Jev {j['choice']} p={j['p_choice']}"
        if j["act"]:
            r["decision"] = JEV_TO_DECISION.get(j["choice"], "unsure")
            r["confidence"] = j["p_choice"]
            r["reason"] = f"{r['reason']}; {tag}"
            r["drop"] = ""
            if r["decision"] == "match":
                if r["lifecyclestage"] in hs["engaged_or_later"]: r["drop"] = "hubspot_engaged_or_later"
                elif r["open_deals"]: r["drop"] = "hubspot_open_deal"
            if r["decision"] == "unsure":
                residual.append(r)
            elif r["decision"] == "no match":
                # Jev rejected the name rule's candidate, not the builder: HubSpot may hold it under
                # another name (seen 2026-11-27: the right company was two words off). The agent still searches.
                r["reason"] += " (candidate rejected; search HubSpot by other names before accepting no match)"
                rejected.append(r)
        else:
            r["reason"] = f"{r['reason']}; {tag} " + ("(shadow, not applied)" if j["mode"] == "shadow" else "below gate" if not j["dry_run"] else "(dry run)")
            residual.append(r)
    for r in out:
        r.pop("_x", None); r.pop("_hit", None)
    unsure = residual

    outp = os.path.join(ROOT, "runs", a.date, "decisions-hubspot.csv")
    cols = ["key","builder","tier","hubspot_company_id","hubspot_name","lifecyclestage","lifecycle_label","owner",
            "notes_last_contacted","open_deals","decision","confidence","drop","reason","source","adjudicated"]
    # hand-checked rows (adjudicated=yes) in an earlier version of this file are kept as they are
    kept = 0
    if os.path.exists(outp):
        old_adj = {r["builder"]: r for r in csv.DictReader(open(outp, newline="", encoding="utf-8")) if (r.get("adjudicated") or "").strip().lower() == "yes"}
        for i, r in enumerate(out):
            if r["builder"] in old_adj: out[i] = dict(old_adj[r["builder"]], key=r["key"]); kept += 1
        unsure = [r for r in unsure if r["builder"] not in old_adj]
        rejected = [r for r in rejected if r["builder"] not in old_adj]
    with open(outp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(out)
    print(f"companies: {len(companies)} from {os.path.relpath(comp_path, ROOT)}; builder deals: {len(deals)}; open-deal companies: {len(open_deals)}")
    print(f"builders checked: {len(out)} (cached {cached}); match {sum(1 for r in out if r['decision']=='match')}, "
          f"no match {sum(1 for r in out if r['decision']=='no match')}, unsure {sum(1 for r in out if r['decision']=='unsure')}; "
          f"drops: {sum(1 for r in out if r['drop'])}; adjudicated rows kept: {kept}")
    if jev_outs:
        settled = sum(1 for j in jev_outs if j["act"] and j["choice"] != "unsure")
        print(f"Jev pass: {len(jev_outs)} below-floor rows sent, {settled} settled, {len(jev_outs) - settled} left for the agent")
        print(jev_decide.summary(jev_outs), file=sys.stderr)
    if unsure:
        print(f"\n{len(unsure)} still below {hs['match_min_confidence']} confidence after the Jev pass, for the agent to adjudicate (edit {os.path.relpath(outp, ROOT)}):")
        for r in unsure:
            print(f"  [{r['confidence']}] {r['builder']}  ->  {r['hubspot_name']} (id {r['hubspot_company_id']}, {r['lifecycle_label']}): {r['reason']}")
    if rejected:
        print(f"\n{len(rejected)} candidate(s) rejected by Jev: 'no match' stands only after ONE search_crm_objects on COMPANY by another name finds nothing (then add 'adjudicated by agent: searched <terms>' to reason):")
        for r in rejected:
            print(f"  [{r['confidence']}] {r['builder']}  -/->  {r['hubspot_name']} (id {r['hubspot_company_id']})")
    print(f"wrote {os.path.relpath(outp, ROOT)}")

if __name__ == "__main__":
    main()
