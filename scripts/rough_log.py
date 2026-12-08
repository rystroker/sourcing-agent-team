#!/usr/bin/env python3
"""The Rough log (Ryan, 2026-12-08: "Is there a log that shows the projects assigned to the reps, their efforts, their
results, and the timeline of progression?" then "A, build the Rough log on the GTM tab").

One row per builder ever dealt to a rep's Rough: rep, assigned date, every logged effort since assignment (date, call or
email, outcome), result, business days to the first attempt and to engagement. Sources: rough-state.json (slots, exits,
removals) and HubSpot activity (builder-history.csv from the morning pull, plus the card histories embedded in a live
app when patching it). Nothing estimated: no logged effort = "not logged".

  python3 -I scripts/rough_log.py --date 2026-12-07         # writes runs/<date>/rough-log.csv, prints a summary
"""
import argparse, csv, glob, html, json, os, sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import rough as R  # noqa: E402  parse_day, bd_after (one home for business-day maths)
import facts as F  # noqa: E402  F.bkey: the one builder join key (registry)

e = lambda v: html.escape(str(v if v is not None else ""))
REPS = {"ben": "Ben Conte", "mike": "Mike Lipman"}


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
                out[F.bkey(x.get("builder", ""))] = x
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
            chk = checks.get(F.bkey(b))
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
    st = newest("rough-state.json", a.date)
    hp = newest("builder-history.csv", a.date)
    rows = build(json.load(open(st, encoding="utf-8")), Hist().add_csv(hp).add_csv(newest("rough-activity-hubspot.csv", a.today or a.date)), today, load_checks(a.date))
    out = os.path.join(ROOT, "runs", a.date, "rough-log.csv")
    write_csv(rows, out)
    for rep in sorted({r["rep"] for r in rows}):
        print(rep, summary(rows, rep))
    print(os.path.relpath(out, ROOT))


if __name__ == "__main__":
    main()
