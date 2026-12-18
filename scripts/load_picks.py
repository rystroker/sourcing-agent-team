#!/usr/bin/env python3 -I
"""Load the board's shared picks into each rep's Rough, on Ryan's word (Ryan, 2026-12-03: "B, build the shared picks").
Stdlib only, no model, no HubSpot call.

    python3 -I scripts/load_picks.py --date 2026-12-03 --picks runs/2026-12-03/launch/picks.json            # dry run
    python3 -I scripts/load_picks.py --date 2026-12-03 --picks runs/2026-12-03/launch/picks.json --apply --quote "Ryan's words"

--picks is the board's db collection "picks" (one collection that outlives the morning republish), read with ArtifactData list and saved as JSON: a list of
{"builder", "pick"} (extra fields ignored; a {"documents": [...]} or {"docs": [...]} wrapper is accepted, with each
document's fields at the top or under "data").
  * Ben / Mike: the builder takes an open slot in that rep's Rough (moved if it sits in the other rep's), with the
    project the refill would give it (rough.load_candidates: the call list row, in-window project attached).
  * Pass, or a pick cleared to "": a builder now in a Rough leaves it (listed under the rep's "removed", not an exit).
  * A builder with no pick document: unchanged.
Edits runs/<date>/rough-state.json in place (same day's state) and rewrites rough-status.md and cadence-arms.csv.
Then rebuild the call sheets and the board (the /daily skill's 1a, 1a2, 1b, with the HubSpot pulls first).
"""
import argparse, csv, json, os, sys
from datetime import date, datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rough as R

TAG = {"Ben": "ben", "Mike": "mike"}


def _et_day(t):
    """The US Eastern date of an ISO time ("" when empty; a bare date or unparseable text is kept as its first 10 chars)."""
    t = str(t or "").strip()
    if not t:
        return ""
    try:
        from zoneinfo import ZoneInfo
        x = datetime.fromisoformat(t.replace("Z", "+00:00"))
        return x.astimezone(ZoneInfo("America/New_York")).date().isoformat() if x.tzinfo else x.date().isoformat()
    except Exception:
        return t[:10]


def read_picks(path, released_only=False, today=""):
    """{builder: pick}. released_only (Ryan, 2026-12-07: picks are released from the board before they reach the Call
    Sheets): only Ben / Mike picks carrying released_at and no loaded_at; Pass and cleared picks are left alone."""
    raw = json.load(open(path, encoding="utf-8"))
    if isinstance(raw, dict):
        raw = raw.get("documents") or raw.get("docs") or raw.get("items") or list(raw.values())
    out = {}
    for d in raw:
        d = d.get("data", d) if isinstance(d, dict) else {}
        b, p = d.get("builder"), d.get("pick")
        # Ryan, 2026-12-11 (mid-day rebuild): rough.py rebuilds today from yesterday's record, so a pick loaded earlier today
        # loads again (a builder already in the Rough is left alone); "skipped …" / "removed …" marks stay out
        la = _et_day(d.get("loaded_at"))   # US Eastern day: a 7 pm ET load is "today", not tomorrow's UTC date
        if released_only and not (p in ("Ben", "Mike") and d.get("released_at") and (not la or (today and la == today))):
            continue
        if isinstance(b, str) and p in ("Ben", "Mike", "Pass", ""):
            out[b] = p
    return out


