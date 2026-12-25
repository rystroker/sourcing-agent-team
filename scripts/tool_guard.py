#!/usr/bin/env python3 -I
"""PreToolUse hook: the floor under ground rules 1 and 2, and the run's token ceiling. No model.

Policy is data in .claude/guardrails.json; this file only applies it.
  - Blocks the listed Gmail / HubSpot / Sheets / Drive tools on ANY MCP server name, so a connector
    reconnected under a new Mac prefix is still covered (the exact-name deny list in
    .claude/settings.json is layer 1 and is enforced by Claude Code in every permission mode).
  - Token ceiling: in the unattended cloud run, once the session (main + subagents) has spent the
    ceiling in fresh tokens, new Agent / Task / Workflow calls are refused so the run finishes with
    what it has. Measured by scripts/session_usage.py.
Exit 2 blocks the call (stderr is shown to Claude as the reason); exit 0 lets it through. Any error
in this script lets the call through (fail open): the deny rules still hold, and a meter bug must
never stop the morning run.

    python3 -I scripts/tool_guard.py            # as the hook: event JSON on stdin
    python3 -I scripts/tool_guard.py --check    # settings.json deny list and hook vs guardrails.json
    python3 -I scripts/tool_guard.py --test     # self-test on sample calls (no tools are called)
"""
import datetime, json, re, os, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import session_usage  # noqa: E402

GUARD = os.path.join(ROOT, ".claude", "guardrails.json")
SETTINGS = os.path.join(ROOT, ".claude", "settings.json")


def load(path=GUARD):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def split_mcp(name):
    """'mcp__<server>__<tool>' -> (server, tool); anything else -> (None, None)."""
    if not name.startswith("mcp__"):
        return None, None
    rest = name[5:]
    if "__" not in rest:
        return None, None
    server, tool = rest.split("__", 1)
    return server, tool


def unattended(env, ceiling, transcript):
    when = ceiling.get("applies_when", {})
    if when.get("env_unattended") and str(env.get("CLAUDE_CODE_SESSION_ATTENDED", "")).lower() in ("0", "false", "no"):
        return True
    marks = when.get("first_prompt_contains") or []
    if marks and transcript:
        first = session_usage.first_prompt(session_usage.main_of(transcript))
        return any(mk in first for mk in marks)
    return False


