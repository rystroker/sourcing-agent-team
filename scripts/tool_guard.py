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


def decide(event, env, g):
    """(block, reason) for one PreToolUse event."""
    name = event.get("tool_name") or ""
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
            owner_only = bool(upd) and all(str(o.get("objectType", "")).lower() in ("companies", "company", "0-2")
                                           and set((o.get("properties") or {})) == {"hubspot_owner_id"}
                                           and not o.get("associations") for o in upd)
            # Ryan, 2026-12-11: the system completes sequence tasks (status -> COMPLETED, nothing else on the task)
            task_types = {"tasks", "task", "0-27"}
            task_done = bool(upd) and all(str(o.get("objectType", "")).lower() in task_types
                                          and (o.get("properties") or {}) == {"hs_task_status": "COMPLETED"}
                                          and not o.get("associations") for o in upd)
            if upd and not (owner_only or task_done):
                bad = bad + ["an update other than a company owner or completing a task"]
            if bad or ("create" not in blob and not (owner_only or task_done)) or (types - allowed - {"create", "createoperation", "create_objects"} - (task_types if task_done else set())):
                return True, (f"Blocked by the team's guardrails ({system}): {spec.get('rule', '')} "
                              f"Only creating company, contact and lead records, a company owner change or completing a task is allowed (found: {bad or sorted(types - allowed) or 'no create'}). "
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
            if used >= int(spec.get("per_day", 0)):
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
    hooked = any("tool_guard.py" in h.get("command", "") and all(t in m.get("matcher", "") for t in ("mcp__", "Agent"))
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
        ("mcp__HubSpot__manage_crm_objects", attended, True, {"updateRequest": {"objects": [{"objectType": "contacts", "objectId": 5, "properties": {"hubspot_owner_id": "2"}}]}}),
        ("mcp__HubSpot__manage_crm_objects", attended, True, {"updateRequest": {"objects": [{"objectType": "deals", "objectId": 5, "properties": {"hubspot_owner_id": "2"}}]}}),
        ("mcp__HubSpot__manage_crm_objects", attended, True, {"createRequest": {"objects": [{"objectType": "deals", "properties": {"dealname": "X"}}]}}),
        # Ryan, 2026-12-11 ("yes, allow Lead creation"): a Lead create passes; a Lead update or delete never does
        ("mcp__HubSpot__manage_crm_objects", attended, False, {"confirmationStatus": "CONFIRMED", "createRequest": {"objects": [{"objectType": "leads", "properties": {"hs_lead_name": "X", "signal_id": "AO-1"}, "associations": [{"targetObjectId": 5, "targetObjectType": "COMPANY"}]}]}}),
        ("mcp__HubSpot__manage_crm_objects", attended, True, {"updateRequest": {"objects": [{"objectType": "leads", "objectId": 5, "properties": {"hs_pipeline_stage": "x"}}]}}),
        ("mcp__HubSpot__manage_crm_objects", attended, False, {"createRequest": {"objects": [{"objectType": "LEAD", "properties": {"hs_lead_name": "X"}, "associations": [{"targetObjectId": 5, "targetObjectType": "CONTACT"}]}]}}),   # Ryan, 2026-12-11: lead creates
        ("mcp__HubSpot__manage_crm_objects", attended, True, {"updateRequest": {"objects": [{"objectType": "LEAD", "objectId": 5, "properties": {"hs_lead_name": "Y"}}]}}),   # a lead is created, never updated
        ("mcp__HubSpot__manage_crm_objects", attended, False, {"updateRequest": {"objects": [{"objectType": "tasks", "objectId": 5, "properties": {"hs_task_status": "COMPLETED"}}]}}),   # Ryan, 2026-12-11: complete a sequence task
        ("mcp__HubSpot__manage_crm_objects", attended, True, {"updateRequest": {"objects": [{"objectType": "tasks", "objectId": 5, "properties": {"hs_task_status": "COMPLETED", "hs_task_subject": "X"}}]}}),
        ("mcp__HubSpot__manage_crm_objects", attended, True, {"updateRequest": {"objects": [{"objectType": "tasks", "objectId": 5, "properties": {"hs_task_status": "NOT_STARTED"}}]}}),
        ("mcp__HubSpot__manage_crm_objects", attended, True, {"updateRequest": {"objects": [{"objectType": "tasks", "objectId": 5, "properties": {"hs_task_status": "COMPLETED"}}]}, "createRequest": {"objects": [{"objectType": "deals", "properties": {"dealname": "X"}}]}}),
        ("mcp__HubSpot__manage_crm_objects", attended, True, {"createRequest": {"objects": [{"objectType": "tasks", "properties": {"hs_task_subject": "X"}}]}}),
        ("Bash", unatt, False),
    ]
    fails = []
    for case in cases:
        name, env, want = case[:3]
        got, _ = decide({"tool_name": name, "tool_input": case[3] if len(case) > 3 else {}}, env, g)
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
        n_ = int(g2["capped"]["Elementix"]["per_day"])
        res = [decide({"tool_name": "mcp__Elementrix__submit_contact_enrichment", "tool_input": {"x": i}}, attended, g2)[0] for i in range(n_ + 1)]
        if res != [False] * n_ + [True]:
            fails.append(f"cap: got {res}")
    print(f"tool_guard self-test: {len(cases) + 7 - len(fails)} of {len(cases) + 7} passed")
    for f in fails:
        print("  FAIL", f)
    return 1 if fails else 0


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    sys.exit(check() if arg == "--check" else test() if arg == "--test" else hook())
