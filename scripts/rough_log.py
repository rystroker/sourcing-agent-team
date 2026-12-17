#!/usr/bin/env python3
"""The Rough log (Ryan, 2026-12-08: "Is there a log that shows the projects assigned to the reps, their efforts, their
results, and the timeline of progression?" then "A, build the Rough log on the GTM tab").

One row per builder ever dealt to a rep's Rough: rep, assigned date, every logged effort since assignment (date, call or
email, outcome), result, business days to the first attempt and to engagement. Sources: rough-state.json (slots, exits,
removals) and HubSpot activity (builder-history.csv from the morning pull, plus the card histories embedded in a live
app when patching it). Nothing estimated: no logged effort = "not logged".

  python3 -I scripts/rough_log.py --date 2026-12-07         # writes runs/<date>/rough-log.csv, prints a summary
"""
import argparse, csv, glob, html, json, os, re, sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import rough as R  # noqa: E402  parse_day, bd_after (one home for business-day maths)
import facts as F  # noqa: E402  F.bkey: the one builder join key (registry)

e = lambda v: html.escape(str(v if v is not None else ""))
import team as T  # noqa: E402  rules/team.json: the reps in one place
REPS = T.field("display_name", "page")


def newest(pattern, on_or_before=None):
    xs = sorted(glob.glob(os.path.join(ROOT, "runs", "*", pattern)))
    if on_or_before:
        xs = [x for x in xs if os.path.basename(os.path.dirname(x)) <= on_or_before] or xs
    return xs[-1] if xs else None


class Hist:
    """HubSpot activity by company id and normalized name. Sources overlap (the morning pull, a later pull, a live app's
    card histories), so for each builder and (date, kind, direction) the source with the most events wins; never summed."""
    def __init__(self):
        self.src = []  # [(by_id, by_name)]

    def _new(self):
        self.src.append(({}, {}))
        return self.src[-1]

    def _add(self, tgt, cid, name, ev):
        by_id, by_name = tgt
        if cid:
            by_id.setdefault(str(cid), []).append(ev)
        if name:
            by_name.setdefault(F.bkey(name), []).append(ev)

    def add_csv(self, path):
        if path and os.path.exists(path):
            t = self._new()
            for h in csv.DictReader(open(path, encoding="utf-8")):
                self._add(t, h.get("company_id"), h.get("builder"), {k: h.get(k, "") or "" for k in ("date", "kind", "direction", "who", "what", "outcome")})
        return self

    def add_cards(self, S):
        t = self._new()
        for rep in (S.get("reps") or {}).values():
            for c in rep.get("cards", []):
                cid = c.get("company_id") or c.get("hubspot_company_id") or c.get("hsid")
                for h in c.get("history") or []:
                    self._add(t, cid, c.get("builder"), {k: h.get(k, "") or "" for k in ("date", "kind", "direction", "who", "what", "outcome")})
        return self

    def get(self, cid, name):
        best = {}
        for by_id, by_name in self.src:
            evs = (by_id.get(str(cid)) if cid else None) or by_name.get(F.bkey(name)) or []
            groups = {}
            for ev in evs:
                groups.setdefault((ev["date"][:10], ev["kind"], ev["direction"]), []).append(ev)
            for k, g in groups.items():
                if len(g) > len(best.get(k, [])) or (len(g) == len(best.get(k, [])) and sum(bool(x["outcome"]) for x in g) > sum(bool(x["outcome"]) for x in best[k])):
                    best[k] = g
        return [ev for g in best.values() for ev in g]


def load_checks(date_s):
    out = {}
    for p in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "launch", "engage-checks.json"))):
        if os.path.basename(os.path.dirname(os.path.dirname(p))) > date_s:
            continue
        for d in json.load(open(p, encoding="utf-8")).get("docs", []):
            x = d.get("data", d)
            if x.get("financing") or x.get("q1") or x.get("q2"):
                # Ryan, 2026-12-11: a Quick check belongs to one project; a company-only key only for answers with none
                pj = (x.get("project") or "").strip().lower()
                k = F.bkey(x.get("builder", "")) + ("|" + pj if pj and x.get("project_ok") != "Not theirs" else "")
                if k not in out or str(x.get("at") or "") > str(out[k].get("at") or ""):
                    out[k] = x
    return out