def write_mirrors(st, run, today):
    R.write_status(os.path.join(run, "rough-status.md"), st, today)
    arms = [{"date_assigned": s.get("entered") or st["date"], "rep": R.sb.REPS[t][0] if t in R.sb.REPS else t,
             "position_in_hand": s.get("slot"), "builder": s["builder"], "project": s.get("project", ""),
             "hubspot_company_id": s.get("company_id") or "not in HubSpot", "arm": s.get("arm", ""),
             "refill": "yes" if s.get("refill") else "no", "source": "rough-state.json (rough.py)"}
            for t in st["reps"] for s in st["reps"][t]["slots"] if s.get("status") == "filled"]
    with open(os.path.join(run, "cadence-arms.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(arms[0])); w.writeheader(); w.writerows(arms)


def doc_id(builder):
    """The board's picks document id (make_launch_sheets.py did()): every character outside [A-Za-z0-9_-] becomes "_"."""
    import re
    return re.sub(r"[^A-Za-z0-9_-]", "_", builder)[:140]


def suggest_writes(suggested, live, at):
    """Ryan, 2026-12-10 ("A: Pool suggests"): the refill's picks go to the board's Pick column as suggestions and wait for his
    release. suggested = [{builder, pick}]; live = {doc_id: (version, fields)} from the picks collection. A builder whose
    document already holds a pick (Ryan's, released or not, or Pass) is left alone; a document with no pick is updated
    (pinned to its version); a builder with no document gets one. Returns ArtifactData batch entries."""
    out = []
    for x in suggested:
        did = doc_id(x["builder"])
        data = {"builder": x["builder"], "pick": x["pick"], "by": "claude-suggested", "suggested_at": at,
                "why": x.get("why", "")}
        if did in live:
            ver, f = live[did]
            if f.get("pick") not in (None, "") or f.get("released_at"):
                continue
            out.append({"op": "update", "collection": "picks", "doc_id": did, "data": data, "if_version": ver})
        else:
            out.append({"op": "set", "collection": "picks", "doc_id": did, "data": data})
    return out


def _test_suggest():
    live = {"Ryan_s": (3, {"builder": "Ryan's", "pick": "Mike", "released_at": "x"}), "Empty_Co": (2, {"builder": "Empty Co"}),
            "Passed": (1, {"builder": "Passed", "pick": "Pass"})}
    w = suggest_writes([{"builder": "Ryan's", "pick": "Ben"}, {"builder": "Empty Co", "pick": "Ben"},
                        {"builder": "Passed", "pick": "Mike"}, {"builder": "New & Co", "pick": "Mike"}], live, "t")
    assert [(e["op"], e["doc_id"]) for e in w] == [("update", "Empty_Co"), ("set", "New___Co")], w
    assert w[0]["if_version"] == 2 and w[0]["data"]["by"] == "claude-suggested"
    print("load_picks suggest self-test: PASS (Ryan's picks, released picks and Pass untouched)")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", required=True)
    ap.add_argument("--picks", required=True)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--released-only", action="store_true", help="load only picks Ryan released on the board (released_at set, not yet loaded)")
    ap.add_argument("--quote", default="", help="Ryan's exact words approving the load (required with --apply)")
    ap.add_argument("--suggest", metavar="OUT", help="write the refill's suggestions (rough-state 'suggested') as an ArtifactData "
                    "batch file for the board's picks collection; --picks is the live collection (list with out_dir, or a JSON list)")
    ap.add_argument("--test", action="store_true")
    if "--test" in sys.argv:
        _test_suggest()
        # the arm is set once per entry (rough.entry_arm); no writer recounts it from entry_seq parity
        src = open(os.path.abspath(__file__), encoding="utf-8").read()
        assert "entry_seq\"] % 2" not in src, "load_picks.py sets an arm from entry_seq parity: use rough.entry_arm"
        return R.test_arm_kept()
    a = ap.parse_args()
    if a.suggest:
        st = R.F.rough_state(a.date)
        sug = [x for t in st["reps"] for x in st["reps"][t].get("suggested", [])]
        live = {}
        if os.path.isdir(a.picks):
            for fn in os.listdir(a.picks):
                if fn.endswith(".json"):
                    live[fn[:-5]] = (None, json.load(open(os.path.join(a.picks, fn), encoding="utf-8")))
        else:
            raw = json.load(open(a.picks, encoding="utf-8"))
            for d in (raw if isinstance(raw, list) else raw.get("documents") or raw.get("docs") or []):
                live[d.get("doc_id") or doc_id(d.get("builder", ""))] = (d.get("version"), d.get("data", d))
        vers = {}
        vp = a.picks.rstrip("/") + ".versions.json"
        if os.path.exists(vp):
            vers = json.load(open(vp, encoding="utf-8"))
        live = {k: (vers.get(k, v[0]), v[1]) for k, v in live.items()}
        w = suggest_writes(sug, live, datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
        missing = [e["doc_id"] for e in w if e["op"] == "update" and not e.get("if_version")]
        if missing:
            sys.exit("no version for " + ", ".join(missing) + f": write {vp} as {{doc_id: version}} from the list result")
        json.dump(w, open(a.suggest, "w", encoding="utf-8"), indent=1)
        print(f"{len(w)} suggestion(s) to write ({len(sug)} from the refill; picks already set are left alone): {a.suggest}")
        return 0
    if a.apply and not a.quote.strip():
        sys.exit("--apply needs --quote with Ryan's words")
    today = date.fromisoformat(a.date)
    run = os.path.join(ROOT, "runs", a.date)
    st = R.F.rough_state(a.date)   # today's view, through facts.py (systems plan step 6)
    picks = read_picks(a.picks, a.released_only, a.date)
    _raw = json.load(open(a.picks, encoding="utf-8"))
    _raw = _raw.get("docs", _raw) if isinstance(_raw, dict) else _raw
    LOADED = {(d.get("data", d) or {}).get("builder"): (d.get("data", d) or {}).get("loaded_at") for d in _raw if isinstance(d, dict)}
    RULE_ENGAGED = ('Any company lifecycle stage that is engaged or further along does not qualify for the "loop" or the Rough. '
                    '... Remove them and put them in a new bucket called "My Projects"')
    where = {s["builder"]: (t, s) for t, rep in st["reps"].items() for s in rep["slots"] if s.get("status") == "filled"}
    cands = {R.norm(c["builder"]): c for c in R.load_candidates(os.path.join(run, "call-list.csv"), None, today)}
    # One door: a pick loads only what the gate engine offers (pool.json); nothing passes around the gates.
    # One door (2026-12-16 plan, agreed by the System Engineer and the GTM Strategist): a pick loads only a project the gate
    # engine offers (runs/<d>/pool.json offer=yes), with that row's project and company. No pool.json = nothing loads.
    import pool as _POOL
    _PR = _POOL.load(a.date)
    _PB = _POOL.by_builder(_PR)
    _AT = {}
    for d in (_raw if isinstance(_raw, list) else []):
        d = d.get("data", d) if isinstance(d, dict) else {}
        if d.get("builder"):
            _AT[d["builder"]] = str(d.get("at") or "")
    exact = {}   # Ryan, 2026-12-16 (D-040 pilot): the pick names the board row's builder spelling; two rows of one builder
    for r in csv.DictReader(open(os.path.join(run, "call-list.csv"), encoding="utf-8")):   # (Pinnacle: Bluffton Park,
        cands.setdefault(R.norm(r["builder"]), R.candidate_from_call_list(r))                # Providence Road) load the row
        exact.setdefault(r["builder"], R.candidate_from_call_list(r))                       # Ryan picked, not the first one
    plan, problems = [], []
    # CLAUDE.md: "Engaged or later never enters the Rough" (Ryan, 2026-12-07: the 20 released picks). A builder in either
    # rep's My Engaged Builders, or at HubSpot lifecycle Engaged / Pipeline / Customer (launch/picks-lifecycle.json, a
    # read-only pull), is skipped and listed; it already lives under My Engaged Builders or with its HubSpot owner.
    import rough_kpi as RK
    engaged = {m["builder"]: t for t, ms in (RK.my_projects(run, today) or {}).items() for m in ms}
    lp = os.path.join(run, "launch", "picks-lifecycle.json")
    life = json.load(open(lp, encoding="utf-8")).get("builders", {}) if os.path.exists(lp) else {}
    # 2026-12-14: picks-lifecycle.json was written once (2026-12-07) and never again, so the Disqualified guard below passed
    # silently (Raleigh Custom Homes loaded). Fall back to the day's HubSpot company match (decisions-hubspot.csv, a daily pull).
    dh = os.path.join(run, "decisions-hubspot.csv")
    if os.path.exists(dh):
        for r in csv.DictReader(open(dh, encoding="utf-8")):
            if r.get("builder") and r.get("lifecyclestage") and r.get("builder") not in life:
                life[r["builder"]] = [r["lifecyclestage"], r.get("lifecycle_label", "")]
    elif not life:
        print(f"WARNING: no HubSpot lifecycle for the picks ({lp} and {dh} missing): the Disqualified guard cannot run")
    LATE = {"salesqualifiedlead": "Engaged", "opportunity": "Pipeline", "customer": "Customer"}
    skipped = []
    for b in list(picks):
        lc = (life.get(b) or ["", ""])[0]
        # Ryan, 2026-12-09: Engaged needs the prospect's effort, so HubSpot "Engaged" alone no longer blocks a pick (My Engaged
        # Builders already requires an effort); Pipeline / Customer still do.
        # Ryan, 2026-12-14: "If a project Is released to the allocation pool, and they are already egnaged, they go directly to
        # the My Engaged Builders Section for the Rep that owns It. If they are engaged, but show no ownership, they still go
        # the Rough". Only a builder owned by a rep and engaged (that rep's My Engaged Builders) is kept out; a HubSpot stage
        # alone (Engaged, Pipeline, Customer) with no rep owner no longer blocks the load.
        if picks[b] in TAG and b in engaged:
            why = f"in {engaged[b].title()}'s My Engaged Builders"
            skipped.append((b, picks[b], why)); problems.append(f"{b}: picked for {picks[b]}, not added: Engaged or later ({why})")
            # Ryan, 2026-12-11 (JSJ Builders): a pick loaded earlier today that a later pull shows engaged left the Rough today.
            # rough.py rebuilt today without it, so close its entry in the record (Ryan's standing rule, 2026-12-04)
            if a.apply and str(LOADED.get(b) or "").startswith(a.date):
                _c = cands.get(R.norm(b)) or {}
                st["reps"][TAG[picks[b]]].setdefault("removed", []).append({
                    "builder": _c.get("builder") or b, "company_id": _c.get("company_id"), "slot": None, "entered": a.date,
                    "touches": 0, "removed_on": a.date, "by": "Ryan Stroker",
                    "quote": RULE_ENGAGED, "why": f"engaged at entry ({why}; seen in a later pull the same day)", "to": "My Projects"})
                plan.append(f"close   {b}: loaded earlier today, engaged ({why}); moves to My Engaged Builders")
            del picks[b]
        elif picks[b] in TAG and lc == "164524984":
            # Ryan, 2026-12-14 (replaces 2026-12-09 "take it off If It's disqualified"): "If It's disqualified, let It pass
            # through, but notify the rep In the project details". It loads; the call sheet card carries the notice.
            problems.append(f"{b}: picked for {picks[b]}, loaded: HubSpot company is Disqualified (the rep sees a notice on the card)")

    def remove(tag, s, why):
        rep = st["reps"][tag]
        rep.setdefault("removed", []).append({"builder": s["builder"], "company_id": s.get("company_id"), "slot": s["slot"],
                                              "entered": s.get("entered"), "touches": s.get("touches", 0), "removed_on": a.date,
                                              "by": "Ryan Stroker", "quote": a.quote, "why": why})
        n = s["slot"]; s.clear(); s.update({"slot": n, "status": "open", "vacated_on": a.date})

    KEPT = {}
    for b, p in sorted(picks.items()):
        cur = where.get(b)
        if p in ("Pass", "") and cur:
            plan.append(f"remove  {b} from {cur[0]}'s Rough ({p or 'pick cleared'})")
            if a.apply:
                remove(cur[0], cur[1], "board pick: " + (p or "cleared"))
        elif p in TAG:
            tag = TAG[p]
            if cur and cur[0] == tag:
                continue
            c = exact.get(b) or cands.get(R.norm(b))
            if not c:
                problems.append(f"{b}: picked for {p} but not on today's Call List, so it has no project to attach; not added")
                continue
            if R.F.is_held(b):
                problems.append(f"{b}: a held name (not a builder, or not yet mapped); not added")
                continue
            # Ryan, 2026-12-16: "stop asking me to make a call on individual builders ... Otherwise assume you should not
            # allow it to progress". A pick that fails a gate is refused here, never brought to him one builder at a time.
            # one door: the engine's offer for this builder (pool.json), checked at read time for a slot already holding
            # its company (a mid-day Pick release does not rebuild pool.json; SE)
            if _PR is None:
                problems.append(f"{b}: no pool.json for {a.date} (gates.py and pool.py run first); not added")
                continue
            _rows = _PB.get(_POOL.bid(b), [])
            _off = next((r for r in _rows if r.get("offer_builder")), None) or next((r for r in _rows if r.get("offer") == "yes"), None)
            if not _off and str(LOADED.get(b) or "") and _et_day(LOADED.get(b)) == a.date:
                # a re-apply (the refresh rebuilds today's Rough from yesterday's record, then re-applies today's loads): pool.json
                # was built from the Rough before the rebuild, so this pick's own slot reads "allocated: current". Accept only
                # that exact slot: same builder name, same rep (2026-12-16 6:42 PM refresh refused 5 released picks)
                _own = [r for r in _rows if r.get("allocated") == "current" and r.get("rep") == tag and r.get("allocated_builder") == b]
                _off = next((r for r in _own if r.get("allocated_site") and r.get("site_code") == r["allocated_site"]), None) \
                    or next(iter(_own), None)   # the slot's own project (Pinnacle: Providence Road, not Bluffton Park)
            if not _off:
                _h = next((r.get("hold") for r in _rows if r.get("hold")), "no engine row (not on the Radar or the call list)")
                problems.append(f"{b}: not offered by the gate engine ({_h}); not added")
                continue
            if _AT.get(b, "") and _off.get("approved_at") and _AT[b] < _off["approved_at"]:
                problems.append(f"{b}: the pick predates the builder's newest Radar approval ({_off['approved_at'][:16]}); pick again; not added")
                continue
            _cl = next((x for x in exact.values() if x.get("site_code") == _off.get("site_code") and R.F.bkey(x["builder"]) == R.F.bkey(_off["builder"])), None)
            c = dict(_cl or c)
            c["company_id"] = _off.get("company_id") or c.get("company_id") or ""
            _dup = next((t_ for t_, rp in st["reps"].items() for x in rp["slots"] if x.get("status") == "filled"
                         and c["company_id"] and str(x.get("company_id")) == str(c["company_id"]) and x.get("builder") != b), None)
            if _dup:
                problems.append(f"{b}: its HubSpot company {c['company_id']} is already in {_dup}'s Rough under another name; not added")
                continue
            if cur:
                plan.append(f"move    {b} from {cur[0]}'s Rough to {tag}'s")
                if a.apply:
                    remove(cur[0], cur[1], f"board pick moved it to {p}")
            rep = st["reps"][tag]
            opens = [s for s in rep["slots"] if s.get("status") == "open"]
            if not opens:
                problems.append(f"{b}: picked for {p} but {p}'s Rough has no open slot ({len(rep['slots'])} filled); not added")
                continue
            plan.append(f"add     {b} to {tag}'s Rough: {c.get('project') or 'project not named'}")
            if a.apply:
                slot = opens[0]; n = slot["slot"]
                # an arm on the funnel log never changes: a pick loaded earlier today keeps its arm and seq; only a new
                # entry takes the next arm (2026-12-17: a re-load flipped Gracepoint Homes from Loop to Control)
                if tag not in KEPT:
                    KEPT[tag] = R.logged_entries(tag, a.date)
                arm_, seq_ = R.entry_arm(rep, c["builder"], KEPT[tag])
                slot.clear()
                slot.update({"slot": n, "status": "filled", "builder": c["builder"], "key": c["key"], "company_id": c["company_id"],
                             "owner": c["owner"], "entered": a.date, "loop_start": R.next_workday(today).isoformat(),
                             "arm": arm_, "seq": seq_,
                             "project": c["project"], "site_code": c["site_code"], "metro": c["metro"], "type": c["type"],
                             "filed": c["filed"], "lots": c["lots"], "flag": c["flag"], "noLoan": c["noLoan"],
                             "p_financed": c["p_financed"], "why": "Ryan's pick on the allocation board", "refill": False,
                             "project_set_by": f"Ryan's pick on the allocation board ({a.date})", "from_warm_list": False,
                             # one door: the engine's offer at entry rides on the slot's ledger event (check_run one_door)
                             "entry_offer": _POOL.entry_offer(None, b, row=_off)})
                R.slot_progress(slot, [], today)
                rep["slots"].sort(key=lambda s: s["slot"])
                where[b] = (tag, slot)
    print("\n".join(plan) or "no change: the picks match the Rough")
    for p in problems:
        print(("NOTE: " if ", loaded:" in p else "NOT LOADED: ") + p)
    if a.apply and plan:
        st.setdefault("flags", []).append(f"board picks loaded on Ryan's word ({a.date}): {len(plan)} change(s)")
        json.dump(st, open(os.path.join(run, "rough-state.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False, sort_keys=True)
        import rough_events as RE   # the change is recorded in the funnel log, the one record (systems plan step 6)
        print(f"{len(RE.record(st, a.date, src=f'runs/{a.date}/rough-state.json (load_picks.py)'))} Rough changes recorded in data/events/funnel.csv")
        write_mirrors(st, run, today)
        for t, rep in st["reps"].items():
            print(f"  {t}: {sum(1 for s in rep['slots'] if s.get('status') == 'filled')}/{rep.get('allowed') or R.F.rough_size()} filled")
    elif not a.apply:
        print("(dry run: nothing written; add --apply --quote \"<Ryan's words>\" to load)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
