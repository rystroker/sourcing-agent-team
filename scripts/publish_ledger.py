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
  --check --app gtm|reps --live-version <the live artifact's version id> --date <d>
        the cheap check first: the id equals the newest row's artifact_version = PASS with no page read; else exit 3
        ("READ NEEDED": read the page and run --check --live).
  --test

The live read wraps the page in a skeleton (<!doctype html>...<body>); body() strips it so both sides hash the same text.
Stdlib only.
"""
import argparse, collections, csv, datetime as dt, hashlib, html, json, os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(ROOT, "data", "publish-ledger.csv")
COLS = ["time_utc", "app", "version", "artifact_version", "sha256", "commit", "thread", "data_sha256"]
PAGES_FILE = os.path.join(ROOT, "reference", "lead-status-pages.json")


def _pages():
    """Every page the ledger tracks (reference/lead-status-pages.json; D-074): the two apps, Lead gates and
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


# Data-only fingerprint (Format publish, D-077; Ryan, 2026-12-18: "When I adjust a format, I don't need to
# refresh everything"). A Format publish rebuilds the pages with new code on the last refresh's data and must prove only
# presentation changed. Data here = the numbers and the shape; presentation = styles, markup and words:
#   json    every JSON value of DATA_MIN_CHARS or more embedded in a <script> (the builders emit data with json.dumps):
#           its keys, list lengths and order, numbers, booleans and nulls kept; each string reduced to the numbers in it
#           (counts, lots, dates, ids, amounts; markup inside a string is stripped first, so a chart's colours and
#           geometry are presentation, its labelled numbers are data). One hash per block, sorted.
#   numbers every number in the visible text (<style>, <script> and tags removed), as a sorted multiset
# A CSS, markup or wording change leaves the print equal; a changed count, date, amount, row or field does not. Words alone
# (a builder renamed) are not in it: the inputs are proven unchanged separately (scripts/format_publish.py input check).
# A changed big constant or a renamed JSON field reads as data: a refusal, the safe side.
DATA_MIN_CHARS = 200
_SCRIPT = re.compile(r"<script\b[^>]*>(.*?)</script>", re.S | re.I)
_STRIP = re.compile(r"<(script|style)\b[^>]*>.*?</\1>", re.S | re.I)
_TAG = re.compile(r"<[^>]+>")
_NUM = re.compile(r"\d(?:[\d,.:/%-]*\d)?")
_START = re.compile(r'\{\s*"|\[\s*[\[{"\d-]')


def _nums(text):
    """The numbers a reader sees in a string or page (markup removed)."""
    t = str(text)
    if "<" in t:
        t = html.unescape(_TAG.sub(" ", _STRIP.sub(" ", t)))
    return _NUM.findall(t)


