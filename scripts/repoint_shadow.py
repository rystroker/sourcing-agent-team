#!/usr/bin/env python3
"""Source Repoint chunk 3: the side-by-side. What would change for the reps if the system read the filing registry
(Keenan's old tabs + the Signal Explorer Projects tab) instead of the old tabs alone. Shadow only: writes nothing but
runs/<date>/dryruns/repoint/compare.md and compare.json (Ryan, 2026-12-15: "go chunk 3"; 5 weekday runs).

Steps:
  1. scripts/ingest_filings.py, --mode sheet (parity: rebuilds today's files exactly) and --mode registry.
  2. Ranking: scripts/prioritize.py on the old snapshot and on the registry's emitted one, both from a temp copy so both
     see the same "previous" snapshot; compare every candidate's status, tier and fields.
  3. Call windows (the board groups, Call Sheets, Rough refills): facts.window() for every candidate project, with the
     old plat dates and with the registry's.
  4. Signal Radar input: the emitted lead tabs against today's, cell by cell; Projects-tab leads with no old tab (Dallas).
  5. Ids: same filing, same id (id-survival.csv); counts add up (ingest-counts.csv); conflicts listed for Keenan.

  python3 -I scripts/repoint_shadow.py --date 2026-12-15
"""
import argparse, collections, csv, datetime as dt, json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))


