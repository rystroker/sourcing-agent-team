#!/usr/bin/env python3 -I
"""The Rough: rolling per-rep state, deterministic, no model. Stdlib only.

Usage:  python3 -I scripts/rough.py --date 2026-11-30
Reads:  runs/<date>/rough-approved.json     the Strategist writes it ONLY after Ryan approves an allocation
                                            (CLAUDE.md, Allocation). Absent, for another date, or without
                                            approved_by: print "allocation not approved: no slots filled" and
                                            compute nothing else.
        runs/<date>/call-list.csv           ranked candidates (sections ranked, then next up, in rank order)
        --warm-list CSV (optional)          warm builders with a project, ranked; put first. Until it exists the
                                            Call List order is used with rows flagged "known builder" first.
        data/events/funnel.csv              the Rough as of yesterday, replayed (scripts/rough_events.py; systems
                                            plan step 6). rough-state.json is today's view, never the next day's input
        runs/<date>/scoreboard-raw/         K1 (emails), K2 (calls), CB1 (callbacks) TSVs the Scoreboard already pulled
        runs/<date>/rough-events.csv        optional: company_id,builder,event,date,note   event = reply | engaged |
                                            meeting | disqualified | callback (HubSpot facts the Strategist copies in)
        rules/rough-approved.json refill_paused  {"value": true, ...}: progress and exits are still recorded, but no
                                            open slot is filled (Ryan, 2026-12-03)
Writes: runs/<date>/rough-state.json, runs/<date>/rough-status.md   (--out-dir to redirect, for dry runs)
        data/events/funnel.csv              one rough_record event per slot, exit, removal or rep setting that changed

RULES (rules/prioritization.json daily_cap.hand_per_rep_per_loop and hand_growth; README "The Rough")
  * Slots: rules daily_cap.hand_per_rep_per_loop per rep (40 from 2026-12-23, Ryan 2026-12-21; 25 from 2026-12-10 mid-day, Ryan "now"; 15 before). A builder leaves its slot when it ENGAGES (a connected call, a logged reply or meeting dated
    on or after its entry, or a HubSpot lifecycle of Engaged or later: it moves to My Projects, Ryan 2026-12-04), is DISQUALIFIED, gets a CALLBACK date (CB1), or FINISHES its 6
    touches (Control arm also leaves when its 15-business-day window closes). Activity dated on or before the run date
    counts (Ryan, 2026-12-10: a mid-day rebuild shows today's engagements); the freed slot refills through the Pool.
  * Refill: next ranked candidate not already in any rep's slots and never allocated before. A candidate owned by a
    rep goes to that rep only; unowned or departed-owner candidates go to the rep with the most open slots
    (ties: fewer filled, then Ben, then Michael). Candidates are never re-dealt after leaving; the 14-quiet-day
    re-queue goes through the Strategist's --requeue file, not through this script.
  * Arm: alternates per rep by entry order (1st entry Loop, 2nd Control, ...), set at entry, never changed.
  * Loop plan (Ryan, 2026-12-08, the System Map's 7-touch sequence): call + Email 1 on day 1, CEO reply day 3, call day 5,
    Email 2 day 6, call day 8, Email 3 day 10, business days counted from the rep's FIRST logged attempt; before it the
    loop is "not started" and nothing is late.
  * A PLAY ON TIME = the play is done (a logged outbound call WITH a disposition for a call play; a sent, not bounced,
    email for an email play; texts are not counted, as on the Scoreboard) on or before its due business day.
    Call plays match the builder's logged calls in date order, email plays its logged emails in date order.
    Only Loop-arm plays are scheduled; Control builders add no plays (their touches are still logged).
  * GROWTH (+5 slots): checked every run once the rep's Rough is 15 business days old (and 15 business days after any
    earlier growth). Over the last 15 business days (the window ends the day before the run) every Loop call play that
    fell due was logged (any date, with a disposition) AND at least 90% of all Loop plays that fell due were done on
    time. At least one play must have fallen due. Never shrinks. Ceiling rules daily_cap.hand_ceiling, else 115
    (assumptions A2: full-load capacity at 55% prospecting share), flagged when the default is used.
  * ENGAGEMENT CHECK (Ryan, 2026-12-07: "the final barrier to a rep freeing up a slot by virtue of a formal engagement";
    storage "A", the app db): from CHECK_FROM on, a builder that leaves for an engagement leaves its slot LOCKED, not open.
    The slot counts as used and is not refilled until the rep answers the check on the Call Sheets tab (shared app db
    collection engage_checks, pulled to runs/<date>/launch/engage-checks.json). Any answer opens it.
  * Missing data is "not on record": no K1/K2 pull (or capped at 500 rows) means no slot leaves on activity and the
    growth check reads "not on record".
"""
import argparse, csv, glob, json, os, re, sys
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import callbacks as cbk          # business-day maths, CB1 classification
import scoreboard_build as sb    # REPS, HOLIDAYS, TSV readers (no HubSpot calls)
import facts as F                # one home: held names, reachable, who is in a Rough (PLAN.md section 1)
import loop as LP                # the Loop: one definition, one function (Ryan, 2026-12-10)

HOLIDAYS = set(sb.HOLIDAYS)
REPS = sb.REPS                                   # tag -> (name, owner id); order = tie-break order
# Ryan, 2026-12-08 ("see the attached for the most up to date Loop Sequence. It has been shortened to 10 business days";
# System Map p.2 "One builder's file, seven touches"): Day 1 call + Email 1, Day 3 CEO reply, Day 5 follow-up call,
# Day 6 Email 2, Day 8 follow-up call, Day 10 Email 3; then the slot opens. Day 1 = the rep's first logged attempt.
LOOP = LP.definition()                           # the Loop's steps, arms and window: rules/prioritization.json "loop"
LOOP_BD = LOOP["length_bd"]                      # the Loop's length (and the Control window), business days
WINDOW_BD = 15                                   # the growth check's window (growth retired 2026-12-01)
ON_TIME_NEEDED = 0.90
GROWTH_STEP = 5
DEFAULT_CEILING = 115
# Ryan, 2026-12-08: "If a rep engages, they still need to answer the questions in order to get a new slot": every
# engagement since the Rough started (2026-12-01) is asked, earlier ones included.
CHECK_FROM = date(2026, 12, 1)


def load_checks(path):
    """runs/<date>/launch/engage-checks.json (ArtifactData list of engage_checks): {company id or builder key: answer}."""
    try:
        j = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    # Ryan, 2026-12-11 ("always keep the saved answers to the Quick Check for each specific project"): keyed by company
    # and project; a company-only key is kept only for an answer saved without a project. Newest answer wins per key.
    out = {}
    for d in j.get("docs", []):
        x = d.get("data", d)
        if x.get("financing") or x.get("q1") or x.get("q2"):
            pj = (x.get("project") or "").strip().lower()
            for k in (str(x.get("company_id") or ""), F.bkey(x.get("builder") or "")):
                if not k:
                    continue
                # "Not theirs": the card then shows no project, so the answer covers the slot's project (Concept 8)
                kk = f"{k}|{pj}" if pj and x.get("project_ok") != "Not theirs" else k
                if kk not in out or str(x.get("at") or "") > str(out[kk].get("at") or ""):
                    out[kk] = x
    return out


def check_for(checks, rec):
    """The Quick check answer for this Rough record's own project (company id or builder key + project)."""
    pj = (rec.get("project") or "").strip().lower()
    for k in (str(rec.get("company_id") or ""), F.bkey(rec.get("builder") or "")):
        if k and (checks.get(f"{k}|{pj}") or checks.get(k)):
            return checks.get(f"{k}|{pj}") or checks.get(k)
    return None
TIE_ORDER = ["ben", "mike"]
NOT_APPROVED = "allocation not approved: no slots filled"


# ------------------------------------------------------------------ dates
def parse_day(s):
    s = (s or "").strip()[:10]
    try:
        return date.fromisoformat(s)
    except ValueError:
        return None


def is_workday(d):
    return cbk.workday(d, HOLIDAYS)


def next_workday(d):
    while not is_workday(d):
        d += timedelta(days=1)
    return d


ARMS = ("loop", "control")


def logged_entries(tag, day, events=None):
    """CLAUDE.md split test: "arm set per builder at entry, alternating Loop / Control by entry order per rep". Once an
    entry's arm is on the funnel log it never changes. {bkey: {"arm", "seq"}} for this rep's Rough entries dated day, as
    the log first recorded them (the rough event's outcome = arm; the first slot record's seq). A same-day rebuild or a
    re-load of today's picks re-uses these instead of counting the alternation again (2026-12-17: a re-load sorted a new
    pick ahead of Gracepoint Homes and flipped it from Loop to Control)."""
    if events is None:
        import funnel as FN
        events = FN.load()
    out = {}
    for e in events:
        if e.get("rep") != tag or e.get("ts") != day or not e.get("builder"):
            continue
        if e.get("stage") == "rough" and e.get("outcome") in ARMS:
            out.setdefault(F.bkey(e["builder"]), {}).setdefault("arm", e["outcome"])
        elif e.get("stage") == "rough_record":
            try:
                d = json.loads(e.get("detail") or "{}")
            except ValueError:
                continue
            rec = d.get("rec") or {}
            if d.get("kind") == "slot" and rec.get("entered") == day and rec.get("builder") and rec.get("arm") in ARMS:
                x = out.setdefault(F.bkey(rec["builder"]), {})
                x.setdefault("rec_arm", rec["arm"])
                if isinstance(rec.get("seq"), int):
                    x.setdefault("seq", rec["seq"])
    for x in out.values():
        r_ = x.pop("rec_arm", None)
        x.setdefault("arm", r_)
    return out


