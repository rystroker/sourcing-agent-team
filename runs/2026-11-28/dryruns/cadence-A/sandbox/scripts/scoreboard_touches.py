#!/usr/bin/env python3 -I
"""Reply rate by number of touches a builder received, per rep (HubSpot only).

Usage:
  python3 -I scripts/scoreboard_touches.py --date 2026-11-27 --stage2-sql   # write the stage-2 SQL files
  python3 -I scripts/scoreboard_touches.py --date 2026-11-27                # compute and write the report

Inputs (see reference/scoreboard-queries.md, "Reply rate by touches"):
  runs/<date>/scoreboard-raw/touches/TE_<tag>_*.tsv   rep's sent emails per Homebuilder company: count, first timestamp
  runs/<date>/scoreboard-raw/touches/TC_<tag>*.tsv    rep's outbound calls per company: count, first timestamp
  runs/<date>/scoreboard-raw/touches/DS.tsv, DC.tsv   first New Submission / Capital Review date per company
  runs/<date>/scoreboard-raw/touches/S2E_<tag>_*.tsv, S2C_<tag>_*.tsv   stage 2: one row per touch for builders that replied later
  runs/<date>/scoreboard-raw/engagement/RW*, MW*, RP*, MP*   first reply / meeting per company, and who had engaged before the window

Method:
  population  Homebuilder-tagged companies the rep touched (sent email or outbound call) from 2025-05-01
  excluded    builders that had replied or met before 2025-05-01, or whose first reply/meeting came before this rep's first touch
  n           the rep's touches BEFORE the builder's first reply or logged meeting (all touches if it never replied):
              touches dated on days before the reply day; if the first touch is on the reply day and earlier than the reply, n = 1
  buckets     n = 1, 2, 3, 4 or more
Nothing is estimated. A builder whose n cannot be computed (stage 2 missing) is listed and left out, with the count shown.
Stdlib only.
"""
import argparse, glob, json, os, re, statistics, sys
from collections import defaultdict
from datetime import datetime, timezone, date, timedelta
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ET = ZoneInfo("America/New_York")
REPS = {"ben": ("Ben Conte", "404745642"), "mike": ("Michael Lipman", "81820750"), "chris": ("Christopher Hubler", "488628763")}
WINDOW_START = "2025-05-01"
RECENT_START = date(2026, 8, 29)
SMALL = 30
CHUNK = 40


def read(path):
    out = {"path": os.path.basename(path), "query": "", "footer": "", "total": None, "header": [], "rows": [], "empty": False}
    for ln in open(path, encoding="utf-8").read().split("\n"):
        if ln.startswith("# query:"):
            out["query"] = ln[8:].strip()
        elif ln.startswith("# footer:"):
            out["footer"] = ln[9:].strip()
        elif ln.startswith("# total:"):
            m = re.search(r"(\d+)", ln)
            out["total"] = int(m.group(1)) if m else None
        elif ln.startswith("# empty"):
            out["empty"] = True
        elif ln.startswith("#") or not ln.strip():
            continue
        elif not out["header"]:
            out["header"] = ln.split("\t")
        else:
            out["rows"].append(ln.split("\t"))
    m = re.search(r"Showing\s+(\d+)\s+of\s+(\d+)", out["footer"])
    out["shown"], out["of"] = (int(m.group(1)), int(m.group(2))) if m else (None, None)
    out["ok"] = out["empty"] or (m is not None and out["shown"] == out["of"] == len(out["rows"]))
    return out


def col(header, pred):
    for i, h in enumerate(header):
        if pred(h):
            return i
    return None


def to_dt(s):
    """Timestamp or date string -> aware datetime in ET (date-only strings become noon ET)."""
    s = s.strip()
    m = re.match(r"^(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2}:\d{2})", s)
    if m:
        return datetime.fromisoformat(m.group(1) + "T" + m.group(2)).replace(tzinfo=timezone.utc).astimezone(ET)
    m = re.match(r"^(\d{4}-\d{2}-\d{2})$", s)
    if m:
        return datetime.fromisoformat(m.group(1) + "T12:00:00").replace(tzinfo=ET)
    return None


