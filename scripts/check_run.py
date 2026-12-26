#!/usr/bin/env python3
"""Check every Worker's output from one morning run, by code (phase 2 of the always-on Strategist; Ryan, 2026-12-01:
"yes, build the checks"). A Worker's output is checked before a rep or Ryan relies on it; nothing is trusted on the
Worker's own word. Every check is a rule Ryan already set; none adds a rule.

    python3 -I scripts/check_run.py --date 2026-12-01            all checks, writes runs/<date>/checks.md
    python3 -I scripts/check_run.py --date 2026-12-01 --only briefs,rough
    python3 -I scripts/check_run.py --date 2026-12-01 --no-write   print only
    python3 -I scripts/check_run.py --test                        proves each check can fail (planted errors)

Exit 1 when any check has a finding. A check whose input file is missing reports "not produced", which is a finding
for the Workers that ran. Stdlib only; reads the run folder, writes only checks.md.
"""
import argparse, collections, csv, glob, importlib.util, json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = ("ranked", "next up", "needs a person")
SCREEN = ("yes", "unsure", "no entity", "no data", "no")
WINDOW = ("in window", "infill", "not in a window")
SB_SECTIONS = ["Blocked / flagged", "Headline", "Engaged", "New builders per rep", "Cadence", "Activity logged",
               "Weekly view", "Not logged / data gaps", "Queries", "Check", "Trailing 8 weeks"]