def build(state, hist, today, checks=None, live_locks=None, live_eng=None):
    """-> list of row dicts. live_locks: {(rep, norm builder)} still waiting on the Quick check in the live app;
    live_eng: {(rep, norm builder): engaged date} from the live app's HubSpot pull (newer than rough-state)."""
    checks, live_locks, live_eng = checks or {}, live_locks or set(), live_eng or {}
    rows = []
    for rep, RS in (state.get("reps") or {}).items():
        entries = [(s, "slot") for s in RS.get("slots", []) if s.get("builder")]
        entries += [(s, "removed" if (s.get("reason") or "").lower().startswith("removed") else "exited") for s in RS.get("exited", [])]
        entries += [(s, "removed") for s in RS.get("removed", [])]
        seen = set()
        for s, where in entries:
            b, cid = s.get("builder", ""), s.get("company_id") or ""
            ent = R.parse_day(s.get("entered") or s.get("loop_start"))
            key = (F.bkey(b), str(ent))
            if key in seen or not ent:
                continue
            seen.add(key)
            end = R.parse_day(s.get("left_on")) if where != "slot" else None
            evs = [] if where == "removed" else sorted((h for h in hist.get(cid, b)
                          if (d := R.parse_day(h["date"])) and ent <= d <= today and (not h.get("who") or REPS.get(rep, rep).split()[-1].lower() in h["who"].lower() or h["direction"] == "in")),
                         key=lambda h: (h["date"], h["kind"]))
            outs = [h for h in evs if h["direction"] == "out"]
            first = R.parse_day(outs[0]["date"]) if outs else None
            ins = [h for h in evs if h["direction"] == "in"]
            eng = R.parse_day(s.get("event_date")) if where == "exited" and "engaged" in (s.get("reason") or "") else None
            if where == "slot" and (rep, F.bkey(b)) in live_eng:
                eng, where = R.parse_day(live_eng[(rep, F.bkey(b))]), "exited"
            chk = checks.get(F.bkey(b) + "|" + (s.get("project") or "").strip().lower()) or checks.get(F.bkey(b))
            if where == "removed":
                result, tone = "Removed by Ryan", "mute"
            elif where == "exited" and eng:
                waiting = (rep, F.bkey(b)) in live_locks or not chk
                result, tone = f"Engaged {eng:%b} {eng.day}" + (" · Quick check due" if waiting else " · checked"), ("warn" if waiting else "ok")
            elif where == "exited":
                result, tone = (s.get("reason") or "left").split(":")[0].capitalize(), "mute"
            elif s.get("status") == "locked":
                result, tone = "Engaged · Quick check due", "warn"
            elif not outs:
                result, tone = "In Rough · not started", "bad"
            else:
                day = R.bd_after(first, today) + 1
                lab = "Loop day" if s.get("arm") != "control" else "day"
                result, tone = f"In Rough · {lab} {min(day, 10)}" + (" (past day 10)" if day > 10 else ""), "info"
            rows.append({
                "rep": rep, "builder": b, "project": s.get("project") or "", "arm": s.get("arm") or "", "assigned": ent.isoformat(),
                "left_on": end.isoformat() if end else "", "efforts": outs, "replies": ins,
                "calls": sum(1 for h in outs if h["kind"] == "call"), "emails": sum(1 for h in outs if h["kind"] == "email"),
                "first_attempt": first.isoformat() if first else "",
                "bd_to_first": R.bd_after(ent, first) if first else (None if where == "removed" else f">{R.bd_after(ent, today)}"),
                "bd_to_engage": R.bd_after(ent, eng) if eng else None,
                "result": result, "tone": tone, "where": where,
            })
    order = {"bad": 0, "warn": 1, "info": 2, "ok": 3, "mute": 4}
    rows.sort(key=lambda r: (r["rep"], order[r["tone"]], r["assigned"], r["builder"]))
    return rows


