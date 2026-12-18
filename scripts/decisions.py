#!/usr/bin/env python3 -I
"""The decisions register (Ryan, 2026-12-11: "C"; expert panel 7 of 7, four conditions): one row per decision that changes
what the app, the reps or Ron do, in data/decisions.csv. Everything else is generated from it, never typed by hand:

  reference/decisions.md                      the Settled view (settled, trial with its review date, superseded)
  runs/<d>/decisions-in-force.json            one line per rule in force, by audience (Ron, reps), no history; the GTM
                                              tab and the reps' app read it
  scripts/check_alignment.py                  reads retired_wording from here (one writer) and fails a shared file that
                                              still says it

ryan-principles.md stays the narrative (his words, how it got there). Every proposal names the decision id it checked
(the Strategist's Check). Why: a thread twice contradicted a settled decision by trusting a transcript line over his
recorded words.

    python3 -I scripts/decisions.py --render [--date D]   # write the view and the in-force file
    python3 -I scripts/decisions.py --check               # exit 1 on a bad row or a stale view
    python3 -I scripts/decisions.py --number              # main trunk, at merge: D-NEW-<tag> -> the next D-### (D-067)
    python3 -I scripts/decisions.py --check --strict      # also fails a D-NEW left unnumbered (before a push to main)
    python3 -I scripts/decisions.py --test
Stdlib only."""
import argparse, csv, datetime as dt, json, os, re, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = os.path.join(ROOT, "data", "decisions.csv")
VIEW = os.path.join(ROOT, "reference", "decisions.md")
COLS = ["id", "topic", "rule_in_force", "ryan_words", "date", "status", "review_on", "supersedes", "retired_wording", "source"]
STATUS = ("settled", "trial", "superseded")
# who a rule is for, by topic prefix (the in-force lines on Ron's and the reps' pages)
AUDIENCE = {"hubspot.": ["ron", "reps"], "outreach.": ["reps"], "calls.": ["reps"], "leads.": ["reps"], "rough.": ["reps"]}
ALLOW = r"(?i)superseded|retire|until 20\d\d|\bwas\b|\bD-\d{3}"   # a line that names the change may quote the old wording


def load(path=REG):
    return list(csv.DictReader(open(path, newline="", encoding="utf-8"))) if os.path.exists(path) else []


NEW = re.compile(r"\bD-NEW(?:-[a-z0-9]+)*\b")   # Ryan, 2026-12-17 ("go with D-NEW numbered at merge"): a branch never picks a number


def problems(rows, strict=False):
    out, ids = [], set()
    for i, r in enumerate(rows, 2):
        rid = (r.get("id") or "").strip()
        if NEW.fullmatch(rid):
            if strict:
                out.append(f"line {i}: {rid} is not numbered yet: run scripts/decisions.py --number (the main trunk, at merge)")
        elif not re.match(r"^D-\d{3}[a-z]?$", rid):
            out.append(f"line {i}: id '{rid}' is not D-### or D-NEW-<tag>")
        if rid in ids:
            out.append(f"line {i}: duplicate id {rid}")
        ids.add(rid)
        if r.get("status") not in STATUS:
            out.append(f"{rid}: status '{r.get('status')}' is not one of {', '.join(STATUS)}")
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", r.get("date") or ""):
            out.append(f"{rid}: date '{r.get('date')}' is not YYYY-MM-DD")
        if r.get("status") == "trial" and not re.match(r"^\d{4}-\d{2}-\d{2}$", r.get("review_on") or ""):
            out.append(f"{rid}: a trial needs its review_on date")
        if not (r.get("rule_in_force") or "").strip() or not (r.get("ryan_words") or "").strip():
            out.append(f"{rid}: needs the rule in force and Ryan's words")
    by = {r["id"]: r for r in rows}
    for r in rows:
        for s in filter(None, (x.strip() for x in (r.get("supersedes") or "").split("|"))):
            if s not in by:
                out.append(f"{r['id']}: supersedes {s}, which is not in the register")
            elif by[s].get("status") != "superseded":
                out.append(f"{r['id']}: supersedes {s}, but {s} is still '{by[s].get('status')}'")
    return out


def retired(rows=None):
    """[(phrase, decision id)] for check_alignment.py: wording a decision retired."""
    out = []
    for r in rows if rows is not None else load():
        for p in filter(None, (x.strip() for x in (r.get("retired_wording") or "").split("|"))):
            out.append((p, r["id"]))
    return out