def entry_arm(rep, builder, kept):
    """(arm, seq) for a builder entering rep's Rough. kept = logged_entries() for the rep and day. A builder already
    logged today keeps its arm and seq; only a new entry takes the next number in the rep's alternation (odd = Loop),
    numbered after every seq already used today, so a re-load never renumbers an existing entry."""
    k = kept.get(F.bkey(builder)) or {}
    used = [x["seq"] for x in kept.values() if isinstance(x.get("seq"), int)]
    if k.get("arm") in ARMS:
        if isinstance(k.get("seq"), int):
            rep["entry_seq"] = max(rep.get("entry_seq", 0), k["seq"])
        return k["arm"], k.get("seq")
    rep["entry_seq"] = max([rep.get("entry_seq", 0)] + used) + 1
    return ("loop" if rep["entry_seq"] % 2 == 1 else "control"), rep["entry_seq"]


def test_arm_kept():
    """Fails on the pre-2026-12-17 behavior (arm = entry_seq parity, recounted on every re-load in name order)."""
    day = "2026-12-17"
    rec = lambda b, arm, seq: {"ts": day, "rep": "ben", "stage": "rough_record", "builder": b,
                               "detail": json.dumps({"kind": "slot", "i": 11, "rec": {"builder": b, "entered": day, "arm": arm, "seq": seq}})}
    ev = [{"ts": day, "rep": "ben", "stage": "rough", "outcome": "loop", "builder": "Gracepoint Homes"},
          rec("Gracepoint Homes", "loop", 35), rec("Gracepoint Homes", "control", 36),   # a later bad re-load: first record wins
          {"ts": day, "rep": "ben", "stage": "rough", "outcome": "control", "builder": "Risewell Homes"}, rec("Risewell Homes", "control", 36),
          {"ts": day, "rep": "mike", "stage": "rough", "outcome": "control", "builder": "Adeo Homes"},          # other rep: ignored
          {"ts": "2026-12-16", "rep": "ben", "stage": "rough", "outcome": "control", "builder": "Adeo Homes"}]  # other day: ignored
    kept = logged_entries("ben", day, ev)
    rep = {"entry_seq": 34}   # rough.py rebuilt today from yesterday's record
    got = {b: entry_arm(rep, b, kept) for b in sorted(["Adeo Homes", "Gracepoint Homes", "Marbella Homes", "Risewell Homes"])}
    ok = [got["Gracepoint Homes"] == ("loop", 35), got["Risewell Homes"] == ("control", 36),
          got["Adeo Homes"] == ("loop", 37), got["Marbella Homes"] == ("control", 38), rep["entry_seq"] == 38,
          entry_arm({"entry_seq": 0}, "New Co", {}) == ("loop", 1)]
    print("rough arm-kept self-test:", "PASS" if all(ok) else f"FAIL {ok} {got}")
    return 0 if all(ok) else 1


def add_bd(d, n):
    return cbk.add_business_days(d, n, HOLIDAYS)


def sub_bd(d, n):
    while n > 0:
        d -= timedelta(days=1)
        if is_workday(d):
            n -= 1
    return d


def bd_after(a, b):
    return cbk.business_days_after(a, b, HOLIDAYS)


# ------------------------------------------------------------------ activity (the Scoreboard's raw pulls)
def load_activity(raw_dir):
    """-> (list of events, status). Event: rep, company_id, name, kind (call|email), date, disposition (str|None),
    texted, connected, duration_min (float|None), act_id. status: 'ok' | 'not on record: ...'.
    Every rep's K1 (emails) and K2 (calls) must be present and under the 500-row cap, else not complete."""
    if not raw_dir or not os.path.isdir(raw_dir):
        return None, "not on record: no scoreboard-raw folder"
    events, problems = {}, []
    for tag in REPS:
        k1, k2 = sb.find(raw_dir, "K1", tag), sb.find(raw_dir, "K2", tag)
        if not k1 or not k2:
            problems.append(f"{tag}: K1/K2 pull missing")
            continue
        if sb.capped(k1) or sb.capped(k2):
            problems.append(f"{tag}: K1/K2 capped or errored")
        for kind, parts in (("email", k1), ("call", k2)):
            for p in parts:
                h = p["header"]
                i_co = sb.col(h, lambda x: x.startswith("Company [") or x.startswith("Company ID"))
                i_nm = sb.col(h, lambda x: x.startswith("Company name"))
                i_ts = sb.col(h, lambda x: x.startswith("Activity date"))
                i_act = sb.col(h, lambda x: "hs_object_id" in x and not x.startswith("Company"))
                i_dp = sb.col(h, lambda x: "disposition" in x.lower() or "Call outcome" in x)
                i_du = sb.col(h, lambda x: "duration" in x.lower())
                for r in p["rows"]:
                    if None in (i_co, i_ts, i_act) or len(r) <= max(i_co, i_ts, i_act):
                        continue
                    if r[i_co] in ("Unassigned", ""):
                        continue
                    d = sb.parse_day(r[i_ts])
                    if d is None:
                        continue
                    disp = r[i_dp].strip() if i_dp is not None and len(r) > i_dp else None
                    if disp in ("Unassigned",):
                        disp = ""
                    dur = None
                    if i_du is not None and len(r) > i_du:
                        try:
                            dur = float(r[i_du]) / 60000.0   # HubSpot hs_call_duration is milliseconds
                        except ValueError:
                            dur = None
                    texted = kind == "call" and disp is not None and (sb.TEXTED in disp or "Texted" in disp)
                    connected = kind == "call" and disp is not None and (any(c in disp for c in sb.CONNECTED) or "Connected" in disp or "Verified Contact" in disp)
                    events[(kind, r[i_act], r[i_co])] = {
                        "rep": tag, "company_id": r[i_co], "name": r[i_nm] if i_nm is not None and len(r) > i_nm else "",
                        "kind": kind, "date": d, "disposition": disp, "texted": texted, "connected": connected,
                        "duration_min": dur, "act_id": r[i_act]}
    if problems:
        return list(events.values()), "not on record: " + "; ".join(problems)
    return list(events.values()), "ok"


def load_events_csv(path):
    out = []
    if path and os.path.exists(path):
        for r in csv.DictReader(open(path, newline="", encoding="utf-8")):
            d = parse_day(r.get("date"))
            ev = (r.get("event") or "").strip().lower()
            if d and ev:
                out.append({"company_id": (r.get("company_id") or "").strip(), "builder": (r.get("builder") or "").strip(),
                            "event": ev, "date": d, "note": r.get("note", "")})
    return out


def load_callbacks(raw_dir):
    """CB1 rows from the Scoreboard pull -> {tag: [ {company_id, builder, callback_date, outcome} ] | None}"""
    out = {}
    for tag in REPS:
        parts = sb.find(raw_dir, "CB1", tag) if raw_dir and os.path.isdir(raw_dir) else []
        if not parts or sb.capped(parts):
            out[tag] = None
            continue
        cdp, cop, _ = cbk.config()
        rows = []
        bad = False
        for p in parts:
            if p["empty"]:
                continue
            h = p["header"]
            i_id = sb.col(h, lambda x: "[hs_object_id]" in x)
            i_nm = sb.col(h, lambda x: "[name]" in x)
            i_cd = sb.col(h, lambda x: x.endswith("[" + cdp + "]"))
            i_co = sb.col(h, lambda x: x.endswith("[" + cop + "]"))
            if None in (i_id, i_nm, i_cd):
                bad = True
                break
            for r in p["rows"]:
                if len(r) <= max(i_id, i_nm, i_cd):
                    continue
                d = sb.parse_day(r[i_cd])
                if d:
                    rows.append({"company_id": r[i_id], "builder": r[i_nm], "callback_date": d,
                                 "outcome": (r[i_co] if i_co is not None and len(r) > i_co else "") or ""})
        out[tag] = None if bad else rows
    return out


# ------------------------------------------------------------------ candidates
def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def no_loan(row):
    """noLoan only when the loan screen RAN and found no construction loan on record (p_financed_basis starts with
    the 'prior' form, no per-lot loans, no 'screen unsure', no loan flag). Anything else: not asserted."""
    basis = (row.get("p_financed_basis") or "").lower()
    flag = (row.get("flag") or "").lower()
    return bool(basis.startswith("prior") and "screen unsure" not in basis and "per-lot" not in basis
                and "bank line" not in flag and "loan" not in flag)


def owner_rep(owner):
    o = (owner or "").strip()
    for tag, (name, oid) in REPS.items():
        if o in (name, oid):
            return tag
    return None


def days_since(filed, today):
    d = parse_day(filed)
    return (today - d).days if d else None


ENGAGED_PLUS = {"salesqualifiedlead", "opportunity", "customer"}   # 4 - Engaged, 5 - Pipeline, 6 - Customer
ENGAGED_PLUS_LABELS = ("4 - engaged", "5 - pipeline", "6 - customer")