def publish_gate(ti, spec, now=None):
    """Ryan, 2026-12-15 (data freshness): (block, reason) for an Artifact call aimed at one of the two apps. Threads
    published past refresh_today's NOT READY nine times in 13 days; this is the floor under it, whoever publishes."""
    import hashlib
    if (ti.get("action") or "publish") != "publish" or ti.get("asset"):
        return False, ""
    url, fp = str(ti.get("url") or ""), str(ti.get("file_path") or "")
    to_app = any(u in url for u in spec.get("app_urls", []))
    m = re.search(r"runs[/\\](\d{4}-\d{2}-\d{2})[/\\]launch[/\\]([^/\\]+)$", fp)
    app_file = bool(m) and m.group(2) in spec.get("app_files", [])
    if not to_app and not app_file:
        return False, ""
    why = spec.get("rule", "")
    if not app_file:
        return True, f"Publish refused: an app is published only from runs/<d>/launch/app.html or gtm-app.html. {why}"
    if ti.get("edits"):
        return True, f"Publish refused: never edit a built app in the publish call (one build); change the source and rebuild. {why}"
    run = os.path.dirname(os.path.dirname(fp if os.path.isabs(fp) else os.path.join(ROOT, fp)))
    try:
        b = json.load(open(os.path.join(run, "launch", "build.json"), encoding="utf-8"))
        h = (json.load(open(os.path.join(run, "data-health.json"), encoding="utf-8")).get("sources") or {}).get("hubspot") or {}
        body = open(os.path.join(run, "launch", m.group(2)), "rb").read()
    except (OSError, ValueError) as e:
        return True, f"Publish refused: no build record or data health for this run ({type(e).__name__}). Run scripts/refresh_today.py. {why}"
    if (b.get("outputs") or {}).get(m.group(2)) != hashlib.sha256(body).hexdigest():
        return True, f"Publish refused: {m.group(2)} is not the file make_app.py built (hash differs from launch/build.json). Rebuild. {why}"
    held = b.get("hold") or {}   # Ryan, 2026-12-16: an app with a live outside edit is held; the other app still publishes
    if ("gtm" if m.group(2) == "gtm-app.html" else "reps") in held:
        return True, (f"Publish refused: {m.group(2)} is held because an outside edit is live on it "
                      f"({str(held.get('gtm' if m.group(2) == 'gtm-app.html' else 'reps'))[:160]}). Port the edit into code, "
                      f"or record it in data/publish-ledger.csv on Ryan's yes, then rebuild. {why}")
    ack = b.get("d021_ack") or {}
    if ack and str(ack.get("ryan_yes") or "").strip() and str(ack.get("ryan_yes")).strip() != str(ack.get("reason") or "").strip():
        return False, ""   # Ryan's own words, recorded by refresh_today --ryan-yes
    if ack:
        return True, f"Publish refused: this build passed NOT READY with no Ryan quote (d021_ack). {why}"
    try:
        at = datetime.datetime.fromisoformat(str(h.get("at")).replace("Z", "+00:00"))
    except (ValueError, TypeError):
        return True, f"Publish refused: HubSpot has no pull time today ({h.get('headline', 'not on record')}). Fire the Data refresh run. {why}"
    now = now or datetime.datetime.now(datetime.timezone.utc)
    age = (now - at).total_seconds() / 3600
    # D-079 (Ryan, 2026-12-18, "change the 2 hours old restraint"): a format publish whose check proved this exact file
    # carries the live page's own data passes the age limit (format_publish.py --check writes data_match_live)
    try:
        fp_ = json.load(open(os.path.join(run, "launch", "format-publish.json"), encoding="utf-8"))
        dig = hashlib.sha256(body).hexdigest()
        if h.get("status") != "fail" and any(pg.get("data_match_live") and pg.get("file_sha256") == dig
                                             for pg in (fp_.get("pages") or {}).values()):
            return False, ""
    except (OSError, ValueError):
        pass
    if h.get("status") == "fail" or age > float(spec.get("max_age_hours", 2)):
        return True, (f"Publish refused: the oldest HubSpot pull is {age:.1f} h old (limit {spec.get('max_age_hours', 2)} h; "
                      f"{h.get('headline', '')}). Fire the \"Data refresh\" run instead. {why}")
    return False, ""


PUSH_MAIN = re.compile(r"(?:^|[\n;|&(])\s*(?:sudo\s+)?git(?:\s+-C\s+\S+)?\s+push\b([^;&|\n)\x22'`]*)")


def main_push(cmd, cwd=None):
    """True when a Bash command pushes to main: an explicit main / HEAD:main refspec, or a bare push while on main."""
    import subprocess
    for m in PUSH_MAIN.finditer(cmd):
        args = [a for a in m.group(1).split() if not a.startswith("-")]
        if any(a in ("main", "refs/heads/main") or a.endswith(":main") or a.endswith(":refs/heads/main") for a in args):
            return True
        if len(args) <= 1:   # `git push` or `git push origin`: goes to the current branch
            try:
                br = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=cwd or ROOT,
                                    capture_output=True, text=True, timeout=5).stdout.strip()
            except Exception:
                br = ""
            if br == "main":
                return True
    return False


def main_writer(env, spec, transcript):
    """Ryan, 2026-12-17 (D-060): may this session push to main?"""
    if spec.get("allow_local") and not env.get("CLAUDE_CODE_REMOTE"):
        return True
    if spec.get("allow_unattended") and str(env.get("CLAUDE_CODE_SESSION_ATTENDED", "")).lower() in ("0", "false", "no"):
        return True
    sid = str(env.get("CLAUDE_CODE_REMOTE_SESSION_ID", ""))
    if any(sid.split("_", 1)[-1] == s.split("_", 1)[-1] for s in spec.get("sessions", [])):
        return True
    if transcript and spec.get("run_prompts"):
        try:
            first = session_usage.first_prompt(session_usage.main_of(transcript))
        except Exception:
            first = ""
        if any(mk in first for mk in spec["run_prompts"]):
            return True
    return False