def in_force(rows, today):
    """{audience: [line]}: settled and trial rules, one line each, no history (a trial past its review date says so)."""
    out = {"ron": [], "reps": [], "all": []}
    for r in rows:
        if r["status"] == "superseded":
            continue
        line = f"{r['rule_in_force']} ({r['id']}" + (f"; trial, review {r['review_on']}" if r["status"] == "trial" else "") + ")"
        if r["status"] == "trial" and r.get("review_on") and r["review_on"] < today:
            line += " · review overdue"
        out["all"].append({"id": r["id"], "line": line})
        for pre, aud in AUDIENCE.items():
            if r["topic"].startswith(pre):
                for a in aud:
                    out[a].append({"id": r["id"], "line": line})
    return out


def view(rows, today):
    md = lambda s: str(s or "").replace("|", "/").replace("\n", " ")
    L = ["# Decisions register", "", "Generated by `scripts/decisions.py --render` from `data/decisions.csv`. Do not edit by hand.",
         "Ryan's narrative and how each decision came about: `.claude/agent-memory/gtm-strategist/ryan-principles.md`.", ""]
    for st, title in (("settled", "Settled"), ("trial", "Trial (with a review date)"), ("superseded", "Superseded")):
        rs = [r for r in rows if r["status"] == st]
        L += [f"## {title} ({len(rs)})", ""]
        if not rs:
            L += ["None.", ""]
            continue
        head = "| Id | Topic | Rule in force | Ryan's words | Date |" + (" Review |" if st == "trial" else "") + (" Replaces |" if st == "settled" else "")
        L += [head, "|" + "---|" * (head.count("|") - 1)]
        for r in rs:
            rev = (f" {r['review_on']}{' (overdue)' if r['review_on'] < today else ''} |" if st == "trial" else "")
            rep = (f" {md(r.get('supersedes')) or '—'} |" if st == "settled" else "")
            L.append(f"| {r['id']} | {md(r['topic'])} | {md(r['rule_in_force'])} | \"{md(r['ryan_words'])}\" | {r['date']} |{rev}{rep}")
        L.append("")
    return "\n".join(L).rstrip() + "\n"