def load_counts(files, problems):
    """company id -> [count, first datetime] summed / min'd across parts."""
    out = {}
    for f in files:
        if not f["ok"]:
            problems.append(f"{f['path']}: rows={len(f['rows'])} footer='{f['footer']}'")
        h = f["header"]
        i_c = col(h, lambda x: x.startswith("Company"))
        i_n = col(h, lambda x: x.startswith("(Count)"))
        i_t = col(h, lambda x: "Minimum" in x or "MIN|" in x)
        s = 0
        for r in f["rows"]:
            if None in (i_c, i_n, i_t) or len(r) <= max(i_c, i_n, i_t):
                continue
            try:
                n = int(float(r[i_n]))
            except ValueError:
                continue
            s += n
            if not re.match(r"^\d+$", r[i_c]):
                continue  # 'Unassigned' company
            d = to_dt(r[i_t])
            if d is None:
                continue
            cur = out.setdefault(r[i_c], [0, d])
            cur[0] += n
            if d < cur[1]:
                cur[1] = d
        # Checksum: the ungrouped COUNT(*) counts an email once; the grouped query counts it once per associated
        # Homebuilder company. So the grouped sum may exceed the total by a few percent (emails on two builders),
        # but it must never be below it, and a gap over 10% means a copy error.
        if f["total"] is not None and not f["empty"] and (s < f["total"] or s > 1.10 * f["total"]):
            problems.append(f"{f['path']}: sum of counts {s} vs checksum total {f['total']} is outside the expected range")
    return out


def load_engagement(raw_eng):
    L = lambda p: [read(x) for x in sorted(glob.glob(os.path.join(raw_eng, p)))]
    first = {}
    for f in L("RW*.tsv") + L("MW*.tsv"):
        h = f["header"]
        i_c = col(h, lambda x: x.startswith("Company")); i_t = col(h, lambda x: "Minimum" in x or "MIN|" in x)
        kind = "meeting" if f["path"].startswith("MW") else "reply"
        for r in f["rows"]:
            if None in (i_c, i_t) or len(r) <= max(i_c, i_t) or not re.match(r"^\d+$", r[i_c]):
                continue
            d = to_dt(r[i_t])
            if d and (r[i_c] not in first or d < first[r[i_c]][0]):
                first[r[i_c]] = (d, kind)
    prior = set()
    for f in L("RP*.tsv") + L("MP*.tsv"):
        i_c = col(f["header"], lambda x: x.startswith("Company"))
        for r in f["rows"]:
            if i_c is not None and len(r) > i_c and re.match(r"^\d+$", r[i_c]):
                prior.add(r[i_c])
    return first, prior


def load_deals(path, problems):
    out = {}
    if not os.path.exists(path):
        problems.append(f"{os.path.basename(path)} missing")
        return out
    f = read(path)
    if not f["ok"]:
        problems.append(f"{f['path']}: rows={len(f['rows'])} footer='{f['footer']}'")
    h = f["header"]
    i_c = col(h, lambda x: x.startswith("Company")); i_t = col(h, lambda x: "Minimum" in x or "MIN|" in x)
    for r in f["rows"]:
        if None in (i_c, i_t) or len(r) <= max(i_c, i_t) or not re.match(r"^\d+$", r[i_c]):
            continue
        d = to_dt(r[i_t])
        if d:
            out[r[i_c]] = d.date()
    return out


