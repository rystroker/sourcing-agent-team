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


def find(text, rules=None):
    """[(line_no, kind, masked)] for each contact value in text. Allowed email domains pass."""
    rules = load_rules() if rules is None else rules
    allow = {d.lower() for d in rules.get("allowed_email_domains", [])}
    allow_local = {d.lower() for d in rules.get("allowed_email_locals", [])}
    fre = _field_re(rules)
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        for m in EMAIL.finditer(line):
            dom = m.group(2).lower()
            if dom in allow or any(dom.endswith("." + a) for a in allow) or m.group(1).lower() in allow_local:
                continue
            if re.search(r"\.(png|jpg|jpeg|gif|svg|webp|js|css)$", dom):   # file@2x.png, pkg@1.2.js
                continue
            if dom.rsplit(".", 1)[-1] in FAKE_TLDS:   # RFC 2606 test names (fixtures)
                continue
            out.append((n, "email", mask(m.group(0))))
        for m in PHONE.finditer(line):
            if not FICTIONAL.search(m.group(0)):
                out.append((n, "phone", mask(m.group(0))))
        for m in fre.finditer(line):
            if DIGITS.fullmatch(re.sub(r"[\s().-]", "", m.group(1))) and not PHONE.search(m.group(0)) \
                    and not FICTIONAL.search(re.sub(r"[\s().-]", "", m.group(1))):
                out.append((n, "phone", mask(m.group(1))))
    return out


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


def selftest():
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
