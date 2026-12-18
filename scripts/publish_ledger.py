#!/usr/bin/env python3 -I
"""Publish ledger: what the repo threads last published to each app, so an outside publish is caught, not overwritten.

Ryan, 2026-12-14: the Radar edits at 19:42Z and 19:52Z came from the Claude chat on the GTM app page itself; it edits and
republishes the live page and never reaches git. Nothing recorded what we published, so nobody could tell the live page
had changed. The ledger holds one row per publish (app, version, sha256 of the page body, commit, thread); before a
publish, the live page is read and checked against the newest row.

  --app is a key in reference/lead-status-pages.json: gtm, reps, gates (Lead gates), tuning (Gate Tuning snapshot).
  --record --app gtm|reps --file <published html> --version v129 --thread "<name>" [--artifact-version <id>]
        after a publish: append a row (the hash is of the file that was published)
  --check --app gtm|reps --live <saved Artifact read file> --date <d>
        before a publish: hash the live body; same as the newest row = PASS; different = BLOCK (exit 2): an outside
        publish is live. Port it (read live, diff, move the change into code) or get Ryan's yes to overwrite.
        Writes runs/<d>/launch/live-check.json, which refresh_today.py reads.
  --test

The live read wraps the page in a skeleton (<!doctype html>...<body>); body() strips it so both sides hash the same text.
Stdlib only.
"""
import argparse, csv, datetime as dt, hashlib, json, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(ROOT, "data", "publish-ledger.csv")
COLS = ["time_utc", "app", "version", "artifact_version", "sha256", "commit", "thread"]
PAGES_FILE = os.path.join(ROOT, "reference", "lead-status-pages.json")


def _pages():
    """Every page the ledger tracks (reference/lead-status-pages.json; D-NEW-ledgerfanout): the two apps, Lead gates and
    the Gate Tuning snapshot. {key: url}."""
    try:
        return {p["key"]: p["url"] for p in json.load(open(PAGES_FILE, encoding="utf-8"))["pages"]}
    except (OSError, ValueError, KeyError):
        return {"gtm": "https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S", "reps": "https://claude.ai/artifact/1MxkQPm8jLbTLzwjgRJqPz"}


APPS = _pages()


def body(text):
    """The page as authored: the publish skeleton (doctype ... <body>, </body></html>) removed, outer whitespace trimmed."""
    t = text
    if t.lstrip().lower().startswith("<!doctype html><html><head>") and "<body>" in t:
        t = t[t.find("<body>") + len("<body>"):]
        if "</body>" in t:
            t = t[:t.rfind("</body>")]
    return t.strip()


def digest(text):
    return hashlib.sha256(body(text).encode("utf-8")).hexdigest()


def rows(path=LEDGER):
    if not os.path.exists(path):
        return []
    return list(csv.DictReader(open(path, encoding="utf-8")))


def last(app, path=LEDGER):
    r = [x for x in rows(path) if x["app"] == app]
    return r[-1] if r else None


def record(app, file, version, thread, artifact_version="", path=LEDGER, commit=None):
    if commit is None:
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    row = {"time_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "app": app, "version": version,
           "artifact_version": artifact_version, "sha256": digest(open(file, encoding="utf-8").read()), "commit": commit,
           "thread": thread}
    new = not os.path.exists(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        if new:
            w.writeheader()
        w.writerow(row)
    return row


def check(app, live_file, path=LEDGER):
    """(status, message): pass | block | warn (no ledger row yet)."""
    ref = last(app, path)
    h = digest(open(live_file, encoding="utf-8").read())
    if not ref:
        return "warn", f"{app}: no ledger row yet; record this publish with --record so the next one is checked", h
    if h == ref["sha256"]:
        return "pass", f"{app}: live page is {ref['version']} as published by {ref['thread']} ({ref['time_utc']})", h
    return "block", (f"{app}: OUTSIDE PUBLISH FOUND. The live page is not {ref['version']} (published by {ref['thread']} "
                     f"{ref['time_utc']}). Someone changed it outside git (e.g. the chat on the app page). Port it: read "
                     "live, diff, move the change into code. Or get Ryan's yes to overwrite. Do not publish over it."), h


def write_status(date, results):
    p = os.path.join(ROOT, "runs", date, "launch", "live-check.json")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    old = {}
    if os.path.exists(p):
        try:
            old = json.load(open(p, encoding="utf-8"))
        except ValueError:
            old = {}
    old.update(results)
    json.dump(old, open(p, "w", encoding="utf-8"), indent=1)
    return p


def selftest():
    ok = True
    with tempfile.TemporaryDirectory() as d:
        led = os.path.join(d, "ledger.csv")
        page = os.path.join(d, "page.html")
        open(page, "w", encoding="utf-8").write('<meta charset="utf-8">\n<title>T</title>\n<p>hello</p>\n')
        live = os.path.join(d, "live.html")
        skel = ('<!doctype html><html><head><meta charset=utf8><style>x{}</style></head><body>\n'
                + open(page, encoding="utf-8").read() + '\n</body></html>')
        open(live, "w", encoding="utf-8").write(skel)
        cases = []
        cases.append(("missing ledger warns", check("gtm", live, led)[0] == "warn"))
        record("gtm", page, "v1", "test", path=led, commit="abc")
        cases.append(("same page through the skeleton passes", check("gtm", live, led)[0] == "pass"))
        open(live, "w", encoding="utf-8").write(skel.replace("hello", "hellp"))
        cases.append(("one changed byte blocks", check("gtm", live, led)[0] == "block"))
        cases.append(("other app has no row", check("reps", live, led)[0] == "warn"))
        record("gtm", live, "v2", "test", path=led, commit="abd")
        cases.append(("newest row is the reference", check("gtm", live, led)[0] == "pass"))
        cases.append(("body() of a bare page is the page", body(" <p>x</p>\n") == "<p>x</p>"))
        cases.append(("every lead-status page is a ledger app", {"gtm", "reps", "gates", "tuning"} <= set(APPS)))
        record("gates", page, "v1", "test", path=led, commit="abe")
        cases.append(("a page keeps its own rows", check("gates", live, led)[0] == "block" and last("gates", led)["version"] == "v1"))
        for name, good in cases:
            print(("PASS " if good else "FAIL ") + name)
            ok &= good
    print("publish_ledger self-test " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--record", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--app", choices=sorted(APPS))
    ap.add_argument("--file")
    ap.add_argument("--live")
    ap.add_argument("--version", default="")
    ap.add_argument("--artifact-version", default="")
    ap.add_argument("--thread", default="")
    ap.add_argument("--date", default=dt.date.today().isoformat())
    a = ap.parse_args()
    if a.test:
        return selftest()
    if a.record:
        if not (a.app and a.file and a.version and a.thread):
            ap.error("--record needs --app, --file, --version, --thread")
        r = record(a.app, a.file, a.version, a.thread, a.artifact_version)
        print(f"recorded {r['app']} {r['version']} {r['sha256'][:12]} on {r['commit']}")
        return 0
    if a.check:
        if not (a.app and a.live):
            ap.error("--check needs --app and --live")
        st, msg, h = check(a.app, a.live)
        write_status(a.date, {a.app: {"status": st, "message": msg, "live_sha256": h,
                                      "checked_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}})
        print(st.upper() + ": " + msg)
        return 2 if st == "block" else 0
    ap.error("one of --record, --check, --test")


if __name__ == "__main__":
    sys.exit(main())