def _shape(v):
    if isinstance(v, dict):
        return {k: _shape(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_shape(x) for x in v]
    if isinstance(v, str):
        return _nums(v)
    return v


def data_print(text):
    """{json: [sha], numbers: [str]} for one page (the publish skeleton removed first)."""
    t = body(text)
    dec, js = json.JSONDecoder(), []
    for sc in _SCRIPT.findall(t):
        i = 0
        while True:
            m = _START.search(sc, i)
            if not m:
                break
            try:
                v, end = dec.raw_decode(sc, m.start())
            except ValueError:
                i = m.start() + 1
                continue
            if end - m.start() >= DATA_MIN_CHARS:
                c = json.dumps(_shape(v), sort_keys=True, separators=(",", ":"))
                js.append(hashlib.sha256(c.encode("utf-8")).hexdigest())
                i = end
            else:
                i = m.start() + 1
    return {"json": sorted(js), "numbers": sorted(_nums(_STRIP.sub(" ", t)) if "<" in t else _nums(t))}


def data_digest(text=None, printed=None):
    p = printed if printed is not None else data_print(text)
    return hashlib.sha256(json.dumps(p, sort_keys=True).encode("utf-8")).hexdigest()


def data_diff(a, b):
    """One line: how two data prints differ ("" when equal)."""
    if a == b:
        return ""
    out = []
    ja, jb = collections.Counter(a["json"]), collections.Counter(b["json"])
    if ja != jb:
        out.append(f"{sum((ja - jb).values())} embedded data block(s) changed or removed, {sum((jb - ja).values())} new")
    na, nb = collections.Counter(a["numbers"]), collections.Counter(b["numbers"])
    if na != nb:
        gone, new = sorted((na - nb).elements())[:5], sorted((nb - na).elements())[:5]
        out.append(f"numbers shown differ (only in the first: {', '.join(gone) or '-'}; only in the second: {', '.join(new) or '-'})")
    return "; ".join(out)


def rows(path=LEDGER):
    if not os.path.exists(path):
        return []
    return list(csv.DictReader(open(path, encoding="utf-8")))


def last(app, path=LEDGER):
    r = [x for x in rows(path) if x["app"] == app]
    return r[-1] if r else None


def record(app, file, version, thread, artifact_version="", path=LEDGER, commit=None, sha256="", data_sha256="", time_utc=""):
    """file=None with sha256: a publish made by an earlier run of ours whose push was refused, recorded from the hashes it
    saved in its lock doc (2026-12-25: the 11:37 AM refresh published, its push was refused, the ledger was fixed by hand)."""
    if commit is None:
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    text = open(file, encoding="utf-8").read() if file else None
    row = {"time_utc": time_utc or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "app": app, "version": version,
           "artifact_version": artifact_version, "sha256": digest(text) if text is not None else sha256, "commit": commit,
           "thread": thread, "data_sha256": data_digest(text) if text is not None else data_sha256}
    new = not os.path.exists(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not new:   # a ledger from before data_sha256 (2026-12-18): rewrite it once with the new header, old rows blank there
        with open(path, encoding="utf-8", newline="") as f:
            r = csv.reader(f)
            head = next(r, [])
        if head != COLS:
            old = rows(path)
            with open(path, "w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=COLS, extrasaction="ignore")
                w.writeheader()
                for x in old:
                    w.writerow({k: x.get(k) or "" for k in COLS})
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
        # data print (Format publish): CSS, markup and wording leave it equal; a changed number or data field does not
        big = json.dumps({"rows": [{"builder": "A Homes", "lots": 12, "note": "x" * 200}]})
        pg = f'<style>.a{{color:red}}</style><p>Total <b>12</b> leads</p><script>const D={big};const L={{"t":"Raw"}};</script>'
        css = pg.replace("color:red", "color:blue;padding:4px 9px").replace("Total", "All")
        css = css.replace('{"t":"Raw"}', '{"t":"Raw leads"}').replace("<p>", '<p class="k-wide" style="width:300px">')
        css = css.replace('"x" * 200', '"y"').replace("x" * 200, "<i style='color:#123'>" + "y" * 200 + "</i>")
        cases.append(("a CSS, markup or wording change keeps the data print", data_digest(pg) == data_digest(css)))
        cases.append(("the publish skeleton does not change the data print",
                      data_digest('<!doctype html><html><head><style>z{}</style></head><body>' + pg + '</body></html>') == data_digest(pg)))
        cases.append(("a changed field changes the data print", data_digest(pg) != data_digest(pg.replace('"lots": 12', '"lots": 13'))))
        cases.append(("a changed shown number changes the data print", data_digest(pg) != data_digest(pg.replace("<b>12</b>", "<b>11</b>"))))
        cases.append(("the diff names what moved", "numbers shown differ" in data_diff(data_print(pg), data_print(pg.replace("<b>12</b>", "<b>11</b>")))))
        old_led = os.path.join(d, "old.csv")
        open(old_led, "w", encoding="utf-8").write("time_utc,app,version,artifact_version,sha256,commit,thread\nT,gtm,v1,,abc,c1,old\n")
        record("gtm", page, "v2", "test", path=old_led, commit="c2")
        R = rows(old_led)
        cases.append(("an old ledger gains data_sha256 and keeps its rows",
                      [x["version"] for x in R] == ["v1", "v2"] and R[0]["data_sha256"] == "" and len(R[1]["data_sha256"]) == 64))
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
    ap.add_argument("--sha256", default="", help="with --record and no --file: the page hash an earlier run of ours saved in its lock doc")
    ap.add_argument("--data-sha256", default=""); ap.add_argument("--time-utc", default="")
    ap.add_argument("--live")
    ap.add_argument("--live-version", default="", help="the live artifact's version id (metadata only): pass without reading the page when it is the ledger's")
    ap.add_argument("--version", default="")
    ap.add_argument("--artifact-version", default="")
    ap.add_argument("--thread", default="")
    ap.add_argument("--date", default=dt.date.today().isoformat())
    a = ap.parse_args()
    if a.test:
        return selftest()
    if a.record:
        if not (a.app and (a.file or a.sha256) and a.version and a.thread):
            ap.error("--record needs --app, --file (or --sha256 from an earlier run's lock doc), --version, --thread")
        r = record(a.app, a.file, a.version, a.thread, a.artifact_version, sha256=a.sha256, data_sha256=a.data_sha256, time_utc=a.time_utc)
        print(f"recorded {r['app']} {r['version']} {r['sha256'][:12]} on {r['commit']}")
        return 0
    if a.check:
        if not (a.app and (a.live or a.live_version)):
            ap.error("--check needs --app and --live or --live-version")
        if a.live_version and not a.live:
            # the cheap check (2026-12-24: the GTM app grew too large for a run to read): the live artifact's version id,
            # from the artifact's metadata, equals the id recorded at our last publish = nobody published since. No page read.
            ref = last(a.app)
            if ref and ref.get("artifact_version") and ref["artifact_version"] == a.live_version.strip():
                st, msg, h = "pass", f"{a.app}: live version id {a.live_version} is {ref['version']} as published by {ref['thread']} ({ref['time_utc']}); page not read", ref["sha256"]
            else:
                print(f"OURS? {a.app}: before reading the page, list GTM `data_refreshes` (and `pick_releases`): a doc whose "
                      f"published.{a.app}.artifact_version is {a.live_version} is our own publish whose push was refused: record it "
                      f"(--record --app {a.app} --version <its vN> --artifact-version {a.live_version} --sha256 <its sha256> "
                      f"--data-sha256 <its data_sha256> --time-utc <its time> --thread \"Data refresh\") and run this check again.")
                print(f"READ NEEDED: {a.app}: live version id {a.live_version} is not the ledger's "
                      f"({(ref or {}).get('artifact_version') or 'none recorded'}): read the page and run --check --live <file>")
                return 3
        else:
            st, msg, h = check(a.app, a.live)
        write_status(a.date, {a.app: {"status": st, "message": msg, "live_sha256": h,
                                      "checked_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}})
        print(st.upper() + ": " + msg)
        return 2 if st == "block" else 0
    ap.error("one of --record, --check, --test")


if __name__ == "__main__":
    sys.exit(main())