def state_from_funnel(events, until=None):
    """The Rough as the funnel log (data/events/funnel.csv, scripts/funnel.py) sees it, in rough-state.json's shape.
    One record per Rough entry (event_id entry:<rep>:<builder_id>:<day>). Ryan's removal closes its own entry (same
    event_id); any other exit (engaged, disqualified, callback, finished) closes the earliest open entry on or before it.
    What stays open is in the slot (locked when its Quick check is due)."""
    ev = sorted((e for e in events if not until or e["ts"] <= until), key=lambda e: (e["ts"], e["stage"] != "rough"))
    reps, opened, byid = {}, {}, {}
    # one dealing seen twice: as a slot (entry:X) and as Ryan's removal (entry:removed:X). The later file wins; the same
    # file listing both means removed and dealt again that day, and the slot stands
    def src_day(e):
        m = re.search(r"\d{4}-\d{2}-\d{2}", e.get("source_ref") or "")
        return m.group(0) if m else ""
    first, pos = {}, {}
    for i, e in enumerate(events):   # pos: where each entry first appears in the log (append order)
        if e.get("stage") == "rough" and e.get("event_id"):
            pos.setdefault(e["event_id"], i)
    for e in ev:
        if e["stage"] == "rough" and e.get("event_id"):
            first.setdefault(e["event_id"], src_day(e))
    # the rough_record stream (rough_events.record, append order) says which came last on a same day: a slot record for the
    # same rep, builder and entry day written after the removal record means the builder was dealt again (Durham, 2026-12-16)
    rr_last = {}
    for i, e in enumerate(events):
        if e.get("stage") == "rough_record":
            try:
                d_ = json.loads(e.get("detail") or "{}")
            except ValueError:
                continue
            if d_.get("kind") in ("slot", "removed"):
                rr_last[(e.get("rep"), e.get("builder_id"), (d_.get("rec") or {}).get("entered"), d_["kind"])] = i
    drop = set()
    for eid, d in first.items():
        if eid.startswith("entry:removed:"):
            twin = "entry:" + eid[len("entry:removed:"):]
            if twin in first:
                # an earlier file wins by day; on the same day, the entry logged later wins (Ryan, 2026-12-10: the 20
                # refilled builders were returned to the Pool that afternoon, after their slots were logged). A builder
                # removed and dealt again the same day reuses its slot's event_id, so it would read as removed: re-deal it
                # through a released pick the next day
                # Dated: up to 2026-12-09 a same-day pair kept the slot (TruForge, 2026-12-03, removed and dealt again)
                _r, _b, _day = (eid[len("entry:removed:"):].split(":") + ["", "", ""])[:3]
                _sl, _rm = rr_last.get((_r, _b, _day, "slot"), -1), rr_last.get((_r, _b, _day, "removed"), -1)
                if first[twin] != d:
                    drop.add(twin if first[twin] < d else eid)
                elif _rm >= 0 and _sl > _rm:
                    drop.add(eid)   # removed, then dealt again the same day (the later rough_record is a slot)
                elif d >= "2026-12-10" and pos.get(eid, 0) > pos.get(twin, 0):
                    drop.add(twin)
                else:
                    drop.add(eid)
    for e in ev:
        if not e["rep"]:
            continue
        if e["stage"] == "rough" and e.get("event_id") in drop:
            continue
        R = reps.setdefault(e["rep"], {"slots": [], "exited": [], "removed": []})
        k = (e["rep"], e["builder_id"])
        eid = e.get("event_id") or ""
        if e["stage"] == "rough":
            rec = {"builder": e["builder"], "company_id": "", "entered": e["ts"], "loop_start": e["ts"], "arm": e["outcome"],
                   "project": e["project"], "_eng": None, "_lock": False, "_rm": eid.startswith("entry:removed:")}
            byid[eid] = rec
            opened.setdefault(k, []).append(rec)
        elif e["stage"] == "engaged":
            for x in opened.get(k, []):
                if not x["_rm"]:
                    x["_eng"] = x["_eng"] or e["ts"]
                    break
        elif e["stage"] == "check_due":
            live = [x for x in opened.get(k, []) if not x["_rm"]]
            if live:
                live[-1]["_lock"] = True
        elif e["stage"] == "back_in_rough":   # Ryan, 2026-12-09: an engagement on HubSpot's word alone is undone
            for x in reversed(R["exited"]):
                if F.bkey(x["builder"]) == F.bkey(e["builder"]) and str(x.get("reason", "")).startswith("engaged"):
                    R["exited"].remove(x)
                    back = {k_: v for k_, v in x.items() if k_ not in ("left_on", "reason", "event_date")}
                    back.update({"_eng": None, "_lock": False, "_rm": False})
                    opened.setdefault(k, []).append(back)
                    break
        elif e["stage"] == "left_rough":
            op = opened.get(k, [])
            if eid.startswith("exit:removed:"):
                if "entry:" + eid[5:] in drop:
                    continue   # the removal was undone the same day (dealt again): the slot stands
                rec = byid.get("entry:" + eid[5:])
                if rec in op:
                    op.remove(rec)
                    R["removed"].append({k_: v for k_, v in rec.items() if not k_.startswith("_")})
                continue
            live = [x for x in op if not x["_rm"]]
            if not live:
                continue
            rec = live[0]
            op.remove(rec)
            clean = {k_: v for k_, v in rec.items() if not k_.startswith("_")}
            if e["outcome"] == "removed":   # an exit record whose reason is a removal keeps its exit day
                R["removed"].append(dict(clean, left_on=e["ts"]))
            else:
                R["exited"].append(dict(clean, left_on=e["ts"], reason=e["reason"], event_date=rec["_eng"] or e["ts"]))
    for (rep, _b), op in opened.items():
        for x in op:
            clean = {k_: v for k_, v in x.items() if not k_.startswith("_")}
            if x["_rm"]:
                reps[rep]["removed"].append(clean)   # removal not yet on record: still listed as removed
            else:
                reps[rep]["slots"].append(dict(clean, status="locked" if x["_lock"] else "filled"))
    return {"reps": reps}


