#!/usr/bin/env python3
"""PostToolUse hook: every app publish from a repo session is recorded in data/publish-ledger.csv at once.

Ryan, 2026-12-16 ("go fix the outside-publish problem"): Data refreshes stopped twice (2026-12-15 4:57 PM, 2026-12-16
10:24 AM) because an app was published and never recorded, so the next refresh could not tell it from someone's
unported edit. A publish that tool_guard let through is a fresh make_app.py build; this hook records it the moment the
Artifact call succeeds, so no thread can forget step 7a. Never blocks anything; any error is printed and ignored.

  python3 -I scripts/ledger_hook.py --test
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
APP_URLS = {"Gb9rgid619LNCDgwhF4g5S": "gtm", "1MxkQPm8jLbTLzwjgRJqPz": "reps"}
FILES = {"gtm-app.html": "gtm", "app.html": "reps"}


def plan(event):
    """(app, file, artifact_version) to record, or None."""
    if event.get("tool_name") != "Artifact":
        return None
    ti = event.get("tool_input") or {}
    if (ti.get("action") or "publish") != "publish" or ti.get("asset"):
        return None
    app = next((a for u, a in APP_URLS.items() if u in str(ti.get("url") or "")), None)
    fp = str(ti.get("file_path") or "")
    m = re.search(r"runs[/\\]\d{4}-\d{2}-\d{2}[/\\]launch[/\\]([^/\\]+)$", fp)
    if not app or not m or FILES.get(m.group(1)) != app:
        return None
    resp = event.get("tool_response")
    text = resp if isinstance(resp, str) else json.dumps(resp or "")
    if re.search(r"\b(refused|error|failed|conflict)\b", text[:400], re.I):
        return None
    v = re.search(r"version (\d{9,}-[0-9a-f]{4})", text)
    return app, (fp if os.path.isabs(fp) else os.path.join(ROOT, fp)), (v.group(1) if v else "")


def main():
    if "--test" in sys.argv:
        ok = plan({"tool_name": "Artifact", "tool_input": {"url": "https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S",
                   "file_path": "runs/2026-12-16/launch/gtm-app.html"}, "tool_response": "Published version 1797434655-6d4f"}) \
            == ("gtm", os.path.join(ROOT, "runs/2026-12-16/launch/gtm-app.html"), "1797434655-6d4f")
        ok &= plan({"tool_name": "Artifact", "tool_input": {"url": "https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S",
                    "file_path": "runs/2026-12-16/launch/gtm-app.html"}, "tool_response": "Publish refused: stale"}) is None
        ok &= plan({"tool_name": "Artifact", "tool_input": {"url": "https://claude.ai/artifact/Gb9rgid619LNCDgwhF4g5S",
                    "file_path": "runs/2026-12-16/launch/app.html"}, "tool_response": "ok"}) is None   # wrong file for the app
        ok &= plan({"tool_name": "Artifact", "tool_input": {"action": "read", "url": "x"}}) is None
        print("ledger_hook self-test:", "PASS" if ok else "FAIL")
        return 0 if ok else 1
    try:
        p = plan(json.load(sys.stdin))
        if not p:
            return 0
        import publish_ledger as PL
        app, f, av = p
        ref = PL.last(app)
        if ref and ref.get("sha256") == PL.digest(open(f, encoding="utf-8").read()):
            return 0   # the thread recorded it already
        PL.record(app, f, "auto", "recorded by the publish hook (scripts/ledger_hook.py)", artifact_version=av)
        print(f"ledger_hook: recorded the {app} publish in data/publish-ledger.csv; commit it with the launch files", file=sys.stderr)
    except Exception as e:   # never block: the refresh's ledger check still catches a miss
        print(f"ledger_hook: not recorded ({type(e).__name__}: {e})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
