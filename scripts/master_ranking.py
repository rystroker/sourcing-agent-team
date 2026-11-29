#!/usr/bin/env python3 -I
"""The master ranking: every builder with a qualifying project, ranked each morning from filings
and project status alone (Ryan, 2026-11-29: "a master ranking created dynamically on a daily basis
as a function of new filings and statuses of projects builders are working on").

    python3 -I scripts/master_ranking.py --date 2026-11-30 [--run-dir runs/2026-11-30]
                                         [--prev-dir runs/2026-11-28] [--phones file.csv]

Reads, in the run folder: call-list.csv (one scored row per builder, from build_call_list.py) and
candidates.csv (every project row with its status, from prioritize.py). Reads the most recent
earlier run folder for yesterday's rank and yesterday's project statuses.

The rank is the approved urgency score (rules/prioritization.json priority_score: recency, stage
need, unfinanced, lots in play). Warm, phone and owner are columns, never inputs to the rank.
Order: builders with a dated filing inside the recency window by score; then filings older than the
window; then projects with no filing date on record.

Writes master-ranking.csv, master-ranking.md and master-events.csv to the run folder. Stdlib only.
"""
import argparse, csv, datetime as dt, glob, json, os, sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

NO_HOMES = "Lots planned or platted, no homes started"
GROUPS = [("in window", "Dated filing inside the recency window"),
          ("older filing", "Filing older than the recency window"),
          ("no filing date", "No filing date on record"),
          ("land, recent deed", "Land with no plan yet, latest deed inside the recency window"),
          ("land, older or undated", "Land with no plan yet, older deed or no deed date")]
SCORED_GROUPS = 3  # the first three are ranked by score; land (Ryan, 2026-11-29) is ordered by latest deed and carries no score
GROUP_OF = {"ranked": 0, "next up": 0, "stale filing": 1, "unverified stage": 2}


def rd(p):
    if not p or not os.path.exists(p):
        return []
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def fnum(s, default=0.0):
    try:
        return float(s)
    except (TypeError, ValueError):
        return default


def is_land(r):
    return (r.get("type") or "").startswith("Builder land")


def rkey(r):
    """Row key. Land rows have no site code, so their sheet key repeats; the parcel number tells them apart."""
    return f'L|{(r.get("parcel_apn") or "").strip()}|{r["builder"].strip()}' if is_land(r) else r["key"]


def on_ranking(r):
    return r.get("status") == "candidate" or is_land(r)


def group_of(row):
    return GROUP_OF.get((row.get("section") or "").strip(), 0)


def order(rows):
    """Master order: group, then score, then newest filing, then name."""
    def k(r):
        d = (r.get("entered_stage_on") or "").strip()
        d = d if len(d) == 10 and d[4] == "-" else "0000-00-00"
        inv = "".join(chr(255 - ord(c)) for c in d)  # newest first inside a string sort
        return (group_of(r), -fnum(r.get("priority_score")), inv, (r.get("builder") or "").lower())
    return sorted(rows, key=k)


def plain_status(r):
    if is_land(r):
        return "land, no plan yet"
    t = (r.get("type") or "").strip()
    t = {"Project (subdivided)": "plat recorded", "Project (plan filed)": "plan filed",
         "Builder land (not subdivided)": "land, not subdivided"}.get(t, t)
    s = (r.get("stage") or "").strip()
    s = {NO_HOMES: "no homes started", "Building homes": "building homes"}.get(s, s.lower())
    sub = (r.get("substage") or "").strip()
    return f"{t}, {s}" + (f" ({sub.lower()})" if sub and t == "plan filed" else "")


