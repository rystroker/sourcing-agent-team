#!/usr/bin/env python3
"""One detector for builder contact values (phones and emails). Every guard uses it: writers (safe_write),
check_run (pii_tracked), the commit hook (git_sync.sh quarantine) and tool_guard.

Ryan, 2026-12-15 ("The problem is how often this prevents pushes or commits"; plan approved): HubSpot is the only store
of phones and emails. The repo holds keys and statuses only. Values a build needs for a moment live in PRIVATE_DIR,
outside the repo, never under runs/.

Policy is data: rules/pii.json (allowed email domains, phone field names, paths never scanned).
Never prints a value: findings carry the file, line, kind and a masked hint only.

  python3 -I lib/pii.py --test                 self-test (planted values caught; ids, dates, own-domain emails pass)
  python3 -I lib/pii.py --scan-tracked         every tracked file; exit 1 on any finding (counts only)
  python3 -I lib/pii.py --scan-staged          staged files; prints one path per line that holds a value
  python3 -I lib/pii.py --scan FILE...         named files
  python3 -I lib/pii.py --quarantine           unstage staged files holding values, log them, keep the rest staged
  python3 -I lib/pii.py --redact-run DATE      tokens in every kept file of the run + its sheet snapshot (refresh_today step)
  python3 -I lib/pii.py --clean-staged         the commit step: redact staged files holding values and re-stage them
  python3 -I lib/pii.py --redact FILE...       replace values with tokens in place (full copy kept in the private dir)
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES = os.path.join(ROOT, "rules", "pii.json")
PRIVATE_DIR = os.environ.get("SOURCING_PRIVATE_DIR") or os.path.join(os.path.expanduser("~"), ".cache", "sourcing-private")

EMAIL = re.compile(r"(?<![A-Za-z0-9._%+-])([A-Za-z0-9._%+-]+)@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,})(?![A-Za-z0-9-])")
# Formatted North American number: (713) 555-1234, 713-555-1234, 713.555.1234, +1 713 555 1234. Exchange starts 2-9.
PHONE = re.compile(r"(?<![\d\w])(?:\+?1[\s.-]?)?(?:\(\d{3}\)\s?|\d{3}[\s.-])[2-9]\d{2}[\s.-]\d{4}(?![\d])")
DIGITS = re.compile(r"\+?1?\d{10}")
FICTIONAL = re.compile(r"555[\s.-]?01\d\d")   # NANP 555-0100..0199, reserved for fiction: fixtures use these
FAKE_TLDS = {"test", "example", "invalid", "localhost"}


def load_rules(path=RULES):
    try:
        return json.load(open(path, encoding="utf-8"))
    except FileNotFoundError:
        return {}


def _field_re(rules):
    names = rules.get("phone_fields") or ["phone", "mobilephone", "mobile", "cell", "tel", "phone_number"]
    # "phone": "7135551234"  |  phone,7135551234 is not caught here (CSV headers are handled in find_csv)
    return re.compile(r'"(?:%s)"\s*:\s*"(\+?[\d\s().-]{10,18})"' % "|".join(map(re.escape, names)), re.I)


def mask(v):
    v = str(v)
    return (v[:1] + "***" + v[-2:]) if len(v) > 4 else "***"


def _values(line, rules):
    """(start, end, kind, value) for each contact value in one line, left to right, never overlapping."""
    allow = {d.lower() for d in rules.get("allowed_email_domains", [])}
    allow_local = {d.lower() for d in rules.get("allowed_email_locals", [])}
    out = []
    for m in EMAIL.finditer(line):
        dom = m.group(2).lower()
        if dom in allow or any(dom.endswith("." + a) for a in allow) or m.group(1).lower() in allow_local:
            continue
        if re.search(r"\.(png|jpg|jpeg|gif|svg|webp|js|css)$", dom):   # file@2x.png, pkg@1.2.js
            continue
        if dom.rsplit(".", 1)[-1] in FAKE_TLDS:   # RFC 2606 test names (fixtures)
            continue
        out.append((m.start(), m.end(), "email", m.group(0)))
    for m in PHONE.finditer(line):
        if not FICTIONAL.search(m.group(0)):
            out.append((m.start(), m.end(), "phone", m.group(0)))
    for m in _field_re(rules).finditer(line):
        bare = re.sub(r"[\s().-]", "", m.group(1))
        if DIGITS.fullmatch(bare) and not PHONE.search(m.group(0)) and not FICTIONAL.search(bare):
            out.append((m.start(1), m.end(1), "phone", m.group(1)))
    out.sort()
    keep, last = [], -1
    for v in out:
        if v[0] >= last:
            keep.append(v)
            last = v[1]
    return keep


# A CSV column named for phones holds phones, whatever their shape (2026-12-25: runs/<d>/new-leads-contacts.csv and
# hubspot-pending.csv carried bare 10-digit numbers, "7134820198 / 7134820142", in contact_N_phones; PHONE needs a separator
# and the field rule reads JSON only, so they reached git). Bare digits are a phone only inside such a column: a parcel
# number or an id elsewhere is never touched.
PHONE_COL = re.compile(r"(phone|mobile|(^|_)cell($|_)|(^|_)tel($|_))", re.I)
BARE_PHONE = re.compile(r"(?<![\d\[:a-f])(?:\+?1[\s.-]?)?\(?[2-9]\d{2}\)?[\s.-]?\d{3}[\s.-]?\d{4}(?!\d)")


def _csv_phone_cells(text):
    """(rows, header, [col indexes]) when text is a CSV with a phone-named column, else None."""
    import csv, io
    head = text.split("\n", 1)[0]
    if "," not in head or not PHONE_COL.search(head) or "<" in head or "{" in head:
        return None
    try:
        rows = list(csv.reader(io.StringIO(text)))
    except csv.Error:
        return None
    cols = [i for i, h in enumerate(rows[0]) if PHONE_COL.search(h.strip())] if rows else []
    return (rows, cols) if cols else None


def _csv_phone_values(text):
    """[(row_no, value)] for each bare phone in a phone-named CSV column (fixtures in the fictional 555 range pass)."""
    got = _csv_phone_cells(text)
    out = []
    for n, r in enumerate(got[0][1:], 2) if got else []:
        for i in got[1]:
            if i < len(r):
                out += [(n, m.group(0)) for m in BARE_PHONE.finditer(r[i]) if not FICTIONAL.search(m.group(0))]
    return out


def _redact_csv_phones(text):
    """Each bare phone found in a phone-named column becomes its token, in place: the file's own quoting and line ends
    are kept (a csv rewrite changed 500 untouched lines on the first try)."""
    vals = {v for _, v in _csv_phone_values(text)}
    for v in sorted(vals, key=len, reverse=True):
        text = re.sub(r"(?<![\d\[:a-f])" + re.escape(v) + r"(?!\d)", lambda m: token("phone", v), text)
    return text


def find(text, rules=None):
    """[(line_no, kind, masked)] for each contact value in text. Allowed email domains pass."""
    rules = load_rules() if rules is None else rules
    return [(n, kind, mask(v)) for n, line in enumerate(text.splitlines(), 1) for _, _, kind, v in _values(line, rules)] \
        + [(n, "phone", mask(v)) for n, v in _csv_phone_values(text)]


# ---------------------------------------------------------------- redaction tokens
# A value in a tracked file is replaced by a token that carries no value but keeps what the code downstream needs:
#   email -> [email:<domain>:<hash16>]   phone -> [phone:<hash16>]
# The hash is dedupe.hkey's (sha256 of the lower-case email, or the last 10 digits), so duplicate checks still match;
# the domain keeps web-presence checks; a token is non-empty, so "has a contact" stays true; tags such as "(risky)"
# after the value are kept, so email_ok still reads them. Pages show the value live from HubSpot (ui_kit Kit.who).
TOKEN = re.compile(r"\[(email):([a-z0-9.-]*):([0-9a-f]{16})\]|\[(phone):([0-9a-f]{16})\]")


def vhash(v):
    """dedupe.hkey, the one hash for a contact value: an email (lower case) or a phone (last 10 digits) -> 16 hex."""
    import hashlib
    v = (v or "").strip().lower()
    t = TOKEN.fullmatch(v)
    if t:
        return t.group(3) or t.group(5)
    if "@" in v:
        v = re.sub(r"\s*\(.*$", "", v).strip()
    else:
        d = re.sub(r"\D", "", v)
        v = d[-10:] if len(d) >= 10 else ""
    return hashlib.sha256(v.encode()).hexdigest()[:16] if v else ""


def token(kind, v):
    if kind == "email":
        return f"[email:{v.split('@')[-1].lower()}:{vhash(v)}]"
    return f"[phone:{vhash(v)}]"


def is_token(v):
    return bool(TOKEN.search(str(v or "")))


def token_domain(v):
    t = TOKEN.search(str(v or ""))
    return t.group(2) if t and t.group(1) else ""


def redact(text, rules=None):
    """text with every contact value replaced by its token. Idempotent (a token is never matched again)."""
    rules = load_rules() if rules is None else rules
    text = _redact_csv_phones(text)
    out = []
    for line in text.split("\n"):
        vals = _values(line, rules)
        for s, e, kind, v in reversed(vals):
            line = line[:s] + token(kind, v) + line[e:]
        out.append(line)
    return "\n".join(out)


def token_map(paths):
    """{token: value} for every email and every phone-column phone in the given CSV files: the D-083 tables that keep
    Keenan's contacts in the repo (data/market-data, data/master-leads, data/workbook). In memory only: lets a plan built in
    a container with no private copy turn a token back into its value (2026-12-25). Never written anywhere tracked."""
    import csv
    out = {}
    for p in paths:
        try:
            with open(p, newline="", encoding="utf-8") as f:
                rows = list(csv.reader(f))
        except (OSError, UnicodeDecodeError, csv.Error):
            continue
        if not rows:
            continue
        pc = [i for i, h in enumerate(rows[0]) if PHONE_COL.search(h.strip())]
        ec = [i for i, h in enumerate(rows[0]) if "email" in h.lower()]
        for r in rows[1:]:
            for i in ec:
                for m in EMAIL.finditer(r[i]) if i < len(r) else ():
                    out.setdefault(token("email", m.group(0)), m.group(0))
            for i in pc:
                for m in BARE_PHONE.finditer(r[i]) if i < len(r) else ():
                    out.setdefault(token("phone", m.group(0)), m.group(0))
    return out


def restore(text, tmap):
    """text with each token the map knows turned back into its value; an unknown token stays a token."""
    return TOKEN.sub(lambda m: tmap.get(m.group(0), m.group(0)), text or "")


def write_split(path, text, rules=None):
    """The one way a producer writes a tracked file that may carry contacts (plan chunk 2): the full text goes to the
    private dir (outside the repo, same relative path), the repo file gets tokens. -> number of values redacted."""
    full = os.path.abspath(path)
    rules = load_rules() if rules is None else rules
    n = len(find(text, rules))
    if full.startswith(ROOT + os.sep):
        rel = os.path.relpath(full, ROOT)
        if n:
            p = os.path.join(PRIVATE_DIR, "repo", rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                f.write(text)
        text = redact(text, rules) if n else text
    os.makedirs(os.path.dirname(full) or ".", exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)
    return n


def full_path(path):
    """The private full copy of a repo file written by write_split, when this machine has it; else the repo file itself
    (tokens). Only steps that send a value to HubSpot read it (release_creates); everything else reads the repo file."""
    full = os.path.abspath(path)
    if full.startswith(ROOT + os.sep):
        p = os.path.join(PRIVATE_DIR, "repo", os.path.relpath(full, ROOT))
        if os.path.exists(p) and os.path.getmtime(p) >= os.path.getmtime(full) - 5:
            return p
    return path


def skipped(path, rules=None):
    rules = load_rules() if rules is None else rules
    p = path.replace(os.sep, "/")
    import fnmatch
    return any(fnmatch.fnmatch(p, g) for g in rules.get("never_scan", []))


def scan_file(path, rules=None, root=ROOT):
    rules = load_rules() if rules is None else rules
    if skipped(os.path.relpath(path, root) if os.path.isabs(path) else path, rules):
        return []
    full = path if os.path.isabs(path) else os.path.join(root, path)
    try:
        with open(full, "rb") as f:
            raw = f.read(8_000_000)
    except (FileNotFoundError, IsADirectoryError):
        return []
    if b"\0" in raw[:4096]:
        return []
    return find(raw.decode("utf-8", "replace"), rules)


class ContactValueError(ValueError):
    pass


def safe_write(path, text, rules=None):
    """Write text to path, unless path is inside the repo and text holds a contact value. Fails at write time, with the
    file and line, so the build stops where the same thread can fix it (not at commit time)."""
    full = os.path.abspath(path)
    if full.startswith(ROOT + os.sep) and not full.startswith(os.path.abspath(PRIVATE_DIR) + os.sep):
        hits = find(text, rules)
        if hits:
            n, kind, _ = hits[0]
            raise ContactValueError(f"{os.path.relpath(full, ROOT)}: line {n} holds a {kind} ({len(hits)} values). "
                                    f"Contacts live in HubSpot; write a status or a HubSpot id, or write the file "
                                    f"under pii.private_path().")
    os.makedirs(os.path.dirname(full) or ".", exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)


def private_path(date, *parts):
    """A path outside the repo for values a build needs for a moment (raw HubSpot contact pulls, unlock results)."""
    p = os.path.join(PRIVATE_DIR, date, *parts)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


def _git(*args, root=ROOT):
    return subprocess.run(["git", "-C", root, *args], capture_output=True, text=True).stdout


def tracked_findings(root=ROOT, rules=None, files=None):
    """{path: [findings]} over tracked files (or the given list)."""
    rules = load_rules() if rules is None else rules
    files = files if files is not None else [f for f in _git("ls-files", "-z", root=root).split("\0") if f]
    out = {}
    for f in files:
        hits = scan_file(f, rules, root)
        if hits:
            out[f] = hits
    return out


def staged_files(root=ROOT):
    return [f for f in _git("diff", "--cached", "--name-only", "--diff-filter=AM", "-z", root=root).split("\0") if f]


def quarantine(root=ROOT, today=None):
    """Unstage each staged file that holds a contact value, log it, keep everything else staged. The commit then goes
    ahead: a contact value never blocks a push, and never reaches GitHub. -> list of quarantined paths."""
    import datetime
    hits = tracked_findings(root=root, files=staged_files(root))
    if not hits:
        return []
    if today is None:
        try:
            from zoneinfo import ZoneInfo
            today = datetime.datetime.now(ZoneInfo("America/New_York")).date().isoformat()
        except Exception:
            today = datetime.date.today().isoformat()
    for f in hits:
        _git("reset", "-q", "--", f, root=root)
    log = os.path.join(root, "runs", today, "quarantine.csv")
    new = not os.path.exists(log)
    os.makedirs(os.path.dirname(log), exist_ok=True)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(log, "a", encoding="utf-8") as fh:
        if new:
            fh.write("time_utc,path,emails,phones,action\n")
        for f, h in sorted(hits.items()):
            e = sum(1 for x in h if x[1] == "email")
            fh.write(f"{stamp},{f},{e},{len(h) - e},unstaged (contact values stay out of git; fix the writer)\n")
    _git("add", "--", os.path.relpath(log, root), root=root)
    return sorted(hits)


TEXT_EXT = (".json", ".csv", ".md", ".html", ".jsonl", ".txt", ".tsv", ".prev", ".js")


def _ignored(paths, root=ROOT):
    if not paths:
        return set()
    r = subprocess.run(["git", "-C", root, "check-ignore", "--stdin"], input="\n".join(paths), capture_output=True, text=True)
    return {x for x in r.stdout.split("\n") if x}


def redact_run(date, root=ROOT, rules=None):
    """Plan chunk 2 (Ryan, 2026-12-15, "A"): before the apps are built, every file of the run git would keep, the day's
    sheet snapshot and the call-sheet pages get tokens (full copies in the private dir). Pages then read the values live.
    Git-ignored working inputs (paid-contact files, raw pulls, the create payload) stay as they are: only the HubSpot
    create steps read them. -> {path: values redacted}."""
    rules = load_rules() if rules is None else rules
    cands = []
    for base in (os.path.join("runs", date), os.path.join("data", f"sheet-{date}")):
        for dp, _, fs in os.walk(os.path.join(root, base)):
            for f in fs:
                if f.endswith(TEXT_EXT) and f != "quarantine.csv":
                    cands.append(os.path.relpath(os.path.join(dp, f), root))
    ign = _ignored(cands, root)
    pages = {c for c in cands if c.startswith(os.path.join("runs", date, "call-sheets") + os.sep) and c.endswith(".html")}
    out = {}
    for rel in sorted(c for c in cands if c not in ign or c in pages):
        if skipped(rel, rules):
            continue
        p = os.path.join(root, rel)
        try:
            t = open(p, encoding="utf-8").read()
        except (UnicodeDecodeError, OSError):
            continue
        n = write_split(p, t, rules) if find(t, rules) else 0
        if n:
            out[rel] = n
    return out


def clean_staged(root=ROOT, today=None):
    """Replaces the quarantine as the commit step (Ryan: "how often this prevents pushes or commits"): each staged file
    holding a value is redacted in place (full copy private) and staged again, so the commit goes ahead with nothing held
    back and nothing leaked. A file that cannot be redacted (not text) falls back to the quarantine. -> (redacted, held)."""
    hits = tracked_findings(root=root, files=staged_files(root))
    done, held = [], []
    for f in sorted(hits):
        p = os.path.join(root, f)
        try:
            write_split(p, open(p, encoding="utf-8").read())
            _git("add", "--", f, root=root)
            done.append(f)
        except (UnicodeDecodeError, OSError):
            held.append(f)
    if held or tracked_findings(root=root, files=staged_files(root)):
        held += quarantine(root, today)
    return done, held


def selftest():
    import tempfile
    rules = {"allowed_email_domains": ["avenueone.com", "aveone.com", "example.com"],
             "allowed_email_locals": ["noreply"], "phone_fields": ["phone", "mobilephone"], "never_scan": ["lib/pii.py"]}
    bad = [
        ("call 713-482-0198 today", "phone"), ("(704) 482 0123", "phone"), ("+1 919.482.0142", "phone"),
        ('{"phone": "7134820198"}', "phone"), ("frank@weaver-homes.com", "email"), ("x info@builder.co.uk y", "email"),
    ]
    good = [
        "company 20622672555 owner 81820750", "date 2026-12-15 12:30", "ryan@avenueone.com", "noreply@anthropic.com",
        "sig 1234-5678", "img logo@2x.png", "ts 1700000000.000200", "zip 77001-1234", "a@example.com", "lots 5-75",
        "id 123-45-678", "v1.2.3 build 2026.12.15", '"hs_object_id": "1234567890"',
        "fixture 713-555-0142", "ann@builder.test", '{"phone": "7135550101"}',
    ]
    fails = []
    for t, kind in bad:
        h = find(t, rules)
        if not h or h[0][1] != kind:
            fails.append(f"missed {kind}: case {bad.index((t, kind)) + 1}")
    for t in good:
        if find(t, rules):
            fails.append(f"false alarm: {t!r}")
    # redaction: no value left, tags kept, idempotent, hash matches dedupe.hkey, domain kept
    src = 'x,"ann@weaver-homes.com (risky); 713-482-0198",{"phone": "7134820198"}'
    red = redact(src, rules)
    if find(red, rules) or "(risky)" not in red or redact(red, rules) != red:
        fails.append("redact left a value, dropped a tag or is not idempotent")
    # a phone-named CSV column: bare digits are phones there, and only there (2026-12-25)
    csv_ = "builder,contact_1_phones,parcel\nAcme,7134820198 / 7134820142,7134820111\nFix,7135550142,1\n"
    rc = redact(csv_)
    if [k for _, k, _ in find(csv_)] != ["phone", "phone"] or "7134820198" in rc or "7134820142" in rc or "7134820111" not in rc \
            or "7135550142" not in rc or find(rc) or redact(rc) != rc or find("id,parcel\n1,7134820198\n"):
        fails.append("a bare phone in a phone-named CSV column is not caught, or a number outside it is")
    with tempfile.TemporaryDirectory() as td_:
        tp_ = os.path.join(td_, "market.csv")
        open(tp_, "w", encoding="utf-8").write("builder,contact_1_phones,contact_1_emails\nAcme,7134820198 / 713-482-0142,ann@weaver-homes.com (deliverable)\n")
        tm_ = token_map([tp_])
        red_ = redact(open(tp_, encoding="utf-8").read())
        if restore(red_, tm_) != open(tp_, encoding="utf-8").read() or restore("[phone:0000000000000000]", tm_) != "[phone:0000000000000000]":
            fails.append("token_map / restore does not bring a tokenized contact table back, or invents a value for an unknown token")
    if vhash("[phone:" + vhash("(713) 482-0198") + "]") != vhash("713.482.0198") or token_domain(red) != "weaver-homes.com":
        fails.append("token hash or domain does not round-trip")
    import importlib.util
    sp = importlib.util.spec_from_file_location("dedupe_x", os.path.join(ROOT, "scripts", "dedupe.py"))
    if os.path.exists(sp.origin):
        sys.path.insert(0, os.path.join(ROOT, "scripts"))
        try:
            dd = importlib.util.module_from_spec(sp); sp.loader.exec_module(dd)
            if dd.hkey("Ann@Weaver-Homes.com (risky)") != vhash("ann@weaver-homes.com"):
                fails.append("vhash differs from dedupe.hkey")
        except Exception as ex:   # dedupe needs its own imports; the hash check is skipped, not failed
            print("  (dedupe hash check skipped:", type(ex).__name__ + ")")
    # safe_write: refuses inside the repo, allows the private dir
    import tempfile
    tmp = os.path.join(ROOT, "runs", "_pii_selftest.txt")
    try:
        safe_write(tmp, "call 713-482-0198", rules)
        fails.append("safe_write wrote a phone inside the repo")
    except ContactValueError:
        pass
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    global PRIVATE_DIR
    old, PRIVATE_DIR = PRIVATE_DIR, tempfile.mkdtemp()
    try:
        safe_write(private_path("2099-01-01", "x.txt"), "call 713-555-0198", rules)
    except ContactValueError:
        fails.append("safe_write refused the private dir")
    finally:
        PRIVATE_DIR = old
    print("pii selftest:", "PASS" if not fails else "FAIL")
    for f in fails:
        print("  -", f)
    return 0 if not fails else 1


def main(argv):
    if "--test" in argv:
        return selftest()
    if "--redact" in argv:
        files = argv[argv.index("--redact") + 1:]
        tot = 0
        for f in files:
            try:
                t = open(f, encoding="utf-8").read()
            except (UnicodeDecodeError, FileNotFoundError, IsADirectoryError):
                continue
            n = len(find(t))
            if n and not skipped(os.path.relpath(os.path.abspath(f), ROOT)):
                write_split(f, t)
                tot += n
        print(f"pii: redacted {tot} values in {len(files)} file(s)")
        return 0
    if "--redact-run" in argv:
        d = argv[argv.index("--redact-run") + 1]
        out = redact_run(d)
        print(f"pii: {sum(out.values())} values replaced by tokens in {len(out)} file(s) of {d} (full copies under the private dir)")
        return 0
    if "--clean-staged" in argv:
        done, held = clean_staged()
        if done or held:
            print(f"Git sync: {len(done)} file(s) had phones or emails replaced by tokens (values stay in HubSpot)"
                  + (f"; {len(held)} held back (runs/<today>/quarantine.csv)" if held else "") + ".")
        return 0
    if "--quarantine" in argv:
        q = quarantine()
        if q:
            print(f"Git sync: {len(q)} file(s) held back because they hold phones or emails (runs/<today>/quarantine.csv); "
                  f"everything else is committed.")
        return 0
    if "--scan-staged" in argv:
        hits = tracked_findings(files=staged_files())
        for f in sorted(hits):
            print(f)
        return 1 if hits else 0
    if "--scan-tracked" in argv:
        hits = tracked_findings()
        by_kind = {}
        for f, h in hits.items():
            for _, k, _ in h:
                by_kind[k] = by_kind.get(k, 0) + 1
        print(f"pii: {len(hits)} tracked files hold contact values {by_kind or ''}")
        if "--list" in argv:
            for f in sorted(hits):
                print(f"  {f}: {len(hits[f])} (first: line {hits[f][0][0]}, {hits[f][0][1]})")
        return 1 if hits else 0
    if "--scan" in argv:
        files = argv[argv.index("--scan") + 1:]
        hits = tracked_findings(files=files)
        for f in sorted(hits):
            print(f"{f}: {len(hits[f])} (first: line {hits[f][0][0]}, {hits[f][0][1]})")
        return 1 if hits else 0
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
