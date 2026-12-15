#!/usr/bin/env python3
"""The pull queue: one queue for every scripted HubSpot pull, results saved by code, never copied by hand. An add-on to
step 4's pull scripts and schemas (scripts/pulls.py); Ryan, 2026-12-09: "A, add it on top".

One registry, one queue, results harvested by code (systems plan step 4; Ryan, 2026-12-09:
"start step 4, scripted pulls").

Before: each pull printed its queries and the model copied every result's "Dataset TSV" block into a file by hand, with
rules that differed per pull (header or not, "# query:" lines, raw JSON, empty files). Now:

  1. python3 -I scripts/pull_queue.py --plan --date <today> [--only history,board]
     Runs each pull's own --plan (reference/pull-queue.json, in order) and writes runs/<today>/raw/pulls-queue.json. Prints
     every query still to run, numbered, exactly as it must be sent.
  2. The model (a Haiku worker is enough) runs each printed query with the HubSpot connector's query_crm_data,
     verbosityLevel LOW, the SQL unchanged. It saves nothing and copies nothing.
  3. python3 -I scripts/pull_queue.py --harvest --date <today>
     Reads this session's transcript (and its subagents'), finds each queued query's result by its exact SQL, and
     writes the file the pull's --build expects. A query whose result is not found stays "todo"; re-run --plan to see it.
     A pull with a second stage (My Projects: deals needs the companies) shows its next query on the next --plan.
  4. python3 -I scripts/pull_queue.py --build --date <today>
     Runs each pull's own --build, in order, and prints one line per pull. Exit 1 if any failed.

  python3 -I scripts/pull_queue.py --status --date <today>     # one line per queued file: done / todo
  python3 -I scripts/pull_queue.py --test

Read-only: no script calls HubSpot. The transcript format is internal to Claude Code (scripts/session_usage.py reads it
the same way); if it changes, --harvest finds nothing, says so, and the old by-hand save still works because every
file path and format is unchanged. Stdlib only."""
import argparse, glob, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
REGISTRY = os.path.join(ROOT, "reference", "pull-queue.json")
TOOL = "query_crm_data"


def registry(path=REGISTRY):
    return json.load(open(path, encoding="utf-8"))["pulls"]


def norm_sql(s):
    return re.sub(r"\s+", " ", (s or "").strip())


def queue_path(date, root=ROOT):
    return os.path.join(root, "runs", date, "raw", "pulls-queue.json")


def items_for(p, date, root=ROOT):
    """-> queue items of one pull, from the plan.json its own --plan wrote."""
    raw = os.path.join(root, "runs", date, p["raw"])
    pp = os.path.join(raw, "plan.json")
    if not os.path.exists(pp):
        return []
    q = json.load(open(pp, encoding="utf-8")).get("queries") or {}
    out = []
    for name, sql in q.items():
        fmt = (p.get("formats") or {}).get(name, p["format"])
        fname = (p.get("files") or {}).get(name, name + {"raw_json": ".json", "records_jsonl": ".jsonl"}.get(fmt, ".tsv"))
        out.append({"id": f"{p['id']}/{name}", "pull": p["id"], "name": name, "sql": sql, "format": fmt,
                    "save": os.path.relpath(os.path.join(raw, fname), root)})
    return out


def status(item, root=ROOT):
    return "done" if os.path.exists(os.path.join(root, item["save"])) else "todo"