def classify(prev, cur):
    """Events between yesterday's and today's row for one project. Returns [(text, effect)]."""
    out = []
    pt, ps = prev["type"].strip(), prev["stage"].strip()
    ct, cs = cur["type"].strip(), cur["stage"].strip()
    if is_land(prev) and is_land(cur):
        pd, cd = (prev.get("entered_stage_on") or "").strip(), (cur.get("entered_stage_on") or "").strip()
        if pd != cd and cd:
            out.append((f"new deed on the parcel ({cd})" if pd else f"deed date now on record ({cd})", "moves up the land group"))
        return out
    if (pt, ps) != (ct, cs):
        if cs == NO_HOMES and ct == "Project (subdivided)" and pt != "Project (subdivided)":
            was = "plan" if pt == "Project (plan filed)" else "land"
            out.append((f"{was} → plat recorded", "up: clock resets, stage need at its highest"))
        elif cs == NO_HOMES and ct == "Project (plan filed)" and pt == "Builder land (not subdivided)":
            out.append(("land → plan filed", "up: enters as a filed plan"))
        elif cs == "Building homes" and ps == NO_HOMES:
            out.append(("homes started", "down: stage need drops"))
        elif cs in ("Sold out", "Built out (inactive 3+ yrs)"):
            out.append((cs.split(" (")[0].lower(), "leaves"))
        elif cs == "Stalled":
            out.append(("stalled", "leaves"))
        elif cs == NO_HOMES and ps in ("Stalled", "Built out (inactive 3+ yrs)"):
            out.append((f"active again (was {ps.lower()})", "up: back on the ranking"))
        else:
            out.append((f"status changed: {ps} → {cs}", "re-scored"))
    else:
        a, b = (prev.get("substage") or "").strip(), (cur.get("substage") or "").strip()
        if a != b and (a or b):
            out.append((f"plan step: {a or 'not on record'} → {b or 'not on record'}", "re-scored"))
        pd, cd = (prev.get("entered_stage_on") or "").strip(), (cur.get("entered_stage_on") or "").strip()
        if pd != cd:
            if not pd or pd.lower() == "not on record":
                out.append((f"filing date now on record ({cd})", "up: can be ranked by date"))
            else:
                out.append((f"stage date changed {pd} → {cd}", "re-scored"))
    hp0, hp1 = fnum(prev.get("homes_permitted"), None), fnum(cur.get("homes_permitted"), None)
    if hp0 is not None and hp1 is not None and hp1 > hp0 and not any("homes started" in e[0] for e in out):
        out.append((f"+{int(hp1 - hp0)} homes permitted", "down: less left to finance"))
    return out


def find_prev(run_dir, explicit):
    if explicit:
        return explicit
    here = os.path.basename(os.path.normpath(run_dir))
    days = sorted(d for d in glob.glob(os.path.join(os.path.dirname(os.path.normpath(run_dir)), "20??-??-??"))
                  if os.path.basename(d) < here and os.path.exists(os.path.join(d, "candidates.csv")))
    return days[-1] if days else None