def decide(event, env, g):
    """(block, reason) for one PreToolUse event."""
    name = event.get("tool_name") or ""
    pg = g.get("publish_gate") or {}
    if pg and name == pg.get("tool"):
        return publish_gate(event.get("tool_input") or {}, pg)
    if name == "Bash":
        cmd = str((event.get("tool_input") or {}).get("command") or "")
        for r in g.get("bash_rules") or []:
            if re.search(r.get("pattern", "$^"), cmd):
                return True, f"Blocked by the team's guardrails ({r.get('name')}): {r.get('rule', '')}"
        # D-106 made a rule the hook enforces (Ryan, 2026-12-24, "A"; pushes refused 12-22, 12-23 x2, 12-24): in an unattended
        # run, a push chained with anything (`&&`, `|`, `;`, a redirect) does not match the settings allow rule
        # `Bash(git push:*)`, falls to the cloud permission check and is refused there, which stopped a release of 28 leads.
        # The run is told to push with the bare command, which the allow list passes.
        if (str(env.get("CLAUDE_CODE_SESSION_ATTENDED", "")).lower() in ("0", "false", "no")
                or (str(env.get("CLAUDE_CODE_REMOTE", "")).lower() == "true" and main_push(cmd, event.get("cwd")))) and PUSH_MAIN.search(cmd) \
                and not re.fullmatch(r"\s*git push(?: [\w./:@+-]+)*\s*", cmd):
            return True, ("Blocked by the team's guardrails (bare push, D-106): run the push as its own Bash call with nothing "
                          "before or after it, exactly: git push origin main (no cd, &&, |, ;, 2>&1, -u or other flags). "
                          "The settings allow list passes that form; a chained push is refused by the cloud permission check.")
        mw = g.get("main_writers") or {}
        if mw and main_push(cmd, event.get("cwd")) and not main_writer(env, mw, event.get("transcript_path") or ""):
            return True, (f"Blocked by the team's guardrails (one merger): {mw.get('rule', '')} Push your branch "
                          f"(git push -u origin <branch>) and send the main trunk thread "
                          f"(session_0126ACQhn3PHD5szN9Ce9TQH) one line with send_message.")
        if mw and main_push(cmd, event.get("cwd")):
            # Ryan, 2026-12-17 ("go with D-NEW numbered at merge"): main never carries an unnumbered decision
            reg = os.path.join(event.get("cwd") or ROOT, "data", "decisions.csv")
            try:
                unnumbered = os.path.exists(reg) and re.search(r"^D-NEW", open(reg, encoding="utf-8").read(), re.M)
            except Exception:
                unnumbered = False
            if unnumbered:
                return True, ("Blocked by the team's guardrails (decision numbers): data/decisions.csv still has a D-NEW row. "
                              "Run python3 -I scripts/decisions.py --number, commit, then push.")
    server, tool = split_mcp(name)
    if tool:
        for system, spec in g.get("blocked", {}).items():
            if tool in spec.get("tools", []) and server not in g.get("suffix_exceptions", {}).get(tool, []):
                return True, (f"Blocked by the team's guardrails ({system}): {spec.get('rule', '')} "
                              f"Tool: {name}. Do not retry or work around it; if the change is needed, "
                              f"put it on Ron's list or in Blocked / flagged for Ryan.")
    for system, spec in (g.get("conditional") or {}).items():
        if tool and tool == spec.get("tool") and server in [x[5:-2] for x in g.get("known_prefixes", {}).get(system, [])] + [system]:
            blob = json.dumps(event.get("tool_input") or {}).lower()
            bad = [w for w in spec.get("block_words", []) if w in blob]
            types = set(re.findall(r'"(?:objecttype|object_type|type)"\s*:\s*"([^"]+)"', blob))
            allowed = {t.lower() for t in spec.get("allowed_object_types", [])}
            ti = event.get("tool_input") or {}
            upd = (ti.get("updateRequest") or {}).get("objects") or []
            own_types = {t.lower() for t in spec.get("owner_update_types", ["companies", "company", "0-2"])}   # data: guardrails.json
            owner_only = bool(upd) and all(str(o.get("objectType", "")).lower() in own_types
                                           and set((o.get("properties") or {})) == {"hubspot_owner_id"}
                                           and not o.get("associations") for o in upd)
            if upd and not owner_only:
                bad = bad + ["an update other than an owner (company, contact or Lead)"]
            if bad or ("create" not in blob and not owner_only) or (types - allowed - {"create", "createoperation", "create_objects"}):
                return True, (f"Blocked by the team's guardrails ({system}): {spec.get('rule', '')} "
                              f"Only creating company, contact and Lead records is allowed (found: {bad or sorted(types - allowed) or 'no create'}). "
                              f"Tool: {name}. Put any other change on Ron's list.")
        elif tool and tool == spec.get("tool"):
            pass
    for system, spec in (g.get("capped") or {}).items():
        if tool and tool == spec.get("tool") and server in [x[5:-2] for x in g.get("known_prefixes", {}).get(system, [])] + [system]:
            # Ryan, 2026-12-08: up to per_day calls a US Eastern day; every allowed call is written to the ledger
            led = os.path.join(ROOT, spec.get("ledger", "data/capped-calls.csv"))
            try:
                from zoneinfo import ZoneInfo
                day = datetime.datetime.now(ZoneInfo("America/New_York")).date().isoformat()
            except Exception:
                day = datetime.date.today().isoformat()
            used = 0
            if os.path.exists(led):
                used = sum(1 for ln in open(led, encoding="utf-8") if ln.startswith(day + ","))
            # per_day null = no daily cap (Ryan, 2026-12-21, D-093): never blocked, still written to the ledger
            if spec.get("per_day") is not None and used >= int(spec.get("per_day", 0)):
                return True, (f"Daily cap reached ({system}): {used} of {spec.get('per_day')} {tool} calls today "
                              f"({spec.get('ledger')}). {spec.get('rule', '')} Leave the rest for tomorrow's run; "
                              f"leads still without a contact go to the Signal Radar 'Needs contact' group.")
            if not env.get("TOOL_GUARD_DRY"):
                os.makedirs(os.path.dirname(led), exist_ok=True)
                new = not os.path.exists(led)
                with open(led, "a", encoding="utf-8") as f:
                    if new:
                        f.write("date,time_utc,tool,input\n")
                    f.write(f"{day},{datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S')}Z,{tool},\"{json.dumps(event.get('tool_input') or {})[:300].replace(chr(34), chr(39))}\"\n")
    c = g.get("token_ceiling") or {}
    if c.get("mode") == "enforce" and name in c.get("blocks", []):
        transcript = event.get("transcript_path") or ""
        if unattended(env, c, transcript):
            m = session_usage.meter(transcript)
            limit = int(c.get("fresh_tokens") or 0)
            if m["metered"] and limit and m["fresh"] >= limit:
                return True, (f"Token ceiling reached: this run has spent {m['fresh']:,} fresh tokens; the ceiling is "
                              f"{limit:,} (.claude/guardrails.json). Start no more subagents or workflows. Finish the "
                              f"files you can yourself and put 'token ceiling reached' first under Blocked / flagged.")
    return False, ""