def load_lifecycle(path):
    """runs/<date>/rough-lifecycle.csv (company_id, lifecyclestage, engaged_date): the Rough companies' HubSpot lifecycle,
    read-only, pulled each morning. Ryan, 2026-12-04: "Any company lifecycle stage that is engaged or further along does
    not qualify for the "loop" or the Rough." Missing file: {} (no lifecycle exits, flagged)."""
    if not path or not os.path.exists(path):
        return None
    out = {}
    for r in csv.DictReader(open(path, encoding="utf-8")):
        cid = (r.get("company_id") or "").strip()
        if cid:
            out[cid] = {"stage": (r.get("lifecyclestage") or "").strip(), "engaged": parse_day((r.get("engaged_date") or "")[:10])}
    return out


def candidate_from_call_list(r):
    cid = (r.get("hubspot_company_id") or "").strip()
    return {"builder": r["builder"], "key": r.get("key") or (r.get("site_code", "") + "|" + r["builder"]),
            "company_id": cid if cid.isdigit() else "", "owner": r.get("owner", ""),
            "project": r.get("project", ""), "site_code": r.get("site_code", ""), "metro": r.get("market", "") or r.get("metro", ""),
            "type": r.get("type", ""), "filed": r.get("entered_stage_on", ""), "lots": r.get("lots", ""),
            "flag": r.get("flag", ""), "noLoan": no_loan(r), "p_financed": r.get("p_financed", ""),
            "known_builder": "known builder" in (r.get("flag", "").lower()), "hs_stage": r.get("HubSpot stage", "")}


def candidate_from_warm(r):
    cid = (r.get("hubspot_company_id") or "").strip()
    return {"builder": r["builder"], "key": (r.get("lead_site_code") or "warm") + "|" + r["builder"],
            "company_id": cid if cid.isdigit() else "", "owner": r.get("current_owner", ""),
            "project": r.get("lead_project", ""), "site_code": r.get("lead_site_code", ""), "metro": r.get("lead_metro_county", ""),
            "type": r.get("lead_type", ""), "filed": r.get("lead_filing_date", ""), "lots": r.get("lead_lots", ""),
            "flag": r.get("call_list_flags", ""), "noLoan": False, "p_financed": r.get("p_financed", ""), "known_builder": True}


def attach_window_project(c, projects, today, plat_on):
    """Ryan, 2026-12-02: "yes, attach the in-window project." A slot carries the builder's project that is in its call
    window (scripts/facts.py: window, IN_WINDOW), not the call list's lead project, when the lead is not the one in a
    window. The lead stays when it is itself in a window, or when no project of the builder is. Returns c."""
    rows = [r for r in projects.get(F.bkey(c["builder"]), []) if (r.get("status") or "candidate") == "candidate"]
    if not rows or not today:
        return c
    placed = [(F.window(r, today, plat_on), r) for r in rows]
    lead = [w for w, r in placed if r.get("site_code", "").strip() == (c.get("site_code") or "").strip()]
    if lead and lead[0][0] in F.IN_WINDOW:
        return c
    inw = sorted([(w, r) for w, r in placed if w[0] in F.IN_WINDOW], key=lambda x: (sorted(F.IN_WINDOW).index(x[0][0]), x[0][1]))
    if not inw:
        return c
    (g, _k, verdict), r = inw[0]
    plat = "plan filed" not in r.get("type", "") and r.get("stage", "").strip() != "Building homes"
    filed = (plat_on or {}).get((r.get("site_code", "").strip(), r.get("builder", "").strip()), "") if plat else ""
    c = dict(c, project_set_by=f"refill: in-window project attached ({verdict}); the call list's lead project was {c.get('project') or 'not named'}")
    c.update({"project": r.get("project", ""), "site_code": r.get("site_code", "").strip(),
              "key": r.get("key") or (r.get("site_code", "").strip() + "|" + c["builder"]),
              "type": "plan filed" if "plan filed" in r.get("type", "") else "plat recorded",
              "filed": filed or (r.get("entered_date_iso") or "").strip(), "lots": str(r.get("lots_n") or r.get("lots") or "")})
    return c


def load_candidates(call_list_path, warm_list_path, today=None):
    cands = []
    # Ryan, 2026-12-01: an unscreened builder never fills a Rough slot, warm or not. When the call list carries
    # loan_screened, a warm builder is taken only if the call list shows a screen for it.
    screen_, window_ = {}, {}
    if os.path.exists(call_list_path):
        for r in csv.DictReader(open(call_list_path, newline="", encoding="utf-8")):
            if "loan_screened" in r:
                screen_[r["builder"]] = r["loan_screened"]
            if "call_window" in r:
                window_[r["builder"]] = r["call_window"]
    if warm_list_path and os.path.exists(warm_list_path):
        for r in csv.DictReader(open(warm_list_path, newline="", encoding="utf-8")):
            if r.get("builder") and r.get("lead_project"):          # the gate: a project worth calling about
                if screen_ and screen_.get(r["builder"], "no") in ("no", ""):
                    continue
                if window_ and window_.get(r["builder"], "") != "in window":   # warm is never a reason to be on a list
                    continue
                cands.append(candidate_from_warm(r))
    # Held names never fill a slot (Ryan, 2026-12-01): bare LLC / LP names not yet mapped to a builder, and names that
    # are not builders (the newest runs/*/launch/unmapped-entities.csv, written by make_launch_sheets.py).
    held_ = set(F.held_names())   # one home: scripts/facts.py (the list for Keenan + rules/prioritization.json filters.held_names)
    # A builder fills a slot only with a phone or an email on record (Ryan, 2026-11-29 and 2026-11-30); phones.csv sits
    # beside the call list (an older file has no email column: phone only, as before).
    on_record_ = F.contacts_on_record(os.path.join(os.path.dirname(call_list_path), "phones.csv"))
    leads_ = F.lead_contacts()   # Keenan's new leads tab: named contacts with phones / emails (Ryan, 2026-12-02)
    cands = [c for c in cands if F.bkey(c["builder"]) not in held_]
    rows = []
    if os.path.exists(call_list_path):
        for r in csv.DictReader(open(call_list_path, newline="", encoding="utf-8")):
            # Ryan, 2026-12-01: an unscreened builder never fills a Rough slot (loan_screened is written by
            # build_call_list.py; older call lists have no such column and are taken as before).
            if r.get("section") in ("ranked", "next up") and (r.get("loan_screened") or "yes") != "no":
                # Ryan, 2026-11-30: "we are only prioritizing prospects who are timely". The automatic refill takes
                # only builders with a project in its call window; infill and out-of-window builders reach a rep
                # only when a rep or Ryan picks them (older call lists have no call_window column: taken as before).
                if (r.get("call_window") or "in window") != "in window":
                    continue
                if F.bkey(r["builder"]) in held_:
                    continue
                if on_record_ and not F.reachable(r.get("hubspot_company_id"), on_record_) and not any(leads_.get(F.bkey(r["builder"]), (False, False))):
                    continue   # no phone and no email on record: waits for the contact lookup, or for a pick
                rows.append(r)
    sec = {"ranked": 0, "next up": 1}

    def rk(r):
        try:
            return int(r.get("rank") or 10**6)
        except ValueError:
            return 10**6
    rows.sort(key=lambda r: (sec[r["section"]], rk(r)))
    # One door (2026-12-16 plan): when the run has pool.json, the refill suggests only builders the gate engine offers
    # (offer=yes, approved on the Radar), never a call-list row around the gates
    try:
        import pool as _POOLR
        _pr = _POOLR.load(os.path.basename(os.path.dirname(call_list_path)))
    except Exception:
        _pr = None
    if _pr is not None:
        _ok = {r["builder_id"] for r in _pr if r.get("offer") == "yes"}
        rows = [r for r in rows if _POOLR.bid(r["builder"]) in _ok]
        cands = [c for c in cands if _POOLR.bid(c.get("builder", "")) in _ok]
    cl = [candidate_from_call_list(r) for r in rows]
    if not (warm_list_path and os.path.exists(warm_list_path)):
        cl = [c for c in cl if c["known_builder"]] + [c for c in cl if not c["known_builder"]]   # stable
    # Ryan, 2026-12-02: a filled slot carries the builder's in-window project (candidates.csv sits beside the call list).
    cp = os.path.join(os.path.dirname(call_list_path), "candidates.csv")
    if today and os.path.exists(cp):
        projects = {}
        # Ryan, 2026-12-10 ("one identity, fixed once"): a project a rep marked Not theirs never reaches a slot
        import registry as REGM
        for r in REGM.drop_not_theirs(csv.DictReader(open(cp, newline="", encoding="utf-8"))):
            projects.setdefault(F.bkey(r.get("builder", "")), []).append(r)
        plat_on = F.plat_dates()
        return REGM.drop_not_theirs([attach_window_project(c, projects, today, plat_on) for c in cands + cl])
    import registry as REGM
    return REGM.drop_not_theirs(cands + cl)