def plan(date, only=None, root=ROOT, run=True, refresh=False):
    """refresh (Ryan, 2026-12-10: "any HubSpot refresh must include ALL Hubspot checks - activity and owners etc"):
    every pull is queued again, none kept from earlier in the day; --refresh refuses --only."""
    if refresh and only:
        raise SystemExit("--refresh pulls everything; it takes no --only (Ryan, 2026-12-10)")
    run_dir = os.path.join(root, "runs", date)
    queue, notes = [], []
    for p in registry():
        if only and p["id"] not in only:
            continue
        missing = [n for n in p.get("needs", []) if not os.path.exists(os.path.join(run_dir, n))]
        if missing:
            notes.append(f"{p['id']}: not planned, {', '.join(missing)} not in runs/{date} yet ({p['after']})")
            continue
        if run:
            r = subprocess.run([sys.executable, "-I", os.path.join(root, p["script"]), "--plan", "--date", date],
                               capture_output=True, text=True, cwd=root)
            if r.returncode != 0:
                notes.append(f"{p['id']}: --plan failed: {(r.stderr or r.stdout).strip().splitlines()[-1:]}")
                continue
        queue += items_for(p, date, root)
    if refresh:   # the earlier copy stays as <file>.prev until the new one is harvested
        for it in queue:
            f = os.path.join(root, it["save"])
            if os.path.exists(f):
                os.replace(f, f + ".prev")
    for it in queue:
        it["status"] = status(it, root)
    os.makedirs(os.path.dirname(queue_path(date, root)), exist_ok=True)
    json.dump({"date": date, "tool": TOOL, "verbosityLevel": "LOW", "items": queue, "notes": notes},
              open(queue_path(date, root), "w", encoding="utf-8"), indent=1)
    return queue, notes


# ---------- harvest: read results from the transcript ----------

def transcripts(session_id="", cwd=""):
    """The session's main transcript and its subagents' (session_usage.py finds the main one)."""
    import session_usage as SU
    main = SU.find_transcript(session_id, cwd or ROOT)
    if not main:
        return []
    return [main] + sorted(glob.glob(os.path.join(main[: -len(".jsonl")], "subagents", "*.jsonl")))


def _text(content):
    """A tool_result's content -> its text; follows a 'saved to <file>' note for a result too large to keep inline."""
    if isinstance(content, list):
        content = "".join(c.get("text", "") for c in content if isinstance(c, dict))
    content = content or ""
    m = re.search(r"(?:Output has been saved to|Full output saved to:)\s+(\S+?\.txt)", content)
    if m and os.path.exists(m.group(1)):
        return open(m.group(1), encoding="utf-8").read()
    return content


def results(paths):
    """-> {normalized SQL: newest result text} for every query_crm_data call in the transcripts."""
    # Newest by the result's own timestamp, not by file order (2026-12-14: a subagent's earlier, incomplete result read
    # after the main transcript overwrote a newer complete re-run of the same SQL; Kinger's callback went missing).
    uses, out, when = {}, {}, {}
    for p in paths:
        try:
            f = open(p, encoding="utf-8")
        except OSError:
            continue
        with f:
            for line in f:
                try:
                    _o = json.loads(line)
                    m = (_o.get("message") or {})
                    ts = str(_o.get("timestamp") or "")
                except (ValueError, AttributeError):
                    continue
                for c in m.get("content") if isinstance(m.get("content"), list) else []:
                    if not isinstance(c, dict):
                        continue
                    if c.get("type") == "tool_use" and str(c.get("name", "")).endswith(TOOL):
                        uses[c.get("id")] = norm_sql((c.get("input") or {}).get("sql"))
                    elif c.get("type") == "tool_result" and c.get("tool_use_id") in uses and not c.get("is_error"):
                        k = uses[c["tool_use_id"]]
                        if ts >= when.get(k, ""):
                            out[k], when[k] = _text(c.get("content")), ts
    return out


def _dataset(body):
    """The lines of a "Dataset TSV" block (header first), or [] when the body has no rows."""
    if "Dataset TSV:\n" not in body or "the dataset is empty" in body:
        return []
    lines = []
    for ln in body.split("Dataset TSV:\n", 1)[1].split("\n"):
        if not ln.strip() or re.match(r"Showing \d+ of \d+", ln):
            break
        lines.append(ln)
    return lines