def hook():
    try:
        event = json.load(sys.stdin)
        block, reason = decide(event, os.environ, load())
    except Exception as e:  # fail open, say why in the debug log
        print(f"tool_guard: error, allowing the call: {e}", file=sys.stderr)
        return 0
    if block:
        print(reason, file=sys.stderr)
        return 2
    return 0


def expected_denies(g):
    out = set()
    for system, spec in g.get("blocked", {}).items():
        for prefix in g.get("known_prefixes", {}).get(system, []):
            out |= {prefix + t for t in spec.get("tools", [])}
    return out


def check():
    g, s = load(), load(SETTINGS)
    deny = set((s.get("permissions") or {}).get("deny") or [])
    want = expected_denies(g)
    missing = sorted(want - deny)
    extra = sorted(d for d in deny - want if d.startswith("mcp__"))
    hooked = any("tool_guard.py" in h.get("command", "") and all(t in m.get("matcher", "") for t in ("mcp__", "Agent", "Artifact"))
                 for m in (s.get("hooks") or {}).get("PreToolUse", []) for h in m.get("hooks", []))
    ok = not missing and not extra and hooked
    print(f"guardrails {g.get('version')}: {len(want)} exact denies expected, {len(deny)} in settings.json; "
          f"missing {len(missing)}, not in guardrails {len(extra)}; PreToolUse hook registered: {hooked}; "
          f"ceiling {g.get('token_ceiling', {}).get('mode')} at {g.get('token_ceiling', {}).get('fresh_tokens'):,} fresh tokens")
    for d in missing:
        print("  missing from settings.json deny:", d)
    for d in extra:
        print("  in settings.json deny but not in guardrails.json:", d)
    print("OK" if ok else "MISMATCH")
    return 0 if ok else 1