def rd(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def slug_words(s):
    return set(norm(s.replace("&", " and ")).split())


def held_names(root):
    return set(FACTS.held_names())   # one home: scripts/facts.py


# ---------------------------------------------------------------- Builder Prioritization: the Call List
def check_call_list(run, root):
    p = os.path.join(run, "call-list.csv")
    if not os.path.exists(p):
        return ["call-list.csv not produced"]
    rows, bad = rd(p), []
    rules = json.load(open(os.path.join(root, "rules", "prioritization.json"), encoding="utf-8"))
    unverified = {u["key"] for u in rules.get("builder_unverified", {}).get("rows", [])}
    for c in ("builder", "key", "section", "site_code", "entered_stage_on", "loan_screened", "flag"):
        if rows and c not in rows[0]:
            bad.append(f"missing column {c}")
    if bad:
        return bad
    has_window = "call_window" in rows[0]
    seen = set()
    for r in rows:
        if r["section"] not in LIVE:
            continue
        b = r["builder"]
        if b in seen:
            bad.append(f"{b}: listed twice")
        seen.add(b)
        if r["key"] in unverified:
            bad.append(f"{b}: builder unverified ({r['key']}) must not reach a rep list (Ryan, 2026-11-29)")
        if r["loan_screened"] not in SCREEN:
            bad.append(f"{b}: loan_screened '{r['loan_screened']}' is not a known value")
        if has_window and r["call_window"] not in WINDOW:
            bad.append(f"{b}: call_window '{r['call_window']}' is not a known value")
        if r["section"] == "ranked":
            if not re.match(r"\d{4}-\d{2}-\d{2}$", r["entered_stage_on"] or ""):
                bad.append(f"{b}: ranked with no dated record (entered_stage_on '{r['entered_stage_on']}')")
            if r["loan_screened"] == "no":
                bad.append(f"{b}: ranked but never loan-screened")
            if r["loan_screened"] == "no data" and "no mortgage data" not in r["flag"]:
                bad.append(f"{b}: no mortgage data but not flagged (Ryan, 2026-12-01)")
        if r["section"] == "needs a person" and has_window and r["call_window"] != "in window":
            bad.append(f"{b}: held for a loan screen although no project is in a call window (Ryan, 2026-12-01)")
    return bad


# ---------------------------------------------------------------- Scoreboard
def check_scoreboard(run, root):
    p, dp = os.path.join(run, "scoreboard.md"), os.path.join(run, "scoreboard-data.json")
    if not os.path.exists(p) or not os.path.exists(dp):
        return ["scoreboard.md or scoreboard-data.json not produced"]
    text = open(p, encoding="utf-8").read()
    heads = [h.strip() for h in re.findall(r"^## (.+)$", text, flags=re.M)]
    bad = []
    for i, want in enumerate(SB_SECTIONS):
        if i >= len(heads) or not heads[i].startswith(want):
            bad.append(f"section {i + 1} should start '{want}', found '{heads[i] if i < len(heads) else 'nothing'}' (fixed layout)")
    if len(heads) > len(SB_SECTIONS):
        bad.append(f"extra sections: {heads[len(SB_SECTIONS):]}")
    d = json.load(open(dp, encoding="utf-8"))
    h = d.get("headline", {})
    m = re.search(r"Capital Team this month:\s+\*\*(\d+)\*\*", text)
    if not m:
        bad.append("headline number not found on the screen")
    elif int(m.group(1)) != h.get("capital_review_this_month"):
        bad.append(f"headline shows {m.group(1)} Projects to Capital Review, the data file says {h.get('capital_review_this_month')}")
    m = re.search(r"last month:\s+(\d+)", text)
    if m and int(m.group(1)) != h.get("capital_review_last_month"):
        bad.append(f"headline shows last month {m.group(1)}, the data file says {h.get('capital_review_last_month')}")
    if d.get("run_date") and d["run_date"] != os.path.basename(os.path.normpath(run)) and not run.startswith(tempfile.gettempdir()):
        bad.append(f"data file is for {d['run_date']}, not this run")
    # Needs attention is typed items (Ryan, 2026-12-07: "visually determined Intuitively"): each has a known kind, an owner,
    # an action and a source, so no block shows without who acts and where the number came from
    sp = os.path.join(run, "launch", "scoreboard.html")
    if os.path.exists(sp):
        m = re.search(r"const D=(\{.*?\});\n", open(sp, encoding="utf-8").read(), flags=re.S)
        try:
            att = json.loads(m.group(1)).get("attention") if m else None
        except ValueError:
            att = None
        if att is None:
            bad.append("scoreboard page has no Needs attention items (D.attention)")
        else:
            kinds = {"late_loop", "logging_gap", "hold_no_reason", "data_check", "not_tracked", "decision",
                     "stuck_deal", "no_next_step", "unlinked_deals"}   # the Scoreboard deal items (2026-12-14)
            for it in att:
                miss = [k for k in ("owner", "action", "source") if not str(it.get(k) or "").strip()]
                if it.get("kind") not in kinds or miss:
                    bad.append(f"Needs attention item '{it.get('title', '?')}': kind {it.get('kind')!r}, missing {miss}")
    return bad


# ---------------------------------------------------------------- The Rough (script output)
def rough_state(run):
    p = os.path.join(run, "rough-state.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def check_rough(run, root):
    st = rough_state(run)
    if st is None:
        return ["rough-state.json not produced"]
    if not st.get("approved"):
        return [f"the Rough did not run: {st.get('reason') or st.get('message')}"]
    bad, held, where = [], held_names(root), {}
    # The size comes only from the rules (Ryan, 2026-12-10, systems-engineer change S4: no silent fallback)
    size = st.get("rules", {}).get("size")
    if size is None:
        return ["rough-state.json carries no rules.size: the Rough size must come from rules daily_cap.hand_per_rep_per_loop"]
    seedp = os.path.join(root, "rules", "rough-seed.json")
    seed = json.load(open(seedp, encoding="utf-8")) if os.path.exists(seedp) else None
    for tag, rep in st["reps"].items():
        filled = [s for s in rep["slots"] if s["status"] == "filled"]
        if len(rep["slots"]) > size or rep.get("allowed", size) > size:
            bad.append(f"{tag}: {len(rep['slots'])} slots, the Rough is {size} and does not grow (Ryan, 2026-12-01)")
        for s in filled:
            if s["builder"] in where:
                bad.append(f"{s['builder']}: in both {where[s['builder']]}'s and {tag}'s Rough")
            where[s["builder"]] = tag
            if norm(s["builder"]) in held:
                bad.append(f"{tag}: {s['builder']} is a held name (not a builder, or not yet mapped to one)")
            want = "loop" if s.get("seq", 1) % 2 == 1 else "control"
            if s.get("arm") != want:
                bad.append(f"{tag}: {s['builder']} entry {s.get('seq')} should be {want}, is {s.get('arm')}")
        _ap = st.get("approval", {})
        _sug = (_ap.get("refill_mode") or {}).get("value") == "suggest" and str(st.get("date", "")) >= str((_ap.get("refill_mode") or {}).get("since") or "9")
        if (_ap.get("refill_paused") or {}).get("value") is True or _sug:
            # pool_door (Ryan, 2026-12-10, "A: Pool suggests"): a builder enters a Rough only through a released board pick
            for s in filled:
                # SE fix (one door): the refill sets project_set_by too; only a released board pick counts as the door
                if s.get("entered") == st.get("date") and not str(s.get("project_set_by") or "").startswith("Ryan's pick on the allocation board"):
                    bad.append(f"{tag}: {s['builder']} entered the Rough today without a released pick on the Allocation Pool"
                               + (" (Ryan, 2026-12-10: the Pool is the only door)" if _sug else " while the refill is paused (Ryan, 2026-12-03)"))
        if seed:
            gone = {x["builder"] for x in rep.get("exited", [])} | {x["builder"] for x in rep.get("removed", [])}
            for s in seed["reps"].get(tag, {}).get("slots", []):
                if s["status"] == "filled" and s["builder"] not in {x["builder"] for x in filled} | gone:
                    bad.append(f"{tag}: Ryan's pick {s['builder']} is no longer in the Rough and has no recorded exit")
    return bad


# ---------------------------------------------------------------- Outreach Prep: briefs
def brief_files(run):
    return sorted(f for f in glob.glob(os.path.join(run, "briefs", "*.md")) if os.path.basename(f) != "INDEX.md")


_spf = importlib.util.spec_from_file_location("facts", os.path.join(ROOT, "scripts", "facts.py"))
FACTS = importlib.util.module_from_spec(_spf); _spf.loader.exec_module(FACTS)
_spb = importlib.util.spec_from_file_location("bf", os.path.join(ROOT, "scripts", "brief_facts.py"))
BF = importlib.util.module_from_spec(_spb); _spb.loader.exec_module(BF)
IGNORE_PAUSE = False   # the self-test checks the brief rules with the pause off


def briefs_paused(root):
    p = os.path.join(root, "rules", "workers.json")
    if IGNORE_PAUSE or not os.path.exists(p):
        return False
    op = json.load(open(p, encoding="utf-8")).get("outreach_prep", {})
    # Ryan, 2026-12-18: back on for call-sheet email drafts only; briefs stay off unless "briefs" is in its scope
    return bool(op.get("paused")) or ("scope" in op and "briefs" not in op["scope"])


def check_briefs(run, root):
    d = os.path.join(run, "briefs")
    if briefs_paused(root):   # Ryan, 2026-12-01: "pause sending the Briefs until we've refined the templates"
        since = json.load(open(os.path.join(root, "rules", "workers.json"), encoding="utf-8"))["outreach_prep"].get("since", "")
        if os.path.basename(os.path.normpath(run)) <= since:
            return []   # the pause began during this run's day (Ryan, 2026-12-10): briefs written before it stand
        return ["briefs were written while Outreach Prep is paused or scoped to call-sheet drafts (rules/workers.json)"] if brief_files(run) else []
    tb = BF.check_template()
    if tb:
        return tb
    if not os.path.isdir(d) or not brief_files(run):
        return ["no briefs produced"]
    bad, held = [], held_names(root)
    rules = json.load(open(os.path.join(root, "rules", "prioritization.json"), encoding="utf-8"))
    unverified = {norm(u["key"].split("|", 1)[1]) for u in rules.get("builder_unverified", {}).get("rows", [])}
    st = rough_state(run)
    rough = {}
    if st and st.get("approved"):
        for tag, rep in st["reps"].items():
            for s in rep["slots"]:
                if s["status"] == "filled":
                    rough[s["builder"]] = tag
    index = open(os.path.join(d, "INDEX.md"), encoding="utf-8").read() if os.path.exists(os.path.join(d, "INDEX.md")) else ""
    if not index:
        bad.append("briefs/INDEX.md not produced")
    briefed = {}
    for f in brief_files(run):
        name = os.path.basename(f)
        text = open(f, encoding="utf-8").read()
        lines = [l for l in text.split("\n") if l.strip()]
        first = lines[0] if lines else ""
        builder = first.split("·")[0].strip()
        briefed[builder] = name
        # Ryan, 2026-12-02: the brief is the call sheet's content, as text (scripts/brief_facts.py); openers only in the email drafts
        if not first.startswith("# ") or "·" not in first:
            bad.append(f"{name}: first line is not '# <Builder> · <project>, <metro>'")
        builder = first.lstrip("# ").split("·")[0].strip(); briefed.pop(first.split("·")[0].strip(), None); briefed[builder] = name
        at = [text.find(f"**{lab}") for lab in BF.SECTIONS]
        if -1 in at or at != sorted(at):
            bad.append(f"{name}: sections are not the call sheet's, in its order (missing or out of order: "
                       + ", ".join(l for l, i in zip(BF.SECTIONS, at) if i == -1) + ")")
        if BF.OPENER_RX.search(text):
            bad.append(f"{name}: prints an opener or the tagline (Ryan, 2026-12-02: openers only in the email drafts)")
        if norm(builder) in unverified:
            bad.append(f"{name}: builder is on the unverified list and must not be briefed")
        if norm(builder) in held:
            bad.append(f"{name}: builder is a held name (not a builder, or not yet mapped)")
        if rough and not any(slug_words(builder) <= slug_words(b) or slug_words(b) <= slug_words(builder) for b in rough):
            bad.append(f"{name}: a brief for {builder}, which is in no rep's Rough")
    if rough:
        for b in rough:
            got = any(slug_words(b) <= slug_words(x) or slug_words(x) <= slug_words(b) for x in briefed)
            # explained = named on an INDEX line that says "not briefed" or "carried from" (first two words of the name)
            w_ = norm(b).split()
            phrases = [" ".join(w_[:2])] + ([w_[0]] if len(w_[0]) >= 6 else [])   # a distinctive first word also counts
            explained = any(ph in norm(l) for ph in phrases for l in index.split("\n") if re.search(r"not briefed|carried from", l, flags=re.I))
            if not got and not explained:
                bad.append(f"{b} ({rough[b]}'s Rough): no brief, and INDEX.md does not say why")
    return bad


# ---------------------------------------------------------------- Strategist: Ron's list
def check_ron(run, root):
    p = os.path.join(run, "ron-hubspot.md")
    if not os.path.exists(p):
        return ["ron-hubspot.md not produced"]
    bad, n = [], 0
    for line in open(p, encoding="utf-8"):
        if not line.startswith("|") or re.match(r"\|\s*(#|-+)\s*\|", line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 4:
            bad.append(f"line '{cells[0][:12]}': fewer than four cells (number, builder, change, why)")
            continue
        n += 1
        num, who, change, why = cells[0], cells[1], cells[2], " | ".join(cells[3:])
        for label, v in (("builder or record", who), ("what to change", change), ("why", why)):
            if not v:
                bad.append(f"line {num}: no {label}")
        if re.search(r"\bHOLD\b", who + " " + change) and re.search(r"owner", change, flags=re.I) and not re.search(r"no (owner )?change|stays", change, flags=re.I):
            bad.append(f"line {num}: an owner change on a HOLD deal (Ryan, 2026-11-28: never a candidate)")
    if n == 0:
        bad.append("no lines found in the table")
    return bad


# ---------------------------------------------------------------- Strategist: the note and the dashboard
def check_note(run, root):
    bad = []
    p, dpath = os.path.join(run, "priorities.md"), os.path.join(run, "dashboard.md")
    if not os.path.exists(p):
        return ["priorities.md not produced"]
    text = open(p, encoding="utf-8").read()
    heads = re.findall(r"^## (.+)$", text, flags=re.M)
    if not heads or not heads[0].startswith("Blocked / flagged"):
        bad.append("priorities.md does not open with 'Blocked / flagged'")
    if not any(h.startswith("Ryan's note") for h in heads):
        bad.append("priorities.md has no 'Ryan's note' section")
    st = rough_state(run)
    if st is not None and not st.get("approved") and "not approved" not in text and "Rep dashboards not updated" not in text:
        bad.append("the Rough did not run and the note does not say so")
    jd = os.path.join(run, "jev-doctor.json")
    if os.path.exists(jd) and json.load(open(jd, encoding="utf-8")).get("ok") is False and "Jev" not in text.split("## ")[1]:
        bad.append("Jev doctor failed and it does not lead Blocked / flagged")
    if not os.path.exists(dpath):
        bad.append("dashboard.md not produced")
    elif "## Blocked / flagged" not in open(dpath, encoding="utf-8").read():
        bad.append("dashboard.md has no 'Blocked / flagged' section")
    return bad


# ---------------------------------------------------------------- one home per fact (PLAN.md section 1)
def check_facts(run, root):
    """The refill, the Call List, the arms file and the call sheets agree on who is in a Rough, which names are held,
    which builders are in a window and which can be reached (scripts/facts.py)."""
    st = rough_state(run)
    if not st or not st.get("approved"):
        return []
    bad, held = [], set(FACTS.held_names())
    date = os.path.basename(run.rstrip("/"))
    cl = {r["builder"]: r for r in rd(os.path.join(run, "call-list.csv"))} if os.path.exists(os.path.join(run, "call-list.csv")) else {}
    on_rec = FACTS.contacts_on_record(os.path.join(run, "phones.csv"))
    filled = [(t, x) for t, r in st["reps"].items() for x in r["slots"] if x.get("status") == "filled"]
    for t, x in filled:
        b = x["builder"]
        if FACTS.bkey(b) in held:
            bad.append(f"{b} ({t}'s Rough) is a held name")
        if x.get("refill") and x.get("entered") == date:
            if cl and (cl.get(b, {}).get("call_window") or "in window") != "in window":
                bad.append(f"{b} filled a slot today but the Call List says '{cl.get(b, {}).get('call_window', 'not on the Call List')}'")
            if on_rec and not FACTS.reachable(x.get("company_id"), on_rec) and not any(FACTS.lead_contacts(date).get(FACTS.bkey(b), (False, False))):
                bad.append(f"{b} filled a slot today with no phone or email on record")
    ap = os.path.join(run, "cadence-arms.csv")
    if os.path.exists(ap) and st.get("date") == date:
        arms = {r["builder"] for r in rd(ap)}
        members = {x["builder"] for _, x in filled}
        for b in sorted(members - arms):
            bad.append(f"{b} is in a Rough but not in cadence-arms.csv (the split test would miss it)")
        for b in sorted(arms - members):
            bad.append(f"{b} is in cadence-arms.csv but in no Rough")
    sd = os.path.join(run, "call-sheets")
    if os.path.isdir(sd) and glob.glob(os.path.join(sd, "*.html")):
        on_sheet = set()
        for f in glob.glob(os.path.join(sd, "*.html")):
            try:
                cards, _ = BF.cards_of(f)
            except SystemExit:
                continue
            on_sheet |= {FACTS.bkey(c.get("sheet_builder") or c["builder"]) for c in cards}   # one identity: builder_id
        for _, x in filled:
            if FACTS.bkey(x["builder"], x.get("company_id")) not in on_sheet and FACTS.bkey(x["builder"]) not in on_sheet:
                bad.append(f"{x['builder']} is in a Rough but on no call sheet")
    return bad


def check_hubspot_fresh(run, root):
    """Ryan, 2026-12-03: "that is absolutely critical upon any update of this artifcat / dashboard". No board or call
    sheet is published on HubSpot data from another day: the history pull and the board pull must both be today's."""
    bad, day = [], os.path.basename(run.rstrip(os.sep))
    hp = os.path.join(run, "raw", "history", "plan.json")
    if not os.path.exists(hp):
        bad.append("HubSpot history pull not run today (raw/history/plan.json missing)")
    else:
        pl = json.load(open(hp, encoding="utf-8"))
        if pl.get("not_read") or "read" not in pl:
            bad.append("HubSpot history pull incomplete: " + ", ".join(pl.get("not_read") or ["--build not run"]))
    bp = os.path.join(run, "launch", "board-hubspot.json")
    if not os.path.exists(bp):
        bad.append("board HubSpot pull not run today (launch/board-hubspot.json missing; scripts/pull_board_hubspot.py)")
    elif json.load(open(bp, encoding="utf-8")).get("_date") != day:
        bad.append("launch/board-hubspot.json is not from today's pull")
    mp = os.path.join(run, "raw", "my-projects", "pulled.json")   # Ryan, 2026-12-07: My Projects has its own pull
    if not os.path.exists(mp) or json.load(open(mp, encoding="utf-8")).get("date") != day:
        bad.append("My Projects pull not run today (raw/my-projects/pulled.json; scripts/pull_my_projects.py)")
    cp = os.path.join(run, "raw", "calendar", "pulled.json")   # Ryan, 2026-12-07: the Scoreboard's 2-week calendar
    if not os.path.exists(cp) or json.load(open(cp, encoding="utf-8")).get("date") != day:
        bad.append("Scoreboard calendar not built today (raw/calendar/pulled.json; scripts/pull_calendar.py)")
    return bad



def check_elementix_fresh(run, root):
    """Ryan, 2026-12-03: "Make sure that Elementix is added to that daily refresh when Priority Projects are added".
    Every Priority project on the board has a usable Elementix loan screen (scripts/board_loan_queue.py): none new to
    Priority and unscreened, none whose loans were only counted. Wake (no mortgage data) is exempt."""
    if not os.path.exists(os.path.join(run, "launch", "allocation.html")):
        return []
    import importlib.util as _u
    sp = _u.spec_from_file_location("board_loan_queue", os.path.join(root, "scripts", "board_loan_queue.py"))
    m = _u.module_from_spec(sp); sp.loader.exec_module(m)
    return [f"Priority project with no usable Elementix screen: {r['builder']} · {r['project']} ({r['why']})"
            for r in m.queue(os.path.basename(run.rstrip(os.sep)), run) if r["blocking"] == "yes"]


def check_priority_dates(run, root):
    """Ryan, 2026-12-06 ("A, and add the check"), after a partial sheet snapshot hid every plat date: every Priority project
    on the board carries its dated signal (a month count), and the newest full snapshot still has plat dates. Undated
    projects belong on Flow ("Waiting on Keenan"), never in a Priority group."""
    p = os.path.join(run, "launch", "allocation.html")
    if not os.path.exists(p):
        return []
    s = open(p, encoding="utf-8").read()
    i = s.find("const D=")
    if i < 0:
        return ["allocation.html has no board data (const D=)"]
    D, _ = json.JSONDecoder().raw_decode(s[i + 8:])
    out = [f"Priority project with no date: {c.get('sheet_builder') or c.get('builder')} · {c.get('project', '')} (group {c.get('band')})"
           for c in D if c.get("band") in (1, 1.3, 1.4, 1.5, 1.6) and c.get("months") is None]
    import importlib.util as _u
    sp = _u.spec_from_file_location("facts", os.path.join(root, "scripts", "facts.py"))
    F_ = _u.module_from_spec(sp); sp.loader.exec_module(F_)
    if not any(v for v in F_.plat_dates().values()):
        out.append("the newest full sheet snapshot has no plat dates (data/sheet-<date>/projects.csv)")
    return out


def check_data_health(run, root):
    """Ryan, 2026-12-04 (data health meter, plan v2): the meter must be built for the run, and none of our own refreshes
    (HubSpot, Elementix) may have failed. A source that is behind (Keenan's sheet, county filings) is not a finding here:
    it goes to the top of Ryan's note with its owner and fix (/daily step 1a5)."""
    p = os.path.join(run, "data-health.json")
    if not os.path.exists(os.path.join(run, "launch", "allocation.html")):
        return []
    if not os.path.exists(p):
        return ["data-health.json not built (scripts/data_health.py --date <today>)"]
    h = json.load(open(p, encoding="utf-8"))
    # Ryan, 2026-12-06 ("a"): the meter must be rebuilt after every HubSpot pull, or the page ages the old pull time
    # live and shows "Refresh failed" while the pull itself worked
    bh = os.path.join(run, "launch", "board-hubspot.json")
    pulled = (json.load(open(bh, encoding="utf-8")).get("_pulled_at") or "") if os.path.exists(bh) else ""
    stale = [f"data-health.json built {h.get('built_at') or 'with no time'}, before the HubSpot pull at {pulled}: "
             "re-run scripts/data_health.py --date <today>, then make_app.py"] if pulled and (h.get("built_at") or "") < pulled else []
    return stale + [f"{v.get('label', k)} refresh failed: {v.get('headline', '')}" for k, v in (h.get("sources") or {}).items()
            if v.get("kind") == "refresh" and v.get("status") == "fail"]


def check_gtm_lockstep(run, root):
    """Ryan, 2026-12-04: "both dashboards should always be in lock step". Whenever the shared app is built, Ryan's
    private copy (scripts/make_gtm_app.py) is built from the same run, no older than it, with today's GTM lists."""
    app = os.path.join(run, "launch", "app.html")
    if not os.path.exists(app):
        return []
    gtm = os.path.join(run, "launch", "gtm-app.html")
    out = []
    if not os.path.exists(gtm):
        out.append("gtm-app.html not built: Ryan's private app is out of step (make_app.py builds both)")
    elif os.path.getmtime(gtm) < os.path.getmtime(app):
        out.append("gtm-app.html is older than app.html: rebuild with make_app.py and publish both")
    if not os.path.exists(os.path.join(run, "gtm-decisions.json")):
        out.append("gtm-decisions.json not written: Ryan's GTM lists show an earlier day")
    return out

def check_county_notes(run, root):
    """County recorder profiles (research/county-process/*.json; Ryan, 2026-12-07): every shown fact has an https source
    and every profile is under 90 days old. Counties with no profile yet are listed by county_info.py --coverage, not failed."""
    import datetime as _dt
    bad = []
    src = os.path.join(run, "county-process") if os.path.isdir(os.path.join(run, "county-process")) else os.path.join(root, "research", "county-process")   # a run-local copy is the self-test's
    for p in sorted(glob.glob(os.path.join(src, "*.json"))):
        try:
            d = json.load(open(p, encoding="utf-8"))
        except ValueError as er:
            bad.append(f"{os.path.basename(p)}: not valid JSON ({er})"); continue
        on = d.get("researched_on", "")
        try:
            age = (_dt.date.fromisoformat(os.path.basename(os.path.normpath(run))) - _dt.date.fromisoformat(on)).days
        except ValueError:
            age = None
        if age is None or age > 90:
            bad.append(f"{os.path.basename(p)}: researched_on '{on}' missing or over 90 days old")
        facts = [f for c in (d.get("counties") or {}).values() for f in [c.get("approver"), c.get("bonding"), c.get("deadline"), *(c.get("steps") or {}).values()] if f]
        facts += [f for rules in (d.get("state_rules") or {}).values() for f in rules]
        for f in facts:
            if not str(f.get("source_url", "")).startswith("https://") or not (f.get("text") or "").strip():
                bad.append(f"{os.path.basename(p)}: a fact without an https source or text: {str(f)[:80]}")
    return bad


def check_engage(run, root):
    """The engagement check (Ryan, 2026-12-07): a builder that left a Rough for an engagement on or after 2026-12-08 either
    holds a locked slot (waiting on the rep) or has the rep's answers on its exit record. No slot opens without an answer."""
    p = os.path.join(run, "rough-state.json")
    st = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    bad = []
    for tag, r in (st.get("reps") or {}).items():
        locked = {x.get("builder") for x in r.get("slots", []) if x.get("status") == "locked"}
        for x in r.get("slots", []):
            if x.get("status") == "locked" and (not x.get("builder") or x.get("check") != "pending"):
                bad.append(f"{tag}: locked slot {x.get('slot')} has no builder or no pending check")
        for x in r.get("exited", []):
            if str(x.get("reason", "")).startswith("engaged") and str(x.get("left_on", "")) >= "2026-12-08" \
                    and x.get("builder") not in locked and not ((x.get("check") or {}).get("financing") or (x.get("check") or {}).get("q1")):
                bad.append(f"{tag}: {x.get('builder')} left for an engagement on {x.get('left_on')}; its slot opened with no answer from the rep")
    return bad


def check_triage_worked(run, root):
    """Ryan, 2026-12-08: a filing from a builder someone already works "should not happen if done correctly". No triage row
    may belong to a builder in a Rough or on a call sheet, or to a HubSpot company in a Rough (scripts/lead_triage.py)."""
    p = os.path.join(run, "lead-triage.json")
    if not os.path.exists(p):
        return []
    rows = json.load(open(p, encoding="utf-8")).get("rows", [])
    sp = os.path.join(run, "rough-state.json")
    ids = set()
    if os.path.exists(sp):
        for r in (json.load(open(sp, encoding="utf-8")).get("reps") or {}).values():
            ids |= {str(x.get("company_id")) for x in r.get("slots", []) if x.get("status") == "filled" and x.get("company_id")}
    bad = []
    for r in rows:
        if (r.get("builder") or "").strip() and "builder_id" in r and not r["builder_id"]:
            bad.append(f"{r.get('builder')} ({r.get('id')}): no builder_id; add it to the registry (scripts/registry.py --build)")
        if r.get("in_rough") or (r.get("on_call_sheet") or "").strip() or (r.get("hubspot_id") and str(r["hubspot_id"]) in ids):
            bad.append(f"{r.get('builder')} ({r.get('id')}): already worked ({r.get('in_rough') or r.get('on_call_sheet') or 'company in a Rough'}) but on the triage list")
    return bad


RULE_HOME = {"rules": os.path.join(ROOT, "rules", "prioritization.json"), "log": os.path.join(ROOT, "rules", "prioritization-log.csv"),
             "scan": [os.path.join(ROOT, "scripts", f) for f in ("lead_triage.py", "verify_rule.py", "load_approved.py", "facts.py")]}
NAME_JOIN_SCAN = [os.path.join(ROOT, "scripts", f) for f in ("lead_triage.py", "rough.py", "rough_kpi.py", "rough_log.py", "load_approved.py",
                                                            "make_callsheets_from_picks.py", "new_leads.py")]
NAME_JOIN = re.compile(r"\b(F|FACTS|R|RL\.R)\.norm\(|(?<![\w.])norm\([^)]*builder")
HARD_CODED = ['"salesqualifiedlead"', '"164524984"', '"Christopher Hubler"', '"488628763"', "habitat for humanity", "held-names.json", "verify.json"]


def check_rules(run, root):
    """Ryan, 2026-12-08: "the rules MUST live in one place only ... and there must be a log kept with the changes, as well
    as a timeline". Fails when rules/prioritization.json changed without a row in rules/prioritization-log.csv, or a script
    that applies the lead rules holds one of them as a literal instead of reading the rules file."""
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import rules_log as RL
    bad = RL.check(RULE_HOME["log"], RULE_HOME["rules"])
    for f in NAME_JOIN_SCAN:   # one identity: builder joins go through F.bkey / registry.py, never a bare name match
        for i, line in enumerate(open(f, encoding="utf-8"), 1):
            if NAME_JOIN.search(line.split("#", 1)[0]):
                bad.append(f"{os.path.basename(f)}:{i} joins builders by name: use F.bkey (scripts/registry.py)")
    for f in RULE_HOME["scan"]:
        for i, line in enumerate(open(f, encoding="utf-8"), 1):
            code = line.split("#", 1)[0]
            for lit in HARD_CODED:
                if lit in code:
                    bad.append(f"{os.path.basename(f)}:{i} hard-codes {lit}: read it from rules/prioritization.json")
    return bad


SCHEMA_HOME = {"pairs": None}   # None = rules/prioritization.json and rules/team.json against schemas/ (the self-test points it at a plant)
TEAM_SCAN = [os.path.join(ROOT, "scripts", f) for f in ("rough_log.py", "rough_kpi.py", "scoreboard_build.py", "funnel.py", "time_split.py",
                                                       "make_callsheets_from_picks.py", "pull_calendar.py", "engagement_rate.py",
                                                       "scoreboard_page.py", "prioritize.py", "data_health.py", "load_approved.py")]
TEAM_LITERALS = ['"404745642"', '"81820750"', '"Mike Lipman"', '"Michael Lipman"', '"Ben Conte"', '"Houston", "Charlotte"']


def check_schema(run, root):
    """Step 3 (Ryan, 2026-12-09: "start step 3, lean rules file with schema"). Fails on any type, required-key or range
    violation in rules/prioritization.json or rules/team.json, and when a script that reads the team holds its own copy
    of a rep or the market order instead of reading rules/team.json through scripts/team.py."""
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import rules_schema as RS
    bad = RS.check(SCHEMA_HOME["pairs"])
    for f in TEAM_SCAN:
        for i, line in enumerate(open(f, encoding="utf-8"), 1):
            code = line.split("#", 1)[0]
            for lit in TEAM_LITERALS:
                if lit in code:
                    bad.append(f"{os.path.basename(f)}:{i} hard-codes {lit}: read it from rules/team.json (scripts/team.py)")
    return bad


ARM_FROZEN_FROM = "2026-12-17"   # rough.entry_arm: an entry's arm is kept from the funnel log


def check_rough_log_parity(run, root):
    """Systems plan step 2: the Rough log now reads the funnel log. Until rough-state.json retires, both must give the same
    rows (rep, builder, entry day, where, result, days, efforts); a difference means the funnel log is missing a fact."""
    date = os.path.basename(run.rstrip("/"))
    if not os.path.exists(os.path.join(ROOT, "data", "events", "funnel.csv")) or not os.path.exists(os.path.join(run, "rough-state.json")):
        return []
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import rough_log as RL, funnel as FN
    ev = [e for e in FN.load() if e["ts"] <= date]
    if not ev:
        return []
    today = RL.R.parse_day(date)
    H = RL.Hist().add_csv(RL.newest("builder-history.csv", date)).add_csv(RL.newest("rough-activity-hubspot.csv", date))
    chk = RL.load_checks(date)
    old = RL.build(json.load(open(os.path.join(run, "rough-state.json"), encoding="utf-8")), H, today, chk)
    new = RL.build(RL.state_from_funnel(ev, date), RL.hist_from_funnel(ev), today, chk)
    f = ("result", "bd_to_first", "bd_to_engage", "calls", "emails", "first_attempt", "left_on")
    k = lambda r: (r["rep"], FACTS.bkey(r["builder"]), r["assigned"], r["where"])
    A, B = {k(r): r for r in old}, {k(r): r for r in new}
    bad = [f"Rough log: {A[x]['builder']} ({x[0]}, {x[2]}, {x[3]}) is in rough-state.json but not in the funnel log" for x in set(A) - set(B)]
    bad += [f"Rough log: {B[x]['builder']} ({x[0]}, {x[2]}, {x[3]}) is in the funnel log but not in rough-state.json" for x in set(B) - set(A)]
    bad += [f"Rough log: {A[x]['builder']} {c}: {A[x][c]} (rough-state) vs {B[x][c]} (funnel log)" for x in set(A) & set(B) for c in f if A[x][c] != B[x][c]]
    # Systems plan step 6: the funnel log is the one record of the Rough; the day's rough-state.json is only its view
    st = json.load(open(os.path.join(run, "rough-state.json"), encoding="utf-8"))
    # CLAUDE.md split test: an entry's arm is set once and never changes. A slot's arm must be the one the funnel log first
    # recorded for that entry (2026-12-17: a re-load flipped Gracepoint Homes from Loop to Control). Entries from
    # ARM_FROZEN_FROM on; earlier flips (PINNACLE HOMES USA, 2026-12-16: control at entry, loop since) predate the fix
    import rough as RO
    _kept = {}
    for t_, rp in st.get("reps", {}).items():
        for s_ in rp.get("slots", []):
            if s_.get("status") != "filled" or str(s_.get("entered") or "") < ARM_FROZEN_FROM or s_.get("arm") not in RO.ARMS:
                continue
            kk = (t_, s_["entered"])
            if kk not in _kept:
                _kept[kk] = RO.logged_entries(t_, s_["entered"], ev)
            was = (_kept[kk].get(FACTS.bkey(s_["builder"])) or {}).get("arm")
            if was and was != s_["arm"]:
                bad.append(f"Rough arm: {s_['builder']} ({t_}, entered {s_['entered']}) is {s_['arm']} in rough-state.json, "
                           f"but the funnel log set it {was} at entry; an arm never changes (rough.entry_arm)")
    if st.get("approved"):
        import rough_events as RE
        bad += [f"Rough view: {x}" for x in RE.view_matches(st, date)]
    return bad


def tracked(pattern):
    """Paths git tracks under ROOT that match a glob (git ls-files)."""
    import subprocess
    r = subprocess.run(["git", "-C", ROOT, "ls-files", "--", pattern], capture_output=True, text=True)
    return [x for x in r.stdout.split("\n") if x]


PII_HOME = {"extra": None}   # self-test only: one planted file scanned as if tracked


def check_pii_tracked(run, root):
    """Ryan, 2026-12-15 (contact-info plan, "The problem is how often this prevents pushes or commits"): one detector
    (lib/pii.py). No tracked file holds a phone or email value: values live in HubSpot, the repo keeps tokens
    ([phone:<hash>] / [email:<domain>:<hash>]). Replaces contacts_git (paid-contact files only, 2026-12-10). The build
    (refresh_today --redact-run) and the commit step (pii.py --clean-staged) keep this at 0; a finding names the file and
    a count, never the value."""
    sys.path.insert(0, os.path.join(ROOT, "lib"))
    import pii
    files = tracked(".")
    if PII_HOME["extra"]:
        files.append(PII_HOME["extra"])
    hits = pii.tracked_findings(root=ROOT, files=files)
    return [f"{f}: {len(h)} contact value(s), first on line {h[0][0]} ({h[0][1]}); keep a HubSpot id or a status, "
            f"or use a fictional fixture (555-01xx, name@x.test)" for f, h in sorted(hits.items())]


def check_release_stale(run, root):
    """Ryan, 2026-12-14 (D-029: "Release button launches the run, morning run as backstop"): a Release press never waits
    silently. Fails on a release doc (the GTM app's loan_requests, saved under raw/loan-requests) still "requested" from an
    earlier day, or "running" since an earlier day: the button's run and this morning's backstop both missed it."""
    d = os.path.join(run, "raw", "loan-requests", "loan_requests")
    day = os.path.basename(run.rstrip("/"))
    bad = []
    for p in sorted(glob.glob(os.path.join(d, "*.json"))):
        try:
            x = json.load(open(p, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if x.get("kind") != "release":
            continue
        st, when = x.get("status"), (x.get("started_at") if x.get("status") == "running" else x.get("at")) or ""
        if st in ("requested", "running") and when[:10] < day:
            bad.append(f"{os.path.basename(p)}: release {st} since {when[:16]} ({len(x.get('ids') or [])} leads); run "
                       f".claude/skills/daily/release.md for it, or mark it blocked with the reason")
    return bad


CONTACT_LEDGER_FROM = {"from": "2026-12-14"}   # the contact ledger starts here; the self-test opens it to its fixture run


def check_contact_record(run, root):
    """Systems review, 2026-12-14: the tracked ledger data/registry/contact-lookups.csv is the one record of contact state
    (has_phone / has_good_email). Fails when a lead in any lead-contacts-elementix.csv on this machine has no ledger row:
    a lookup done without scripts/unlock_queue.py --record, invisible to every other run (the trunk's 4 lookups, 2026-12-14)."""
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import facts as F
    day = os.path.basename(run.rstrip("/"))
    led = F.lookups("9999-12-31")
    bad = []
    for p in sorted(glob.glob(os.path.join(os.path.dirname(run.rstrip("/")), "*", "lead-contacts-elementix.csv"))):
        if p.split(os.sep)[-2] > day or p.split(os.sep)[-2] < CONTACT_LEDGER_FROM["from"]:   # the ledger starts 2026-12-14
            continue
        for r in csv.DictReader(open(p, encoding="utf-8")):
            if r.get("id") and r["id"] not in led:
                bad.append(f"{r['id']} ({r.get('builder', '')}): looked up in {p.split(os.sep)[-2]} but not in the contact ledger; run unlock_queue.py --record --date {p.split(os.sep)[-2]}")
    return bad



# Lead Ledger chunk 1 (Ryan, 2026-12-14, "architecture and data standardization"): the run day's events use only the
# stages and outcomes in rules/lifecycle.json, every funnel stage is in the lifecycle, and the field-ownership view is
# current. The rest of the event contract is reported (scripts/events.py --report) until the chunk-2 migration.
STD_HOME = {"log": None}


def check_standards(run, root):
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import events as EV
    import field_ownership as FO
    day = os.path.basename(run.rstrip("/"))
    life = EV.lifecycle()
    bad = [f"lifecycle: funnel stage {s!r} missing from rules/lifecycle.json" for s in EV._funnel_order() if s not in life["stages"]]
    log = STD_HOME["log"] or EV.LOG
    rows = list(csv.DictReader(open(log, encoding="utf-8"))) if os.path.exists(log) else []
    enforce = life.get("enforce_from") or ""
    if enforce and day >= enforce and os.path.exists(log):
        # Lead Ledger chunk 2, guard 2: a thread on older code rewrites the log without the v2 columns. Fail it loudly.
        with open(log, newline="", encoding="utf-8") as _f:
            _head = next(csv.reader(_f), [])
        _lost = [c for c in ("event_time", "recorded_time", "schema_version") if c not in _head]
        if _lost:
            bad.append(f"event log is missing the v2 columns {_lost}: a writer on old code rewrote it; restore it from git "
                       f"and pull main before writing (data/events/migrations/2026-12-15-v2.json)")
    for r in rows:
        if (r.get("ts") or "")[:10] != day:
            continue
        for k, m in EV.validate(r, life):
            # Lead Ledger chunk 2: from enforce_from, a v2 row (written after the migration) must meet the whole contract
            if k in ("unknown_stage", "unknown_outcome") or (enforce and day >= enforce and str(r.get("schema_version")) == "2"):
                bad.append(f"event {r.get('event_id') or r.get('builder')}: {m} (add it to rules/lifecycle.json or fix the writer)")
    if enforce and day >= enforce:
        bad += [f"event order: {m}" for k, m in EV.order_errors(rows, life) if k == "illegal_order" and f" on {day}" in m]
    bad += ["field ownership: " + x for x in FO.problems()]
    return bad

def check_leads(run, root):
    """Leads plan, chunk 2: runs/<d>/leads.json is the one file for every lead. The triage list and the unlock queue must
    agree with it, and no lead in the Pool (or Ready) may carry a failed gate (PLAN.md section 11, the 6 gates)."""
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import leads as LD
    return LD.views_agree(os.path.basename(run.rstrip("/")), run)


def check_coverage(run, root):
    """D-091 rule 5 (Ryan, 2026-12-21: "each and every one of them processed and run through all gates"): every row of the
    gate run is ready, held with a reason, waiting on a named owner, or listed here because a check never ran; and every
    record of the newest Market Data load has a gate row or a labeled drop (scripts/coverage.py). A warning, never a stop
    of the publish (reference/publish-blockers.json level "lead"); the alert ladder reads runs/<d>/coverage.json."""
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import coverage as CV
    if not os.path.exists(os.path.join(run, "gates.json")):
        return []   # a run before the gate engine (2026-12-15) has no gate run to count
    d = os.path.basename(run.rstrip("/"))
    why = CV.stale(d, root, run)   # the count itself must have run on today's gate run (alert ladder, D-091 rule 6)
    return ([f"coverage: {why}: run scripts/coverage.py --date {d}"] if why else []) + CV.findings(d, root, run)


SHEET_HOME = {"root": None}   # None = the repo; the self-test points it at a plant


def check_sheet_snapshot(run, root):
    """Every row of the stored workbook copy's consolidated tab is in the day's snapshot data/sheet-<d>/consolidated.csv
    (the only file the gate engine reads; by project + builder, the snapshot's own key). 2026-12-23: the snapshot was built
    before Keenan's 32 Jacksonville rows were copied in, so 0 of 33 reached the gates. Clears by
    load_watch.py --rebuild-sheet (data-refresh.md step 2, the snapshot check)."""
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import load_watch as LW
    d = os.path.basename(run.rstrip("/"))
    G = LW.sheet_gap(d, SHEET_HOME["root"] or ROOT)
    return [f"sheet snapshot: {len(G)} row(s) of the workbook copy are not in data/sheet-{d}/consolidated.csv, so they never reach "
            f"the gates (e.g. {'; '.join((x['builder'] or '?') + ' · ' + x['project'] + ' (' + x['source_tab'] + ')' for x in G[:3])}): "
            f"run python3 -I scripts/load_watch.py --date {d} --rebuild-sheet"] if G else []


PROCESSING_FORCE = {"on": None}   # self-test only: run the check whatever the switch says


def check_processing(run, root):
    """D-104 (Ryan, 2026-12-22: "The data refresh is a process. It can't be accountable"): while runs/<d>/processing-todo.csv
    lists a check not run, the Builder Prioritization and Processing agent must have worked it: its processing-report.json
    covers exactly this todo and names why each row is still not run and who it waits on (scripts/coverage.py --report)."""
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import coverage as CV
    rules = json.load(open(os.path.join(root or ROOT, "rules", "prioritization.json"), encoding="utf-8"))
    if not (PROCESSING_FORCE["on"] or ((rules.get("fixes") or {}).get("processing_step") or {}).get("on")):
        return []   # fix 3 ships behind its switch (Ryan, 2026-12-23: every fix ships behind a switch; one goes live per day)
    return CV.report_findings(run)


def check_pulls(run, root):
    """Systems plan step 4 (Ryan, 2026-12-09: "Pulls are scripts with schemas; nothing typed by hand"): every pulled file in
    the run matches its schema in schemas/pulls/, and a pull that was planned (raw/<pull>/plan.json) was built."""
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import pulls as PL
    bad = []
    for f in PL.pulled_files():
        p = os.path.join(run, f)
        stem = PL.schema_for(f).get("raw", "").rstrip("/").split("/")[-1]
        if not os.path.exists(p):
            if stem and os.path.exists(os.path.join(run, "raw", stem, "plan.json")):
                bad.append(f"{f}: planned (raw/{stem}/plan.json) but not built")
            continue
        bad += [f"{f}: {e}" for e in PL.validate(p)]
    return bad


def check_one_build(run, root):
    """Systems plan step 5 (one build, no live patching): the published apps in launch/ are exactly what make_app.py builds
    from the run's sources now. A hand edit, or a source changed after the build, fails; the fix is
    scripts/refresh_today.py (rebuild), never editing the HTML."""
    date = os.path.basename(run.rstrip("/"))
    L = os.path.join(run, "launch")
    if not os.path.exists(os.path.join(L, "app.html")):
        return []
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import make_app as MA
    bad = []
    man = os.path.join(L, MA.MANIFEST)
    m = json.load(open(man, encoding="utf-8")).get("outputs", {}) if os.path.exists(man) else {}
    tmp = tempfile.mkdtemp(prefix="one-build-")
    try:
        MA.build_all(date, tmp)
        for f in MA.OUTPUTS:
            p = os.path.join(L, f)
            if not os.path.exists(p):
                continue
            if not m.get(f):
                bad.append(f"{f}: no build record (launch/build.json): not built by make_app.py")
            elif MA.sha(p) != m[f]:
                bad.append(f"{f}: edited after make_app.py built it (hash differs from launch/build.json)")
            if MA.sha(p) != MA.sha(os.path.join(tmp, f)):
                bad.append(f"{f}: differs from what make_app.py builds from today's sources: run scripts/refresh_today.py")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return bad


def check_engaged_effort(run, root):
    """Ryan, 2026-12-09: "Engaged should only be when the prospect has made an effort, a voicemail does not count" (a
    connected call counts). Every builder that left a Rough as engaged on or after 2026-12-08 has an effort of its own
    since it entered: an inbound email or call, a connected call or a meeting (facts.efforts)."""
    p = os.path.join(run, "rough-state.json")
    st = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    sys.path.insert(0, os.path.join(root, "scripts"))
    import facts as _F
    eff = _F.efforts(st.get("date") or os.path.basename(run))
    bad = []
    for tag, r in (st.get("reps") or {}).items():
        for x in r.get("exited", []):
            if not str(x.get("reason", "")).startswith("engaged") or str(x.get("left_on", "")) < "2026-12-08":
                continue
            ds = [d for d in eff.get(_F.bkey(x.get("builder") or "", str(x.get("company_id") or "") or None), []) if d >= str(x.get("entered", ""))]
            if not ds:
                bad.append(f"{tag}: {x.get('builder')} counted as engaged on {x.get('left_on')} with no reply, connected call or meeting logged")
    return bad


def check_hubspot_link(run, root):
    """Ryan, 2026-12-09: "the missing HubSpot IDs Is problematic, It tells me that the seamless Integration does not work."
    Every builder in a Rough (filled or locked slot) carries a HubSpot company id, or the daily lookup found none and it
    waits to be created on Release (data/registry/hubspot-lookup.csv verdict "none"). A blank id hides the rep's calls."""
    p = os.path.join(run, "rough-state.json")
    st = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    lk = os.path.join(root, "data", "registry", "hubspot-lookup.csv")
    none = {r["builder"] for r in rd(lk) if r.get("verdict") == "none"} if os.path.exists(lk) else set()
    bad = []
    for tag, r in (st.get("reps") or {}).items():
        for x in r.get("slots", []):
            if x.get("status") in ("filled", "locked") and x.get("builder") and not str(x.get("company_id") or "").strip() \
                    and x["builder"] not in none:
                bad.append(f"{tag}: {x['builder']} has no HubSpot company; run scripts/pull_company_match.py and rough.py")
    return bad


def check_touch_on_other_record(run, root):
    """Ryan, 2026-12-10 ("Concept 8 was contacted today and the phone call was logged"; Weaver; South Creek): a touch the
    rep logged must reach the card. A Rough builder showing 0 touches while the day's activity pull holds touches for it
    since it entered (on another of its HubSpot records, or on one of its contacts) fails, naming the record."""
    p = os.path.join(run, "rough-state.json")
    a = os.path.join(run, "rough-activity-hubspot.csv")
    if not (os.path.exists(p) and os.path.exists(a)):
        return []
    st = json.load(open(p, encoding="utf-8"))
    acts = {}
    for r in rd(a):
        if r.get("direction") == "out":
            acts.setdefault(r.get("builder", ""), []).append(r)
    bad = []
    for tag, rep in (st.get("reps") or {}).items():
        for x in rep.get("slots", []):
            if x.get("status") != "filled" or int(x.get("touches") or 0) > 0:
                continue
            hits = [r for r in acts.get(x.get("builder", ""), []) if r.get("date", "") >= str(x.get("entered", ""))]
            if hits:
                ids = sorted({r.get("company_id", "") for r in hits})
                bad.append(f"{tag}: {x['builder']} shows 0 touches but {len(hits)} are logged since {x.get('entered')} "
                           f"(HubSpot record {', '.join(ids)}; the slot tracks {x.get('company_id') or 'none'})")
    return bad


POOL_HOME = {"loaded": None}   # None = runs/<d>/radar-loaded.json (the self-test points it at a plant)


def _RULES():
    return json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))


def check_pool_in_hubspot(run, root):
    """Ryan, 2026-12-10 ("a system that adds companies when leads are identified ... a company without yet allocating to a
    rep"): every builder on the Allocation list (Call List, project in its call window) has a HubSpot company, or a
    ledger row that says why not (possible duplicate, held for Ryan)."""
    cl = os.path.join(run, "call-list.csv")
    if not os.path.exists(cl):
        return []
    sys.path.insert(0, os.path.join(root, "scripts"))
    import registry as _R, release_creates as _RC
    L = _RC.ledger()
    bad = []
    # with the gate engine live on every project (fixes.gate_every_project, D-117), the Allocation list is the engine's Pool:
    # an in-window Call List builder the gates hold (Malibu, Brookson, Newland, 2026-12-24) is not on it
    gp_, pool_b = os.path.join(run, "gates.json"), None
    if ((_RULES().get("fixes") or {}).get("gate_every_project") or {}).get("mode") == "live" and os.path.exists(gp_):
        pool_b = {g.get("builder", "") for g in json.load(open(gp_, encoding="utf-8")).get("rows", [])
                  if g.get("step") == "Pool"}   # "Needs HubSpot" is not on the list yet: it waits for exactly that (Riverside, 2026-12-25)
    for r in rd(cl):
        if (r.get("call_window") or "") != "in window":
            continue
        b = r.get("builder", "")
        if pool_b is not None and b not in pool_b:
            continue
        if (r.get("hubspot_company_id") or "").strip() or _R.best_company(b):
            continue
        led = L.get(_RC.key_of(b)) or {}
        if led.get("status") == "failed" and led.get("note"):
            continue   # held with a reason Ryan sees (possible duplicate)
        bad.append(f"{b} is on the Allocation list with no HubSpot company: run scripts/release_creates.py --plan and create it")
    # D-035 (Ryan, 2026-12-15): a Radar lead in the Pool has its company, a contact and its Lead in HubSpot; no escape. A lead
    # whose builder Ryan already released is past the Pool (the loader flags its gap instead)
    rl = POOL_HOME["loaded"] or os.path.join(run, "radar-loaded.json")
    if os.path.exists(rl) and (_RULES()["intake"].get("hubspot_gate") or {}).get("on"):
        for x in json.load(open(rl, encoding="utf-8")).get("rows", []):
            h = x.get("hubspot")
            if x.get("where") == "Allocation" and not x.get("hubspot_flag") and (h is None or h.get("missing")):
                bad.append(f"{x.get('builder_on_board') or x.get('builder')} ({x.get('id')}) is in the Pool without its HubSpot "
                           + (", ".join(h["missing"]) if h else "check (loaded before the D-035 gate)")
                           + ": rerun scripts/load_approved.py; it waits in 'Needs HubSpot' until the release run creates them")
    return bad


LOOP_HOME = {"scripts": None}   # None = scripts/ (the self-test points it at a plant)
LOOP_COPIES = [(r"\[\s*1\s*,\s*1\s*,\s*3\s*,\s*5\s*,\s*6\s*,\s*8\s*,\s*10\s*\]", "a copy of the Loop's days"),
               (r"def play_schedule\b", "its own Loop schedule"),
               (r"LB_ICONS\s*=", "a hard-coded list of Loop icons"),
               (r'"Email 1",\s*"CEO', "its own list of Loop step names")]


def check_no_old_run_writes(run, root):
    """CLAUDE.md: "Yesterday's files are never overwritten." No script writes into a hard-coded dated run folder
    (make_callsheets_from_picks.py wrote runs/2026-12-01/cadence-arms.csv until 2026-12-13). Reading one is allowed."""
    d = LOOP_HOME["scripts"] or os.path.join(root, "scripts")
    pat = re.compile(r'\bROOT\b[^\n]*"runs",\s*"20\d\d-\d\d-\d\d"')   # the repo's runs/, not a self-test's temp root
    bad = []
    for f in sorted(os.listdir(d)):
        if not f.endswith(".py") or f == "check_run.py":
            continue
        for n, line in enumerate(open(os.path.join(d, f), encoding="utf-8"), 1):
            if pat.search(line) and re.search(r'open\([^#]*,\s*"[wa]"|makedirs\(', line):
                bad.append(f"scripts/{f}:{n} writes into a dated earlier run folder: write to runs/<run date>/ instead")
    return bad


RS_HOME = {"from": "2026-12-15"}   # the first run the rule applies to (the self-test sets it earlier for its plant)


def check_run_status_publish(run, root):
    """Ryan, 2026-12-14 (the morning run published nothing and reported success): from 2026-12-15, a run's run-status.md
    starts with "APPS PUBLISHED: ..." or "APPS NOT PUBLISHED: <reason>" (D-014: the morning run is the publisher)."""
    p = os.path.join(run, "run-status.md")
    day = os.path.basename(run.rstrip(os.sep))
    if not os.path.exists(p) or not re.match(r"\d{4}-\d{2}-\d{2}$", day) or day < RS_HOME["from"]:
        return []
    first = next((l.strip() for l in open(p, encoding="utf-8") if l.strip() and not l.startswith("#")), "")
    if not re.match(r"\**APPS (NOT )?PUBLISHED\b", first):
        return [f"run-status.md does not start with APPS PUBLISHED / APPS NOT PUBLISHED (first line: {first[:80]!r})"]
    return []


ACK_HOME = {"from": "2026-12-15"}   # the first run the rule applies to (the self-test sets it earlier for its plant)


def check_ack_ryan_yes(run, root):
    """Ryan, 2026-12-15 (data freshness: threads passed --ack with their own reason and published 5-hour-old pulls on
    2026-12-11, -14 and -15): a build that publishes past due D-021 fixes carries Ryan's exact words. A d021_ack in
    launch/build.json with no ryan_yes, or one that only repeats the thread's reason, fails."""
    day = os.path.basename(run.rstrip(os.sep))
    p = os.path.join(run, "launch", "build.json")
    if not os.path.exists(p) or not re.match(r"\d{4}-\d{2}-\d{2}$", day) or day < ACK_HOME["from"]:
        return []
    try:
        ack = json.load(open(p, encoding="utf-8")).get("d021_ack")
    except (OSError, ValueError):
        return []
    if not ack:
        return []
    yes = str(ack.get("ryan_yes") or "").strip()
    if not yes or yes == str(ack.get("reason") or "").strip():
        return [f"launch/build.json: published past due D-021 fixes with no Ryan quote (reason: {str(ack.get('reason', ''))[:100]!r}). "
                "Fire the \"Data refresh\" run, or get Ryan's words for --ryan-yes"]
    return []


def check_loop_single_source(run, root):
    """Ryan, 2026-12-10 ("simple architecture ... data organization and systems scaling"): the Loop has one definition
    (rules/prioritization.json "loop") and one function (scripts/loop.py). No other script may carry Loop days, step
    names, icons or its own touch-to-step matching."""
    d = LOOP_HOME["scripts"] or os.path.join(root, "scripts")
    bad = []
    for f in sorted(os.listdir(d)):
        if not f.endswith(".py") or f in ("loop.py", "check_run.py"):
            continue
        txt = open(os.path.join(d, f), encoding="utf-8").read()
        for pat, what in LOOP_COPIES:
            if re.search(pat, txt):
                bad.append(f"scripts/{f} carries {what}: read rules/prioritization.json \"loop\" through scripts/loop.py instead")
    return bad


def _page_data(text):
    """Every JSON value a page assigns to a name (const D=[...], H={...}): the data the page renders."""
    dec, out = json.JSONDecoder(), []
    for m in re.finditer(r"\b[A-Za-z_][A-Za-z0-9_]*\s*=\s*(?=[\[{])", text):
        try:
            out.append(dec.raw_decode(text, m.end())[0])
        except ValueError:
            continue
    return out


def _projects_shown(v, builder="", under_others=False):
    """-> [(builder, site code, project)] for every project a card, slot or board row shows (lead, My Projects row, check,
    "Their other projects")."""
    out = []
    if isinstance(v, dict):
        if v.get("basis") == "rep: not their project":
            # the rep feedback panel (scripts/gate_feedback.py) records the rep's "not theirs" answer itself: that row is
            # the record of the answer, not a card showing the project (Ryan, 2026-12-17: "a")
            return out
        b = v.get("sheet_builder") or v.get("builder") or builder
        name = v.get("project") if isinstance(v.get("project"), str) else (v.get("name") if under_others else None)
        if b and name:
            key = v.get("key") if isinstance(v.get("key"), str) else ""
            out.append((b, str(v.get("site_code") or "") or key.split("|")[0], name))
        for k, x in v.items():
            if isinstance(x, (dict, list)):
                out += _projects_shown(x, b, k == "others")
    elif isinstance(v, list):
        for x in v:
            out += _projects_shown(x, builder, under_others)
    return out


NT_HOME = {"path": None}   # the not-theirs record (None = data/registry/not-theirs.csv); the self-test points it at a plant


def check_not_theirs(run, root):
    """Ryan, 2026-12-10 ("one identity, fixed once"): a project a rep said is not the builder's appears on no card, slot or
    board for the run date (data/registry/not-theirs.csv, decided on or before that date)."""
    sys.path.insert(0, os.path.join(root, "scripts"))
    import registry as _R
    date = os.path.basename(os.path.normpath(run))
    pairs = _R.not_theirs(NT_HOME["path"], as_of=date if re.match(r"\d{4}-\d{2}-\d{2}$", date) else None)
    if not pairs:
        return []
    bad, seen = [], set()
    pages = sorted(glob.glob(os.path.join(run, "launch", "*.html")) + glob.glob(os.path.join(run, "call-sheets", "*.html")))
    for p in pages:
        for v in _page_data(open(p, encoding="utf-8").read()):
            for b, sc, proj in _projects_shown(v):
                k = (os.path.basename(p), b, proj)
                if k not in seen and _R.is_not_theirs(b, sc, proj, pairs=pairs):
                    seen.add(k)
                    bad.append(f"{os.path.relpath(p, run)}: {b} shows {proj}{' (' + sc + ')' if sc else ''}, which a rep said is not theirs")
    return bad


def check_web_presence(run, root):
    """Ryan, 2026-12-10: every lead in runs/<d>/leads.json carries the website fact (facts.web_presence): a value of yes / no /
    unknown and a source kind. Only the verdict is stored: a domain or an email address in the field is itself a finding."""
    p = os.path.join(run, "leads.json")
    if not os.path.exists(p):
        return []
    bad = []
    for x in json.load(open(p, encoding="utf-8")).get("leads", []):
        w = x.get("web_presence") or {}
        if w.get("value") not in ("yes", "no", "unknown") or not w.get("source"):
            bad.append(f"{x.get('id')} {x.get('builder', '')}: no web_presence value")
        elif "@" in json.dumps(w) or set(w) - {"value", "source"}:
            bad.append(f"{x.get('id')} {x.get('builder', '')}: web_presence holds more than the verdict and its source kind")
    return bad


def check_lead_door(run, root):
    """Ryan, 2026-12-11: "leads should NOT make It to the call list without first going through the signal radar door".
    A lead row (site code NL-...) on the day's projects.csv or Call List must be a lead the Radar loader placed in
    Allocation (runs/<d>/radar-loaded.json), or grandfathered (data/registry/lead-door-grandfathered.csv)."""
    date = os.path.basename(os.path.normpath(run))
    rl = os.path.join(run, "radar-loaded.json")
    ok = {x.get("site_code") for x in (json.load(open(rl, encoding="utf-8")).get("rows", []) if os.path.exists(rl) else [])
          if x.get("where") == "Allocation" and x.get("site_code")}
    gf = os.path.join(root, "data", "registry", "lead-door-grandfathered.csv")
    ok |= {r["site_code"] for r in rd(gf)} if os.path.exists(gf) else set()
    # a lead already in a rep's Rough passed the door when it was loaded (load_picks reads the Pool); a later re-check (a web
    # lookup re-run, 2026-12-24: AZ Homes, Bridgeport Homes) never sends it back (Ryan, 2026-12-16: "a project allocated to a
    # rep is never queued for approval again")
    rs = os.path.join(run, "rough-state.json")
    if os.path.exists(rs):
        for b_ in (json.load(open(rs, encoding="utf-8")).get("reps") or {}).values():
            ok |= {x.get("site_code") for x in b_.get("slots", []) if x.get("site_code")}
    bad, seen = [], set()
    for f in (os.path.join(root, "data", f"sheet-{date}", "projects.csv"), os.path.join(run, "call-list.csv")):
        if not os.path.exists(f):
            continue
        for r in rd(f):
            sc = (r.get("site_code") or "").strip()
            if sc.startswith("NL-") and sc not in ok and (f, sc) not in seen:
                seen.add((f, sc))
                bad.append(f"{os.path.basename(f)}: lead {sc} ({r.get('builder', '')}, {r.get('project', '')}) is on the list without "
                           f"passing the Signal Radar (not loaded to Allocation by scripts/load_approved.py)")
    return bad


def check_decisions(run, root):
    """Ryan, 2026-12-11 ("C"): the decisions register is valid (ids, statuses, a trial's review date, what supersedes
    what) and reference/decisions.md is what it generates."""
    sys.path.insert(0, os.path.join(root, "scripts"))
    import decisions as _D
    date = os.path.basename(os.path.normpath(run))
    path = DEC_HOME["path"] or _D.REG
    return _D.check(date if re.match(r"\d{4}-\d{2}-\d{2}$", date) else "2099-01-01", path, DEC_HOME["view"] or _D.VIEW)


DEC_HOME = {"path": None, "view": None}   # None = data/decisions.csv (the self-test points it at a plant)


def check_meter_parity(run, root):
    """Ryan, 2026-12-11 (the meter was wrong three ways in one day; systems-engineer plan, "A"): every Rough meter counts the
    same builders. The Allocation Pool board (launch/allocation.html: rows kept by a rep, and its locked list) must hold
    exactly the builders in each rep's Rough (rough-state.json slots), so the Pool meter, the Call Sheets meter and the
    Rough record agree."""
    sys.path.insert(0, os.path.join(root, "scripts"))
    import team as _T
    bp, sp = os.path.join(run, "launch", "allocation.html"), os.path.join(run, "rough-state.json")
    if not (os.path.exists(bp) and os.path.exists(sp)):
        return []
    vals = _page_data(open(bp, encoding="utf-8").read())
    D = next((v for v in vals if isinstance(v, list) and v and isinstance(v[0], dict) and "sheet_builder" in v[0]), None)
    RS = next((v for v in vals if isinstance(v, dict) and any(isinstance(x, dict) and "locked" in x for x in v.values())), {})
    if D is None:
        return []
    first = {r["tag"]: r["first"] for r in _T.TEAM["reps"]}
    bad = []
    for tag, r in json.load(open(sp, encoding="utf-8")).get("reps", {}).items():
        st = {x["builder"] for x in r.get("slots") or [] if isinstance(x, dict) and x.get("builder")}
        bd = {x.get("sheet_builder") for x in D if x.get("kept") == first.get(tag)}
        lk = {b for _c, b in (RS.get(tag) or {}).get("locked", [])}
        for b in sorted(st - bd):   # one finding per builder, so a new mismatch always shows
            bad.append(f"{first.get(tag, tag)}: {b} is in the Rough but not counted on the Pool meter")
        for b in sorted(bd - st):
            bad.append(f"{first.get(tag, tag)}: {b} is counted on the Pool meter but not in the Rough")
        for b in sorted(lk - st):
            bad.append(f"{first.get(tag, tag)}: {b} is locked on the Pool meter but not in the Rough")
    return bad


def check_web_presence_hold(run, root):
    """Ryan, 2026-12-11 (Web presence, D-020; expert panel: "nothing held on a guess"): every builder in the Pool's
    "Needs review: web presence" group has a complete lookup in data/registry/web-lookups.csv with a "no" answer."""
    bp = os.path.join(run, "launch", "allocation.html")
    if not os.path.exists(bp):
        return []
    sys.path.insert(0, os.path.join(root, "scripts"))
    import facts as _F, web_lookup as _WL
    vals = _page_data(open(bp, encoding="utf-8").read())
    D = next((v for v in vals if isinstance(v, list) and v and isinstance(v[0], dict) and "sheet_builder" in v[0]), [])
    L = _F.web_lookups()
    bad = []
    for c in D:
        if c.get("band") != 1.7:
            continue
        b = c.get("sheet_builder") or c.get("builder") or ""
        r = L.get(_F.bkey(b))
        if not r or not _WL.complete(r) or "no" not in [(r.get(k) or "").lower() for k in ("site_found", "is_builder", "legit")]:
            bad.append(f"{b} is held for web presence without a complete lookup that answered no: run scripts/web_lookup.py --record")
    return bad


def check_one_row_per_builder(run, root):
    """Ryan, 2026-12-11 (noon call: New Home Inc in the Pool while on Ben's call sheet; systems engineer): one builder
    (registry id, facts.bkey) is one row on the Pool board, whatever name a tab gives it."""
    bp = os.path.join(run, "launch", "allocation.html")
    if not os.path.exists(bp):
        return []
    sys.path.insert(0, os.path.join(root, "scripts"))
    import facts as _F
    vals = _page_data(open(bp, encoding="utf-8").read())
    D = next((v for v in vals if isinstance(v, list) and v and isinstance(v[0], dict) and "sheet_builder" in v[0]), [])
    seen, bad = {}, []
    for c in D:
        if not (isinstance(c.get("band"), (int, float)) and c["band"] < 3) and not c.get("kept"):
            continue
        k = _F.bkey(c.get("sheet_builder") or "", str(c.get("hubspot_company_id") or "").strip() or None)
        if k in seen:
            bad.append(f"{c.get('sheet_builder')} and {seen[k]} are one builder ({k}) but two rows on the Pool")
        else:
            seen[k] = c.get("sheet_builder")
    return bad


def check_card_link(run, root):
    """Ryan, 2026-12-11 (Mike: RiverWILD showed no touches; Ben's Impression Homes about to link the Texas company): every
    filled Rough slot points at a HubSpot company that HubSpot returned in today's lookup (not a merged-away id) and that
    is in the builder's own state."""
    sp = os.path.join(run, "rough-state.json")
    if not os.path.exists(sp):
        return []
    sys.path.insert(0, os.path.join(root, "scripts"))
    import facts as _F, registry as _R
    _st = json.load(open(sp, encoding="utf-8"))
    day = _st.get("date") or os.path.basename(run.rstrip(os.sep))
    rows = [r for r in _R.load_lookup() if r.get("company_id")]
    days = sorted({r.get("checked_on") or "" for r in rows})
    day = day if day in days else (days[-1] if days else "")   # an older run (the self-test's) reads the newest lookup
    look = {}
    for r in rows:
        if r.get("checked_on") == day:
            look.setdefault(r["company_id"], r)
    if not look:
        return []
    bad = []
    for tag, rep in (_st.get("reps") or {}).items():
        for s in rep.get("slots") or []:
            cid = str(s.get("company_id") or "")
            if s.get("status") not in ("filled", "locked") or not cid:
                continue
            st = _F.state_of(*((str(s.get("metro") or "").split(" / ") + [""])[:2]))
            if cid not in look:
                bad.append(f"{tag}: {s.get('builder')} links HubSpot {cid}, which HubSpot did not return today (merged or deleted)")
            elif st and look[cid].get("state") and look[cid]["state"] != st:
                same = sorted(i for i, r in look.items() if r.get("state") == st and i != cid
                              and (_R.resolve(r.get("builder")) or r.get("builder")) == (_R.resolve(s.get("builder")) or s.get("builder")))
                if same:   # the builder has a record in its own state, and the card links another state's
                    bad.append(f"{tag}: {s.get('builder')} links HubSpot {cid} ({look[cid]['state']}); its {st} record is {', '.join(same)}")
    # Ryan, 2026-12-13 (RiverWILD follow-up, "single relink step"): no page a rep or Ryan sees carries an id HubSpot merged
    # away (registry.merged_ids, from hs_merged_object_ids): every app page and every call sheet
    gone = _R.merged_ids()
    pages = sorted(glob.glob(os.path.join(run, "launch", "*.html")) + glob.glob(os.path.join(run, "call-sheets", "*.html")))
    for pp in (pages if gone else []):
        txt = open(pp, encoding="utf-8").read()
        for m in re.finditer(r'"(?:hubspot_company_id|hubspot_record_id|company_id)":\s*"?(\d+)"?|(?:company|record/0-2)/(\d+)', txt):
            i_ = m.group(1) or m.group(2)
            if i_ in gone:
                bad.append(f"{os.path.relpath(pp, run)}: carries merged-away HubSpot {i_} (now {gone[i_]})")
    return sorted(set(bad))


def check_held_off_lists(run, root):
    """Ryan, 2026-12-01 (Rock Service Station, LLC removed; rules filters.held_names, facts.held_by_ryan): a name held by hand is on no Call List row,
    no Pool card and no HubSpot create plan row (it reached the Pool and the plan until 2026-12-11)."""
    sys.path.insert(0, os.path.join(root, "scripts"))
    import facts as _F
    held, bad = set(_F.held_by_ryan()), []
    isheld = lambda b: bool(b) and _F.bkey(b) in held
    cl = os.path.join(run, "call-list.csv")
    for r in (rd(cl) if os.path.exists(cl) else []):
        if isheld(r.get("builder", "")):
            bad.append(f"{r['builder']}: a held name on the Call List")
    bp = os.path.join(run, "launch", "allocation.html")
    if os.path.exists(bp):
        vals = _page_data(open(bp, encoding="utf-8").read())
        D = next((v for v in vals if isinstance(v, list) and v and isinstance(v[0], dict) and "sheet_builder" in v[0]), [])
        for c in D:
            if isheld(c.get("sheet_builder") or ""):
                bad.append(f"{c.get('sheet_builder')}: a held name on the Pool board")
    hp = os.path.join(run, "hubspot-creates.json")
    if os.path.exists(hp):
        for o in json.load(open(hp, encoding="utf-8")).get("rows", []):
            if isheld(o.get("builder") or "") and o.get("status") != "held":
                bad.append(f"{o.get('builder')}: a held name in the HubSpot create plan ({o.get('op')})")
    return sorted(set(bad))


def check_pool_card_link(run, root):
    """Ryan, 2026-12-11 (gap 5): a Pool card whose builder has a HubSpot company (registry or the companies this team
    created, data/hubspot-writes.csv) shows that company's link."""
    bp = os.path.join(run, "launch", "allocation.html")
    if not os.path.exists(bp):
        return []
    sys.path.insert(0, os.path.join(root, "scripts"))
    import facts as _F, registry as _R, release_creates as _RC
    made = set()
    for r in _RC.rd(_RC.LEDGER):
        if r.get("op") == "create_company" and r.get("status") == "verified" and str(r.get("company_id") or "").isdigit():
            made |= {r["key"], _F.bkey(r.get("builder") or "")}
    vals = _page_data(open(bp, encoding="utf-8").read())
    D = next((v for v in vals if isinstance(v, list) and v and isinstance(v[0], dict) and "sheet_builder" in v[0]), [])
    bad = []
    for c in D:
        b = c.get("sheet_builder") or ""
        if b and not c.get("hs") and (_R.best_company(b) or _RC.key_of(b) in made or _F.bkey(b) in made):
            bad.append(f"{b}: in HubSpot but its Pool card shows no company link")
    return bad


def check_health_time(run, root):
    """Ryan, 2026-12-11 ("how many time has this happened?" — the fifth wrong HubSpot age): the time the app ages
    (sources.hubspot.at, UTC) must be the oldest of the pull times the same panel lists ("pulled 2:05 PM ET")."""
    p = os.path.join(run, "data-health.json")
    if not os.path.exists(p):
        return []
    h = (json.load(open(p, encoding="utf-8")).get("sources") or {}).get("hubspot") or {}
    at = h.get("at")
    times = re.findall(r"pulled (\d{1,2}:\d{2} [AP]M) ET", " ".join(h.get("detail") or []))
    if not at or not times:
        return []
    if not str(at).endswith("Z"):
        return [f"Data health: HubSpot time {at} is not marked UTC"]
    import datetime as _d
    try:
        from zoneinfo import ZoneInfo
        loc = _d.datetime.fromisoformat(at.replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York"))
    except Exception:
        return []
    shown = loc.strftime("%-I:%M %p")
    oldest = min(times, key=lambda t: _d.datetime.strptime(t, "%I:%M %p"))
    return [] if shown == oldest else [f"Data health: the app ages HubSpot from {shown} ET, but the oldest pull listed is {oldest} ET"]


BLOCK_HOME = {"registry": None, "script": None}   # None = the repo files (the self-test points them at plants)


def refresh_blocks(root=None):
    """check_run keys that can stop a Data refresh (reference/publish-blockers.json refresh_blocks)."""
    try:
        return set(json.load(open(os.path.join(root or ROOT, "reference", "publish-blockers.json"), encoding="utf-8")).get("refresh_blocks") or {})
    except (OSError, ValueError):
        return set()


def check_publish_blockers(run, root):
    """Ryan, 2026-12-15 ("we must stop this from happening", "a"; the mentor's miss 1): any thread can add a check that stops
    the publish. Every id refresh_today.py raises must be in reference/publish-blockers.json, and an "app" check must name
    a step the Data refresh runbook has (clears_by), so no check can block a refresh the refresh cannot clear."""
    reg_p = BLOCK_HOME["registry"] or os.path.join(root, "reference", "publish-blockers.json")
    scr_p = BLOCK_HOME["script"] or os.path.join(root, "scripts", "refresh_today.py")
    try:
        reg = json.load(open(reg_p, encoding="utf-8"))
    except (OSError, ValueError) as e:
        return [f"reference/publish-blockers.json unreadable: {e}"]
    checks = reg.get("checks") or {}
    book = open(os.path.join(root, reg.get("runbook") or ".claude/skills/daily/data-refresh.md"), encoding="utf-8").read()
    bad = []
    for k, v in checks.items():
        lv = v.get("level")
        if lv not in ("app", "lead", "stop"):
            bad.append(f"publish-blockers {k}: level {lv!r} is not app, lead or stop")
        elif lv == "app" and (not v.get("clears_by") or v["clears_by"] not in book):
            bad.append(f"publish-blockers {k}: blocks the publish but the Data refresh runbook has no step {v.get('clears_by')!r} that clears it")
        elif lv == "stop" and not v.get("owner"):
            bad.append(f"publish-blockers {k}: needs a person but names no owner")
    known = set(k for k, _, _ in CHECKS)
    for k in sorted(set(reg.get("refresh_blocks") or {}) - known):
        bad.append(f"publish-blockers refresh_blocks names {k!r}, which is not a check_run key")
    src = open(scr_p, encoding="utf-8").read()
    for k in sorted(set(re.findall(r'_todo\.(?:append|insert)\((?:0, )?\("([^"]+)"', src))):
        if k not in checks:
            bad.append(f"refresh_today.py raises {k!r}, which is not in reference/publish-blockers.json (it would block with no step to clear it)")
    if re.search(r'_todo\.(?:append|insert)\((?:0, )?f?"', src):
        bad.append("refresh_today.py adds an untyped item to _todo: give it an id from reference/publish-blockers.json")
    return bad


ONE_HOME = {"from": "2026-12-17", "runs": None, "funnel": None}   # the one-door cutover; the self-test points these at plants
SLOT_WRITERS = ("rough.py", "load_picks.py", "rough_remove.py")


def _pool_for(day):
    p = os.path.join(ONE_HOME["runs"] or os.path.join(ROOT, "runs"), day, "pool.json")
    return json.load(open(p, encoding="utf-8")).get("rows", []) if os.path.exists(p) else None


def _slot_detail(e):
    """The {"kind", "i", "rec"} body of a rough_record event, or {} (either JSON spelling)."""
    try:
        d = json.loads(e.get("detail") or "{}")
    except ValueError:
        return {}
    return d if isinstance(d, dict) else {}


def _entry_evidence(events):
    """The ledger's durable record of what the gate engine offered when each slot entered (2026-12-18: pool.json for the
    entry day is rewritten by later same-day Data refreshes, and a rule change can flip it, so it cannot prove an entry).
    Returns {(rep, builder, entered): (first entry time, builder ids, offered-at-entry on the slot's own event)} and
    {builder id: [(day, recorded time)]} of the engine's "Pool" step (qualified events)."""
    entries, pooled = {}, collections.defaultdict(list)
    for e in events:
        st = e.get("stage")
        if st == "rough_record":
            d = _slot_detail(e)
            rec = d.get("rec") or {}
            if d.get("kind") != "slot" or not rec.get("entered") or not rec.get("builder") \
                    or not any(w in (e.get("source_ref") or e.get("src") or "") for w in SLOT_WRITERS):
                continue
            k = (e.get("rep") or "", rec["builder"], rec["entered"])
            t0, ids, off = entries.get(k, ("", set(), False))
            t = e.get("recorded_time") or ""
            ids.add(e.get("builder_id") or "")
            entries[k] = (min(x for x in (t0, t) if x) if (t0 or t) else "", ids,
                          off or (rec.get("entry_offer") or {}).get("offer") == "yes")
        elif st == "qualified":
            try:
                en = (json.loads(e.get("detail") or "{}") or {}).get("engine") or {}
            except ValueError:
                en = {}
            if en.get("step") == "Pool" and e.get("builder_id"):
                pooled[e["builder_id"]].append((e.get("ts") or "", e.get("recorded_time") or ""))
    return entries, pooled


def check_one_door(run, root):
    """One door (2026-12-16 plan, agreed by the System Engineer and the GTM Strategist): from the cutover, a builder reaches
    a Rough only through the gate engine. Every slot entered on or after it was offered by the engine when it entered:
    an offered row in its entry day's pool.json, or (that file is rewritten by later same-day refreshes; 2026-12-18) the
    Project Ledger's durable record: the slot's own entry event carries entry_offer.offer=yes, or the engine's "Pool" step
    for that builder was logged on the entry day at or before the slot's first entry event. A slot with neither fails.
    Every callable Pool board row carries its pool.json key; every slot event in the funnel log comes from a slot writer."""
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import pool as PO
    bad, frm = [], ONE_HOME["from"]
    fp = ONE_HOME["funnel"] or os.path.join(ROOT, "data", "events", "funnel.csv")
    events = list(csv.DictReader(open(fp, encoding="utf-8"))) if os.path.exists(fp) else []
    entries, pooled = None, None
    st = rough_state(run) or {}
    for tag, rep in (st.get("reps") or {}).items():
        for s in rep.get("slots") or []:
            if s.get("status") != "filled" or str(s.get("entered") or "") < frm:
                continue
            rows = _pool_for(s["entered"])
            b_id = PO.bid(s["builder"])
            if rows is not None and any(r.get("offer") == "yes" and r.get("builder_id") == b_id for r in rows):
                continue
            if entries is None:
                entries, pooled = _entry_evidence(events)
            t0, ids, off = entries.get((tag, s["builder"], s["entered"]), ("", set(), False))
            ids = {i for i in ids | {b_id} if i}
            ok = bool(t0 or off) and (off or any(day == s["entered"] and (not t0 or not rt or rt <= t0)
                                                 for i in ids for day, rt in pooled.get(i, [])))
            if ok:
                continue
            why = "no pool.json that day" if rows is None else "the gate engine did not offer it"
            bad.append(f"{tag}: {s['builder']} entered {s['entered']} with {why}, and the Project Ledger has no offer at its entry")
    bc = os.path.join(run, "launch", "board-callable.json")
    if os.path.exists(bc):
        bad += [f"Pool board: {r.get('builder')} is callable without a pool.json row" for r in json.load(open(bc, encoding="utf-8")) if not r.get("pool_key")]
    for e in events:
        if e.get("ts", "") >= frm and e.get("stage") == "rough_record" and _slot_detail(e).get("kind") == "slot" \
                and not any(w in (e.get("source_ref") or e.get("src") or "") for w in SLOT_WRITERS):
            bad.append(f"funnel log: a Rough slot for {e.get('builder')} on {e.get('ts')} written by {e.get('source_ref') or e.get('src') or 'unknown'}, not a slot writer")
    return bad


def check_ledger_table(run, root):
    """Ryan, 2026-12-17: "the ledger is the source of truth"; the Builder Signal Master Data Table "needs to align with the
    ledger". Every project row in the day's table (runs/<d>/signal-explorer.csv) has an event on the Project Ledger
    (data/events/funnel.csv) under one of its ledger ids (signal_explorer.ledger_ids)."""
    p = os.path.join(run, "signal-explorer.csv")
    if not os.path.exists(p):
        return []
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import signal_explorer as SE
    fp = ONE_HOME["funnel"] or os.path.join(ROOT, "data", "events", "funnel.csv")
    have = {e.get("project_id") for e in csv.DictReader(open(fp, encoding="utf-8"))} if os.path.exists(fp) else set()
    miss = [r for r in csv.DictReader(open(p, encoding="utf-8")) if not any(i in have for i in SE.ledger_ids(r))]
    bad = [f"Ledger: {len(miss)} project(s) in the table have no Project Ledger event, e.g. "
           + "; ".join(f"{r.get('builder')} · {r.get('project')}" for r in miss[:3])] if miss else []
    # each project's gate result today is its newest engine step on the ledger (funnel.qualified, every origin; D-067)
    gp = os.path.join(run, "gates.json")
    if os.path.exists(gp):
        import ledger_view as LV
        cur = LV.current(os.path.basename(run.rstrip("/")), path=fp)
        G = json.load(open(gp, encoding="utf-8")).get("rows", [])
        off = [g for g in G if (cur.get(g["id"]) or {}).get("step") != g.get("step")]
        extra = sorted(set(cur) - {g["id"] for g in G})
        if off:
            bad.append(f"Ledger: {len(off)} gate result(s) today are not the newest on the Project Ledger (run funnel.py --sync after gates.py), e.g. "
                       + "; ".join(f"{g['id']} ({g.get('step')})" for g in off[:3]))
        if extra:
            bad.append(f"Ledger: {len(extra)} project(s) current on the Project Ledger are not in today's gate run, e.g. " + "; ".join(extra[:3]))
    return bad


VIEWS_HOME = {"log": None}


def check_views_agree(run, root):
    """D-067 (Ryan, 2026-12-17: "yes, the ledger MUST be the source of truth"): every view's totals (projects, per-gate
    held / flag / pass, passed, ready, approved, steps) equal the Project Ledger's for the day (scripts/ledger_view.py):
    the Lead gates page, the Signal Explorer, the Signal Radar, the Held view and the GTM gate feedback panel.
    D-074 (Ryan, 2026-12-17: "The ledger should update all related lead status artifacts"): every live page in
    reference/lead-status-pages.json is covered: its views must be built from the ledger's newest state (same as_of) with
    the same totals, and a live page that recorded nothing today is a finding. Gate Tuning is a dated research snapshot
    (live: false) and is never compared."""
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import ledger_view as LV
    return LV.check(os.path.basename(run.rstrip("/")), run, path=VIEWS_HOME["log"] or ONE_HOME["funnel"] or None)


def _entry_company(events):
    """{(rep, builder, entered): the HubSpot company the resolver gave at entry}, from the earliest slot event on the Project
    Ledger that carries entry_offer.company_id (pool.entry_offer; 2026-12-18: pool.json is rewritten by later same-day runs)."""
    got = {}
    for e in events:
        if e.get("stage") != "rough_record":
            continue
        d = _slot_detail(e)
        rec = d.get("rec") or {}
        cid = str((rec.get("entry_offer") or {}).get("company_id") or "")
        if d.get("kind") != "slot" or not cid or not rec.get("entered") or not rec.get("builder") \
                or not any(w in (e.get("source_ref") or e.get("src") or "") for w in SLOT_WRITERS):
            continue
        k, t = (e.get("rep") or "", rec["builder"], rec["entered"]), e.get("recorded_time") or ""
        if k not in got or (t and t < got[k][0]):
            got[k] = (t, cid)
    return {k: v[1] for k, v in got.items()}


def check_one_resolver(run, root):
    """One resolver (SE): each slot entered on or after the cutover holds the HubSpot company the resolver gave its builder at
    entry. That company is read from the Project Ledger (the slot's own entry event carries entry_offer.company_id; D-056/D-067),
    not from the entry day's pool.json, which later same-day refreshes rewrite (9 times on 2026-12-17). Only a slot entered
    before the writers recorded company_id has no ledger value; for those alone the check falls back to pool.json."""
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import pool as PO
    bad, frm = [], ONE_HOME["from"]
    fp = ONE_HOME["funnel"] or os.path.join(ROOT, "data", "events", "funnel.csv")
    events = list(csv.DictReader(open(fp, encoding="utf-8"))) if os.path.exists(fp) else []
    given = _entry_company(events)
    st = rough_state(run) or {}
    for tag, rep in (st.get("reps") or {}).items():
        for s in rep.get("slots") or []:
            if s.get("status") != "filled" or str(s.get("entered") or "") < frm:
                continue
            cid, src = given.get((tag, s["builder"], s["entered"]), ""), "the Project Ledger"
            if not cid:
                off = next((r for r in (_pool_for(s["entered"]) or []) if r.get("offer") == "yes" and r.get("builder_id") == PO.bid(s["builder"])), None)
                cid, src = str((off or {}).get("company_id") or ""), "pool.json (no company on the ledger for this entry)"
            if cid and cid != str(s.get("company_id") or ""):
                bad.append(f"{tag}: {s['builder']} holds HubSpot {s.get('company_id') or 'none'}; {src} gives {cid}")
    return bad


CHECKS = [("engaged_effort", "Engaged: the prospect made an effort", check_engaged_effort),
          ("hubspot_link", "HubSpot link: every Rough builder has its company", check_hubspot_link),
          ("call_list", "Builder Prioritization: Call List", check_call_list),
          ("scoreboard", "Scoreboard", check_scoreboard),
          ("briefs", "Outreach Prep: briefs", check_briefs),
          ("rough", "The Rough", check_rough),
          ("ron", "Strategist: Ron's list", check_ron),
          ("note", "Strategist: note and dashboard", check_note),
          ("facts", "One home per fact: Rough, arms, sheets", check_facts),
          ("hubspot", "HubSpot fresh: history and board pulled today", check_hubspot_fresh),
          ("elementix", "Elementix: every Priority project loan-screened", check_elementix_fresh),
          ("dates", "Priority dates: every Priority project dated", check_priority_dates),
          ("county", "County notes: every fact sourced, under 90 days old", check_county_notes),
          ("health", "Data health: our refreshes ran", check_data_health),
          ("gtm", "Ryan's private app in lock step", check_gtm_lockstep),
          ("engage", "Engagement checks: no slot opens without the rep's answer", check_engage),
          ("triage", "Triage: no lead from a builder already worked", check_triage_worked),
          ("rules", "Rules: one home, every change logged", check_rules),
          ("schema", "Rules schema: types, required keys, ranges", check_schema),
          ("funnel", "Funnel log: the one record; the Rough view and Rough log match it", check_rough_log_parity),
          ("pulls", "Pulls: every pulled file matches its schema", check_pulls),
          ("build", "One build: published apps match a fresh build", check_one_build),
          ("leads", "Leads: one file; views agree; no failed gate in the Pool", check_leads),
          ("web", "Leads: every lead has its website fact", check_web_presence),
          ("pii_tracked", "Contacts: no tracked file holds a phone or email (lib/pii.py); values live in HubSpot", check_pii_tracked),
          ("release_stale", "Releases: no Release press left waiting past a run", check_release_stale),
          ("contact_record", "Contacts: every lookup is in the tracked contact ledger", check_contact_record),
          ("standards", "Standards: events use the lifecycle's stages; field ownership current", check_standards),
          ("loop", "The Loop: one definition, one function", check_loop_single_source),
          ("touches", "Every logged touch reaches its Rough card", check_touch_on_other_record),
          ("pool_hubspot", "Every Allocation builder has a HubSpot company; a Radar lead also its contact and Lead (D-035)", check_pool_in_hubspot),
          ("not_theirs", "Not theirs: no excluded project on any card or board", check_not_theirs),
          ("lead_door", "Leads: the Signal Radar is the only door to the Call List", check_lead_door),
          ("decisions", "Decisions register: valid, and its view is generated", check_decisions),
          ("meter", "Rough meters: the Pool board holds exactly each rep's Rough", check_meter_parity),
          ("web_hold", "Web presence: nobody held without a complete lookup", check_web_presence_hold),
          ("one_row", "Pool: one row per builder (registry id)", check_one_row_per_builder),
          ("card_link", "Rough: every card links a live HubSpot company in its state", check_card_link),
          ("held_off", "Held names: on no Call List, Pool card or create plan", check_held_off_lists),
          ("pool_link", "Pool: every card in HubSpot shows its company link", check_pool_card_link),
          ("health_time", "Data health: the age shown matches the oldest pull listed", check_health_time),
          ("old_run_write", "No script writes into an earlier run's folder", check_no_old_run_writes),
          ("run_status", "Morning run: run-status says whether the apps were published", check_run_status_publish),
          ("ack_ryan", "Overrides: a build past due fixes carries Ryan's words", check_ack_ryan_yes),
          ("blockers", "Publish blockers: each typed, and each blocking one cleared by a Data refresh step", check_publish_blockers),
          ("one_door", "One door: every Rough slot and callable Pool row comes through the gate engine (pool.json)", check_one_door),
          ("one_resolver", "One resolver: each slot holds the HubSpot company the Project Ledger gives its builder at entry", check_one_resolver),
          ("ledger_table", "Ledger: every project in the Builder Signal Master Data Table is on the Project Ledger", check_ledger_table),
          ("views_agree", "Ledger views: every view's totals equal the Project Ledger's (D-067)", check_views_agree),
          ("coverage", "Coverage: every lead that passes the free gates has every check run, or a named reason (D-091)", check_coverage),
          ("sheet_snapshot", "Sheet snapshot: every row of the stored workbook copy is in the day's snapshot the gates read", check_sheet_snapshot),
          ("processing", "Processing: the agent worked today's check list and named why and who for every check still not run (D-104)", check_processing)]


def run_checks(run, root, only=None):
    out = []
    for key, label, fn in CHECKS:
        if only and key not in only:
            continue
        try:
            found = fn(run, root)
        except Exception as e:                      # a check that cannot run is itself a finding, never a pass
            found = [f"the check could not run: {type(e).__name__}: {e}"]
        out.append((key, label, found))
    return out


def severity(root=None):
    """(flag set, escalate days, publish rule) from rules/prioritization.json "checks" (Ryan, 2026-12-10, "a": severity is
    data; a flag never stops a publish; a blocking check stops it only on a finding the live build did not have)."""
    try:
        c = json.load(open(os.path.join(root or ROOT, "rules", "prioritization.json"), encoding="utf-8")).get("checks") or {}
    except (OSError, ValueError):
        c = {}
    return set(c.get("flag") or []), int(c.get("flag_escalate_days") or 3), c.get("publish_rule") or "no_regression"


def lead_checks(root=None):
    """check_run keys reference/publish-blockers.json types level "lead": listed as warnings, never a stop."""
    try:
        c = json.load(open(os.path.join(root or ROOT, "reference", "publish-blockers.json"), encoding="utf-8")).get("checks") or {}
    except (OSError, ValueError):
        return set()
    keys = {k for k, _, _ in CHECKS}
    return {k for k, v in c.items() if k in keys and v.get("level") == "lead"}


def gate(results, flags, baseline, rule="no_regression"):
    """Pure. results [(key, label, findings)]; baseline {key: [findings]} of the live build, or None (no live build
    known). -> (blocking [(key, new findings)], flagged [(key, findings)]). no_regression: a blocking check stops the
    publish only with findings the live build did not have; all_pass: any finding stops it."""
    blocking, flagged = [], []
    for key, _, found in results:
        if not found:
            continue
        if key in flags:
            flagged.append((key, found))
            continue
        old = set((baseline or {}).get(key, [])) if (rule == "no_regression" and baseline is not None) else set()
        new = [f for f in found if f not in old]
        if new:
            blocking.append((key, new))
    return blocking, flagged


def live_baseline(date, root=None):
    """(path, why) of the newest runs/<d>/launch/build-checks.json with d < date from a build that was published, or
    (None, why). Published = data/publish-ledger.csv has a gtm/reps row stamped that day or the next (UTC, so an evening
    ET publish counts); the ledger's commit column is a code commit, not the run's, so the date is the cross-check. When
    the ledger is unreadable or matches no day, the newest earlier file is used and the reason says so. Used when the
    baseline is missing, e.g. the 5:30 AM run: today's build-checks.json does not exist yet (Ryan: flags never block,
    only new findings block)."""
    import datetime as _dt
    root = root or ROOT
    runs = os.path.join(root, "runs")
    try:
        days = sorted(d for d in os.listdir(runs) if d < date and re.fullmatch(r"\d{4}-\d\d-\d\d", d)
                      and os.path.exists(os.path.join(runs, d, "launch", "build-checks.json")))
    except OSError:
        days = []
    pub = None
    try:
        pub = set()
        for r in csv.DictReader(open(os.path.join(root, "data", "publish-ledger.csv"), encoding="utf-8")):
            if r.get("app") in ("gtm", "reps") and r.get("time_utc"):
                d0 = _dt.date.fromisoformat(r["time_utc"][:10])
                pub |= {d0.isoformat(), (d0 - _dt.timedelta(days=1)).isoformat()}
    except (OSError, ValueError, KeyError):
        pub = None
    for d in reversed(days):
        if pub is not None and d in pub:
            return os.path.join(runs, d, "launch", "build-checks.json"), f"{d} (a build published that day, per the ledger)"
    if days:
        return (os.path.join(runs, days[-1], "launch", "build-checks.json"),
                f"{days[-1]} (newest earlier build; the ledger shows no publish that day)")
    return None, "none found (no earlier build-checks.json): every finding blocks"


def resolve_baseline(date, explicit, root=None):
    """-> (findings dict or None, label). The explicit file when it exists; else the newest published earlier build."""
    path, why = (explicit, "given") if explicit and os.path.exists(explicit) else live_baseline(date, root)
    if path:
        try:
            return json.load(open(path, encoding="utf-8")).get("findings"), (why if path != explicit else explicit)
        except (OSError, ValueError):
            pass
    return None, "none (unreadable): every finding blocks"


def morning_preview(results, base, rule, root=None):
    """Pure. The findings the full 5:30 AM gate (every non-flag check, the baseline rule) would block on:
    [{check, count, first}]."""
    flags, _, _ = severity(root)
    flags = flags | lead_checks(root)
    blocking, _ = gate(results, flags, base, rule)
    return [{"check": k, "count": len(n), "first": n[0][:200]} for k, n in blocking]


def flags_to_open_items(date, flagged, results, days, root=None):
    """Each flag is an open item (data/open-items.csv, owner REPS, id FLAG-<check>): opened the first day it fails, done
    the day it passes; past `days` it says so, for Ron's list or Ryan."""
    path = os.path.join(root or ROOT, "data", "open-items.csv")
    if not os.path.exists(path):
        return
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    cols = list(rows[0].keys()) if rows else ["id", "owner", "item", "unblocks", "status", "source", "opened"]
    by = {r["id"]: r for r in rows}
    fl = dict(flagged)
    for key, label, _ in results:
        i = f"FLAG-{key}"
        if key in fl:
            r = by.get(i) or {c: "" for c in cols}
            if not by.get(i) or r.get("status") == "done":
                r.update({"id": i, "owner": "REPS", "status": "open", "source": "scripts/check_run.py (flag)", "opened": date})
            age = (dt_date(date) - dt_date(r.get("opened") or date)).days
            r["item"] = f"{label}: {len(fl[key])} finding(s), e.g. {fl[key][0][:140]}" + (f" (open {age} days: escalate)" if age > days else "")
            r["unblocks"] = "a true card for the reps"
            by[i] = r
        elif i in by and by[i].get("status") != "done":
            by[i]["status"] = "done"
    out = list(by.values())
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(out)


def dt_date(s):
    import datetime as _dt
    return _dt.date.fromisoformat(str(s)[:10])


def render(date, results):
    L = [f"# Worker output checks, {date}", "",
         "Each Worker's output checked by code (scripts/check_run.py). A finding means the output breaks a rule Ryan set; "
         "the Worker is run once more, and if it fails again the output is held back and this leads Ryan's note.", "",
         "| Worker | Result | Findings |", "|---|---|---|"]
    for key, label, found in results:
        L.append(f"| {label} | {'pass' if not found else 'FAIL'} | {len(found)} |")
    for key, label, found in results:
        if found:
            L += ["", f"## {label}", ""] + [f"- {f}" for f in found]
    return "\n".join(L) + "\n"


def self_test():
    """Copy the newest complete run to a temp folder, plant one error per check, and require each check to catch it."""
    runs = sorted(d for d in glob.glob(os.path.join(ROOT, "runs", "20*")) if os.path.exists(os.path.join(d, "briefs", "INDEX.md"))
                  and os.path.exists(os.path.join(d, "rough-state.json")) and json.load(open(os.path.join(d, "rough-state.json"))).get("approved"))
    if not runs:
        print("self-test: no complete run to test against"); return 1
    src = runs[-1]
    global IGNORE_PAUSE
    IGNORE_PAUSE = True
    tmp = os.path.join(tempfile.mkdtemp(prefix="check-run-"), os.path.basename(src))
    shutil.copytree(src, tmp, ignore=shutil.ignore_patterns("scoreboard-raw", "dryruns", "launch", "*.html", "*.xlsx"))
    os.makedirs(os.path.join(tmp, "launch"), exist_ok=True)   # a clean HubSpot pull for the base case
    json.dump({"_date": os.path.basename(tmp)}, open(os.path.join(tmp, "launch", "board-hubspot.json"), "w"))
    os.makedirs(os.path.join(tmp, "raw", "history"), exist_ok=True)
    json.dump({"read": ["emails-new"], "not_read": []}, open(os.path.join(tmp, "raw", "history", "plan.json"), "w"))
    os.makedirs(os.path.join(tmp, "raw", "my-projects"), exist_ok=True)
    json.dump({"date": os.path.basename(tmp)}, open(os.path.join(tmp, "raw", "my-projects", "pulled.json"), "w"))
    os.makedirs(os.path.join(tmp, "raw", "calendar"), exist_ok=True)
    json.dump({"date": os.path.basename(tmp)}, open(os.path.join(tmp, "raw", "calendar", "pulled.json"), "w"))
    _dk = next((r["key"] for r in rd(os.path.join(tmp, "decisions-loan.csv")) if r.get("decision") == "keep"), "") \
        if os.path.exists(os.path.join(tmp, "decisions-loan.csv")) else ""
    def _board(k, months=3):   # one Priority card: screened and dated (base), or no screen and no date (plant)
        open(os.path.join(tmp, "launch", "allocation.html"), "w").write("const D=" + json.dumps([{"band": 1, "key": k, "sheet_builder": "Test", "project": "Test", "months": months}]) + ";")
    _board(_dk)
    _hp = os.path.join(tmp, "data-health.json")
    json.dump({"sources": {"hubspot": {"label": "HubSpot", "kind": "refresh", "status": "ok"}}}, open(_hp, "w"))
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import make_app as _MA   # both apps built from this run (lock step) by the one build, base case
    _MA.STUB_MISSING = True   # for this whole test process: a fresh checkout lacks the git-ignored call-sheet page, so every
    _MA.build_all(os.path.basename(tmp), os.path.join(tmp, "launch"))   # build here (base, plant, one-build) uses a placeholder
    json.dump([], open(os.path.join(tmp, "gtm-decisions.json"), "w"))
    json.dump({"rows": []}, open(os.path.join(tmp, "lead-triage.json"), "w"))   # base: an empty triage list
    _lh = os.path.join(tmp, "lead-hubspot.json")   # base: a lead pull that matches its schema
    json.dump(json.load(open(os.path.join(ROOT, "schemas", "pulls", "lead-hubspot.json.json")))["example"], open(_lh, "w"))
    _nt = os.path.join(os.path.dirname(tmp), "not-theirs.csv")   # base: an empty not-theirs record
    open(_nt, "w").write("builder_id,builder,site_code,project,source,decided_on\n")
    NT_HOME["path"] = _nt
    base = {k: f for k, _, f in run_checks(tmp, ROOT)}
    _x = json.load(open(_lh)); next(iter(_x["companies"].values()))["deals"] = ""; json.dump(_x, open(_lh, "w"))   # plant: a hand-typed value
    _gp = os.path.join(tmp, "gates.json")   # plant: a lead through the free gates whose loan screen never ran (2026-12-21: 16 of them)
    _gj = json.load(open(_gp)) if os.path.exists(_gp) else {"rows": []}
    _gj["rows"].append({"id": "planted:unrun", "builder": "Planted Builder", "project": "Planted", "step": "held: not_financed",
                        "gates": {"not_financed": {"result": "held", "why": "loan screen not run (held until screened)"}}})
    json.dump(_gj, open(_gp, "w"))
    PROCESSING_FORCE["on"] = True
    with open(os.path.join(tmp, "processing-todo.csv"), "w", newline="") as _f:   # plant: a check list nobody worked (D-104)
        _f.write("id,builder,project,check,how,runs_not_run,since\nplanted:unrun,Planted Builder,Planted,loan screen,x,1,\n")
    _pr = os.path.join(tmp, "processing-report.json")
    if os.path.exists(_pr):
        os.remove(_pr)
    json.dump({"leads": [{"id": "planted", "builder": "Planted Builder", "stage": "Pool", "unlock": None, "was": {},   # plant: a Pool lead
                          "gates": {"timely": {"result": "fail", "why": "already building"}}}]},                      # with a failed gate
                                                                                                                          # and no web_presence
              open(os.path.join(tmp, "leads.json"), "w"))
    json.dump({"rows": [{"id": "planted", "builder": "Planted Builder", "in_rough": "ben"}]}, open(os.path.join(tmp, "lead-triage.json"), "w"))   # plant: a worked builder on triage
    global tracked
    _tr = tracked
    tracked = lambda pattern: ["runs/2099-01-01/lead-contacts-elementix.csv"]   # plant: a contact file committed
    os.remove(os.path.join(tmp, "launch", "gtm-app.html"))   # plant: the shared app rebuilt without Ryan's copy
    with open(os.path.join(tmp, "launch", "app.html"), "a", encoding="utf-8") as _f:   # plant: the live app patched in place
        _f.write("<!-- patched -->")
    json.dump({"sources": {"hubspot": {"label": "HubSpot", "kind": "refresh", "status": "fail", "headline": "Last pulled 30 hours ago"}}}, open(_hp, "w"))   # stale pull
    _board("X-00000|Planted builder", None)
    # plant
    json.dump({"_date": "1999-01-01"}, open(os.path.join(tmp, "launch", "board-hubspot.json"), "w"))   # yesterday's pull
    os.remove(os.path.join(tmp, "raw", "my-projects", "pulled.json"))   # My Projects not pulled
    cl = rd(os.path.join(tmp, "call-list.csv")); r0 = next(r for r in cl if r["section"] == "ranked")
    r0["entered_stage_on"] = "not on record"; r0["loan_screened"] = "no"
    with open(os.path.join(tmp, "call-list.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(cl[0].keys())); w.writeheader(); w.writerows(cl)
    p = os.path.join(tmp, "scoreboard.md"); s = open(p).read()
    open(p, "w").write(re.sub(r"(Capital Team this month:\s+\*\*)(\d+)", lambda m: m.group(1) + str(int(m.group(2)) + 7), s, count=1))
    open(os.path.join(tmp, "briefs", "Planted-Builder.md"), "w").write(   # an opener, no sections, a builder in no Rough
        "# Planted Builder · Nowhere, Houston\n\nOpener (hook): Avenue One has originated over $3Bn of assets.\n")
    p = os.path.join(tmp, "rough-state.json"); st = json.load(open(p)); tag = sorted(st["reps"])[0]
    fs = [x for x in st["reps"][tag]["slots"] if x["status"] == "filled"]; fs[0]["arm"] = "control" if fs[0]["arm"] == "loop" else "loop"
    st["reps"][tag]["slots"] += [{"slot": 99, "status": "open"}]; json.dump(st, open(p, "w"))
    open(os.path.join(tmp, "ron-hubspot.md"), "a").write("\n| 99 | Example Homes (deal on HOLD) | Set deal owner to Ben Conte |  |\n")
    p = os.path.join(tmp, "priorities.md"); open(p, "w").write(open(p).read().replace("## Blocked / flagged", "## Notes", 1))
    with open(os.path.join(tmp, "cadence-arms.csv"), "a", encoding="utf-8") as f_:   # an arms row for a builder in no Rough
        f_.write("2026-12-01,Ben Conte,99,Planted Builder,Nowhere,1,loop,no,planted\n")
    os.makedirs(os.path.join(tmp, "county-process"), exist_ok=True)   # a county fact with no official source
    json.dump({"researched_on": os.path.basename(tmp), "counties": {"Nowhere": {"approver": {"text": "planted", "source_url": "http://x"}}}},
              open(os.path.join(tmp, "county-process", "planted.json"), "w"))
    st_ = json.load(open(os.path.join(tmp, "rough-state.json"))); st_["date"] = os.path.basename(tmp)
    st_["reps"][sorted(st_["reps"])[0]].setdefault("exited", []).append(   # an engaged builder whose slot opened unanswered
        {"builder": "Planted Builder", "reason": "engaged: moves to My Projects", "left_on": "2099-01-01", "slot": 98}); json.dump(st_, open(os.path.join(tmp, "rough-state.json"), "w"))
    _rl = os.path.join(os.path.dirname(tmp), "rules-plant"); os.makedirs(_rl, exist_ok=True)   # plant: an unlogged rules edit
    shutil.copy(RULE_HOME["rules"], os.path.join(_rl, "p.json")); shutil.copy(RULE_HOME["log"], os.path.join(_rl, "l.csv"))
    shutil.copy(os.path.join(ROOT, "rules", "team.json"), os.path.join(_rl, "team.json"))   # the log hash covers team.json too
    open(os.path.join(_rl, "p.json"), "a").write(" ")
    RULE_HOME.update(rules=os.path.join(_rl, "p.json"), log=os.path.join(_rl, "l.csv"))
    _sp = json.load(open(RULE_HOME["rules"], encoding="utf-8")); _sp["lot_band"]["min"] = "five"   # plant: a schema violation (type)
    _sp["priority_score"]["weights"]["recency"] = 1.7                                             # and a range violation
    json.dump(_sp, open(os.path.join(_rl, "s.json"), "w", encoding="utf-8"))
    SCHEMA_HOME["pairs"] = [(os.path.join(_rl, "s.json"), os.path.join(ROOT, "schemas", "prioritization.schema.json"))]
    _ps = os.path.join(tmp, "rough-state.json"); _st = json.load(open(_ps))   # plant: a Rough slot the funnel log never saw
    sorted(_st["reps"].values(), key=lambda r: 0)[0].setdefault("slots", []).append({"slot": 97, "status": "filled", "builder": "Planted Funnel Builder",
                                                                                      "entered": "2026-12-01", "arm": "loop"})
    _st["reps"][sorted(_st["reps"])[0]].setdefault("exited", []).append(   # plant: an engagement with no effort (a voicemail)
        {"builder": "Planted Voicemail Builder", "reason": "engaged (HubSpot lifecycle): moves to My Projects", "left_on": "2099-01-02",
         "entered": "2026-12-01", "company_id": "1"})
    json.dump(_st, open(_ps, "w"))
    _lp = os.path.join(os.path.dirname(tmp), "loop-plant"); os.makedirs(_lp, exist_ok=True)   # plant: a script with its own Loop days
    open(os.path.join(_lp, "planted.py"), "w").write("DAYS = [1, 1, 3, 5, 6, 8, 10]\n"   # + a write into an earlier run's folder
                                                     'open(os.path.join(ROOT, "runs", "2026-12-01", "x.csv"), "w")\n')
    LOOP_HOME["scripts"] = _lp
    _bk = json.load(open(os.path.join(ROOT, "reference", "publish-blockers.json"), encoding="utf-8"))   # plant: a blocker the refresh cannot clear
    _bk["checks"]["planted_gate"] = {"level": "app", "what": "planted", "clears_by": "## 99. No such step"}
    json.dump(_bk, open(os.path.join(_lp, "blockers.json"), "w"))
    open(os.path.join(_lp, "refresh_plant.py"), "w").write(open(os.path.join(ROOT, "scripts", "refresh_today.py"), encoding="utf-8").read()
                                                          + '\n_todo.append(("unregistered_gate", "x"))\n')
    BLOCK_HOME["registry"], BLOCK_HOME["script"] = os.path.join(_lp, "blockers.json"), os.path.join(_lp, "refresh_plant.py")
    sys.path.insert(0, os.path.join(ROOT, "scripts")); import pool as _POT; PO_BID = _POT.bid
    _od = os.path.join(os.path.dirname(tmp), "one-door"); os.makedirs(os.path.join(_od, "2099-01-02"), exist_ok=True)   # plants: one door
    json.dump({"rows": [{"builder": "Planted Resolver Builder", "builder_id": PO_BID("Planted Resolver Builder"), "offer": "yes", "company_id": "1"}]},
              open(os.path.join(_od, "2099-01-02", "pool.json"), "w"))
    ONE_HOME["runs"] = _od
    _st = json.load(open(_ps)); _r0 = _st["reps"][sorted(_st["reps"])[0]]
    _r0["slots"].append({"slot": 95, "status": "filled", "builder": "Planted Door Builder", "entered": "2099-01-01", "arm": "loop"})
    _r0["slots"].append({"slot": 94, "status": "filled", "builder": "Planted Resolver Builder", "entered": "2099-01-02", "arm": "loop", "company_id": "2"})
    # plants (2026-12-18): entry day 2099-01-04's pool.json was rewritten after the entries and offers none of them. The ledger
    # shows the engine's Pool step before entry (Rewritten) or the offer on the slot's own event (Entry): both pass. Pool only
    # after the entry (Late) or no ledger record at all (Bare): both still fail
    os.makedirs(os.path.join(_od, "2099-01-04"), exist_ok=True)
    json.dump({"rows": [{"builder": n, "builder_id": PO_BID(n), "offer": "no", "hold": "allocated: current (x)"}
                        for n in ("Planted Rewritten Builder", "Planted Entry Builder", "Planted Late Builder", "Planted Bare Builder")]},
              open(os.path.join(_od, "2099-01-04", "pool.json"), "w"))
    _rk = sorted(_st["reps"])[0]
    for _i, _n in enumerate(("Planted Rewritten Builder", "Planted Entry Builder", "Planted Late Builder", "Planted Bare Builder")):
        _r0["slots"].append({"slot": 90 - _i, "status": "filled", "builder": _n, "entered": "2099-01-04", "arm": "loop"})
    # plants (2026-12-18, one_resolver reads the ledger): entry day 2099-01-05's pool.json was rewritten later and now gives every
    # builder company 9. Ledger Ok: slot holds 5, the ledger's entry event says 5 -> passes. Ledger Bad: slot holds 7, ledger says 6
    # (pool.json says 7) -> fails, the ledger wins
    os.makedirs(os.path.join(_od, "2099-01-05"), exist_ok=True)
    json.dump({"rows": [{"builder": n, "builder_id": PO_BID(n), "offer": "yes", "company_id": "9"}
                        for n in ("Planted Ledger Ok Builder", "Planted Ledger Bad Builder")]},
              open(os.path.join(_od, "2099-01-05", "pool.json"), "w"))
    for _i, (_n, _c) in enumerate((("Planted Ledger Ok Builder", "5"), ("Planted Ledger Bad Builder", "7"))):
        _r0["slots"].append({"slot": 80 - _i, "status": "filled", "builder": _n, "entered": "2099-01-05", "arm": "loop", "company_id": _c})
    json.dump(_st, open(_ps, "w"))
    os.makedirs(os.path.join(tmp, "launch"), exist_ok=True)
    json.dump([{"builder": "Planted Callable Builder", "pool_key": ""}], open(os.path.join(tmp, "launch", "board-callable.json"), "w"))
    _ff = os.path.join(_od, "funnel.csv")
    with open(_ff, "w", newline="", encoding="utf-8") as _f:
        _w = csv.DictWriter(_f, fieldnames=["ts", "stage", "builder", "builder_id", "rep", "src", "source_ref", "recorded_time", "detail"]); _w.writeheader()
        _w.writerow({"ts": "2099-01-03", "stage": "rough_record", "builder": "Planted Hand Builder", "src": "hand edit", "detail": '{"kind": "slot", "i": 1}'})
        _src = "runs/2099-01-04/rough-state.json (load_picks.py)"
        for _n, _t, _off in (("Planted Rewritten Builder", "2099-01-04T15:00:00Z", None), ("Planted Entry Builder", "2099-01-04T15:00:00Z", "yes"),
                             ("Planted Late Builder", "2099-01-04T15:00:00Z", None)):
            _rec = {"builder": _n, "entered": "2099-01-04", **({"entry_offer": {"offer": _off}} if _off else {})}
            _w.writerow({"ts": "2099-01-04", "stage": "rough_record", "builder": _n, "builder_id": "Bp" + _n.split()[1], "rep": _rk,
                         "source_ref": _src, "recorded_time": _t, "detail": json.dumps({"kind": "slot", "i": 2, "rec": _rec}, separators=(",", ":"))})
        for _n, _t in (("Planted Rewritten Builder", "2099-01-04T14:00:00Z"), ("Planted Late Builder", "2099-01-04T16:00:00Z")):
            _w.writerow({"ts": "2099-01-04", "stage": "qualified", "builder": _n, "builder_id": "Bp" + _n.split()[1], "source_ref": "runs/2099-01-04/gates.json",
                         "recorded_time": _t, "detail": json.dumps({"engine": {"id": "pi:" + _n, "step": "Pool"}})})
        for _n, _c in (("Planted Ledger Ok Builder", "5"), ("Planted Ledger Bad Builder", "6")):
            _rec = {"builder": _n, "entered": "2099-01-05", "entry_offer": {"offer": "yes", "company_id": _c}}
            _w.writerow({"ts": "2099-01-05", "stage": "rough_record", "builder": _n, "builder_id": "Bp" + _n.split()[2], "rep": _rk,
                         "source_ref": "runs/2099-01-05/rough-state.json (rough.py)", "recorded_time": "2099-01-05T15:00:00Z",
                         "detail": json.dumps({"kind": "slot", "i": 2, "rec": _rec}, separators=(",", ":"))})
    ONE_HOME["funnel"] = _ff
    _sx = os.path.join(tmp, "signal-explorer.csv")   # plant: a table row with no ledger event
    _sxr = list(csv.DictReader(open(_sx, encoding="utf-8"))) if os.path.exists(_sx) else []
    _sxc = list(_sxr[0].keys()) if _sxr else ["key", "builder", "builder_id", "project", "site_code", "lead_ids"]
    _sxr.append({**{k: "" for k in _sxc}, "key": "S-PLANT|Planted Ledger Builder", "builder": "Planted Ledger Builder",
                 "builder_id": "Bplanted0", "project": "Planted", "site_code": "S-PLANT"})
    with open(_sx, "w", newline="", encoding="utf-8") as _f:
        _w = csv.DictWriter(_f, fieldnames=_sxc); _w.writeheader(); _w.writerows(_sxr)
    _cl = os.path.join(tmp, "call-list.csv")   # plant: an Allocation builder not in HubSpot
    _rows = list(csv.DictReader(open(_cl, encoding="utf-8"))) if os.path.exists(_cl) else []
    _cols = list(_rows[0].keys()) if _rows else ["builder", "call_window", "hubspot_company_id"]
    _rows.append({**{k: "" for k in _cols}, "builder": "Planted Pool Builder", "call_window": "in window"})
    if "site_code" in _cols:   # plant: a lead on the Call List that never passed the Radar (lead_door)
        _rows.append({**{k: "" for k in _cols}, "builder": "Planted Lead Builder", "site_code": "NL-PLANTED0", "call_window": "in window"})
    with open(_cl, "w", newline="", encoding="utf-8") as _f:
        _w = csv.DictWriter(_f, fieldnames=_cols); _w.writeheader(); _w.writerows(_rows)
    _st = json.load(open(_ps)); _r0 = _st["reps"][sorted(_st["reps"])[0]]   # plant: a touch logged on another record
    _r0.setdefault("slots", []).append({"slot": 96, "status": "filled", "builder": "Planted Touch Builder", "entered": "2026-12-01",
                                        "arm": "loop", "touches": 0, "company_id": "111"})
    json.dump(_st, open(_ps, "w"))
    _ap = os.path.join(tmp, "rough-activity-hubspot.csv"); _new = not os.path.exists(_ap)
    with open(_ap, "a", encoding="utf-8") as _f:
        if _new:
            _f.write("builder,company_id,date,kind,direction,who,what,outcome,id\n")
        _f.write("Planted Touch Builder,222,2026-12-02,call,out,Ben Conte,,No answer,999\n")
    _nt = os.path.join(os.path.dirname(tmp), "not-theirs.csv")   # plant: a card shows a project a rep said is not theirs
    with open(_nt, "w", newline="", encoding="utf-8") as _f:   # the base ran with no rows (other plants touch the apps)
        _f.write("builder_id,builder,site_code,project,source,decided_on\n,Planted NT Builder,X-NT,Planted NT Project,rep: Ben,2000-01-01\n")
    open(os.path.join(tmp, "launch", "planted-nt.html"), "w").write(
        'const D=[{"builder": "Planted NT Builder", "project": "Other", "key": "X-OK|Planted NT Builder",'
        ' "others": [{"name": "Planted NT Project", "lots": 9}]}];')
    _dp = os.path.join(os.path.dirname(tmp), "decisions.csv")   # plant: a register where a replaced decision is still settled
    import decisions as _DD
    with open(_dp, "w", newline="", encoding="utf-8") as _f:
        _w = csv.DictWriter(_f, fieldnames=_DD.COLS); _w.writeheader()
        _w.writerow({**dict.fromkeys(_DD.COLS, ""), "id": "D-900", "topic": "x", "rule_in_force": "new", "ryan_words": "w", "date": "2026-12-11", "status": "settled", "supersedes": "D-901"})
        _w.writerow({**dict.fromkeys(_DD.COLS, ""), "id": "D-901", "topic": "x", "rule_in_force": "old", "ryan_words": "w", "date": "2026-12-10", "status": "settled"})
    DEC_HOME["path"], DEC_HOME["view"] = _dp, _dp + ".md"
    _ap_ = os.path.join(tmp, "launch", "allocation.html")   # plant: a builder held for web presence with no lookup
    _txt = open(_ap_, encoding="utf-8").read()
    _vals = _page_data(_txt)
    _D0 = next((v for v in _vals if isinstance(v, list) and v and isinstance(v[0], dict) and "sheet_builder" in v[0]), [])
    _i = _txt.find("const D=")
    if _i >= 0:
        _end = _i + 8 + json.JSONDecoder().raw_decode(_txt[_i + 8:])[1]
        _txt = _txt[:_i] + "const D=" + json.dumps(_D0 + [{"band": 1.7, "sheet_builder": "Planted Web Builder", "key": "X-WEB|Planted Web Builder"},
                                                         {"band": 1, "sheet_builder": "Planted Twin Builder", "key": "X-T1|Planted Twin Builder"},
                                                         {"band": 1.5, "sheet_builder": "Planted Twin Builder", "key": "X-T2|Planted Twin Builder"},
                                                         {"band": 3, "sheet_builder": "Rock Service Station, LLC", "key": "X-H|Rock Service Station, LLC"},
                                                         {"band": 1, "sheet_builder": "SHAIL CONSTRUCTION LLC", "key": "X-L|SHAIL CONSTRUCTION LLC", "hs": ""}]) + _txt[_end:]
        open(_ap_, "w", encoding="utf-8").write(_txt)
    _dhp = os.path.join(tmp, "data-health.json")   # plant: an Eastern time written back as UTC (5 hours off)
    _dh = json.load(open(_dhp, encoding="utf-8")) if os.path.exists(_dhp) else {"sources": {}}
    _hs = _dh.setdefault("sources", {}).setdefault("hubspot", {})
    _hs["at"] = "2026-12-11T14:05:36Z"
    _hs["detail"] = list(_hs.get("detail") or []) + ["Scoreboard: pulled 2:05 PM ET", "Board: pulled 5:12 PM ET"]
    json.dump(_dh, open(_dhp, "w", encoding="utf-8"))
    _rsp = os.path.join(tmp, "rough-state.json")   # plant: a Rough slot on a merged-away HubSpot id
    if os.path.exists(_rsp):
        _rs = json.load(open(_rsp, encoding="utf-8"))
        for _rep in (_rs.get("reps") or {}).values():
            _rep.setdefault("slots", []).append({"slot": 99, "status": "filled", "builder": "Planted Merged Builder",
                                                 "company_id": "99999999999", "metro": "Raleigh / Wake"})
            break
        json.dump(_rs, open(_rsp, "w", encoding="utf-8"))
    _pgp = os.path.join(tmp, "call-sheets", "planted.html")   # plant: a call sheet on RiverWILD's merged-away record
    os.makedirs(os.path.dirname(_pgp), exist_ok=True)
    open(_pgp, "w", encoding="utf-8").write('<script>const D=[{"builder":"Planted","hubspot_company_id":"31952098156"}]</script>')
    ACK_HOME["from"] = "0000-00-00"   # plant: a build published past due fixes on a thread's own reason
    _bj = os.path.join(tmp, "launch", "build.json")
    _bjd = json.load(open(_bj, encoding="utf-8")) if os.path.exists(_bj) else {}
    _bjd["d021_ack"] = {"reason": "presentation only (planted)", "due": ["HubSpot: refresh"]}
    json.dump(_bjd, open(_bj, "w", encoding="utf-8"))
    RS_HOME["from"] = "0000-00-00"   # plant: a run-status with no publish line
    CONTACT_LEDGER_FROM["from"] = "0000-00-00"   # the fixture run may predate the ledger (2026-12-14): its planted lookup must still be caught
    open(os.path.join(tmp, "run-status.md"), "w", encoding="utf-8").write("# Run status\n\nThis was a cloud run.\n")
    with open(os.path.join(tmp, "lead-contacts-elementix.csv"), "a", encoding="utf-8") as _f:   # plant: a lookup not in the ledger
        _f.write("" if os.path.getsize(_f.name) else "id,builder\n")
        _f.write("planted:1,Planted Builder\n")
    _lr = os.path.join(tmp, "raw", "loan-requests", "loan_requests"); os.makedirs(_lr, exist_ok=True)   # plant: a Release nobody ran
    json.dump({"kind": "release", "status": "requested", "at": "2000-01-01T12:00:00Z", "ids": ["planted"]},
              open(os.path.join(_lr, "release-planted.json"), "w"))
    _stl = os.path.join(tmp, "planted-funnel.csv")   # plant: an event on the run day with a stage not in the lifecycle
    with open(_stl, "w", encoding="utf-8") as _f:
        _f.write("ts,builder_id,project_id,stage,outcome,actor\n" + os.path.basename(tmp) + ",B00000000,B00000000,teleport,,script\n")
    STD_HOME["log"] = _stl
    _rl0 = os.path.join(tmp, "radar-loaded.json")   # plant: a Radar lead in the Pool whose HubSpot Lead is missing (D-035)
    _rl = json.load(open(_rl0, encoding="utf-8")) if os.path.exists(_rl0) else {"rows": []}
    _rl["rows"].append({"id": "planted:pool", "builder": "Planted Pool Builder", "where": "Allocation", "site_code": "NL-PLANTED",
                        "hubspot": {"company_id": "1", "lead_id": "", "missing": ["lead"]}})
    POOL_HOME["loaded"] = os.path.join(tmp, "planted-radar-loaded.json")
    json.dump(_rl, open(POOL_HOME["loaded"], "w", encoding="utf-8"))
    PII_HOME["extra"] = os.path.join(tmp, "planted-pii.md")   # plant: a tracked file with a (non-fiction-range) phone
    open(PII_HOME["extra"], "w").write("call 713-482-" + "0198\n")   # split so this file holds no value
    VIEWS_HOME["log"] = os.path.join(tmp, "planted-ledger.csv")   # plant: a view whose totals are not the ledger's (D-067)
    with open(VIEWS_HOME["log"], "w", encoding="utf-8", newline="") as _f:   # a one-project ledger on the run day, so as_of is known
        _w = csv.DictWriter(_f, fieldnames=["ts", "stage", "builder", "project", "rule_version", "event_id", "detail"]); _w.writeheader()
        _w.writerow({"ts": os.path.basename(tmp), "stage": "qualified", "builder": "Planted", "project": "P", "rule_version": "h",
                     "event_id": f"qualified:planted:{os.path.basename(tmp)}:e1",
                     "detail": json.dumps({"engine": {"id": "planted", "step": "your approval", "sig": "timely+"}, "as_of": os.path.basename(tmp) + "T10:00:00Z"})})
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import ledger_view as _LV
    _LV.record(os.path.basename(tmp), "Planted view", {"projects": -1}, tmp)
    _LV.record(os.path.basename(tmp), "Lead gates page", {"projects": -1, "as_of": "2000-01-01T00:00:00Z"}, tmp)   # plant: a stale Lead gates page
    # plant: Signal Explorer tab counts (Held at a gate, All Leads, All Builders; Ryan, 2026-12-18) the ledger does not hold
    # and Ryan, 2026-12-18 ("show all leads, including those sent to the reps"): All Leads and its status breakdown are every lead
    _LV.record(os.path.basename(tmp), "Signal Explorer tabs", {"leads": 2, "lead_builders": 3, "held": 4, "held_tab": 4, "held_allocated": 0,
                                                              "lead_status": {"held": 0, "waiting": 0, "ready": 0, "needs": 0, "pool": 0,
                                                                              "with a rep now": 2, "with a rep before": 0},
                                                              "as_of": os.path.basename(tmp) + "T10:00:00Z"}, tmp)
    _sh = os.path.join(os.path.dirname(tmp), "sheet-home"); _shd = os.path.basename(tmp)   # plant: a snapshot built before a workbook row
    os.makedirs(os.path.join(_sh, "data", "sheet-" + _shd), exist_ok=True); os.makedirs(os.path.join(_sh, "data", "workbook", _shd), exist_ok=True)
    open(os.path.join(_sh, "data", "sheet-" + _shd, "consolidated.csv"), "w").write("source_tab,project,builder\nHouston,Oak,Acme\n")
    open(os.path.join(_sh, "data", "workbook", _shd, "consolidated-projects-list.csv"), "w").write("source_tab,project,builder\nHouston,Oak,Acme\nJacksonville,Planted Pine,Planted Builder\n")
    SHEET_HOME["root"] = _sh
    after = {k: f for k, _, f in run_checks(tmp, ROOT)}
    SHEET_HOME["root"] = None
    if not any(x.startswith("Lead gates (Lead gates page): stale") for x in after.get("views_agree", [])):
        print("FAIL views_agree: a Lead gates page built from an older ledger state was not caught (D-074)"); return 1
    print("  Lead-status pages: a Lead gates page built from an older ledger state was caught")
    _tabs = [x for x in after.get("views_agree", []) if x.startswith("Signal Explorer tabs: ")]
    if not all(any(x.startswith(f"Signal Explorer tabs: {k} ") for x in _tabs) for k in ("leads", "lead_builders", "lead_status", "held")):
        print("FAIL views_agree: Signal Explorer tab counts (All Leads, its status breakdown, All Builders, Held) that differ from the ledger were not caught: " + "; ".join(_tabs)); return 1
    print("  Signal Explorer tabs: All Leads, its status breakdown, All Builders and Held counts that differ from the ledger were caught")
    VIEWS_HOME["log"] = None
    PII_HOME["extra"] = None
    STD_HOME["log"] = None
    if os.path.basename(tmp) >= "2026-12-15" and not any("missing the v2 columns" in x for x in after.get("standards", [])):
        print("FAIL standards: an old-format event log (no v2 columns) was not caught"); return 1
    POOL_HOME["loaded"] = None
    RS_HOME["from"] = "2026-12-15"
    ACK_HOME["from"] = "2026-12-15"
    _rt = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "scripts", "refresh_today.py"), "--date", os.path.basename(tmp),
                          "--ack", "planted: a thread's own reason", "--no-sync-check"], cwd=ROOT, capture_output=True, text=True)
    if _rt.returncode != 2 or "REFUSED" not in _rt.stdout:   # plant: an --ack with no --ryan-yes must stop before any build
        print("FAIL refresh_today: an --ack with no --ryan-yes was not refused"); return 1
    print("  Overrides: refresh_today refused an --ack with no --ryan-yes")
    _od_f = " ".join(after.get("one_door", []))
    if "Planted Rewritten Builder" in _od_f or "Planted Entry Builder" in _od_f:
        print("FAIL one_door: a slot whose entry-day pool.json was rewritten later failed although the ledger shows its offer at entry"); return 1
    if "Planted Late Builder" not in _od_f or "Planted Bare Builder" not in _od_f or "Planted Door Builder" not in _od_f:
        print("FAIL one_door: a slot with no offer on the ledger at its entry passed"); return 1
    print("  One door: a rewritten pool.json with the ledger's offer at entry passed; no offer at entry (late, bare, none) failed")
    _or_f = " ".join(after.get("one_resolver", []))
    if "Planted Ledger Ok Builder" in _or_f:
        print("FAIL one_resolver: a slot matching the ledger's company at entry failed because pool.json was rewritten later"); return 1
    if "Planted Ledger Bad Builder" not in _or_f or "Planted Resolver Builder" not in _or_f:
        print("FAIL one_resolver: a slot holding a company other than the ledger's at entry passed (or the pool.json fallback was lost)"); return 1
    print("  One resolver: a rewritten pool.json did not fail a slot the ledger shows right; a slot off the ledger's company failed")
    if not any(x.startswith(os.path.join("call-sheets", "planted.html")) for x in after["card_link"]):
        print("FAIL card_link: a call sheet on a merged-away id was not caught"); return 1
    tracked = _tr
    LOOP_HOME["scripts"] = None
    BLOCK_HOME["registry"] = BLOCK_HOME["script"] = None
    ONE_HOME["runs"] = ONE_HOME["funnel"] = None
    NT_HOME["path"] = None
    DEC_HOME["path"] = DEC_HOME["view"] = None
    ok = True
    for key, label, _ in CHECKS:
        caught = len(after[key]) > len(base[key])
        ok &= caught
        print(f"  {label}: {'caught the planted error' if caught else 'MISSED the planted error'} ({len(base[key])} -> {len(after[key])} findings)")
    shutil.rmtree(os.path.dirname(tmp), ignore_errors=True)
    R = [("build", "B", ["x"]), ("touches", "T", ["w"]), ("rules", "R", ["old", "new"])]
    g1 = gate(R, {"touches"}, {"rules": ["old"], "build": []})
    g2 = gate(R, {"touches"}, None)
    gok = g1 == ([("build", ["x"]), ("rules", ["new"])], [("touches", ["w"])]) and g2[0] == [("build", ["x"]), ("rules", ["old", "new"])] \
        and gate(R, {"touches"}, {"rules": ["old", "new"], "build": ["x"]})[0] == []
    gok &= "views_agree" in lead_checks() and "views_agree" not in refresh_blocks()   # D-067: a warning, never a stop
    print(f"  Publish gate: {'flags never block; only new findings block' if gok else 'WRONG'}")
    ok &= gok
    # no same-day baseline: yesterday's published build is the baseline (the 5:30 AM run; 12-18 One door replay)
    _bt = tempfile.mkdtemp()
    try:
        for _d, _f in (("2026-12-16", {"one_door": ["old-stale"]}), ("2026-12-17", {"one_door": ["a", "b"], "funnel": ["f"]})):
            os.makedirs(os.path.join(_bt, "runs", _d, "launch")); json.dump({"findings": _f}, open(os.path.join(_bt, "runs", _d, "launch", "build-checks.json"), "w"))
        os.makedirs(os.path.join(_bt, "data"))
        open(os.path.join(_bt, "data", "publish-ledger.csv"), "w").write(
            "time_utc,app,version,artifact_version,sha256,commit,thread\n2026-12-17T23:06:00Z,gtm,v1,x,y,abc,t\n")
        _R = [("one_door", "O", ["a", "b"]), ("funnel", "F", ["f"])]
        _b, _w = resolve_baseline("2026-12-18", os.path.join(_bt, "runs", "2026-12-18", "launch", "build-checks.json"), _bt)
        _n = gate(_R, set(), _b)[0]
        _n3 = gate([("one_door", "O", ["a", "b", "NEW"])], set(), _b)[0]
        _pv = morning_preview([("one_door", "O", ["x1"]), ("funnel", "F", ["f"])], _b, "no_regression")
        fok = (_n == [] and _w.startswith("2026-12-17") and _n3 == [("one_door", ["NEW"])]
               and [p["check"] for p in _pv] == ["one_door"] and resolve_baseline("2026-12-17", None, _bt)[0] == {"one_door": ["old-stale"]}
               and gate(_R, set(), None)[0] != [])
        print(f"  Baseline fallback: {'no same-day baseline -> yesterday published build: same findings pass, a new one blocks; the preview lists a full-gate blocker' if fok else 'WRONG'}")
        ok &= fok
    finally:
        shutil.rmtree(_bt, ignore_errors=True)
    print("self-test:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date"); ap.add_argument("--run-dir", default=None); ap.add_argument("--only", default="")
    ap.add_argument("--no-write", action="store_true"); ap.add_argument("--test", action="store_true")
    ap.add_argument("--baseline", default=None, help="the live build's findings (launch/build-checks.json as published)")
    ap.add_argument("--refresh", action="store_true", help="Data refresh mode (Ryan, 2026-12-16): only the keys in "
                    "reference/publish-blockers.json refresh_blocks can block; every other finding is a flag")
    a = ap.parse_args()
    if a.test:
        sys.exit(self_test())
    if not a.date:
        ap.error("--date is required")
    run = a.run_dir or os.path.join(ROOT, "runs", a.date)
    results = run_checks(run, ROOT, set(x for x in a.only.split(",") if x) or None)
    text = render(a.date, results)
    flags, days, rule = severity()
    flags |= lead_checks()   # check_run keys typed "lead" in reference/publish-blockers.json warn, never block (views_agree, D-067)
    if a.refresh:   # the refresh's own short list: only the 3 dangers stop it (bad data, contact leak, overwrite)
        flags = flags | (set(k for k, _, _ in CHECKS) - refresh_blocks())
    base, base_why = resolve_baseline(a.date, a.baseline, ROOT)
    blocking, flagged = gate(results, flags, base, rule)
    preview = morning_preview(results, base, rule) if a.refresh else None
    text += "\n## Publish gate\n\n" + f"Baseline: {base_why}.\n\n" + (f"Rule: {rule}; flags never block ({', '.join(sorted(flags))}).\n\n") + (
        "\n".join(f"- BLOCKS: {k}: {len(n)} new finding(s), e.g. {n[0][:160]}" for k, n in blocking) or "- Nothing blocks the publish.") + "\n"
    if not a.no_write:
        open(os.path.join(run, "checks.md"), "w", encoding="utf-8").write(text)
        os.makedirs(os.path.join(run, "launch"), exist_ok=True)
        json.dump({"date": a.date, "findings": {k: f for k, _, f in results}}, open(os.path.join(run, "launch", "build-checks.json"), "w",
                  encoding="utf-8"), indent=1, sort_keys=True)
        flags_to_open_items(a.date, flagged, results, days)
        if preview is not None:   # what the 5:30 AM gate would stop on; health.md section 3 alerts on a non-empty list
            json.dump({"date": a.date, "baseline": base_why, "would_block": preview}, open(os.path.join(run, "launch", "morning-preview.json"),
                      "w", encoding="utf-8"), indent=1)
    if preview:
        text += "\n## WILL BLOCK AT 5:30\n\n" + "\n".join(f"- {p['check']}: {p['count']}, e.g. {p['first'][:160]}" for p in preview) + "\n"
    print(text)
    sys.exit(1 if blocking else 0)


if __name__ == "__main__":
    main()