def rd(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def sh(*args):
    r = subprocess.run([sys.executable, "-I", *args], cwd=ROOT, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def prioritize(snapdir, out):
    code, txt = sh(os.path.join(ROOT, "scripts", "prioritize.py"), "--date", os.path.basename(snapdir)[6:], "--snapshot", snapdir, "--out", out)
    if code:
        raise SystemExit(f"prioritize.py failed on {snapdir}:\n{txt[-800:]}")
    return rd(out)


def ranking(date, emit, tmp):
    """Both runs from temp snapshot copies named like the real one, so prioritize.py picks the same previous snapshot."""
    sd = os.path.join(ROOT, "data", f"sheet-{date}")
    res = {}
    for name, projects in (("old", os.path.join(sd, "projects.csv")), ("new", os.path.join(emit, "projects.csv"))):
        d = os.path.join(tmp, name, f"sheet-{date}")
        os.makedirs(d)
        shutil.copy(projects, os.path.join(d, "projects.csv"))
        shutil.copy(os.path.join(sd, "builders.csv"), os.path.join(d, "builders.csv"))
        res[name] = prioritize(d, os.path.join(tmp, name, "candidates.csv"))
    key = lambda r: (r["key"], r["project"], r["type"])
    o, n = {key(r): r for r in res["old"]}, {key(r): r for r in res["new"]}
    moves = collections.Counter((o[k]["status"], n[k]["status"]) for k in o if k in n and o[k]["status"] != n[k]["status"])
    fields = collections.Counter(c for k in o if k in n for c in o[k] if o[k][c] != n[k].get(c))
    cand = lambda rows: {r["builder"] for r in rows if r["status"] == "candidate"}
    return {"rows_old": len(res["old"]), "rows_new": len(res["new"]), "only_old": len(set(o) - set(n)), "only_new": len(set(n) - set(o)),
            "status_moves": {f"{a} -> {b}": v for (a, b), v in moves.items()}, "fields_changed": dict(fields),
            "candidate_builders_old": len(cand(res["old"])), "candidate_builders_new": len(cand(res["new"])),
            "builders_gained": sorted(cand(res["new"]) - cand(res["old"])), "builders_lost": sorted(cand(res["old"]) - cand(res["new"]))}, res


def windows(date, emit, cands):
    import facts as F
    today = dt.date.fromisoformat(date)

    def dates(p):
        pl, rv = {}, {}
        for r in rd(p):
            k = (r["site_code"].strip(), r["builder"].strip())
            pl[k], rv[k] = (r.get("plat_recorded_on") or "")[:10], (r.get("plat_review_on") or "")[:10]
        return pl, rv
    old = dates(os.path.join(ROOT, "data", f"sheet-{date}", "projects.csv"))
    new = dates(os.path.join(emit, "projects.csv"))
    names = {1: "in window", 2: "past window", 3: "building, lots open", 4: "window opens later", 5: "stale or no date"}
    moves, inwin, examples = collections.Counter(), {"old": set(), "new": set()}, []
    for r in cands:
        if r["status"] != "candidate":
            continue
        k = (r["site_code"].strip(), r["builder"].strip())
        g = {}
        for nm, (pl, rv) in (("old", old), ("new", new)):
            g[nm], _, v = F.window(dict(r, plat_review_on=rv.get(k, "")), today, plat_on=pl)
            g[nm + "_v"] = v
            if g[nm] == 1:
                inwin[nm].add(r["builder"])
        if g["old"] != g["new"]:
            moves[f"{names[g['old']]} -> {names[g['new']]}"] += 1
            examples.append({"builder": r["builder"], "project": r["project"], "old": g["old_v"], "new": g["new_v"]})
    return {"moves": dict(moves), "builders_in_window_old": len(inwin["old"]), "builders_in_window_new": len(inwin["new"]),
            "builders_entering_window": sorted(inwin["new"] - inwin["old"]), "builders_leaving_window": sorted(inwin["old"] - inwin["new"]),
            "examples": examples}


def radar(date, emit):
    sd = os.path.join(ROOT, "data", f"sheet-{date}", "raw")
    out = {}
    for f in ("tab-held-leads.json", "tab-just-new-project-leads.json"):
        a, b = os.path.join(emit, "raw", f), os.path.join(sd, f)
        if not (os.path.exists(a) and os.path.exists(b)):
            continue
        ea, eb = json.load(open(a, encoding="utf-8")), json.load(open(b, encoding="utf-8"))
        h = eb[0]
        diff = collections.Counter()
        for x, y in zip(ea[1:], eb[1:]):
            y = (list(y) + [""] * len(h))[:len(h)]
            diff.update(c for i, c in enumerate(h) if str(x[i]) != str(y[i]))
        out[f] = {"rows_old": len(eb) - 1, "rows_new": len(ea) - 1, "cells_changed": dict(diff)}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    a = ap.parse_args()
    out = os.path.join(ROOT, "runs", a.date, "dryruns", "repoint")
    for mode in ("sheet", "registry"):
        code, txt = sh(os.path.join(ROOT, "scripts", "ingest_filings.py"), "--date", a.date, "--mode", mode)
        if code and mode == "sheet":
            raise SystemExit("parity failed: the registry does not rebuild today's files\n" + txt[-1500:])
        if code:
            print(txt[-1500:])
    emit = os.path.join(out, "emit")
    tmp = tempfile.mkdtemp(prefix="repoint-")
    try:
        rank, res = ranking(a.date, emit, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    win = windows(a.date, emit, res["old"])
    rad = radar(a.date, emit)
    counts = rd(os.path.join(out, "ingest-counts.csv"))[-1]
    surv = rd(os.path.join(out, "id-survival.csv"))
    conf = rd(os.path.join(out, "conflicts.csv"))
    cons = rd(os.path.join(ROOT, "data", f"sheet-{a.date}", "consolidated.csv")) if os.path.exists(os.path.join(ROOT, "data", f"sheet-{a.date}", "consolidated.csv")) else []
    only_tab = collections.Counter(r["source_tab"] for r in cons if r["source_tab"] == "Dallas (new)")
    J = {"date": a.date, "ranking": rank, "windows": win, "radar": rad, "ingest": counts, "id_churn": len(surv),
         "conflicts_for_keenan": len(conf), "leads_only_on_projects_tab": dict(only_tab)}
    json.dump(J, open(os.path.join(out, "compare.json"), "w", encoding="utf-8"), indent=1)
    radar_cells = sum(sum(v["cells_changed"].values()) for v in rad.values())
    L = [f"# Side by side: old tabs vs filing registry ({a.date})", "",
         "| What reps would see | Old tabs | Registry | Change |", "|---|---|---|---|",
         f"| Ranking candidates (builders) | {rank['candidate_builders_old']} | {rank['candidate_builders_new']} | {len(rank['builders_gained'])} in, {len(rank['builders_lost'])} out |",
         f"| Candidate rows that change status | | | {sum(rank['status_moves'].values())} |",
         f"| Builders in a call window | {win['builders_in_window_old']} | {win['builders_in_window_new']} | +{len(win['builders_entering_window'])} / -{len(win['builders_leaving_window'])} |",
         f"| Projects that change board group | | | {sum(win['moves'].values())} |",
         f"| Signal Radar input cells changed | | | {radar_cells} |",
         f"| Filing ids that would change | | | {len(surv)} |",
         f"| Conflicts kept at the old value, for Keenan | | | {len(conf)} |", ""]
    if win["moves"]:
        L += ["Board group moves: " + "; ".join(f"{k} {v}" for k, v in win["moves"].items()), ""]
        L += [f"- {e['builder']} · {e['project']}: {e['old']} -> {e['new']}" for e in win["examples"][:20]] + [""]
    if win["builders_entering_window"]:
        L += ["Builders entering a call window (each needs a loan screen before a Rough slot): " + "; ".join(win["builders_entering_window"]), ""]
    if rank["fields_changed"]:
        L += ["Ranking fields that changed: " + ", ".join(f"{k} {v}" for k, v in rank["fields_changed"].items()), ""]
    if only_tab:
        L += [f"Leads only on the Projects tab (no old tab, not routed to the Radar yet): " + ", ".join(f"{k} {v}" for k, v in only_tab.items()), ""]
    L += [f"Ingest {counts['date']}: received {counts['received']} = new {counts['new']} + repeat {counts['repeat']} + updated "
          f"{counts['updated']} + probable duplicate {counts['probable_duplicate']} + rejected {counts['rejected']}."]
    open(os.path.join(out, "compare.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