def test():
    g = load()
    attended, unatt = {"CLAUDE_CODE_SESSION_ATTENDED": "1"}, {"CLAUDE_CODE_SESSION_ATTENDED": "0"}
    child = {"CLAUDE_CODE_REMOTE": "true", "CLAUDE_CODE_SESSION_ATTENDED": "1", "CLAUDE_CODE_REMOTE_SESSION_ID": "cse_0126ACQkpcFUR3HQXVHgHBAd"}
    trunk = dict(child, CLAUDE_CODE_REMOTE_SESSION_ID="cse_0126ACQhn3PHD5szN9Ce9TQH")
    run = dict(child, CLAUDE_CODE_SESSION_ATTENDED="0")
    cases = [
        ("mcp__Gmail__send_message", attended, True),
        ("mcp__123a550e-d600-4a05-9569-4c3a055ed50d__send_message", attended, True),
        ("mcp__0000aaaa-new-prefix__send_message", attended, True),   # reconnected connector
        ("mcp__claude-code-remote__send_message", attended, False),   # session messaging, not email
        ("mcp__Gmail__reply", attended, True),
        ("mcp__Gmail__create_draft", attended, False),
        ("mcp__Gmail__update_draft", attended, False),
        ("mcp__HubSpot__manage_crm_objects", attended, True),   # no input: blocked (no create)
        ("mcp__HubSpot__query_crm_data", attended, False),
        ("mcp__HubSpot__search_crm_objects", attended, False),
        ("mcp__Google_Sheets__update_values", attended, True),
        ("mcp__Google_Sheets__get_values", attended, False),
        ("mcp__Google_Drive__share_file", attended, True),
        ("mcp__Google_Drive__create_file", attended, False),
        ("mcp__Elementrix__get_entity_mortgages", attended, False),
        ("mcp__Elementrix__unlock_document", attended, True),
        ("Agent", attended, False),
        ("mcp__HubSpot__manage_crm_objects", attended, False, {"confirmationStatus": "CONFIRMED", "createRequest": {"objects": [{"objectType": "companies", "properties": {"name": "X", "hubspot_owner_id": "1"}}]}}),
        ("mcp__HubSpot__manage_crm_objects", attended, False, {"createRequest": {"objects": [{"objectType": "contacts", "properties": {"firstname": "A"}, "associations": [{"targetObjectId": 5, "targetObjectType": "COMPANY"}]}]}}),
        ("mcp__HubSpot__manage_crm_objects", attended, False, {"createRequest": {"objects": [{"objectType": "companies", "properties": {"name": "Paid Contact Builder", "hubspot_owner_id": ""}}]}}),   # a paid contact's company, no rep yet
        ("mcp__HubSpot__manage_crm_objects", attended, False, {"updateRequest": {"objects": [{"objectType": "companies", "objectId": 5, "properties": {"hubspot_owner_id": "2"}}]}}),
        ("mcp__HubSpot__manage_crm_objects", attended, True, {"updateRequest": {"objects": [{"objectType": "companies", "objectId": 5, "properties": {"hubspot_owner_id": "2", "name": "X"}}]}}),
        ("mcp__HubSpot__manage_crm_objects", attended, False, {"updateRequest": {"objects": [{"objectType": "contacts", "objectId": 5, "properties": {"hubspot_owner_id": "2"}}]}}),   # Ryan, 2026-12-14
        ("mcp__HubSpot__manage_crm_objects", attended, False, {"updateRequest": {"objects": [{"objectType": "LEAD", "objectId": 5, "properties": {"hubspot_owner_id": ""}}]}}),
        ("mcp__HubSpot__manage_crm_objects", attended, True, {"updateRequest": {"objects": [{"objectType": "contacts", "objectId": 5, "properties": {"hubspot_owner_id": "2", "email": "x@y.z"}}]}}),
        ("mcp__HubSpot__manage_crm_objects", attended, True, {"updateRequest": {"objects": [{"objectType": "LEAD", "objectId": 5, "properties": {"project_name": "X"}}]}}),
        ("mcp__HubSpot__manage_crm_objects", attended, True, {"updateRequest": {"objects": [{"objectType": "deals", "objectId": 5, "properties": {"hubspot_owner_id": "2"}}]}}),
        ("mcp__HubSpot__manage_crm_objects", attended, True, {"createRequest": {"objects": [{"objectType": "deals", "properties": {"dealname": "X"}}]}}),
        # Ryan, 2026-12-11 ("yes, allow Lead creation"): a Lead create passes; a Lead update or delete never does
        ("mcp__HubSpot__manage_crm_objects", attended, False, {"confirmationStatus": "CONFIRMED", "createRequest": {"objects": [{"objectType": "leads", "properties": {"hs_lead_name": "X", "signal_id": "AO-1"}, "associations": [{"targetObjectId": 5, "targetObjectType": "COMPANY"}]}]}}),
        ("mcp__HubSpot__manage_crm_objects", attended, True, {"updateRequest": {"objects": [{"objectType": "leads", "objectId": 5, "properties": {"hs_pipeline_stage": "x"}}]}}),
        ("Bash", unatt, False),
        # Ryan, 2026-12-15 (contact-info plan): no force-add, any spelling
        ("Bash", attended, True, {"command": "git add -f runs/2026-12-14"}),
        ("Bash", attended, True, {"command": "cd x && git add --force runs/"}),
        ("Bash", attended, True, {"command": "git -C /repo add -Af ."}),
        ("Bash", attended, False, {"command": "git add -A && git commit -m 'fix -f flag'"}),
        ("Bash", attended, False, {"command": "cat >> notes.md <<'X'\ntool_guard blocks `git add -f`; never force\nX"}),   # text, not a command
        ("Bash", attended, False, {"command": "echo \"never git add -f\""}),
        ("Bash", attended, True, {"command": "ls && git add -f runs/x"}),
        ("Bash", attended, False, {"command": "git add runs/2026-12-15/scoreboard.md"}),
        ("Bash", attended, False, {"command": "rm -f x; git add y"}),
        # Ryan, 2026-12-17 (D-060): one merger
        ("Bash", child, True, {"command": "git push origin HEAD:main"}),
        ("Bash", child, True, {"command": "git fetch && git push -u origin main"}),
        ("Bash", child, False, {"command": "git push -u origin claude/held-triage"}),
        ("Bash", child, False, {"command": "echo 'never git push origin main'"}),
        ("Bash", child, False, {"command": "cat > x.md <<'E'\nPush your branch (git push -u origin <branch>) and tell the main trunk\nE"}),
        ("Bash", trunk, False, {"command": "git push origin HEAD:main"}),
        ("Bash", run, False, {"command": "git push origin HEAD:main"}),
        ("Bash", run, False, {"command": "git push origin main"}),
        ("Bash", run, True, {"command": "git push -u origin main 2>&1 | tail -5"}),   # the 12-24 release's refused push
        ("Bash", run, True, {"command": "git commit -m x && git push origin main"}),
        ("Bash", attended, False, {"command": "git commit -m x && git push origin HEAD:main"}),
        ("Bash", attended, False, {"command": "git push origin HEAD:main"}),   # Ryan's Mac
    ]
    fails = []
    clean = tempfile.mkdtemp()   # a checkout with no D-NEW rows, so the cases do not depend on this repo's register
    dirty = tempfile.mkdtemp(); os.makedirs(os.path.join(dirty, "data"))
    open(os.path.join(dirty, "data", "decisions.csv"), "w").write("id,topic\nD-NEW-x,t\n")
    fails += [] if decide({"tool_name": "Bash", "tool_input": {"command": "git push origin HEAD:main"}, "cwd": dirty}, trunk, g)[0] else ["trunk push with a D-NEW row was allowed"]
    for case in cases:
        name, env, want = case[:3]
        got, _ = decide({"tool_name": name, "tool_input": case[3] if len(case) > 3 else {}, "cwd": clean}, env, g)
        if got != want:
            fails.append(f"{name}: blocked={got}, expected {want}")
    # ceiling: a fake session over the limit, recognised by env or by the cloud prompt
    limit = int(g["token_ceiling"]["fresh_tokens"])
    mark = g["token_ceiling"]["applies_when"]["first_prompt_contains"][0]
    with tempfile.TemporaryDirectory() as d:
        def fake(fname, prompt, tokens):
            p = os.path.join(d, fname)
            with open(p, "w") as f:
                f.write(json.dumps({"type": "user", "message": {"role": "user", "content": prompt}}) + "\n")
                f.write(json.dumps({"type": "assistant", "message": {"id": "m1", "model": "x", "usage": {"input_tokens": 0, "cache_creation_input_tokens": tokens, "cache_read_input_tokens": 9, "output_tokens": 0}}}) + "\n")
                f.write(json.dumps({"type": "assistant", "message": {"id": "m1", "model": "x", "usage": {"input_tokens": 0, "cache_creation_input_tokens": tokens, "cache_read_input_tokens": 9, "output_tokens": 0}}}) + "\n")
            return p
        over_run = fake("a.jsonl", f"You are starting the ... {mark} ...", limit)
        over_chat = fake("b.jsonl", "Can you check something for me?", limit)
        under_run = fake("c.jsonl", f"... {mark} ...", limit // 2 + 1)   # counted once despite the repeated line
        for name, tr, env, want in [
            ("Agent", over_run, attended, True),     # cloud prompt recognised
            ("Workflow", over_run, attended, True),
            ("Agent", over_chat, unatt, True),       # unattended by env
            ("Agent", over_chat, attended, False),   # Ryan's own session: never capped
            ("Agent", under_run, attended, False),
            ("Read", over_run, attended, False),     # only spawning is capped
        ]:
            got, _ = decide({"tool_name": name, "transcript_path": tr}, env, g)
            if got != want:
                fails.append(f"ceiling {name} {os.path.basename(tr)}: blocked={got}, expected {want}")
    # cap: per_day allowed calls a day, the next one blocked (a temporary ledger)
    with tempfile.TemporaryDirectory() as d:
        g2 = json.loads(json.dumps(g)); g2["capped"]["Elementix"]["ledger"] = os.path.join(d, "led.csv")
        g2["capped"]["Elementix"]["per_day"] = 3   # a numbered cap still blocks the call after it
        res = [decide({"tool_name": "mcp__Elementrix__submit_contact_enrichment", "tool_input": {"x": i}}, attended, g2)[0] for i in range(4)]
        if res != [False] * 3 + [True]:
            fails.append(f"cap: got {res}")
        # no daily cap (per_day null; Ryan, 2026-12-21): nothing is blocked and every call is on the ledger
        g3 = json.loads(json.dumps(g2)); g3["capped"]["Elementix"]["per_day"] = None; g3["capped"]["Elementix"]["ledger"] = os.path.join(d, "led3.csv")
        res = [decide({"tool_name": "mcp__Elementrix__submit_contact_enrichment", "tool_input": {"x": i}}, attended, g3)[0] for i in range(40)]
        rows_ = sum(1 for _ in open(os.path.join(d, "led3.csv"), encoding="utf-8")) - 1
        if any(res) or rows_ != 40:
            fails.append(f"no cap: blocked {sum(res)} of 40, ledger rows {rows_}")
    # publish gate (Ryan, 2026-12-15): a planted run folder; fresh build passes, each stale or edited case is refused
    with tempfile.TemporaryDirectory() as d:
        import hashlib
        run = os.path.join(d, "runs", "2026-12-15"); os.makedirs(os.path.join(run, "launch"))
        app = os.path.join(run, "launch", "app.html"); open(app, "w").write("<p>built</p>")
        sha_ = hashlib.sha256(open(app, "rb").read()).hexdigest()
        pg = g["publish_gate"]; now = datetime.datetime(2026, 12, 15, 16, 0, tzinfo=datetime.timezone.utc)   # 11:00 AM ET
        def plant(at, ack=None, status="ok", sha=sha_):
            json.dump({"outputs": {"app.html": sha}, **({"d021_ack": ack} if ack else {})}, open(os.path.join(run, "launch", "build.json"), "w"))
            json.dump({"sources": {"hubspot": {"status": status, "at": at, "headline": "x"}}}, open(os.path.join(run, "data-health.json"), "w"))
        pub = {"file_path": app, "url": "https://claude.ai/artifact/1MxkQPm8jLbTLzwjgRJqPz"}
        for label, setup, ti, want in [
            ("fresh 90 min", ("2026-12-15T14:30:00Z",), pub, False),
            ("5:45 AM pull at 11:00", ("2026-12-15T10:45:00Z",), pub, True),
            ("thread's own ack", ("2026-12-15T10:45:00Z", {"reason": "layout only"}), pub, True),
            ("Ryan's words", ("2026-12-15T10:45:00Z", {"reason": "layout only", "ryan_yes": "yes publish it"}), pub, False),
            ("hand-edited", ("2026-12-15T14:30:00Z", None, "ok", "0" * 64), pub, True),
            ("edits in the call", ("2026-12-15T14:30:00Z",), {**pub, "edits": [{"old_str": "a", "new_str": "b"}]}, True),
            ("other file to the app URL", ("2026-12-15T14:30:00Z",), {"file_path": os.path.join(d, "x.html"), "url": pub["url"]}, True),
            ("another artifact", ("2026-12-15T10:45:00Z",), {"file_path": os.path.join(d, "x.html")}, False),
            ("a read", ("2026-12-15T10:45:00Z",), {"action": "read", "url": pub["url"]}, False),
        ]:
            plant(*setup)
            got = publish_gate(ti, pg, now)[0]
            if got != want:
                fails.append(f"publish gate, {label}: blocked={got}, expected {want}")
        plant("2026-12-15T14:30:00Z")   # Ryan, 2026-12-16: a held app is refused even on a fresh build
        _bj = os.path.join(run, "launch", "build.json"); _b = json.load(open(_bj)); _b["hold"] = {"reps": "outside edit"}; json.dump(_b, open(_bj, "w"))
        if not publish_gate(pub, pg, now)[0]:
            fails.append("publish gate, held app: not refused")
    print(f"tool_guard self-test: {len(cases) + 17 - len(fails)} of {len(cases) + 17} passed")
    for f in fails:
        print("  FAIL", f)
    return 1 if fails else 0


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    sys.exit(check() if arg == "--check" else test() if arg == "--test" else hook())