# ------------------------------------------------------------------ one slot's progress
def slot_progress(slot, acts, today):
    """acts: this builder's activity events dated on/after entry and before today. Adds the progress fields."""
    touches = [e for e in acts if not e["texted"]]
    # Ryan, 2026-12-08: "that timeline needs to begin upon the first effort ... if a rep doesn't begin on the day that a new
    # prospect was assigned, they are always 1 day late". Day 1 = the rep's first logged attempt (call or email); before
    # it, the loop has not started and nothing is late. loop_start stays the planned start (HubSpot's Loop start date).
    calls = [e for e in touches if e["kind"] == "call"]
    good_calls = [e for e in calls if e["disposition"]]          # logged WITH a disposition
    slot["touches"] = len(touches)
    slot["calls"] = len(calls)
    slot["emails"] = sum(1 for e in touches if e["kind"] == "email")
    slot["calls_without_disposition"] = len(calls) - len(good_calls)
    slot["texts"] = sum(1 for e in acts if e["texted"])
    slot["last_touch"] = max((e["date"] for e in touches), default=None)
    slot["last_touch"] = slot["last_touch"].isoformat() if slot["last_touch"] else None
    # The Loop lives in one place (Ryan, 2026-12-10): rules/prioritization.json "loop" + scripts/loop.py. Plays, circles and
    # the summary are derived here every run and read by every surface; nothing else matches touches to steps.
    r = LP.assign(slot.get("arm") or "loop", touches, today, HOLIDAYS, LOOP)
    slot["loop_started"] = r["loop_started"]
    slot["day"] = r["day"]
    slot["plays"] = r["plays"]
    slot["circles"] = r["circles"]
    slot["loop_summary"] = r["summary"]
    slot["steps_done"] = r["summary"]["steps_done"]
    return slot


# ------------------------------------------------------------------ the run
# find_prev_state retired (systems plan step 6): yesterday's Rough is replayed from the funnel log (rough_events.replay)


STANDING_APPROVAL = os.path.join(ROOT, "rules", "rough-approved.json")


REP_PICK = {"ben": "Ben", "mike": "Mike"}   # the board's Pick values (load_picks.TAG, reversed)


def refill_mode(approval, today):
    """'suggest' from rough-approved.json refill_mode.since on (Ryan, 2026-12-10, "A: Pool suggests"), else 'fill'."""
    m = approval.get("refill_mode") or {}
    if isinstance(m, dict) and m.get("value") == "suggest" and m.get("since") and today.isoformat() >= m["since"]:
        return "suggest"
    return "fill"


def read_approval(path, today):
    """A standing approval in rules/rough-approved.json ({"standing": true, "approved_by", "approved_on",
    "date": first run date}) covers every run from its date on: the rolling refill is the approved rule (Ryan,
    2026-11-28); a per-day runs/<date>/rough-approved.json still works for a one-off."""
    if not os.path.exists(path) and os.path.exists(STANDING_APPROVAL):
        path = STANDING_APPROVAL
    if not os.path.exists(path):
        return None, "no rough-approved.json for " + today.isoformat()
    try:
        a = json.load(open(path, encoding="utf-8"))
    except ValueError:
        return None, "rough-approved.json is not valid JSON"
    if a.get("standing") is True:
        if not a.get("date") or a["date"] > today.isoformat():
            return None, f"standing approval starts {a.get('date')}, after {today.isoformat()}"
    elif a.get("date") != today.isoformat():
        return None, f"rough-approved.json is dated {a.get('date')}, not {today.isoformat()}"
    if not (a.get("approved_by") or "").strip():
        return None, "rough-approved.json has no approved_by"
    return a, ""


def new_rep(tag, size):
    return {"name": REPS[tag][0], "owner_id": REPS[tag][1], "allowed": size, "first_alloc": None, "last_growth": None,
            "entry_seq": 0, "slots": [{"slot": i + 1, "status": "open"} for i in range(size)], "exited": [], "callbacks": None,
            "growth_check": None}


def growth_window(today):
    """The 15 business days ending the day before the run: [start, end] inclusive."""
    end = sub_bd(today, 1)
    start = sub_bd(today, WINDOW_BD)
    return start, end


def plays_in_window(rep, start, end):
    """All Loop plays of this rep (current slots and exited builders) whose due date is in [start, end]."""
    out = []
    pool = [s for s in rep["slots"] if s.get("status") == "filled"] + rep["exited"]
    for s in pool:
        if s.get("arm") != "loop":
            continue
        for p in s.get("plays", []):
            if not p.get("live", True):
                continue
            d = parse_day(p["due"])
            if d and start <= d <= end:
                out.append(p)
    return out


def growth_check(rep, today, activity_ok, ceiling, ceiling_note):
    start, end = growth_window(today)
    g = {"window": [start.isoformat(), end.isoformat()], "ceiling": ceiling, "ceiling_note": ceiling_note,
         "calls_due": None, "calls_logged": None, "plays_due": None, "plays_on_time": None,
         "calls_logged_pct": None, "on_time_pct": None, "grew": False, "verdict": ""}
    fa = parse_day(rep["first_alloc"]) if rep["first_alloc"] else None
    if fa is None:
        g["verdict"] = "no Rough set yet"
        return g
    if not activity_ok:
        g["verdict"] = "not on record: K1/K2 activity pull missing or capped"
        return g
    earliest = fa if not rep["last_growth"] else parse_day(rep["last_growth"])
    if start < earliest:
        g["verdict"] = (f"not measurable yet: needs 15 business days since {'the first Rough' if not rep['last_growth'] else 'the last growth'} "
                        f"({earliest.isoformat()}); first check on {add_bd(earliest, WINDOW_BD).isoformat()}")
        return g
    pl = plays_in_window(rep, start, end)
    g["plays_due"] = len(pl)
    if not pl:
        g["verdict"] = "no Loop plays fell due in the window: not measurable"
        return g
    calls = [p for p in pl if p["kind"] == "call"]
    g["calls_due"] = len(calls)
    g["calls_logged"] = sum(1 for p in calls if p["done"])
    g["plays_on_time"] = sum(1 for p in pl if p["done"] and parse_day(p["done"]) <= parse_day(p["due"]))
    g["calls_logged_pct"] = round(100.0 * g["calls_logged"] / g["calls_due"]) if g["calls_due"] else None
    g["on_time_pct"] = round(100.0 * g["plays_on_time"] / g["plays_due"])
    calls_ok = g["calls_logged"] == g["calls_due"]
    time_ok = g["plays_on_time"] >= ON_TIME_NEEDED * g["plays_due"]
    if calls_ok and time_ok:
        if rep["allowed"] >= ceiling:
            g["verdict"] = f"earned, but already at the ceiling ({ceiling})"
        else:
            new = min(ceiling, rep["allowed"] + GROWTH_STEP)
            g["verdict"] = f"grows by {new - rep['allowed']}: {rep['allowed']} to {new} slots (applied today)"
            g["grew"] = True
            g["new_allowed"] = new
    else:
        miss = []
        if not calls_ok:
            miss.append(f"calls logged {g['calls_logged']} of {g['calls_due']} (every call needed)")
        if not time_ok:
            miss.append(f"plays on time {g['plays_on_time']} of {g['plays_due']} = {g['on_time_pct']}% (90% needed)")
        g["verdict"] = f"stays at {rep['allowed']}: " + "; ".join(miss)
    return g