def render(date, path=REG, view_path=VIEW, run_dir=None):
    rows = load(path)
    bad = problems(rows)
    if bad:
        raise SystemExit("decisions register: " + "; ".join(bad))
    open(view_path, "w", encoding="utf-8").write(view(rows, date))
    rd = run_dir or os.path.join(ROOT, "runs", date)
    if os.path.isdir(rd):
        json.dump({"date": date, "source": "data/decisions.csv", **in_force(rows, date)},
                  open(os.path.join(rd, "decisions-in-force.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return rows


def number(base="origin/main", path=REG, root=ROOT):
    """Give every D-NEW row the next free D-### (register order) and replace the same token in every file this merge
    changed. Only the main trunk runs it (D-060: one merger, so two branches can never get the same number)."""
    import subprocess
    rows = load(path)
    todo = [r for r in rows if NEW.fullmatch((r.get("id") or "").strip())]
    if not todo:
        return {}
    top = max([int(m.group(1)) for r in rows for m in [re.match(r"^D-(\d{3})", r.get("id") or "")] if m] or [0])
    tokens = [r["id"].strip() for r in todo]
    if len(set(tokens)) != len(tokens):
        raise SystemExit(f"two rows share a placeholder ({', '.join(tokens)}): give each D-NEW-<tag> its own tag first")
    mapping = {t: f"D-{top + i:03d}" for i, t in enumerate(tokens, 1)}
    for r in rows:
        r["id"] = mapping.get(r["id"].strip(), r["id"])
    with open(path, "w", newline="", encoding="utf-8") as f:
        x = csv.DictWriter(f, fieldnames=COLS); x.writeheader(); x.writerows(rows)
    git = lambda *a: subprocess.run(["git", *a], cwd=root, capture_output=True, text=True).stdout.split("\n")
    files = {f for f in git("diff", "--name-only", f"{base}...HEAD") + git("diff", "--name-only", "HEAD")
             + git("ls-files", "--others", "--exclude-standard") if f}
    for f in sorted(files):
        fp = os.path.join(root, f)
        try:
            txt = open(fp, encoding="utf-8").read()
        except Exception:
            continue
        new = NEW.sub(lambda m: mapping.get(m.group(0), m.group(0)), txt)
        if new != txt:
            open(fp, "w", encoding="utf-8").write(new)
    return mapping


def check(date, path=REG, view_path=VIEW, strict=False):
    rows = load(path)
    out = problems(rows, strict)
    if not rows:
        out.append("data/decisions.csv is missing or empty")
    elif not os.path.exists(view_path) or open(view_path, encoding="utf-8").read() != view(rows, date):
        out.append("reference/decisions.md differs from the register: run scripts/decisions.py --render")
    return out


def self_test():
    d = tempfile.mkdtemp()
    p, v = os.path.join(d, "d.csv"), os.path.join(d, "d.md")
    rows = [dict.fromkeys(COLS, "") | {"id": "D-001", "topic": "hubspot.lead_when", "rule_in_force": "Lead at the Pool", "ryan_words": "x",
                                         "date": "2026-12-11", "status": "settled", "supersedes": "D-001a", "retired_wording": "Lead at allocation"},
            dict.fromkeys(COLS, "") | {"id": "D-001a", "topic": "hubspot.lead_when", "rule_in_force": "old", "ryan_words": "y",
                                         "date": "2026-12-10", "status": "superseded"},
            dict.fromkeys(COLS, "") | {"id": "D-002", "topic": "leads.recency", "rule_in_force": "24 months", "ryan_words": "z",
                                         "date": "2026-11-28", "status": "trial", "review_on": "2026-12-12"}]
    def w(rs):
        with open(p, "w", newline="", encoding="utf-8") as f:
            x = csv.DictWriter(f, fieldnames=COLS); x.writeheader(); x.writerows(rs)
    w(rows)
    assert not problems(load(p)), problems(load(p))
    render("2026-12-13", p, v, run_dir=d)
    assert not check("2026-12-13", p, v)
    f = json.load(open(os.path.join(d, "decisions-in-force.json")))
    assert [x["id"] for x in f["ron"]] == ["D-001"] and "review overdue" in f["reps"][-1]["line"] and len(f["all"]) == 2
    assert retired(load(p)) == [("Lead at allocation", "D-001")]
    w([rows[0], dict(rows[1], status="settled"), dict(rows[2], review_on="")])   # planted: a superseded row still live; a trial with no date
    bad = problems(load(p))
    assert any("still 'settled'" in b for b in bad) and any("review_on" in b for b in bad), bad
    assert check("2026-12-13", p, v)
    nr = dict.fromkeys(COLS, "") | {"id": "D-NEW-queue", "topic": "operations.x", "rule_in_force": "r", "ryan_words": "w",
                                    "date": "2026-12-17", "status": "settled"}
    w(rows + [nr])
    assert not problems(load(p)) and problems(load(p), strict=True)          # a branch may carry D-NEW; main may not
    g = os.path.join(d, "repo"); os.makedirs(g)
    import subprocess, shutil
    run = lambda *a: subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *a], cwd=g, capture_output=True)
    run("init", "-q", "-b", "main"); shutil.copy(p, os.path.join(g, "d.csv")); run("add", "."); run("commit", "-qm", "x")
    open(os.path.join(g, "note.md"), "w").write("Became D-NEW-queue.\n")
    m = number("HEAD", os.path.join(g, "d.csv"), g)
    assert m == {"D-NEW-queue": "D-003"} and "D-003" in open(os.path.join(g, "note.md")).read(), m
    assert not problems(load(os.path.join(g, "d.csv")), strict=True)
    print("decisions self-test: PASS")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--number", action="store_true")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--date", default="")
    a = ap.parse_args()
    if a.test:
        return self_test()
    date = a.date or dt.datetime.now().strftime("%Y-%m-%d")
    if a.number:
        m = number(a.base)
        print("numbered: " + (", ".join(f"{k} -> {v}" for k, v in m.items()) or "nothing to number"))
        if m:
            render(date)
        return 0
    if a.render:
        rows = render(date)
        n = {s: sum(1 for r in rows if r["status"] == s) for s in STATUS}
        print(f"decisions: {n['settled']} settled, {n['trial']} trial, {n['superseded']} superseded -> reference/decisions.md, runs/{date}/decisions-in-force.json")
        return 0
    bad = check(date, strict=a.strict)
    print("decisions register: ok" if not bad else "\n".join(bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