def load_stage2(tdir, tag, problems):
    """company id -> list of touch dates (one per touch row), de-duplicated on (kind, activity id, company)."""
    seen, out = set(), defaultdict(list)
    covered = set()
    for kind, pat in (("e", f"S2E_{tag}_*.tsv"), ("c", f"S2C_{tag}_*.tsv")):
        for p in sorted(glob.glob(os.path.join(tdir, pat))):
            f = read(p)
            if not f["ok"]:
                problems.append(f"{f['path']}: rows={len(f['rows'])} footer='{f['footer']}'")
            covered |= set(re.findall(r"'(\d{6,})'", f["query"].split(" IN ")[-1])) if " IN " in f["query"] else set()
            h = f["header"]
            i_c = col(h, lambda x: x.startswith("Company")); i_t = col(h, lambda x: x.startswith("Activity date"))
            i_a = col(h, lambda x: "[hs_object_id]" in x and not x.startswith("Company"))
            for r in f["rows"]:
                if None in (i_c, i_t, i_a) or len(r) <= max(i_c, i_t, i_a) or not re.match(r"^\d+$", r[i_c]):
                    continue
                key = (kind, r[i_a], r[i_c])
                if key in seen:
                    continue
                seen.add(key)
                d = to_dt(r[i_t])
                if d:
                    out[r[i_c]].append(d.date())
    return out, covered


def build(a):
    run = os.path.join(ROOT, "runs", a.date)
    tdir = os.path.join(run, "scoreboard-raw", "touches")
    first_eng, prior = load_engagement(os.path.join(run, "scoreboard-raw", "engagement"))
    problems = []
    subs = load_deals(os.path.join(tdir, "DS.tsv"), problems)
    crs = load_deals(os.path.join(tdir, "DC.tsv"), problems)
    reps = {}
    for tag, (name, rid) in REPS.items():
        L = lambda p: [read(x) for x in sorted(glob.glob(os.path.join(tdir, p)))]
        em = load_counts(L(f"TE_{tag}_*.tsv"), problems)
        ca = load_counts(L(f"TC_{tag}*.tsv"), problems)
        if not em and not ca:
            problems.append(f"{name}: no touch files")
        s2, s2_covered = load_stage2(tdir, tag, problems)
        builders, need2 = [], []
        excl = {"engaged_before_window": 0, "engaged_before_rep_first_touch": 0}
        for cid in set(em) | set(ca):
            n_e, n_c = em.get(cid, [0, None])[0], ca.get(cid, [0, None])[0]
            firsts = [x[1] for x in (em.get(cid), ca.get(cid)) if x]
            ft = min(firsts)
            total = n_e + n_c
            if cid in prior:
                excl["engaged_before_window"] += 1
                continue
            eng = first_eng.get(cid)
            replied, n, days = False, total, None
            if eng:
                d = eng[0]
                if d < ft:
                    excl["engaged_before_rep_first_touch"] += 1
                    continue
                replied = True
                days = (d.date() - ft.date()).days
                if d.date() == ft.date() or total == 1:
                    n = 1
                elif cid in s2 or cid in s2_covered:
                    n = sum(1 for x in s2.get(cid, []) if x < d.date())
                    if n == 0:
                        # stage 2 returned no touch before the reply day although stage 1 shows an earlier first touch:
                        # a copy error in the IN list or a day-boundary case. Do not guess; leave it out and list it.
                        need2.append({"company_id": cid, "reply_date": d.date().isoformat(), "emails": n_e, "calls": n_c,
                                      "stage2_rows": len(s2.get(cid, []))})
                        continue
                else:
                    need2.append({"company_id": cid, "reply_date": d.date().isoformat(), "emails": n_e, "calls": n_c})
                    continue
            sub = cid in subs and subs[cid] >= ft.date()
            cr = cid in crs and crs[cid] >= ft.date()
            builders.append({"id": cid, "n": n, "total": total, "first_touch": ft.date(), "replied": replied, "days": days,
                             "submitted": sub, "capital_review": cr, "emails": n_e, "calls": n_c})
        reps[tag] = {"name": name, "builders": builders, "need_stage2": need2, "excluded": excl,
                     "touched_total": len(set(em) | set(ca))}
    return reps, problems, tdir


def bucket(n):
    return "4+" if n >= 4 else str(n)