def hist_from_funnel(events):
    h = Hist()
    t = h._new()
    for e in events:
        if e["stage"] == "touch":
            kind, _, direction = (e["outcome"] + " ").partition(" ")
            h._add(t, "", e["builder"], {"date": e["ts"], "kind": kind, "direction": direction.strip(), "who": e["actor"], "what": "", "outcome": e["reason"]})
    return h


def summary(rows, rep):
    rr = [r for r in rows if r["rep"] == rep and r["where"] != "removed"]
    started = [r for r in rr if r["first_attempt"]]
    firsts = [r["bd_to_first"] for r in started if isinstance(r["bd_to_first"], int)]
    return {"assigned": len(rr), "started": len(started), "not_started": sum(1 for r in rr if r["tone"] == "bad"),
            "engaged": sum(1 for r in rr if r["bd_to_engage"] is not None), "removed": sum(1 for r in rows if r["rep"] == rep and r["where"] == "removed"),
            "avg_first": round(sum(firsts) / len(firsts), 1) if firsts else None,
            "calls": sum(r["calls"] for r in rr), "emails": sum(r["emails"] for r in rr)}


def _md(d):
    x = R.parse_day(d)
    return f"{x:%b} {x.day}" if x else ""


def effort_dots(r):
    dots = []
    for h in r["efforts"] + r["replies"]:
        cls = "in" if h["direction"] == "in" else h["kind"]
        lab = ("Reply" if h["direction"] == "in" else ("Call" if h["kind"] == "call" else "Email")) + f" · {_md(h['date'])}"
        if h.get("outcome") and h["direction"] == "out":
            lab += f" · {h['outcome']}"
        dots.append((h["date"], f'<i class="rl-{cls}" title="{e(lab)}"></i>'))
    dots.sort(key=lambda t: t[0])
    return "".join(d for _, d in dots)


CSS = """
.rl-sum{display:flex;flex-wrap:wrap;gap:6px 18px;margin:4px 0 8px;font-size:13px;color:var(--muted)}.rl-sum b{color:var(--fg);font:600 15px var(--f-body)}
.rl-sum .bad b{color:var(--bad)}
.rl-rep{font:600 14px var(--f-body);margin:14px 0 2px}
.rl-dots{display:inline-flex;flex-wrap:wrap;gap:3px;vertical-align:middle;max-width:170px}
.rl-dots i{width:11px;height:11px;border-radius:50%;box-sizing:border-box;display:inline-block}
.rl-call{background:#003F80}.rl-email{background:#FFFFFF;box-shadow:inset 0 0 0 2px #0073E6}.rl-in{background:#12B76A}
.rl-res{font-weight:600;white-space:nowrap}.rl-res.bad{color:var(--bad)}.rl-res.warn{color:#8A5300}.rl-res.ok{color:var(--ok)}.rl-res.mute{color:var(--muted);font-weight:500}
.rl-key{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:12px;color:var(--muted);margin:0 0 6px}.rl-key span{display:inline-flex;align-items:center;gap:5px}
td.n{font-variant-numeric:tabular-nums;white-space:nowrap}
"""