def run(a):
    today = date.fromisoformat(a.date)
    run_dir = a.run_dir or os.path.join(ROOT, "runs", a.date)
    out_dir = a.out_dir or run_dir
    os.makedirs(out_dir, exist_ok=True)
    approval, why = read_approval(a.approval or os.path.join(run_dir, "rough-approved.json"), today)
    if approval is None:
        state = {"date": a.date, "approved": False, "message": NOT_APPROVED, "reason": why}
        json.dump(state, open(os.path.join(out_dir, "rough-state.json"), "w", encoding="utf-8"), indent=1)
        open(os.path.join(out_dir, "rough-status.md"), "w", encoding="utf-8").write(
            f"## Rough status per rep, {a.date}\n\n{NOT_APPROVED}. ({why}.) The Strategist writes `rough-approved.json` only after Ryan approves an allocation.\n")
        print(NOT_APPROVED)
        return 0

    rules = json.load(open(a.rules, encoding="utf-8"))["daily_cap"]
    size = int(rules["hand_per_rep_per_loop"])   # only from the rules, no fallback (Ryan, 2026-12-10, S4)
    ceiling = rules.get("hand_ceiling")
    ceiling_note = "rules daily_cap.hand_ceiling"
    if ceiling is None:
        ceiling, ceiling_note = DEFAULT_CEILING, "default 115 from assumptions A2 (no hand_ceiling in rules)"
    flags = []

    # Systems plan step 6: yesterday's Rough is the funnel log replayed to the end of yesterday (scripts/rough_events.py),
    # never an earlier rough-state.json. --prev-state (a file) is kept for dry runs only.
    import rough_events as RE
    prev_path, prev = None, None
    if a.prev_state:
        prev_path = a.prev_state if os.path.exists(a.prev_state) else None
        prev = json.load(open(prev_path, encoding="utf-8")) if prev_path else None
    else:
        prev = RE.replay(a.date, before=True) or None
        prev_path = f"data/events/funnel.csv (the Rough replayed to the end of the day before {a.date})" if prev else None
    if prev is None and not a.prev_state and approval.get("seed_state"):
        # No earlier Rough: start from the seed named in the approval (Ryan's own first picks), never from
        # empty slots, so a first or repeated run cannot deal over his picks.
        sp_ = os.path.join(ROOT, approval["seed_state"])
        prev_path = sp_ if os.path.exists(sp_) else None
        prev = json.load(open(prev_path, encoding="utf-8")) if prev_path else None
    reps = {}
    for tag in REPS:
        if prev and tag in prev.get("reps", {}):
            reps[tag] = prev["reps"][tag]
        else:
            reps[tag] = new_rep(tag, size)
    if prev is None:
        flags.append("first approved run: no previous rough-state.json, slots start empty")
    only = approval.get("reps")
    active_tags = [t for t in REPS if not only or t in only]

    raw = a.raw or os.path.join(run_dir, "scoreboard-raw")
    activity, astatus = load_activity(raw)
    activity_ok = astatus == "ok"
    if not activity_ok:
        flags.append("activity " + astatus)
    events = load_events_csv(a.events or os.path.join(run_dir, "rough-events.csv"))
    cbs = load_callbacks(raw)
    for tag in REPS:
        reps[tag]["callbacks"] = [dict(c, callback_date=c["callback_date"].isoformat()) for c in cbs[tag]] if cbs[tag] is not None else None
        if cbs[tag] is None:
            flags.append(f"{tag}: callbacks not on record (CB1 pull missing or capped)")

    life = load_lifecycle(a.lifecycle or os.path.join(run_dir, "rough-lifecycle.csv"))
    if life is None:
        flags.append("rough-lifecycle.csv missing: no lifecycle check today (Engaged or later cannot be seen)")
        life = {}
    checks = load_checks(a.checks or os.path.join(run_dir, "launch", "engage-checks.json"))
    # ---- link: every Rough builder carries its HubSpot company (Ryan, 2026-12-09: "the missing HubSpot IDs Is
    # problematic, It tells me that the seamless Integration does not work"). A blank or wrong id is replaced by the
    # registry's pick (the daily company lookup, scripts/pull_company_match.py): the rep's own record first.
    import registry as _REGM, team as _TM
    _st_of = lambda s: F.state_of(*((str(s.get("metro") or "").split(" / ") + [""])[:2]))   # "Charlotte / Mecklenburg" -> NC
    for tag in REPS:
        _own = _TM.field("owner_id").get(tag, "")
        for s in reps[tag]["slots"] + reps[tag]["exited"]:
            if not s.get("builder"):
                continue
            cur = str(s.get("company_id") or "")
            best = _REGM.best_company(s["builder"], cur or None, owner_id=_own, state=_st_of(s))
            if best and best != cur:
                s["company_id"] = best
                flags.append(f"{tag}: {s['builder']} linked to HubSpot company {best}" + (f" (was {cur})" if cur else " (had none)"))
    # ---- effort: Ryan, 2026-12-09: "Engaged should only be when the prospect has made an effort, a voicemail does not
    # count" (a connected call counts: "Yes, a real conversation"). The prospect's efforts (inbound email or call,
    # connected call, meeting) come from facts.efforts; HubSpot's lifecycle stage alone never makes an engagement.
    EFF = F.efforts(a.date)
    def effort_since(b, cid, since):
        return [d for d in EFF.get(F.bkey(b or "", cid or None), []) if d >= str(since)]
    BACK = []   # re-admitted today: one "back_in_rough" event each in the funnel log (the one record)
    # re-admit: a builder that left only because HubSpot said Engaged, with no effort of its own, comes back to its slot
    for tag in REPS:
        rep = reps[tag]
        for x in list(rep.get("exited", [])):
            if not str(x.get("reason", "")).startswith("engaged (HubSpot lifecycle)") or str(x.get("left_on", "")) < "2026-12-01":
                continue
            if effort_since(x.get("builder"), x.get("company_id"), x.get("entered", "")):
                continue
            home = next((s_ for s_ in rep["slots"] if s_.get("status") == "locked" and s_.get("builder") == x.get("builder")), None) \
                or next((s_ for s_ in rep["slots"] if s_.get("status") == "open"), None)
            if home is None:
                flags.append(f"{tag}: {x.get('builder')} should come back (HubSpot Engaged, no prospect effort) but no slot is free")
                continue
            n = home["slot"]; home.clear()
            home.update({k: v for k, v in x.items() if k not in ("left_on", "reason", "event_date", "check", "why", "slot")})
            home.update({"slot": n, "status": "filled"})
            rep["exited"].remove(x)
            BACK.append((tag, x))
            flags.append(f"{tag}: {x.get('builder')} back in the Rough: HubSpot said Engaged, but no reply, connected call or "
                         f"meeting is logged (Ryan, 2026-12-09). Ron resets HubSpot to Working")
    # ---- 0. a locked slot opens once the rep has answered its engagement check
    for tag in REPS:
        for s in reps[tag]["slots"]:
            if s.get("status") == "locked":
                ans = check_for(checks, s)
                if ans:
                    for r_ in reversed(reps[tag]["exited"]):
                        if r_.get("builder") == s.get("builder"):
                            r_["check"] = {k: ans.get(k, "") for k in ("q1", "q2", "q2b", "project_ok", "lots_ok", "lots_fix", "stage_ok", "stage_fix", "financing", "loan_kind", "loan_check_ours", "loan_check_result", "by", "at") if ans.get(k) is not None}
                            break
                    n = s["slot"]; s.clear(); s.update({"slot": n, "status": "open", "vacated_on": today.isoformat(), "opened_by_check": True})
                elif s.get("locked_on") and add_bd(date.fromisoformat(s["locked_on"]), 1) < today:
                    # Ryan, 2026-12-10, "a": a check that never reached the store must not hide. Over 1 business day
                    # locked with no saved answer = either the rep hasn't answered or the save failed; Ryan asks which.
                    flags.append(f"{tag}: {s.get('builder')} slot locked since {s['locked_on']} with no saved Quick check "
                                 f"(engage_checks has none): ask {tag} whether it was answered; if yes, the save failed")
    # ---- 0b. an engagement that left with no answer and no locked slot takes back an open slot until it is answered
    for tag in REPS:
        rep = reps[tag]
        held = {x.get("builder") for x in rep["slots"] if x.get("status") == "locked"}
        for x in rep.get("exited", []):
            if not str(x.get("reason", "")).startswith("engaged") or str(x.get("left_on", "")) < CHECK_FROM.isoformat():
                continue
            if (x.get("check") or {}).get("financing") or (x.get("check") or {}).get("q1") or x.get("builder") in held:
                continue
            ans = check_for(checks, x)
            if ans:
                x["check"] = {k: ans.get(k, "") for k in ("project_ok", "lots_ok", "lots_fix", "stage_ok", "stage_fix", "financing", "loan_kind", "loan_check_ours", "loan_check_result", "q1", "q2", "q2b", "by", "at") if ans.get(k) is not None}
                continue
            free = sorted((s_ for s_ in rep["slots"] if s_.get("status") == "open"), key=lambda s_: s_["slot"])
            if not free:
                flags.append(f"{tag}: {x.get('builder')} engaged with no answer, but no open slot to hold")
                continue
            s_ = free[0]; n = s_["slot"]; s_.clear()
            s_.update({"slot": n, "status": "locked", "check": "pending", "locked_on": today.isoformat(), "builder": x.get("builder", ""),
                       "company_id": x.get("company_id", ""), "project": x.get("project", ""), "lots": x.get("lots", ""), "type": x.get("type", ""),
                       "filed": x.get("filed", ""), "site_code": x.get("site_code", ""), "noLoan": x.get("noLoan"), "flag": x.get("flag", ""),
                       "held_back": True})
            held.add(x.get("builder"))
    # ---- 1. progress and leaves
    # Ryan's CEO replies (Day 3): his outbound emails on a Rough company, from the Rough activity pull
    CEO = {}
    _ra = os.path.join(run_dir, "rough-activity-hubspot.csv")
    if os.path.exists(_ra):
        for r in csv.DictReader(open(_ra, encoding="utf-8")):
            if r.get("kind") == "email" and r.get("direction") == "out" and (r.get("who") or "").strip() == "Ryan Stroker":
                d = parse_day(r.get("date"))
                if d and d < today:
                    CEO.setdefault((r.get("company_id") or "").strip(), []).append(
                        {"rep": "", "company_id": r["company_id"], "name": r.get("builder", ""), "kind": "email", "date": d,
                         "disposition": None, "texted": False, "connected": False, "duration_min": None, "act_id": r.get("id", ""), "ceo": True})
    # Ryan, 2026-12-10 (South Creek: Mike's email sat on the contact, not the company): the Rough activity pull also reads
    # touches on a company's contacts; a rep's outbound touch there that the Scoreboard pull lacks joins the events.
    _seen = {(e["kind"], str(e.get("act_id", ""))) for e in (activity or [])}
    _rep_of = {v[0]: t for t, v in REPS.items()}
    if os.path.exists(_ra):
        for r in csv.DictReader(open(_ra, encoding="utf-8")):
            t_, k_, aid = _rep_of.get((r.get("who") or "").strip()), r.get("kind"), str(r.get("id", ""))
            d = parse_day(r.get("date"))
            if not t_ or r.get("direction") != "out" or not d or (k_, aid) in _seen:
                continue
            _seen.add((k_, aid))
            out_ = (r.get("outcome") or "").strip()
            activity = (activity or []) + [{"rep": t_, "company_id": (r.get("company_id") or "").strip(), "name": r.get("builder", ""),
                                            "kind": k_, "date": d, "disposition": out_ or (None if k_ == "email" else ""),
                                            "texted": "Texted" in out_, "connected": out_ in ("Connected", "Verified Contact"),
                                            "duration_min": None, "act_id": aid}]
    by_co = {}
    for e in activity or []:
        # Ryan, 2026-12-10 ("nothing waits until tomororw. now."; Ben's same-day engagements): a mid-day rebuild counts
        # today's logged activity too, so a connected call or reply moves the slot the same day
        if e["date"] <= today:
            by_co.setdefault((e["rep"], e["company_id"]), []).append(e)
    # Ryan, 2026-12-10 (Outreach Alignment; "nothing waits until tomororw. now." then "A: Yes to both"): a phone call the
    # rep marked in the app (engage_checks kind "call", scripts/rep_inputs.py) counts now, today's included, flagged
    # "app" until HubSpot shows it. Connected opens the slot as an engagement; Not interested opens it as disqualified.
    # A HubSpot call on the same company and day wins (no double count). Emails stay HubSpot's alone.
    import rep_inputs as RI
    APP, UNDONE_HS = {}, []
    for c in RI.by_kind(a.checks or os.path.join(run_dir, "launch", "engage-checks.json"), "call"):
        t_, d = c.get("rep"), parse_day(c.get("at"))
        cid = str(c.get("company_id") or "")
        if t_ not in REPS or not d or d > today or not cid or c.get("undone"):
            # Systems engineer, Dec 11: the app's Undo never edits HubSpot. If the HubSpot copy still reads Connected,
            # it counts as the record and data health warns the rep to fix the outcome there
            if c.get("undone") and c.get("hs_call_id") and any(str(e.get("act_id", "")) == str(c["hs_call_id"]) and e.get("connected")
                                                               for es in by_co.values() for e in es):
                UNDONE_HS.append({"rep": t_, "builder": c.get("builder", ""), "company_id": cid, "hs_call_id": str(c["hs_call_id"]),
                                  "outcome": c.get("outcome"), "at": c.get("at")})
            continue   # an app call the rep undid the same day (Dec 11, noon call panel) never counts
        if any(e["kind"] == "call" and e["date"] == d for e in by_co.get((t_, cid), [])):
            continue
        # v2 (Ryan, 2026-12-11): a call the app logged in HubSpot is that HubSpot call; never count it twice, any day
        if c.get("hs_call_id") and any(str(e.get("act_id", "")) == str(c["hs_call_id"]) for es in by_co.values() for e in es):
            continue
        APP.setdefault((t_, cid), []).append({"rep": t_, "company_id": cid, "name": c.get("builder", ""), "kind": "call", "date": d,
                                              "disposition": c.get("outcome"), "texted": False, "connected": c.get("outcome") == "Connected",
                                              "duration_min": None, "act_id": "app:" + str(c.get("tap", "")), "app": True})
    try:
        json.dump(UNDONE_HS, open(os.path.join(run_dir, "undone-in-hubspot.json"), "w", encoding="utf-8"), indent=1)
    except OSError:
        pass
    refill_log = {t: [] for t in REPS}
    left_today = {t: [] for t in REPS}
    for tag in REPS:
        rep = reps[tag]
        cb_map = {c["company_id"]: c for c in (cbs[tag] or []) if c["company_id"]}
        for s in rep["slots"]:
            if s.get("status") != "filled":
                continue
            entered = parse_day(s["entered"])
            app_ = [e for e in APP.get((tag, str(s.get("company_id") or "")), []) if e["date"] >= entered]
            acts = [e for e in by_co.get((tag, s["company_id"]), []) if s["company_id"] and e["date"] >= entered] + \
                [e for e in CEO.get(str(s.get("company_id") or ""), []) if e["date"] >= entered] + app_
            slot_progress(s, acts, today)
            reason, ev_date = None, None
            ev = [x for x in events if x["date"] <= today and x["date"] >= entered and
                  ((s["company_id"] and x["company_id"] == s["company_id"]) or (not x["company_id"] and F.bkey(x["builder"]) == F.bkey(s["builder"])))]
            dq = [x for x in ev if x["event"] == "disqualified"]
            eng = [x for x in ev if x["event"] in ("reply", "engaged", "meeting")]
            conn = [e for e in acts if e["connected"]] + [{"date": parse_day(d)} for d in effort_since(s.get("builder"), s.get("company_id"), entered)]
            cb = cb_map.get(s["company_id"]) if s["company_id"] else None
            ni = [e for e in app_ if e["disposition"] == "Not interested"]
            if dq:
                reason, ev_date = "disqualified" + (": " + dq[0]["note"] if dq[0]["note"] else ""), dq[0]["date"]
            elif ni:
                reason, ev_date = "disqualified: not interested (app call, not yet in HubSpot)", ni[0]["date"]
            elif eng or conn:
                first = min([x["date"] for x in eng] + [e["date"] for e in conn])
                reason, ev_date = "engaged: moves to My Projects" + (" (app call, not yet in HubSpot)" if any(e.get("app") for e in conn) and not eng and not any(not e.get("app") for e in conn) else ""), first
            elif life and s.get("company_id") in life and life[s["company_id"]]["stage"] in ENGAGED_PLUS:
                # HubSpot says Engaged or later, but the prospect made no effort (Ryan, 2026-12-09): it stays in the Rough
                flags.append(f"{tag}: {s['builder']}: HubSpot says {life[s['company_id']]['stage']}, but no reply, connected call or "
                             f"meeting is logged: stays in the Rough; Ron resets HubSpot to Working")
            elif cb:
                reason, ev_date = "callback " + cb["callback_date"].isoformat(), cb["callback_date"]
            elif s["loop_summary"]["finished"]:
                reason = f"finished its {s['loop_summary']['live_steps']} " + ("touches" if s["arm"] == "control" else "live Loop steps")
                ev_date = max(e["date"] for e in acts if not e["texted"])
            elif s["arm"] == "control" and s["loop_summary"]["window_closed"]:
                reason, ev_date = f"Control window closed ({LOOP_BD} business days from the first attempt)", add_bd(parse_day(s["loop_started"]), LOOP_BD)
            if reason:
                rec = {k: v for k, v in s.items() if k not in ("status",)}
                rec.update({"left_on": today.isoformat(), "reason": reason, "event_date": ev_date.isoformat() if ev_date else None})
                rep["exited"].append(rec)
                left_today[tag].append(rec)
                s.clear()
                ans_ = check_for(checks, rec)
                if ans_:
                    rec["check"] = {k: ans_.get(k, "") for k in ("q1", "q2", "q2b", "project_ok", "lots_ok", "lots_fix", "stage_ok", "stage_fix", "financing", "loan_kind", "loan_check_ours", "loan_check_result", "by", "at") if ans_.get(k) is not None}
                if reason.startswith("engaged") and (ev_date or today) >= CHECK_FROM and not ans_:
                    s.update({"slot": rec["slot"], "status": "locked", "check": "pending", "locked_on": today.isoformat(),
                              "builder": rec["builder"], "company_id": rec.get("company_id", ""), "project": rec.get("project", ""),
                              "lots": rec.get("lots", ""), "type": rec.get("type", ""), "filed": rec.get("filed", ""),
                              "site_code": rec.get("site_code", ""), "noLoan": rec.get("noLoan"), "flag": rec.get("flag", "")})
                else:
                    s.update({"slot": rec["slot"], "status": "open", "vacated_on": today.isoformat()})
            else:
                ls = s["loop_summary"]
                if s["arm"] == "loop" and s["day"] > LOOP_BD and not ls["finished"]:
                    flags.append(f"{tag}: {s['builder']} is past day {LOOP_BD} with {ls['steps_done']} of {ls['live_steps']} live Loop steps (still in its slot)")

    # ---- 2. growth check (before refilling, so new slots fill today)
    for tag in REPS:
        rep = reps[tag]
        g = growth_check(rep, today, activity_ok, ceiling, ceiling_note)
        if rules.get("growth_retired", {}).get("value"):
            # Ryan, 2026-12-01: the Rough is 15, full stop. Logging and on-time numbers stay as hygiene; no slots are earned.
            g["grew"] = False; g["new_allowed"] = rep["allowed"]
            g["verdict"] = f"the Rough stays at {size} (growth retired by Ryan, 2026-12-01); logging shown as hygiene"
        rep["growth_check"] = g
        # Ryan, 2026-12-10: the rules size is the Rough's size. When the rules raise it (15 -> 25, Outreach Alignment),
        # the new slots open today and fill in this run; it never shrinks a Rough already larger.
        if rep["allowed"] < size:
            for i in range(rep["allowed"], size):
                rep["slots"].append({"slot": i + 1, "status": "open", "vacated_on": today.isoformat(), "new_capacity": True,
                                     "why": f"rules size {size} (was {rep['allowed']})"})
            flags.append(f"{tag}: the Rough grows from {rep['allowed']} to {size} slots (rules daily_cap.hand_per_rep_per_loop)")
            rep["allowed"] = size
        elif rep["allowed"] > size:
            # Ryan, 2026-12-10 (the GTM tab's Rough size): a smaller size closes open slots only, highest first; a builder
            # already in a slot keeps it, and the Rough settles at the new size as builders leave
            extra = rep["allowed"] - size
            opens = sorted((x for x in rep["slots"] if x.get("status") == "open"), key=lambda x: -int(x.get("slot") or 0))[:extra]
            drop = {id(x) for x in opens}
            rep["slots"] = [x for x in rep["slots"] if id(x) not in drop]
            for i, x in enumerate(sorted(rep["slots"], key=lambda x: int(x.get("slot") or 0)), 1):
                x["slot"] = i
            rep["allowed"] = max(size, len(rep["slots"]))
            flags.append(f"{tag}: the Rough shrinks toward {size} slots: {len(opens)} open slot(s) closed"
                         + (f"; {rep['allowed'] - size} more close as builders leave" if rep["allowed"] > size else ""))
        if g["grew"]:
            for i in range(rep["allowed"], g["new_allowed"]):
                rep["slots"].append({"slot": i + 1, "status": "open", "vacated_on": today.isoformat(), "new_capacity": True})
            rep["allowed"] = g["new_allowed"]
            rep["last_growth"] = today.isoformat()

    # ---- 3. refill in rank order (skipped while Ryan has the refill paused, rules/rough-approved.json refill_paused;
    #         Ryan, 2026-12-03: remove the automatic fills "so I can go through with Ben and Mike")
    paused = (approval.get("refill_paused") or {}).get("value") is True
    # Ryan, 2026-12-10 ("A: Pool suggests"): the Allocation Pool is the only door into a Rough. In "suggest" mode the refill
    # runs the same loop but fills nothing: each pick goes to rough-state "suggested" (load_picks.py --suggest writes it to
    # the board's Pick column) and waits for Ryan's release. Dated, so earlier days replay as they ran ("fill").
    mode = refill_mode(approval, today)
    suggested = {t: [] for t in REPS}
    passed = set()   # Ryan's Pass on the board (launch/picks.json, saved by the morning run) keeps a builder out of the refill
    _pk = os.path.join(run_dir, "launch", "picks.json")
    if os.path.exists(_pk):
        import load_picks as _LP
        passed = {F.bkey(b) for b, p in _LP.read_picks(_pk).items() if p == "Pass"}
    cands = [] if paused else load_candidates(a.call_list or os.path.join(run_dir, "call-list.csv"), a.warm_list, today)
    if paused:
        flags.append(f"refill paused by Ryan since {approval['refill_paused'].get('since')}: open slots stay open")
    elif not cands:
        flags.append("no ranked candidates (call-list.csv missing or empty): nothing to fill")
    taken_ids, taken_names = set(), set()
    for tag in REPS:
        for s in reps[tag]["slots"] + reps[tag]["exited"]:
            if s.get("builder"):
                taken_names.add(F.bkey(s["builder"]))
                if s.get("company_id"):
                    taken_ids.add(s["company_id"])
    kept_arms = {}
    for c in cands:
        open_by = {t: [s for s in reps[t]["slots"] if s["status"] == "open"][len(suggested[t]):] for t in active_tags}
        if not any(open_by.values()):
            break
        if F.bkey(c["builder"]) in taken_names or (c["company_id"] and c["company_id"] in taken_ids) or F.bkey(c["builder"]) in passed:
            continue
        _st = (c.get("hs_stage") or "").lower()
        _recent = [d for d in EFF.get(F.bkey(c["builder"], c.get("company_id") or None), []) if d >= (today - timedelta(days=273)).isoformat()]
        if _recent or _st.startswith(("5 - pipeline", "6 - customer", "disqualified")) or \
                (c["company_id"] in life and life[c["company_id"]]["stage"] in ("opportunity", "customer", "164524984")):
            continue   # engaged (an effort inside 9 months) or Pipeline/Customer never takes a slot; HubSpot "Engaged" alone does not block (Ryan, 2026-12-09)
        own = owner_rep(c["owner"])
        if own:
            tgt = own if own in active_tags and open_by.get(own) else None
        else:
            opts = [t for t in active_tags if open_by[t]]
            tgt = sorted(opts, key=lambda t: (-len(open_by[t]), len([x for x in reps[t]["slots"] if x["status"] == "filled"]), TIE_ORDER.index(t)))[0] if opts else None
        if not tgt:
            continue
        if mode == "suggest":
            d_ = days_since(c["filed"], today)
            suggested[tgt].append({"builder": c["builder"], "key": c["key"], "company_id": c["company_id"], "pick": REP_PICK.get(tgt, tgt.title()),
                                   "project": c["project"], "lots": c["lots"], "rank": len(suggested[tgt]) + 1,
                                   "why": ", ".join(x for x in (f"{c['type']} {c['filed']} ({d_} days ago)" if c["type"] and c["filed"] else "",
                                                                 f"{c['lots']} lots" if c["lots"] else "",
                                                                 "no construction loan on record" if c["noLoan"] else "") if x)})
            taken_names.add(F.bkey(c["builder"]))
            if c["company_id"]:
                taken_ids.add(c["company_id"])
            continue
        rep = reps[tgt]
        slot = open_by[tgt][0]
        if tgt not in kept_arms:   # an arm on the funnel log never changes (logged_entries)
            kept_arms[tgt] = logged_entries(tgt, today.isoformat())
        arm_, seq_ = entry_arm(rep, c["builder"], kept_arms[tgt])
        rep["first_alloc"] = rep["first_alloc"] or today.isoformat()
        is_refill = bool(slot.get("vacated_on")) and not slot.get("new_capacity")
        n = slot["slot"]
        d_ = days_since(c["filed"], today)
        why_bits = []
        t_ = c["type"]
        if t_ and c["filed"]:
            why_bits.append(f"{t_} {c['filed']} ({d_} days ago)")
        if c["lots"]:
            why_bits.append(f"{c['lots']} lots")
        if c["noLoan"]:
            why_bits.append("no construction loan on record")
        # one door: the engine's offer at entry rides on the slot's ledger event (check_run one_door; pool.json is rewritten
        # by later same-day refreshes, 2026-12-18)
        try:
            import pool as _POOLE
            _eo = _POOLE.entry_offer(_POOLE.load(today.isoformat()), c["builder"])
        except Exception:
            _eo = None
        slot.clear()
        slot.update({"slot": n, "status": "filled", "builder": c["builder"], "key": c["key"], "company_id": c["company_id"],
                     "owner": c["owner"], "entered": today.isoformat(), "loop_start": next_workday(today).isoformat(),
                     "arm": arm_, "seq": seq_,
                     "project": c["project"], "site_code": c["site_code"], "metro": c["metro"], "type": c["type"],
                     "filed": c["filed"], "lots": c["lots"], "flag": c["flag"], "noLoan": c["noLoan"], "p_financed": c["p_financed"],
                     "why": ", ".join(why_bits), "refill": is_refill,
                     **({"project_set_by": c["project_set_by"]} if c.get("project_set_by") else {}),
                     **({"entry_offer": _eo} if _eo else {}),
                     "from_warm_list": bool(a.warm_list and c["known_builder"])})
        slot_progress(slot, [], today)
        taken_names.add(F.bkey(c["builder"]))
        if c["company_id"]:
            taken_ids.add(c["company_id"])
        refill_log[tgt].append(slot["builder"])
    if mode == "suggest" and any(suggested.values()):
        flags.append("refill suggests, the Pool decides: " + "; ".join(f"{t} {len(v)}" for t, v in suggested.items() if v)
                     + " suggested on the Allocation Pool, waiting for Ryan's release")
    for tag in REPS:
        reps[tag]["suggested"] = suggested[tag]
        for s in reps[tag]["slots"]:
            if s["status"] == "filled" and s.get("entered") == today.isoformat() and "plays" not in s:
                slot_progress(s, [], today)
        reps[tag]["slots"].sort(key=lambda s: s["slot"])

    # a builder filled today links to its HubSpot company too (the link pass above runs before the refill)
    for tag in REPS:
        _own = _TM.field("owner_id").get(tag, "")
        for s in reps[tag]["slots"]:
            if s.get("status") == "filled" and s.get("builder") and not s.get("company_id"):
                best = _REGM.best_company(s["builder"], None, owner_id=_own, state=_st_of(s))
                if best:
                    s["company_id"] = best
                    flags.append(f"{tag}: {s['builder']} linked to HubSpot company {best} (had none)")
    # a same-day removal (rough_remove.py, load_picks.py) lives in the funnel log; a re-run of this day keeps it (Ryan,
    # 2026-12-10: the 20 returned to the Pool must stay on record when the Rough is rebuilt the same day)
    try:
        import rough_events as _RE
        for e in _RE.FN.load():   # every removal record written today, in log order (a re-run may have shortened the list)
            if e.get("stage") != _RE.STAGE or e.get("ts") != today.isoformat() or e.get("rep") not in reps:
                continue
            d = json.loads(e["detail"])
            x = d.get("rec") or {}
            if d.get("kind") != "removed" or x.get("removed_on") != today.isoformat():
                continue
            have = {(y.get("builder"), y.get("removed_on")) for y in reps[e["rep"]].get("removed", [])}
            if (x.get("builder"), x.get("removed_on")) not in have:
                reps[e["rep"]].setdefault("removed", []).append(x)
    except Exception as _e:   # the log is the record; a failure here must not stop the Rough
        flags.append(f"same-day removals not carried from the funnel log: {_e}")
    state = {"date": a.date, "approved": True, "approval": approval,
             "previous_state": (prev_path if not os.path.isabs(prev_path) else os.path.relpath(prev_path, ROOT)) if prev_path else None,
             "rules": {"size": size, "ceiling": ceiling, "ceiling_note": ceiling_note, "loop": LOOP},
             "activity_status": astatus, "flags": flags,
             # Ryan, 2026-12-14 ("make sure to run a HubSpot refresh every time a Build is requested"): the activity
             # files this Rough was built from, by content; refresh_today.py refuses a build whose pull is newer
             "inputs_sha256": inputs_sha256(run_dir),
             "today": {t: {"left": [{"builder": r["builder"], "reason": r["reason"], "slot": r["slot"]} for r in left_today[t]],
                           "filled": refill_log[t]} for t in REPS},
             "reps": reps}
    json.dump(state, open(os.path.join(out_dir, "rough-state.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False, sort_keys=True)
    write_status(os.path.join(out_dir, "rough-status.md"), state, today)
    if BACK and not a.out_dir and not a.no_record:
        import funnel as _FN
        _FN.append([dict(_FN._ev(a.date, x.get("builder"), x.get("company_id"), _FN._site_of(x), "back_in_rough", "not engaged",
                                 "HubSpot said Engaged; no reply, connected call or meeting logged (Ryan, 2026-12-09)", rep=tag,
                                 src="rough.py", project=x.get("project", "")),
                         event_id=f"back:{tag}:{F.bkey(x.get('builder') or '', x.get('company_id') or None)}:{a.date}") for tag, x in BACK])
    if not a.out_dir and not a.no_record:   # a dry run (--out-dir) records nothing
        n_ = len(RE.record(state, a.date, src=f"runs/{a.date}/rough-state.json (rough.py)"))
        print(f"{n_} Rough changes recorded in data/events/funnel.csv (the one record; rough-state.json is its view)")
    # Who is in a Rough: the funnel log is the record and rough-state.json its view (step 6); the split test reads cadence-arms.csv, so it is
    # written from that state every run (PLAN.md section 1 step 3, 2026-12-02).
    arms = [{"date_assigned": s.get("entered") or a.date, "rep": sb.REPS[t][0] if t in sb.REPS else t,
             "position_in_hand": s.get("slot"), "builder": s["builder"], "project": s.get("project", ""),
             "hubspot_company_id": s.get("company_id") or "not in HubSpot", "arm": s.get("arm", ""),
             "refill": "yes" if s.get("refill") else "no", "source": "rough-state.json (rough.py)"}
            for t in reps for s in reps[t]["slots"] if s.get("status") == "filled"]
    if arms:
        with open(os.path.join(out_dir, "cadence-arms.csv"), "w", newline="", encoding="utf-8") as f_:
            w_ = csv.DictWriter(f_, fieldnames=list(arms[0])); w_.writeheader(); w_.writerows(arms)
    print(f"rough-state.json, rough-status.md and cadence-arms.csv written to {out_dir}")
    for t in REPS:
        used = sum(1 for s in reps[t]["slots"] if s["status"] in ("filled", "locked"))
        print(f"  {t}: {used}/{reps[t]['allowed']} slots, left {len(left_today[t])}, filled {len(refill_log[t])}")
    return 0


def write_status(path, state, today):
    L = [f"## Rough status per rep, {state['date']}", "",
         f"Approved by {state['approval'].get('approved_by')} ({state['approval'].get('approved_on', 'date not on record')}). "
         f"Activity: {state['activity_status']}. Only activity dated before {state['date']} counts; a slot vacated on day N refills on day N+1.", "",
         "| Rep | Slots used / allowed | Left today | Filled today (initial / refilled) | Calls logged (15 bd) | Plays on time (15 bd) | Growth check |",
         "|---|---|---|---|---|---|---|"]
    for t, rep in state["reps"].items():
        used = sum(1 for s in rep["slots"] if s["status"] in ("filled", "locked"))
        filled = [s for s in rep["slots"] if s["status"] == "filled" and s["entered"] == state["date"]]
        ref = sum(1 for s in filled if s.get("refill"))
        g = rep["growth_check"] or {}
        cl = f"{g['calls_logged']} of {g['calls_due']}" if g.get("calls_due") else "not on record"
        ot = f"{g['plays_on_time']} of {g['plays_due']} ({g['on_time_pct']}%)" if g.get("plays_due") else "not on record"
        left = ", ".join(f"{x['builder']} ({x['reason']})" for x in state["today"][t]["left"]) or "none"
        L.append(f"| {rep['name']} | {used} / {rep['allowed']} | {left} | {len(filled)} ({len(filled) - ref} / {ref}) | {cl} | {ot} | {g.get('verdict', 'not on record')} |")
    L += ["", "Window for the growth check: " + (list(state["reps"].values())[0]["growth_check"] or {}).get("window", ["", ""])[0] + " to " +
          (list(state["reps"].values())[0]["growth_check"] or {}).get("window", ["", ""])[1] +
          f". Ceiling {state['rules']['ceiling']} ({state['rules']['ceiling_note']}).",
          "Definitions: a play is on time when its Loop step is done on or before its due business day; every call must be logged with a disposition.", ""]
    if state["flags"]:
        L += ["**Flags:**"] + [f"- {f}" for f in state["flags"]] + [""]
    for t, rep in state["reps"].items():
        L += [f"### {rep['name']}: refills today", ""]
        L += [f"- slot {s['slot']}: {s['builder']} ({s['arm']}; {s['project']}; {s['metro']})" for s in rep["slots"]
              if s["status"] == "filled" and s["entered"] == state["date"]] or ["- none"]
        lk = [s for s in rep["slots"] if s["status"] == "locked"]
        if lk:
            L += ["", f"Locked: waiting on {rep['name']}'s engagement check (Call Sheets tab):"]
            L += [f"- slot {s['slot']}: {s['builder']} (engaged; locked since {s.get('locked_on', '')})" for s in lk]
        L.append("")
    open(path, "w", encoding="utf-8").write("\n".join(L))


def test_ceo_step():
    """The Loop's own tests live in scripts/loop.py; here: rough.py hands touches to it and keeps the result (Ryan, 2026-12-10)."""
    d0 = date(2026, 12, 2)
    ev = lambda d, kind="email", ceo=False: {"kind": kind, "date": d, "disposition": "Left voicemail" if kind == "call" else None,
                                             "texted": False, "connected": False, "ceo": ceo}
    s = slot_progress({"arm": "loop"}, [ev(d0, "call"), ev(d0, "call"), ev(d0), ev(d0), ev(d0)], date(2026, 12, 10))
    ok = [[c[0] for c in s["circles"]] == ["g", "x", "r", "r", "o", "o"], s["touches"] == 5, s["steps_done"] == 2,
          not s["loop_summary"]["finished"], LP._test() == 0,
          # Ryan, 2026-12-10 ("A: Pool suggests"): dated refill mode; earlier days replay as "fill"
          refill_mode({"refill_mode": {"value": "suggest", "since": "2026-12-10"}}, date(2026, 12, 10)) == "suggest",
          refill_mode({"refill_mode": {"value": "suggest", "since": "2026-12-10"}}, date(2026, 12, 9)) == "fill",
          refill_mode({}, date(2026, 12, 10)) == "fill"]
    print("rough CEO-step self-test:", "PASS" if all(ok) else f"FAIL {ok}")
    return 0 if all(ok) else 1


ROUGH_INPUTS = ("rough-activity-hubspot.csv", "builder-history.csv", "launch/engage-checks.json")


def inputs_sha256(run_dir):
    """{file: sha256} of the HubSpot activity and Quick-check answers a Rough is built from (missing file = absent)."""
    import hashlib
    out = {}
    for n in ROUGH_INPUTS:
        p = os.path.join(run_dir, n)
        if os.path.exists(p):
            out[n] = hashlib.sha256(open(p, "rb").read()).hexdigest()
    return out


def main():
    if "--test" in sys.argv:
        sys.exit(test_ceo_step() or test_arm_kept())
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", required=True)
    ap.add_argument("--run-dir", default=None, help="default runs/<date>")
    ap.add_argument("--out-dir", default=None, help="default = run dir (use a dry-run folder to test)")
    ap.add_argument("--approval", default=None, help="default <run-dir>/rough-approved.json")
    ap.add_argument("--call-list", default=None)
    ap.add_argument("--warm-list", default=None, help="ranked warm builders with a project (research/warm/warm-ranked.csv shape); put first")
    ap.add_argument("--prev-state", default=None, help="dry runs only: start from this file instead of the funnel log")
    ap.add_argument("--no-record", action="store_true", help="write the view but record nothing in the funnel log")
    ap.add_argument("--raw", default=None, help="folder with the K1/K2/CB1 TSVs (default <run-dir>/scoreboard-raw)")
    ap.add_argument("--events", default=None)
    ap.add_argument("--checks", default=None, help="engage_checks JSON (default <run-dir>/launch/engage-checks.json)")
    ap.add_argument("--lifecycle", default=None, help="company_id,lifecyclestage,engaged_date CSV (default <run-dir>/rough-lifecycle.csv)")
    ap.add_argument("--rules", default=os.path.join(ROOT, "rules", "prioritization.json"))
    sys.exit(run(ap.parse_args()))


if __name__ == "__main__":
    main()