def render(text, fmt, sql):
    """A raw query_crm_data result -> the file its pull's --build reads, or None if it is not a readable result."""
    try:
        res = json.loads(text).get("results")
    except (ValueError, AttributeError):
        return None
    if res is None:
        return None
    if fmt == "raw_json":
        return text
    if fmt == "records_jsonl":   # each record's "content" string, one per line (no records: an empty file)
        recs = [r["content"] for r in res if isinstance(r, dict) and isinstance(r.get("content"), str)]
        if any("Dataset TSV:" in c or "the dataset is empty" in c for c in recs):
            # Data refresh, 2026-12-15 (first scheduled run stopped here): the connector answers some queries as a
            # "Dataset TSV" table instead of one record per row. Same rows, other shape: write each row as the record
            # line the builds read ({"properties": {internal_name: value}}; header cells are "Label [internal_name]").
            body = "".join(recs)
            shown = re.search(r"Showing (\d+) of (\d+)", body)
            if shown and int(shown.group(1)) < int(shown.group(2)):
                return None   # a cut-off table: rows would be lost, so the harvest reports it instead of saving
            lines = _dataset(body)
            if not lines:
                return ""
            cols = [(re.search(r"\[([^\]]+)\]\s*$", h) or re.match(r"(.*)", h)).group(1).strip() for h in lines[0].split("\t")]
            return "".join(json.dumps({"properties": dict(zip(cols, ln.split("\t")))}, ensure_ascii=False) + "\n" for ln in lines[1:])
        return "".join(c + "\n" for c in recs)
    body = "".join(r.get("content", "") for r in res if isinstance(r, dict) and isinstance(r.get("content"), str))
    m = None
    if "Dataset TSV:\n" in body:   # the block runs to the first blank line or "Showing N of N" line
        lines = []
        for ln in body.split("Dataset TSV:\n", 1)[1].split("\n"):
            if not ln.strip() or re.match(r"Showing \d+ of \d+", ln):
                break
            lines.append(ln)
        m = lines
    foot = re.search(r"Showing \d+ of \d+ total results\.?", body)
    empty = not res or "the dataset is empty" in body or (not m and foot and foot.group(0).startswith("Showing 0 "))
    if empty:
        tsv, foot = "", None
    elif m:
        tsv = "\n".join(m) + "\n"
    else:
        return None   # rows came back as records, not a dataset: this format cannot hold them
    if fmt == "tsv":
        return tsv
    if fmt == "tsv_footer":
        # an empty result is written the way the by-hand saves wrote it, so --build reads the same file
        return f"# query: {sql}\n# footer: " + (foot.group(0) if foot else "Showing 0 of 0 total results.") + "\n" + tsv
    raise ValueError(f"unknown format {fmt}")