def render(rows, as_of, src_note):
    if not rows:
        return ""
    blocks = []
    for rep in sorted({r["rep"] for r in rows}):
        sm = summary(rows, rep)
        tr = []
        removed = [x for x in rows if x["rep"] == rep and x["where"] == "removed"]
        for r in (x for x in rows if x["rep"] == rep and x["where"] != "removed"):
            n = len(r["efforts"])
            cnt = f'{r["calls"]} call{"s" if r["calls"] != 1 else ""} · {r["emails"]} email{"s" if r["emails"] != 1 else ""}' if n else "none logged"
            last = f' · last {_md(r["efforts"][-1]["date"])}' if n else ""
            first = r["bd_to_first"]
            first_s = "—" if first is None else (f"{first}" if isinstance(first, int) else f"not yet ({first[1:]})")
            tr.append(f'<tr><td class="k">{e(r["builder"])}<br><span class="note">{e(r["project"])}{" · " + e(r["arm"].title()) if r["arm"] else ""}</span></td>'
                      f'<td class="d">{_md(r["assigned"])}</td>'
                      + (f'<td><span class="rl-dots">{effort_dots(r)}</span><div class="note" style="margin:2px 0 0">{e(cnt)}{e(last)}</div></td>' if n else '<td class="note">none logged</td>')
                      + f'<td><span class="rl-res {r["tone"]}">{e(r["result"])}</span></td>'
                      f'<td class="n">{e(first_s)}</td><td class="n">{"—" if r["bd_to_engage"] is None else r["bd_to_engage"]}</td></tr>')
        avg = "—" if sm["avg_first"] is None else sm["avg_first"]
        blocks.append(
            f'<div class="rl-rep">{e(REPS.get(rep, rep.title()))}</div>'
            f'<div class="rl-sum"><span><b>{sm["assigned"]}</b> assigned</span><span><b>{sm["started"]}</b> started</span>'
            f'<span class="bad"><b>{sm["not_started"]}</b> not started</span><span><b>{sm["engaged"]}</b> engaged</span>'
            f'<span><b>{avg}</b> business days to first attempt (avg)</span><span><b>{sm["calls"]}</b> call{"s" if sm["calls"] != 1 else ""} · <b>{sm["emails"]}</b> email{"s" if sm["emails"] != 1 else ""} logged</span>'
            + '</div>'
            f'<div class="tw"><table><thead><tr><th>Builder · project</th><th>Assigned</th><th>Efforts since assigned</th><th>Result</th>'
            f'<th>Days to 1st attempt</th><th>Days to engage</th></tr></thead><tbody>{"".join(tr)}</tbody></table></div>'
            + (f'<p class="note" style="margin:6px 0 0">Removed by Ryan before any effort ({len(removed)}): '
               + ", ".join(f'{e(x["builder"])} ({_md(x["assigned"])})' for x in removed) + "</p>" if removed else ""))
    return (f'<style>{CSS}</style><section class="card" id="rough-log"><h2>Rough log</h2>'
            f'<p class="note">Every builder dealt to a rep\'s Rough: when, every logged effort since, and how it ended. Days are business days. '
            f'Not started first. HubSpot as of {e(as_of)} ({e(src_note)}).</p>'
            f'<div class="rl-key"><span><i class="rl-dots"><i class="rl-call"></i></i>Call</span><span><i class="rl-dots"><i class="rl-email"></i></i>Email</span>'
            f'<span><i class="rl-dots"><i class="rl-in"></i></i>Builder reply</span><span>Hover a dot for date and outcome</span></div>'
            + "".join(blocks) + "</section>")


def write_csv(rows, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    cols = ["rep", "builder", "project", "arm", "assigned", "first_attempt", "bd_to_first", "calls", "emails", "replies", "efforts_detail", "result", "bd_to_engage", "left_on"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({**{k: r.get(k, "") for k in cols}, "replies": len(r["replies"]),
                        "efforts_detail": "; ".join(f'{h["date"][:10]} {h["kind"]}{" " + h["outcome"] if h.get("outcome") else ""}' for h in r["efforts"]),
                        "bd_to_engage": "" if r["bd_to_engage"] is None else r["bd_to_engage"]})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--today", help="as-of day for 'days so far' (default: --date)")
    a = ap.parse_args()
    today = R.parse_day(a.today or a.date)
    import funnel as FN   # the funnel log is the source (systems plan step 2); rough-state.json is the parity check
    ev = FN.load()
    rows = build(state_from_funnel(ev, a.today or a.date), hist_from_funnel(ev), today, load_checks(a.date))
    out = os.path.join(ROOT, "runs", a.date, "rough-log.csv")
    write_csv(rows, out)
    for rep in sorted({r["rep"] for r in rows}):
        print(rep, summary(rows, rep))
    print(os.path.relpath(out, ROOT))


if __name__ == "__main__":
    main()