def prev_ranks(prev_dir):
    """Yesterday's master rank per builder; falls back to ordering yesterday's call list."""
    if not prev_dir:
        return {}, "no earlier run"
    m = rd(os.path.join(prev_dir, "master-ranking.csv"))
    if m:
        return {r["builder"]: int(r["master_rank"]) for r in m}, os.path.join(prev_dir, "master-ranking.csv")
    c = rd(os.path.join(prev_dir, "call-list.csv"))
    if c and "priority_score" in c[0]:
        return {r["builder"]: i for i, r in enumerate(order(c), 1)}, os.path.join(prev_dir, "call-list.csv") + " (ordered the same way)"
    return {}, "no earlier ranking to compare"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--run-dir", default="")
    ap.add_argument("--prev-dir", default="")
    ap.add_argument("--phones", default="", help="CSV: hubspot_company_id,phone_on_record (yes/no)[,source]")
    ap.add_argument("--warm-list", default=os.path.join(ROOT, "research", "warm", "warm-ranked.csv"),
                    help="CSV with builder, hubspot_company_id, last_reply_or_meeting (reply or meeting on record)")
    ap.add_argument("--land-hubspot", default="", help="CSV like decisions-hubspot.csv for land-only builders (builder, hubspot_company_id, lifecycle_label, owner)")
    ap.add_argument("--rules", default=os.path.join(ROOT, "rules", "prioritization.json"))
    a = ap.parse_args()
    run_dir = a.run_dir or os.path.join(ROOT, "runs", a.date)
    rules = json.load(open(a.rules, encoding="utf-8"))
    weights = rules["priority_score"]["weights"]
    engaged = set(rules["hubspot"]["engaged_or_later"])
    labels = rules["hubspot"].get("lifecycle_labels", {})
    engaged_labels = {labels.get(k, k) for k in engaged}

    call = rd(os.path.join(run_dir, "call-list.csv"))
    cand = rd(os.path.join(run_dir, "candidates.csv"))
    if not call or not cand:
        sys.exit(f"need call-list.csv and candidates.csv in {run_dir}")
    prev_dir = find_prev(run_dir, a.prev_dir)
    pcand = rd(os.path.join(prev_dir, "candidates.csv")) if prev_dir else []
    pranks, prank_src = prev_ranks(prev_dir)
    phones = {r["hubspot_company_id"].strip(): r for r in rd(a.phones)} if a.phones else {}
    warm_rows = rd(a.warm_list)
    warm_by_id = {r["hubspot_company_id"].strip(): r for r in warm_rows if r.get("hubspot_company_id", "").strip()}
    warm_by_name = {r["builder"].strip(): r for r in warm_rows}

    # ---- events: yesterday's project rows against today's ----
    cur_by, prev_by = {rkey(r): r for r in cand}, {rkey(r): r for r in pcand}
    prev_metros = {r["metro"].strip() for r in pcand}
    events = []  # dicts
    if pcand:
        for k, c in cur_by.items():
            p = prev_by.get(k)
            if p is None:
                if c["metro"].strip() not in prev_metros:
                    continue  # a market added to the run, not a new filing
                if is_land(c):
                    events.append({"key": k, "builder": c["builder"], "project": c["project"], "event": "new land parcel",
                                   "effect": "enters the land group", "detail": plain_status(c)})
                elif c["status"] == "candidate":
                    events.append({"key": k, "builder": c["builder"], "project": c["project"], "event": "new filing",
                                   "effect": "up: enters the ranking", "detail": plain_status(c)})
                continue
            if not on_ranking(p) and not on_ranking(c):
                continue  # never on the ranking, still not
            for text, eff in classify(p, c):
                events.append({"key": k, "builder": c["builder"], "project": c["project"], "event": text, "effect": eff,
                               "detail": f"{plain_status(p)} → {plain_status(c)}"})
        for k, p in prev_by.items():
            if k not in cur_by and on_ranking(p) and p["metro"].strip() in {r["metro"].strip() for r in cand}:
                events.append({"key": k, "builder": p["builder"], "project": p["project"],
                               "event": "land parcel no longer on the sheet (sold, or now a plan or plat)" if is_land(p) else "no longer on the sheet",
                               "effect": "leaves", "detail": plain_status(p)})
    ev_by_builder = defaultdict(list)
    for e in events:
        ev_by_builder[e["builder"]].append(e)

    # ---- land: every parcel a builder owns with no plan or plat yet ----
    today = dt.date.fromisoformat(a.date)
    window_days = int(rules["priority_score"].get("recency_zero_days", 730))
    land_by = defaultdict(list)
    for c in cand:
        if is_land(c):
            land_by[c["builder"]].append(c)
    def land_summary(b):
        ps = land_by.get(b, [])
        tracts = sum(1 for c in ps if (c.get("tract_of_site") or "").strip())
        return len(ps), round(sum(fnum(c.get("acres")) for c in ps), 1), tracts
    land_hs = {r["builder"]: r for r in rd(a.land_hubspot or os.path.join(run_dir, "decisions-hubspot-land.csv"))}

    # ---- the ranking ----
    rows = order(call)
    out = []
    for i, r in enumerate(rows, 1):
        b = r["builder"]
        pr = pranks.get(b)
        if not pranks:
            move = ""
        elif pr is None:
            move = "new"
        else:
            move = "same" if pr == i else (f"up {pr - i}" if pr > i else f"down {i - pr}")
        evs = ev_by_builder.get(b, [])
        changed = "; ".join(f"{e['project']}: {e['event']}" for e in evs)
        if not changed:
            if not pcand:
                changed = "first ranking"
            elif pr is not None:
                changed = "no change on the sheet"
            elif (r.get("metro") or "").strip() not in prev_metros:
                changed = "market added to the run"
            else:
                changed = "newly on the ranking (loan screen, HubSpot or rule change; see decisions.csv)"
        hs = (r.get("HubSpot stage") or "").strip()
        flag = r.get("flag") or ""
        warm_basis = []
        if hs in engaged_labels:
            warm_basis.append(f"HubSpot lifecycle {hs}")
        if "deal" in flag.lower():
            warm_basis.append("a Builder Deal Pipeline record")
        cid = (r.get("hubspot_company_id") or "").strip()
        wl = warm_by_id.get(cid) or warm_by_name.get(b)
        if wl and (wl.get("last_reply_or_meeting") or "").strip():
            warm_basis.append(f"reply or meeting on record {wl['last_reply_or_meeting'].strip()} ({os.path.relpath(a.warm_list, ROOT)})")
        ph = phones.get(cid)
        phone = (ph["phone_on_record"].strip() if ph else ("no HubSpot company" if not cid else "not checked"))
        out.append({
            "master_rank": i, "previous_rank": pr if pr is not None else "", "move": move,
            "builder": b, "market": r.get("market", ""), "lead_project": r.get("project", ""),
            "status": plain_status({"type": {"plat recorded": "Project (subdivided)", "plan filed": "Project (plan filed)"}.get(r.get("type", ""), r.get("type", "")),
                                    "stage": r.get("stage", ""), "substage": r.get("substage", "")}),
            "filed": r.get("entered_stage_on", ""), "days_since_filed": r.get("days since filed", ""),
            "lots": r.get("lots", ""), "projects_in_play": r.get("projects in play", ""),
            "score": r.get("priority_score", ""), "recency": r.get("recency", ""), "stage_need": r.get("stage_need", ""),
            "unfinanced": r.get("unfinanced", ""), "lots_in_play": r.get("lots_in_play", ""),
            "what_changed": changed, "group": GROUPS[group_of(r)][0],
            "warm": "yes" if warm_basis else "no", "warm_basis": "; ".join(warm_basis),
            "owner": r.get("owner", ""), "phone_on_record": phone,
            "hubspot_company_id": cid, "flags": flag, "other_projects": r.get("other_projects", ""),
            "key": r.get("key", ""), "land_parcels": land_summary(b)[0] or "", "land_acres": land_summary(b)[1] or "",
        })

    # ---- land-only builders: two groups after the scored ones, ordered by latest deed, no score ----
    scored_b = {r["builder"] for r in out}
    land_only = []
    for b, ps in land_by.items():
        if b in scored_b:
            continue
        dated = sorted([c for c in ps if (c.get("entered_date_iso") or "").strip()], key=lambda c: c["entered_date_iso"], reverse=True)
        lead = dated[0] if dated else sorted(ps, key=lambda c: -fnum(c.get("acres")))[0]
        d = (lead.get("entered_date_iso") or "").strip()
        days = (today - dt.date.fromisoformat(d)).days if d else None
        land_only.append((3 if days is not None and days <= window_days else 4, d, b, lead, days))
    land_only.sort(key=lambda x: (x[0], "".join(chr(255 - ord(ch)) for ch in (x[1] or "0000-00-00")), x[2].lower()))
    for g, d, b, lead, days in land_only:
        i = len(out) + 1
        pr = pranks.get(b)
        move = "" if not pranks else ("new" if pr is None else ("same" if pr == i else (f"up {pr - i}" if pr > i else f"down {i - pr}")))
        evs = ev_by_builder.get(b, [])
        changed = "; ".join(f"{e['project']}: {e['event']}" for e in evs) or ("first ranking" if not pcand else ("no change on the sheet" if pr is not None else "newly on the ranking (land group)"))
        n, acres, tracts = land_summary(b)
        h = land_hs.get(b, {})
        cid = (h.get("hubspot_company_id") or "").strip()
        ph = phones.get(cid)
        out.append({
            "master_rank": i, "previous_rank": pr if pr is not None else "", "move": move,
            "builder": b, "market": f'{lead["metro"].strip()} / {lead["county"].strip()}', "lead_project": lead["project"],
            "status": "land, no plan yet", "filed": d or "not on record", "days_since_filed": "" if days is None else days,
            "lots": "", "projects_in_play": "", "score": "", "recency": "", "stage_need": "", "unfinanced": "", "lots_in_play": "",
            "what_changed": changed, "group": GROUPS[g][0], "warm": "not checked", "warm_basis": "",
            "owner": (h.get("owner") or "").strip(),
            "phone_on_record": ph["phone_on_record"].strip() if ph else ("not checked" if not h else ("no HubSpot company" if not cid else "not checked")),
            "hubspot_company_id": cid, "flags": (f"{tracts} parcel(s) are the parent tract of an existing site" if tracts else ""),
            "other_projects": "", "key": rkey(lead), "land_parcels": n, "land_acres": acres,
            "lifecycle": (h.get("lifecycle_label") or "").strip() or "not checked",
        })
    for r in out:
        r.setdefault("lifecycle", "")

    # ---- who left since yesterday ----
    today_b = {r["builder"] for r in out}
    left = []
    cand_by_builder = defaultdict(list)
    for c in cand:
        cand_by_builder[c["builder"]].append(c)
    for b, pr in sorted(pranks.items(), key=lambda x: x[1]):
        if b in today_b:
            continue
        evs = [e for e in ev_by_builder.get(b, []) if e["effect"].startswith("leaves") or e["effect"].startswith("down")]
        if evs:
            why = "; ".join(f"{e['project']}: {e['event']}" for e in evs)
        else:
            reasons = Counter(c["drop_reason"] or "still a candidate" for c in cand_by_builder.get(b, []))
            if not reasons:
                why = "not on today's sheet"
            elif "still a candidate" in reasons:
                why = "still has a qualifying project; removed after the sheet step (financed 75%+ or a HubSpot rule; see decisions.csv)"
            else:
                why = "no qualifying project today (" + ", ".join(f"{k} x{v}" for k, v in reasons.items()) + ")"
        left.append({"builder": b, "previous_rank": pr, "why": why})

    # ---- self-check ----
    problems = []
    if len({r["builder"] for r in out}) != len(out):
        problems.append("a builder appears twice")
    for g in range(SCORED_GROUPS):
        sc = [fnum(r["score"]) for r in out if r["group"] == GROUPS[g][0]]
        if sc != sorted(sc, reverse=True):
            problems.append(f"group '{GROUPS[g][0]}' is not in score order")
    for g in range(SCORED_GROUPS, len(GROUPS)):
        ds = [r["filed"] if r["filed"] != "not on record" else "" for r in out if r["group"] == GROUPS[g][0]]
        if [x for x in ds if x] != sorted([x for x in ds if x], reverse=True):
            problems.append(f"group '{GROUPS[g][0]}' is not in deed-date order")
        if any(r["score"] != "" for r in out if r["group"] == GROUPS[g][0]):
            problems.append(f"group '{GROUPS[g][0]}' carries a score")
    n_land = sum(len(v) for v in land_by.values())
    n_placed = sum(int(r["land_parcels"] or 0) for r in out)
    if n_land != n_placed:
        problems.append(f"land parcels not all accounted for: {n_land} on the sheet, {n_placed} placed")
    cand_builders = {c["builder"] for c in cand if on_ranking(c)}
    stray = [r["builder"] for r in out if r["builder"] not in cand_builders]
    if stray:
        problems.append(f"{len(stray)} ranked builders have no qualifying project in candidates.csv: {stray[:5]}")
    wsum = sum(v for v in weights.values())
    if abs(wsum - 1.0) > 0.005:
        problems.append(f"weights sum to {wsum}")

    # ---- write ----
    cols = list(out[0].keys())
    with open(os.path.join(run_dir, "master-ranking.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(out)
    with open(os.path.join(run_dir, "master-events.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["builder", "project", "event", "effect", "detail", "key"]); w.writeheader(); w.writerows(events)

    gcount = Counter(r["group"] for r in out)
    ecount = Counter(e["event"].split(" (")[0] if e["event"].startswith("filing date") else e["event"] for e in events)
    L = [f"# Master ranking, {a.date}", "",
         "Every builder with a qualifying project (10 to 70 lots, plan filed or plat recorded), ranked from filings and "
         "project status alone. Warm, phone and owner are columns, not inputs to the rank.", "",
         "## Check", ""]
    L.append("- " + ("Passed: one row per builder, scored groups in score order, land groups in deed order with no score, every land parcel placed, weights sum to 1."
                     if not problems else "FAILED: " + "; ".join(problems)))
    rel = lambda x: os.path.relpath(x, ROOT) if x and os.path.isabs(x.split(" (")[0]) else x
    psrc = rel(prank_src.split(" (")[0]) + (" (" + prank_src.split(" (", 1)[1] if " (" in prank_src else "") if os.path.isabs(prank_src.split(" (")[0]) else prank_src
    L.append(f"- Compared with: {psrc}; project statuses from {rel(os.path.join(prev_dir, 'candidates.csv')) if prev_dir else 'no earlier run'}.")
    L += ["", "## Counts", "", "| Group | Builders |", "|---|---|"]
    for g, desc in GROUPS:
        L.append(f"| {desc} | {gcount.get(g, 0)} |")
    L.append(f"| **All** | **{len(out)}** |")
    L += ["", f"Score = recency {weights['recency']} + stage need {weights['stage_need']} + unfinanced {weights['unfinanced']} "
              f"+ lots in play {weights['lots_in_play']} (`rules/prioritization.json`).", ""]
    L += ["## What changed since the last run", ""]
    if not pcand:
        L.append("First ranking: nothing to compare.")
    elif not events:
        L.append("No new filings and no status changes on the sheet. Rank moves come from aging, new loan-screen or "
                 "HubSpot results, a market added to the run, or a rule change.")
    else:
        L += ["| Event | Projects |", "|---|---|"] + [f"| {k} | {v} |" for k, v in ecount.most_common()]
        L += ["", "| Builder | Project | What changed | Effect on rank |", "|---|---|---|---|"]
        L += [f"| {e['builder']} | {e['project']} | {e['event']} | {e['effect']} |" for e in events[:60]]
        if len(events) > 60:
            L.append(f"\n{len(events) - 60} more in `master-events.csv`.")
    movers = [r for r in out if r["move"] not in ("", "same")]
    own = [r for r in movers if r["builder"] in ev_by_builder or r["move"] == "new"]
    L += ["", f"Rank moved on the builder's own change: {len(own)}. Shifted by others or by aging: {len(movers) - len(own)}. "
              f"Unchanged: {len(out) - len(movers)}. Left the ranking: {len(left)}.", ""]
    if left:
        L += ["| Left the ranking | Was # | Why |", "|---|---|---|"] + [f"| {x['builder']} | {x['previous_rank']} | {x['why']} |" for x in left] + [""]
    L += [f"Land with no plan yet: {n_land} parcels on the sheet; {sum(len(v) for b, v in land_by.items() if b in scored_b)} belong to builders in the scored groups, "
          f"{sum(len(v) for b, v in land_by.items() if b not in scored_b)} to {len(land_only)} land-only builders. Land carries no score and is not dealt to reps.", ""]
    L += ["## Top 40", "",
          "| # | Was | Builder | Market | Lead project | Status | Filed | Lots | Score | What changed | Warm | Phone | Owner |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in out[:40]:
        L.append(f"| {r['master_rank']} | {r['previous_rank'] or r['move']} | {r['builder']} | {r['market']} | {r['lead_project']} | {r['status']} | "
                 f"{r['filed']} | {r['lots']} | {r['score']} | {r['what_changed']} | {r['warm']} | {r['phone_on_record']} | {r['owner'] or 'none'} |")
    L += ["", f"Full list: `master-ranking.csv` ({len(out)} rows). Source: Keenan's sheet snapshot behind `candidates.csv`; "
              "HubSpot and Elementix columns as carried on `call-list.csv`."]
    with open(os.path.join(run_dir, "master-ranking.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")

    print(f"master ranking: {len(out)} builders ({', '.join(f'{gcount.get(g, 0)} {g}' for g, _ in GROUPS)}); "
          f"{len(events)} events; {len(movers)} moved; {len(left)} left; check: {'ok' if not problems else problems}")
    if problems:
        sys.exit(1)


if __name__ == "__main__":
    main()