def harvest(date, root=ROOT, paths=None, force=False):
    qp = queue_path(date, root)
    if not os.path.exists(qp):
        return None, ["no queue: run --plan first"]
    q = json.load(open(qp, encoding="utf-8"))
    got = results(paths if paths is not None else transcripts())
    done, problems = [], []
    for it in q["items"]:
        if status(it, root) == "done" and not force:
            continue
        text = got.get(norm_sql(it["sql"]))
        if text is None:
            continue
        body = render(text, it["format"], it["sql"])
        if body is None:
            problems.append(f"{it['id']}: result found but not readable as {it['format']}; save it by hand")
            continue
        dest = os.path.join(root, it["save"])
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        open(dest, "w", encoding="utf-8").write(body)
        # Ryan, 2026-12-11 (data health "8 h ago", then "pulled 5:12 PM" after a file restore): the pull time is recorded
        # when a result is saved, in raw/<pull>/_pulled.json, never read from the file's modified time (a copy, checkout
        # or fresh clone resets that)
        sc = os.path.join(os.path.dirname(dest), "_pulled.json")
        try:
            rec = json.load(open(sc, encoding="utf-8")) if os.path.exists(sc) else {}
        except ValueError:
            rec = {}
        rec[os.path.basename(dest)] = __import__("datetime").datetime.now(__import__("datetime").timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        json.dump(rec, open(sc, "w", encoding="utf-8"), indent=1, sort_keys=True)
        done.append(it["id"])
    for it in q["items"]:
        it["status"] = status(it, root)
    json.dump(q, open(qp, "w", encoding="utf-8"), indent=1)
    return done, problems


def build(date, only=None, root=ROOT):
    out = []
    for p in registry():
        if only and p["id"] not in only:
            continue
        flag = ["--build"]
        r = subprocess.run([sys.executable, "-I", os.path.join(root, p["script"])] + flag + ["--date", date],
                           capture_output=True, text=True, cwd=root)
        last = (r.stdout.strip().splitlines() or r.stderr.strip().splitlines() or [""])[-1]
        out.append((p["id"], r.returncode, last))
    return out


def self_test():
    import tempfile, shutil
    d = tempfile.mkdtemp()
    run = os.path.join(d, "runs", "2026-01-02", "raw")
    os.makedirs(os.path.join(run, "a")); os.makedirs(os.path.join(run, "b"))
    json.dump({"queries": {"q1": "SELECT  x FROM CALL", "q2": "SELECT y FROM EMAIL", "q3": "SELECT z FROM DEAL"}}, open(os.path.join(run, "a", "plan.json"), "w"))
    json.dump({"queries": {"e1": "SELECT e FROM EMAIL", "c": "SELECT c FROM COMPANY", "nope": "SELECT n FROM X"}}, open(os.path.join(run, "b", "plan.json"), "w"))
    global registry
    real = registry
    registry = lambda path=None: [{"id": "a", "raw": "raw/a", "format": "tsv", "needs": [], "after": ""},
                                  {"id": "b", "raw": "raw/b", "format": "tsv_footer", "formats": {"c": "raw_json"}, "files": {"c": "c.json"}, "needs": [], "after": ""}]
    try:
        q, _ = plan("2026-01-02", root=d, run=False)
        assert len(q) == 6 and all(i["status"] == "todo" for i in q)
        ds = lambda tsv, n: json.dumps({"results": [{"content": f"Dataset fetched.\n\nDataset TSV:\nA [a]\tB [b]\n{tsv}\nShowing {n} of {n} total results.\n"}]})
        rec = json.dumps({"results": [{"content": "{\"properties\":{\"hs_object_id\":\"1\"}}"}]})
        tr = os.path.join(d, "t.jsonl")
        with open(tr, "w") as f:
            for i, (sql, res) in enumerate([("SELECT x FROM CALL", ds("1\t2", 1)), ("SELECT y FROM EMAIL", json.dumps({"results": []})),
                                            ("SELECT e FROM EMAIL", ds("3\t4", 1)), ("SELECT c FROM COMPANY", rec), ("SELECT n FROM X", rec)]):
                f.write(json.dumps({"message": {"content": [{"type": "tool_use", "id": f"u{i}", "name": "mcp__HubSpot__query_crm_data", "input": {"sql": sql}}]}}) + "\n")
                f.write(json.dumps({"message": {"content": [{"type": "tool_result", "tool_use_id": f"u{i}", "content": [{"type": "text", "text": res}]}]}}) + "\n")
        done, probs = harvest("2026-01-02", root=d, paths=[tr])
        rd = lambda *p: open(os.path.join(run, *p)).read()
        assert rd("a", "q1.tsv") == "A [a]\tB [b]\n1\t2\n", rd("a", "q1.tsv")            # dataset block, header kept
        assert rd("a", "q2.tsv") == ""                                                     # empty result -> empty file
        assert not os.path.exists(os.path.join(run, "a", "q3.tsv"))                        # never run -> stays todo
        assert rd("b", "e1.tsv").startswith("# query: SELECT e FROM EMAIL\n# footer: Showing 1 of 1 total results.\nA [a]")
        assert json.loads(rd("b", "c.json"))["results"]                                    # raw JSON kept as is
        assert probs and "b/nope" in probs[0]                                              # records where a TSV is needed
        assert sorted(done) == ["a/q1", "a/q2", "b/c", "b/e1"], done
        st = {i["id"]: i["status"] for i in json.load(open(queue_path("2026-01-02", d)))["items"]}
        assert st["a/q3"] == "todo" and st["a/q1"] == "done"
        assert render(json.dumps({"results": [{"content": "{\"a\":1}"}, {"content": "{\"b\":2}"}]}), "records_jsonl", "S") == "{\"a\":1}\n{\"b\":2}\n"
        assert render(json.dumps({"results": []}), "records_jsonl", "S") == ""
        # the same two rows as records and as a Dataset TSV give the same lines (Data refresh, 2026-12-15)
        _r = render(json.dumps({"results": [{"content": json.dumps({"properties": {"hs_object_id": "1", "name": "A Homes"}})},
                                            {"content": json.dumps({"properties": {"hs_object_id": "2", "name": "B Homes"}})}]}), "records_jsonl", "S")
        _t = render(json.dumps({"results": [{"content": "Dataset fetched.\n\nDataset TSV:\nRecord ID [hs_object_id]\tCompany name [name]\n1\tA Homes\n2\tB Homes\n\nShowing 2 of 2 total results.\n"}]}), "records_jsonl", "S")
        assert _t == _r, (_t, _r)
        assert render(json.dumps({"results": [{"content": "Dataset fetched. However, the dataset is empty."}]}), "records_jsonl", "S") == ""
        assert render(json.dumps({"results": [{"content": "Dataset TSV:\nA [a]\n1\n\nShowing 1 of 9 total results.\n"}]}), "records_jsonl", "S") is None
        registry = lambda path=None: [{"id": "c", "raw": "raw/c", "format": "records_jsonl", "needs": [], "after": ""}]
        os.makedirs(os.path.join(run, "c")); json.dump({"queries": {"r": "SELECT r FROM COMPANY"}}, open(os.path.join(run, "c", "plan.json"), "w"))
        assert items_for(registry()[0], "2026-01-02", d)[0]["save"].endswith("raw/c/r.jsonl")
        assert render(json.dumps({"results": []}), "tsv_footer", "S") == "# query: S\n# footer: Showing 0 of 0 total results.\n"
        assert render(json.dumps({"results": [{"content": "Dataset fetched. However, the dataset is empty."}]}), "tsv", "S") == ""
    finally:
        registry = real
        shutil.rmtree(d, ignore_errors=True)
    print("pull_queue self-test: 15 passed")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date"); ap.add_argument("--only", default="")
    g = ap.add_mutually_exclusive_group(required=True)
    for k in ("plan", "harvest", "build", "status", "test"):
        g.add_argument("--" + k, action="store_true")
    ap.add_argument("--force", action="store_true", help="--harvest: rewrite files already saved")
    ap.add_argument("--refresh", action="store_true", help="--plan: queue EVERY pull again (a HubSpot refresh is all or nothing)")
    a = ap.parse_args()
    if a.test:
        return self_test()
    if not a.date:
        ap.error("--date is required")
    only = set(x for x in a.only.split(",") if x) or None
    if a.plan:
        q, notes = plan(a.date, only, refresh=a.refresh)
        todo = [i for i in q if i["status"] == "todo"]
        for n in notes:
            print("NOTE", n)
        print(f"{len(q)} queries queued, {len(todo)} to run (runs/{a.date}/raw/pulls-queue.json). "
              f"Run each with {TOOL}, verbosityLevel LOW, SQL unchanged; then --harvest.")
        for n, it in enumerate(todo, 1):
            print(f"\n[{n}] {it['id']}\n{it['sql']}")
        return 0
    if a.harvest:
        done, probs = harvest(a.date, force=a.force)
        if done is None:
            print(probs[0]); return 1
        q = json.load(open(queue_path(a.date), encoding="utf-8"))["items"]
        left = [i["id"] for i in q if i["status"] == "todo"]
        print(f"harvested {len(done)}: {', '.join(done) or 'none'}")
        for p in probs:
            print("PROBLEM", p)
        print(f"still to run: {', '.join(left)}" if left else "every queued query is saved; run --plan again for a next stage, then --build")
        return 1 if probs else 0
    if a.build:
        res = build(a.date, only)
        for pid, rc, last in res:
            print(f"{pid:16} {'ok' if rc == 0 else 'FAILED (exit %d)' % rc}  {last[:140]}")
        return 1 if any(rc for _, rc, _ in res) else 0
    if a.status:
        p = queue_path(a.date)
        if not os.path.exists(p):
            print("no queue for", a.date); return 1
        for it in json.load(open(p, encoding="utf-8"))["items"]:
            print(f"{status(it):5} {it['id']:28} {it['save']}")
        return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