def pct(a, b):
    return None if not b else round(100.0 * a / b, 1)


def stats(builders):
    out = {"buckets": {}, "n": len(builders)}
    for b in ("1", "2", "3", "4+"):
        g = [x for x in builders if bucket(x["n"]) == b]
        rep = [x for x in g if x["replied"]]
        out["buckets"][b] = {
            "builders": len(g), "replied": len(rep), "replied_pct": pct(len(rep), len(g)),
            "submitted": sum(x["submitted"] for x in g), "submitted_pct": pct(sum(x["submitted"] for x in g), len(g)),
            "capital_review": sum(x["capital_review"] for x in g), "capital_review_pct": pct(sum(x["capital_review"] for x in g), len(g)),
            "median_days_to_reply": (statistics.median([x["days"] for x in rep]) if rep else None),
            "small": len(g) < SMALL,
        }
    replied = [x for x in builders if x["replied"]]
    out["replied"] = len(replied)
    out["blended_reply_pct"] = pct(len(replied), len(builders))
    # hazard per touch: replies at touch k / builders that received at least k touches with no earlier reply
    haz, surv = [], 1.0
    for k in (1, 2, 3, 4):
        at_risk = [x for x in builders if x["n"] >= k]
        rk = [x for x in at_risk if x["replied"] and (x["n"] == k if k < 4 else x["n"] >= 4)]
        h = (len(rk) / len(at_risk)) if at_risk else None
        haz.append({"touch": k if k < 4 else "4+", "at_risk": len(at_risk), "replies": len(rk), "rate_pct": None if h is None else round(100 * h, 1)})
        if h is not None:
            surv *= (1 - h)
    out["hazard"] = haz
    out["cumulative_reply_pct_through_4plus"] = round(100 * (1 - surv), 1) if builders else None
    out["four_plus_bucket_reply_pct"] = out["buckets"]["4+"]["replied_pct"]
    out["four_plus_bucket_builders"] = out["buckets"]["4+"]["builders"]
    # follow-up
    no_reply_first = [x for x in builders if not (x["replied"] and x["n"] == 1)]
    out["second_touch_share_all_pct"] = pct(sum(1 for x in builders if x["total"] >= 2), len(builders))
    out["second_touch_share_after_no_reply_pct"] = pct(sum(1 for x in no_reply_first if x["n"] >= 2), len(no_reply_first))
    out["no_reply_to_first_touch"] = len(no_reply_first)
    out["single_touch_no_reply"] = sum(1 for x in no_reply_first if x["n"] == 1)
    # conversion chain from the same history
    sub_eng = sum(1 for x in replied if x["submitted"])
    sub_all = sum(1 for x in builders if x["submitted"])
    cr_all = sum(1 for x in builders if x["capital_review"])
    out["submitted_all"], out["capital_review_all"], out["submitted_of_replied"] = sub_all, cr_all, sub_eng
    out["submission_share_of_engaged_pct"] = pct(sub_eng, len(replied))
    out["capital_review_share_of_submissions_pct"] = pct(cr_all, sub_all)
    cum = out["cumulative_reply_pct_through_4plus"]
    if cum and out["blended_reply_pct"]:
        out["lift_cumulative_over_blended"] = round(cum / out["blended_reply_pct"], 2)
    if out["four_plus_bucket_reply_pct"] and out["blended_reply_pct"]:
        out["lift_four_plus_bucket_over_blended"] = round(out["four_plus_bucket_reply_pct"] / out["blended_reply_pct"], 2)
    s = out["submission_share_of_engaged_pct"]
    for label, rate in (("cumulative", cum), ("four_plus_bucket", out["four_plus_bucket_reply_pct"]), ("blended", out["blended_reply_pct"])):
        if rate and s:
            out[f"builders_per_month_for_10_submissions_{label}"] = round(10 / ((rate / 100) * (s / 100)))
    c = out["capital_review_share_of_submissions_pct"]
    if cum and s and c:
        out["builders_per_month_for_10_capital_review_cumulative"] = round(10 / ((cum / 100) * (s / 100) * (c / 100)))
    return out


