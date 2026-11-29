#!/usr/bin/env python3 -I
"""Meter: tokens one Claude Code session spent, the main session plus every subagent. No model.

    python3 -I scripts/session_usage.py                      # this session (CLAUDE_CODE_SESSION_ID), a table
    python3 -I scripts/session_usage.py --json
    python3 -I scripts/session_usage.py --transcript <~/.claude/projects/<project>/<session>.jsonl>

Why: the Strategist (the main session in the cloud run) was "not metered", so the biggest cost of
the morning was invisible and no token ceiling could be set from data (harness-paper check,
2026-11-29). This reads the session's own transcript files, where every API reply carries its usage.

"fresh" = input + cache-creation + output tokens; this is what the ceiling in .claude/guardrails.json
counts. Cache reads are shown apart (cheap, and they swamp the count). Each API message is counted
once (a reply is written as several transcript lines that repeat its usage).

The transcript format is internal to Claude Code and can change on any release (Claude Code docs,
"sessions"). When no usage can be read the result says "not metered"; nothing is estimated.
Stdlib only; imported by scripts/tool_guard.py and scripts/strategist_usage.py.
"""
import argparse, collections, glob, json, os, re, sys

FIELDS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")


def projects_root():
    return os.path.join(os.path.expanduser("~"), ".claude", "projects")


def find_transcript(session_id="", cwd=""):
    """Main transcript of a session. Session id from the argument or CLAUDE_CODE_SESSION_ID; else the
    newest transcript of this project folder (right in a cloud container, a guess on a busy Mac)."""
    session_id = session_id or os.environ.get("CLAUDE_CODE_SESSION_ID", "")
    cwd = cwd or os.environ.get("CLAUDE_PROJECT_DIR", "") or os.getcwd()
    proj = os.path.join(projects_root(), re.sub(r"[^A-Za-z0-9]", "-", cwd))
    if session_id:
        p = os.path.join(proj, session_id + ".jsonl")
        if os.path.exists(p):
            return p
        hits = glob.glob(os.path.join(projects_root(), "*", session_id + ".jsonl"))
        return hits[0] if hits else ""
    cands = glob.glob(os.path.join(proj, "*.jsonl"))
    return max(cands, key=os.path.getmtime) if cands else ""


def main_of(path):
    """A subagent's transcript (<session>/subagents/agent-x.jsonl) maps to its session's main file."""
    parts = os.path.normpath(path).split(os.sep)
    if "subagents" in parts:
        i = parts.index("subagents")
        return os.sep.join(parts[: i]) + ".jsonl"
    return path


def _read(path, seen):
    """Usage per model in one transcript file; skips message ids already counted."""
    per_model = collections.defaultdict(collections.Counter)
    try:
        f = open(path, encoding="utf-8")
    except OSError:
        return per_model
    with f:
        for line in f:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("type") != "assistant":
                continue
            m = r.get("message")
            if not isinstance(m, dict) or not isinstance(m.get("usage"), dict):
                continue
            key = m.get("id") or r.get("requestId") or r.get("uuid")
            if key in seen:
                continue
            seen.add(key)
            c = per_model[m.get("model") or "unknown"]
            c["messages"] += 1
            for k in FIELDS:
                v = m["usage"].get(k)
                if isinstance(v, (int, float)):
                    c[k] += int(v)
    return per_model


def first_prompt(path):
    """Text of the session's first user message (used by the ceiling to recognise the cloud run)."""
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if r.get("type") != "user" or r.get("isSidechain"):
                    continue
                c = (r.get("message") or {}).get("content")
                if isinstance(c, str):
                    return c
                if isinstance(c, list):
                    return " ".join(b.get("text", "") for b in c if isinstance(b, dict))
    except OSError:
        pass
    return ""


def meter(transcript):
    """{'transcript', 'rows': [{agent, model, runs, messages, fresh, cache_read, ...}], 'fresh', 'cache_read', 'metered'}"""
    main = main_of(transcript) if transcript else ""
    out = {"transcript": main, "rows": [], "fresh": 0, "cache_read": 0, "metered": False}
    if not main or not os.path.exists(main):
        return out
    seen = set()
    agg = {}
    sub_dir = main[: -len(".jsonl")]
    for sp in sorted(glob.glob(os.path.join(sub_dir, "subagents", "**", "agent-*.jsonl"), recursive=True)):
        meta = {}
        try:
            meta = json.load(open(sp[: -len(".jsonl")] + ".meta.json", encoding="utf-8"))
        except (OSError, ValueError):
            pass
        agent = meta.get("agentType") or "subagent"
        for model, c in _read(sp, seen).items():
            row = agg.setdefault((agent, model), {"agent": agent, "model": model, "runs": set(), **{k: 0 for k in ("messages",) + FIELDS}})
            row["runs"].add(sp)
            for k, v in c.items():
                row[k] += v
    for model, c in _read(main, seen).items():
        row = agg.setdefault(("main session", model), {"agent": "main session", "model": model, "runs": {main}, **{k: 0 for k in ("messages",) + FIELDS}})
        for k, v in c.items():
            row[k] += v
    for row in agg.values():
        row["runs"] = len(row["runs"])
        row["fresh"] = row["input_tokens"] + row["cache_creation_input_tokens"] + row["output_tokens"]
        row["cache_read"] = row["cache_read_input_tokens"]
        out["rows"].append(row)
    out["rows"].sort(key=lambda r: (r["agent"] != "main session", -r["fresh"]))
    out["fresh"] = sum(r["fresh"] for r in out["rows"])
    out["cache_read"] = sum(r["cache_read"] for r in out["rows"])
    out["metered"] = any(r["messages"] for r in out["rows"])
    return out


def table(m):
    if not m["metered"]:
        return ["Session meter: not metered (no transcript usage found" + (f" in {m['transcript']}" if m["transcript"] else "") + ")."]
    L = ["| Agent | Model | Runs | API replies | Fresh tokens | Cache reads |", "|---|---|---|---|---|---|"]
    for r in m["rows"]:
        L.append(f"| {r['agent']} | {r['model']} | {r['runs']} | {r['messages']} | {r['fresh']:,} | {r['cache_read']:,} |")
    L.append(f"| **total** | | | | **{m['fresh']:,}** | {m['cache_read']:,} |")
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--transcript", default="")
    ap.add_argument("--session", default="")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    m = meter(a.transcript or find_transcript(a.session))
    if a.json:
        print(json.dumps(m, indent=1))
    else:
        print("\n".join(table(m)))


if __name__ == "__main__":
    sys.exit(main())