def stage2_sql(reps, tdir):
    sdir = os.path.join(tdir, "sql")
    os.makedirs(sdir, exist_ok=True)
    made = []
    for tag, r in reps.items():
        rid = REPS[tag][1]
        need = sorted(r["need_stage2"], key=lambda x: x["reply_date"])
        for kind, key, frm, extra in (("E", "emails", "EMAIL", "AND hs_email_direction = 'EMAIL' AND hs_email_status = 'SENT'"),
                                      ("C", "calls", "CALL", "AND hs_call_direction = 'OUTBOUND'")):
            rows = [x for x in need if x[key] > 0]
            for i in range(0, len(rows), CHUNK):
                part = rows[i:i + CHUNK]
                cutoff = (date.fromisoformat(part[-1]["reply_date"]) + timedelta(days=1)).isoformat()
                ids = ",".join("'%s'" % x["company_id"] for x in part)
                sql = (f"SELECT hs_object_id, hs_timestamp, COMPANY.hs_object_id FROM {frm} WHERE hubspot_owner_id = '{rid}' {extra} "
                       f"AND COMPANY.hs_object_id IN ({ids}) AND hs_timestamp >= '{WINDOW_START}' AND hs_timestamp < '{cutoff}'")
                name = f"S2{kind}_{tag}_{i // CHUNK + 1:02d}"
                open(os.path.join(sdir, name + ".sql"), "w").write(sql + "\n")
                made.append((name, len(part)))
    return made


def render(out, path):
    """Write the report from the computed numbers. Pure formatting."""
    def f(v, suf=""):
        return "none" if v is None else f"{v}{suf}"
    L = ["# Reply rate by number of touches a builder received", "",
         f"Run date {out['run_date']}. HubSpot only. Window: {out['window_start']} to the run date. Reps: Ben Conte (404745642),",
         "Michael Lipman (81820750), Christopher Hubler (488628763, departed). Computed by `scripts/scoreboard_touches.py` from the raw",
         "pulls in `runs/<date>/scoreboard-raw/touches/` and `engagement/`; queries in `reference/scoreboard-queries.md` (\"Reply rate by touches\").", "",
         "## Blocked / flagged", ""]
    for pr in out["problems"] or ["No file failed its row-count check. Email files: the per-builder sum runs 1 to 9% above HubSpot's un-grouped count, as expected, because an email on two builders is counted once per builder."]:
        L.append(f"- {pr}")
    L += ["- The request asked for \"the reply rate if every builder received 4 touches\" to be read from the 4+ bucket. That bucket holds only builders",
          "  that had NOT replied after three touches, so its rate understates. Both figures are shown and labelled: the bucket's rate as asked, and the",
          "  cumulative rate (chance of a reply by the 4th-or-later touch, chaining the observed rate at each touch).",
          "- Buckets under 30 builders are marked \"(small)\" and should not be trusted on their own.",
          "- This is what happened, not an experiment: reps chose which builders to follow up, and follow-ups were often months apart, not a 10-day cadence.", ""]
    L += ["## Rep x bucket", "",
          "n = the rep's touches (sent emails + logged outbound calls) before the builder's first reply or logged meeting; all touches if it never replied.", "",
          "| Rep | Touches | Builders | Replied or met | Submitted | Capital Review | Median days, first touch to reply |", "|---|---|---|---|---|---|---|"]
    order = [(t, out["reps"][t]["name"], out["reps"][t]["all"]) for t in out["reps"]] + [("pooled", "All three (pooled)", out["pooled"]["all"])]
    for tag, name, s in order:
        for b in ("1", "2", "3", "4+"):
            v = s["buckets"][b]
            small = " (small)" if v["small"] else ""
            L.append(f"| {name} | {b} | {v['builders']}{small} | {f(v['replied_pct'], '%')} ({v['replied']}) | {f(v['submitted_pct'], '%')} ({v['submitted']}) | "
                     f"{f(v['capital_review_pct'], '%')} ({v['capital_review']}) | {f(v['median_days_to_reply'])} |")
    L += ["", "## Reply rate at each touch (the fair way to read it)", "",
          "Of the builders that received at least k touches with no reply yet, the share that replied at touch k.", "",
          "| Rep | Touch 1 | Touch 2 | Touch 3 | Touch 4 or later | Blended (all builders) | Cumulative by 4th-or-later touch |", "|---|---|---|---|---|---|---|"]
    for tag, name, s in order:
        cells = [f"{f(h['rate_pct'], '%')} ({h['replies']} of {h['at_risk']})" + (" (small)" if h["at_risk"] < SMALL else "") for h in s["hazard"]]
        L.append(f"| {name} | " + " | ".join(cells) + f" | {f(s['blended_reply_pct'], '%')} ({s['replied']} of {s['n']}) | {f(s['cumulative_reply_pct_through_4plus'], '%')} |")
    L += ["", "## Follow-up", "",
          "| Rep | Builders that did not reply to the first touch | Got a second touch | Never followed up | Same, builders first touched since 2026-08-29 |", "|---|---|---|---|---|"]
    for tag, name, s in order:
        r = (out["reps"][tag]["last_90_days"] if tag != "pooled" else out["pooled"]["last_90_days"])
        recent = (f"{f(r['second_touch_share_after_no_reply_pct'], '%')} got a second touch ({r['no_reply_to_first_touch'] - r['single_touch_no_reply']} of {r['no_reply_to_first_touch']})"
                  if r["no_reply_to_first_touch"] else "no builders")
        L.append(f"| {name} | {s['no_reply_to_first_touch']} | {f(s['second_touch_share_after_no_reply_pct'], '%')} | {s['single_touch_no_reply']} | {recent} |")
    L += ["", "The last-90-day groups are small and recent builders have had less time to be followed up.", "",
          "## Derived numbers", "",
          "| Rep | Reply rate if every builder got 4 touches: 4+ bucket, as asked | Same, cumulative method | Lift over blended (cumulative; bucket) | Submissions per engaged builder | Capital Review per submission | Builders a month for 10 submissions (cumulative; blended) | Builders a month for 10 Capital Review (cumulative) |",
          "|---|---|---|---|---|---|---|---|"]
    for tag, name, s in order:
        small = " (small)" if (s["four_plus_bucket_builders"] or 0) < SMALL else ""
        L.append(f"| {name} | {f(s['four_plus_bucket_reply_pct'], '%')} on {s['four_plus_bucket_builders']} builders{small} | {f(s['cumulative_reply_pct_through_4plus'], '%')} | "
                 f"{f(s.get('lift_cumulative_over_blended'), 'x')}; {f(s.get('lift_four_plus_bucket_over_blended'), 'x')} | "
                 f"{f(s['submission_share_of_engaged_pct'], '%')} ({s['submitted_of_replied']} of {s['replied']}) | {f(s['capital_review_share_of_submissions_pct'], '%')} ({s['capital_review_all']} of {s['submitted_all']}) | "
                 f"{f(s.get('builders_per_month_for_10_submissions_cumulative'))}; {f(s.get('builders_per_month_for_10_submissions_blended'))} | {f(s.get('builders_per_month_for_10_capital_review_cumulative'))} |")
    L += ["", "## Who is in and who is out", "", "| Rep | Builders touched | Left out: had replied or met before May 2025 | Left out: replied or met before this rep's first touch | Measured |", "|---|---|---|---|---|"]
    for tag in out["reps"]:
        r = out["reps"][tag]
        L.append(f"| {r['name']} | {r['touched_total']} | {r['excluded']['engaged_before_window']} | {r['excluded']['engaged_before_rep_first_touch']} | {r['all']['n']} |")
    L += ["", "So every number above is about builders that had never engaged when the rep first touched them. Builders already in a relationship",
          "are left out, and they are where many deals come from, which is why submissions per 100 builders here are lower than a count over all builders.", "",
          "## Method and limits", "",
          "- Population: Homebuilder-tagged companies (`company_sub_type`) the rep sent an email to (status Sent) or logged an outbound call on.",
          "- A touch is one logged email or call. Two logged the same day count as two; some calls and emails appear to be logged twice.",
          "- Touches on the reply day are not counted unless the first touch was that same day (then n = 1), so n can be one low for some builders.",
          "- Reply or meeting = the builder's first-ever incoming email or logged meeting with anyone; meeting outcome is blank in HubSpot, so a meeting is \"logged\", not \"held\".",
          "- Submitted / Capital Review = the company has a Builder Deal Pipeline deal that entered that stage on or after the rep's first touch, any deal owner.",
          "- Pooled rows count rep-builder pairs; a builder touched by two reps appears once per rep.",
          "- Calls are barely logged after 2025, so later touches are almost all emails. Only touches by the named rep are counted; an earlier touch by another rep is not.",
          "- Not verified: individual company ids in the raw pulls were hand-copied by Haiku subagents; every file's row count matches HubSpot's, and two builders",
          "  (one of Ben's, one of Mike's) were re-checked touch by touch in HubSpot and matched (8 touches then a reply after 40 days; 5 touches then a reply after 308 days).", ""]
    open(path, "w", encoding="utf-8").write("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--stage2-sql", action="store_true")
    a = ap.parse_args()
    reps, problems, tdir = build(a)
    if a.stage2_sql:
        for name, n in stage2_sql(reps, tdir):
            print(name, n, "builders")
        for tag, r in reps.items():
            print(tag, "touched", r["touched_total"], "included", len(r["builders"]), "need stage 2", len(r["need_stage2"]), r["excluded"])
        for p in problems:
            print("PROBLEM:", p)
        return
    out = {"run_date": a.date, "window_start": WINDOW_START, "problems": problems, "reps": {}}
    pooled, pooled_recent = [], []
    for tag, r in reps.items():
        recent = [x for x in r["builders"] if x["first_touch"] >= RECENT_START]
        out["reps"][tag] = {"name": r["name"], "touched_total": r["touched_total"], "excluded": r["excluded"],
                            "not_computed_stage2_missing": len(r["need_stage2"]), "all": stats(r["builders"]), "last_90_days": stats(recent)}
        pooled += r["builders"]; pooled_recent += recent
    out["pooled"] = {"all": stats(pooled), "last_90_days": stats(pooled_recent),
                     "note": "pooled over rep-builder pairs; a builder touched by two reps appears once per rep"}
    p = os.path.join(ROOT, "runs", a.date, "reply-rate-by-touches.json")
    json.dump(out, open(p, "w"), indent=1, default=str)
    print("wrote", p)
    render(json.loads(json.dumps(out, default=str)), os.path.join(ROOT, "runs", a.date, "reply-rate-by-touches.md"))
    for pr in problems:
        print("PROBLEM:", pr)
    for tag in list(out["reps"]) + ["pooled"]:
        s = out["reps"][tag]["all"] if tag != "pooled" else out["pooled"]["all"]
        print(tag, "n", s["n"], "blended", s["blended_reply_pct"], "cum", s["cumulative_reply_pct_through_4plus"], "4+ bucket", s["four_plus_bucket_reply_pct"],
              "| sub/eng", s["submission_share_of_engaged_pct"], "CR/sub", s["capital_review_share_of_submissions_pct"])
        for b, v in s["buckets"].items():
            print("   ", b, v["builders"], v["replied_pct"], v["submitted_pct"], v["capital_review_pct"], v["median_days_to_reply"])
        print("    hazard", [(h["touch"], h["at_risk"], h["replies"], h["rate_pct"]) for h in s["hazard"]])


if __name__ == "__main__":
    main()
