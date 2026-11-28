#!/usr/bin/env python3
"""Typed decisions through TypeSafe's Jev (System One) API, with caching, gating and logging.

One decision = one Choice question over one state. The menu of answers lives in this file;
the gating threshold and the mode (live / shadow) per kind live in rules/decisions.json.
Nothing is parsed from prose.

Usage (always `python3 -I`):
  python3 -I lib/jev_decide.py --doctor [--date YYYY-MM-DD]     # step zero of every run; writes runs/<date>/jev-doctor.json
  python3 -I lib/jev_decide.py --kind loan_screen --key "S-48201-0417|Example Homes" --state-json state.json
  python3 -I lib/jev_decide.py --batch decisions.jsonl --agent skip-tracing   # one {"kind","key","state"} per line
  python3 -I lib/jev_decide.py --kind hook_choice --key k --state-json s.json --print-request   # no call

Env: TYPESAFE_API_KEY (required for live calls), TYPESAFE_MODEL (default jev-latest),
TYPESAFE_BASE_URL (default https://api.typesafe.ai/v1/systemone).
Without a key, or when the API refuses the key, every call is a DRY RUN: choice "unsure",
gated "escalate", so pipelines degrade to the "needs a person" table instead of guessing.
A batch never aborts on an API error; the error is the row's evidence.

Output per decision (JSON): kind, key, choice, p_choice, jev_confidence, probabilities,
gated ("auto" | "escalate"), mode ("live" | "shadow"), act (true only when live and auto),
threshold, model, input_tokens, cached, dry_run, evidence.
A batch ends with one summary line on stderr (the "Decisions" line agents paste into
their output): decided, cached, auto, escalated, shadow, dry-run, input tokens.
Decisions are logged per kind to runs/<date>/decisions-<kind>.csv with one write per row,
so parallel agents never interleave; scripts/merge_decisions.py joins them.
"""
import argparse, csv, datetime, hashlib, io, json, os, sys, time, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE_PATH = os.path.join(ROOT, "data", "decisions-cache.json")
DEFAULT_URL = "https://api.typesafe.ai/v1/systemone"

RULES_PATH = os.path.join(ROOT, "rules", "decisions.json")

# Fallback only: the thresholds and modes that count are in rules/decisions.json.
# A drop is the costly error, so dropping needs the higher bar (reference/decisions.md).
FALLBACK_RULES = {
    "hubspot_match": {"threshold": 0.80, "mode": "live"},
    "loan_screen": {"threshold": 0.85, "mode": "live"},
    "contact_role": {"threshold": 0.75, "mode": "shadow"},
    "source_independence": {"threshold": 0.75, "mode": "shadow"},
    "hook_choice": {"threshold": 0.90, "mode": "shadow"},
    "refute": {"threshold": 0.70, "mode": "shadow"},
}


def load_rules():
    """Per-kind threshold and mode from rules/decisions.json; FALLBACK_RULES if it is missing."""
    try:
        with open(RULES_PATH, encoding="utf-8") as f:
            kinds = json.load(f)["kinds"]
    except (OSError, ValueError, KeyError):
        return dict(FALLBACK_RULES)
    out = dict(FALLBACK_RULES)
    for k, v in kinds.items():
        out[k] = {"threshold": float(v.get("threshold", out.get(k, {}).get("threshold", 0.8))),
                  "mode": v.get("mode", "shadow"), **{kk: vv for kk, vv in v.items() if kk not in ("threshold", "mode")}}
    return out


def rule_for(kind):
    r = load_rules().get(kind)
    if not r:
        raise ValueError(f"no rule for decision kind {kind!r} in rules/decisions.json")
    if r["mode"] not in ("live", "shadow"):
        raise ValueError(f"rules/decisions.json: mode for {kind!r} must be live or shadow, not {r['mode']!r}")
    return r

# The question and the menu for each decision kind. Option descriptions are what Jev reads.
QUESTIONS = {
    "hubspot_match": {
        "instructions": "Is the HubSpot company in `candidate` the same home builder as the sheet builder in `builder`? Compare name, parent brand, entity names, city/metro and domain.",
        "criteria": {
            "match": "Same business: names agree after suffixes and parent roll-ups, and location or domain agrees or is absent.",
            "no_match": "A different business: names or locations disagree beyond spelling.",
            "unsure": "Names are similar but a key fact is missing or conflicting.",
        },
    },
    "loan_screen": {
        "instructions": ("Do the recorded mortgages in `mortgages` show that THIS project (`project`) already has its loan? "
            "Only a mortgage recorded on or after `entered_stage_on` against this entity, a related entity, this parcel, "
            "or a property inside the site box (`in_site_box` or `on_project_street`) counts. "
            "If `site_check_method` is `none`, the site itself was not checked: do not choose `not_financed` with high probability. "
            "A deed out of the site to another party after `entered_stage_on` with `financed: true` means the loan may sit with the buyer: choose `unsure`, not `not_financed`. "
            "`bank_facilities` alone (no site-level tie) is `unsure`. Mortgage data is used for this and nothing else."),
        "criteria": {
            "financed": "Open construction loans (per-house or construction bundles) on or after entered_stage_on, on this project's lots, cover three quarters or more of the lots.",
            "not_financed": "No open construction loan covers three quarters of the lots; lot, land, A&D or tract loans and bank lines do NOT count as financed (Ryan, 2026-11-28).",
            "cannot_screen": "The county has no mortgage records (for example Wake) or the rows are unusable.",
            "unsure": "A mortgage might be this project's but the property or date cannot be tied to it.",
        },
    },
    "contact_role": {
        "instructions": "What is this person's role at the builder, from `person` (name, title, source records) and `entities`?",
        "criteria": {
            "principal": "Owner, founder, president, CEO, managing member, or the signer on the builder's deeds and mortgages.",
            "finance": "CFO, controller, finance or capital markets lead, or whoever the records show handling loans.",
            "other": "Any other role (sales, construction, admin, agent).",
            "unsure": "Title and records do not say.",
        },
    },
    "source_independence": {
        "instructions": ("Are the sources in `sources` independent of each other for the contact detail of kind `detail_kind`? "
            "Each source is named with where it came from and its date; the detail itself is not shown. "
            "Two sources are NOT independent when one copies or republishes the other (a company website and a directory "
            "that scrapes it, a LinkedIn profile and a data vendor built from LinkedIn, two pages of the same site). "
            "A recorded county document, a Secretary of State filing, the builder's own site, a HubSpot reply from the "
            "person and a trade directory are different origins."),
        "criteria": {
            "independent": "At least two of the sources have different origins; neither is derived from the other.",
            "not_independent": "Every source traces back to one origin, so they count as one source.",
            "unsure": "The origins cannot be told apart from what is given.",
        },
    },
    "hook_choice": {
        "instructions": ("Which opener hook fits this Call List row (`row`: type, stage, entered_stage_on, homes_permitted, "
            "section)? Code already handles the plain cases; this row is ambiguous (homes permitted, stage unverified, "
            "or no matching type), so answer from the row's own facts and prefer `none` when they conflict."),
        "criteria": {
            "finished_lots": "The plat is recorded and no homes have started: the builder needs a construction loan now.",
            "land_development": "A plan is filed and roads/utilities are next: the builder needs a loan soon.",
            "none": "Neither applies; use a neutral opener.",
        },
    },
    "refute": {
        "instructions": "Does `finding` (an external source) refute or support `suggestion`? Default to refuted when the finding is off-topic or weak.",
        "criteria": {
            "refuted": "The finding contradicts the suggestion or its evidence, or does not support it.",
            "supported": "The finding confirms the suggestion with a comparable number or claim.",
            "unsure": "The finding is related but neither confirms nor contradicts.",
        },
    },
}

PII_KEYS = {"phone", "mobile", "office", "email", "cell", "fax"}

# Expected `state` for loan_screen (from the Prioritization session's v2 method, 2026-11-27):
# {"project": {site_code, builder, builder_entity, county, state, type, entered_stage_on, lots, lat, lon},
#  "site_check_method": "bounds" | "address" | "name-search" | "none",
#  "entity": {id, name, match_method}, "related_entities": [names checked],
#  "mortgages": [{recording_date, lender, amount, county, addresses, borrower_names, lat, lon,
#                 distance_deg_from_site, in_site_box, on_project_street}],
#  "deeds_at_site": [{recording_date, grantor, grantee, address, financed}],
#  "bank_facilities": [{recording_date, lender, amount, county}]}


def scrub(obj):
    """Drop contact details before anything leaves the machine. Names of businesses and
    recorded-document facts stay; phone numbers and emails never go to the API."""
    if isinstance(obj, dict):
        return {k: scrub(v) for k, v in obj.items() if k.lower() not in PII_KEYS}
    if isinstance(obj, list):
        return [scrub(v) for v in obj]
    return obj


def input_hash(kind, state):
    return hashlib.sha256(json.dumps({"kind": kind, "state": state}, sort_keys=True).encode()).hexdigest()[:16]


def load_cache():
    try:
        with open(CACHE_PATH) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_cache(cache):
    os.makedirs(os.path.dirname(CACHE_PATH), exist_ok=True)
    tmp = CACHE_PATH + ".tmp"
    with open(tmp, "w") as f:
        json.dump(cache, f, indent=1, sort_keys=True)
    os.replace(tmp, CACHE_PATH)


def build_request(kind, state, model):
    q = QUESTIONS[kind]
    return {
        "model": model,
        "state": scrub(state),
        "questions": {kind: {"type": "choice", "instructions": q["instructions"], "criteria": q["criteria"]}},
    }


def call_api(body, api_key, url, timeout=30, retries=4):
    data = json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, method="POST", headers={
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "User-Agent": "sourcing-agent-team/0.1",
    })
    delay = 1.0
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            body_txt = e.read().decode(errors="replace")[:500]
            if e.code in (429, 529) or e.code >= 500:
                if attempt == retries:
                    raise RuntimeError(f"HTTP {e.code} after {retries} retries: {body_txt}")
                ra = e.headers.get("retry-after")
                time.sleep(float(ra) if ra and ra.replace(".", "", 1).isdigit() else delay)
                delay = min(delay * 2, 20)
                continue
            raise RuntimeError(f"HTTP {e.code}: {body_txt}")
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt == retries:
                raise RuntimeError(f"network error after {retries} retries: {e}")
            time.sleep(delay)
            delay = min(delay * 2, 20)


def _dry(kind, key, threshold, mode, h, why):
    return {"kind": kind, "key": key, "choice": "unsure", "p_choice": 0.0, "jev_confidence": 0.0,
            "probabilities": {}, "gated": "escalate", "mode": mode, "act": False, "threshold": threshold,
            "model": None, "input_tokens": 0, "cached": False, "dry_run": True, "input_hash": h,
            "evidence": f"DRY RUN: {why}; routed to a person"}


def decide(kind, key, state, *, api_key=None, model=None, url=None, date=None, use_cache=True, log=True,
           agent="", fail_soft=True):
    """One typed decision. `act` is True only when the kind is live AND the chosen option clears
    the threshold; in shadow mode the decision is made, cached and logged but never acted on.
    With fail_soft an API error becomes a dry-run row (escalate) instead of an exception."""
    if kind not in QUESTIONS:
        raise ValueError(f"unknown decision kind {kind!r}; known: {sorted(QUESTIONS)}")
    api_key = api_key or os.environ.get("TYPESAFE_API_KEY")
    model = model or os.environ.get("TYPESAFE_MODEL", "jev-latest")
    url = url or os.environ.get("TYPESAFE_BASE_URL", DEFAULT_URL)
    date = date or datetime.date.today().isoformat()
    rule = rule_for(kind)
    threshold, mode = rule["threshold"], rule["mode"]
    clean = scrub(state)
    h = input_hash(kind, clean)
    cache_key = f"{kind}|{key}"

    cache = load_cache() if use_cache else {}
    hit = cache.get(cache_key)
    if hit and hit.get("input_hash") == h and not hit.get("dry_run"):
        out = dict(hit, cached=True)
        # the gate and the mode are re-applied from today's rules, never from the cache
        p = float(out.get("p_choice", 0.0))
        out["threshold"], out["mode"] = threshold, mode
        out["gated"] = "auto" if p >= threshold else "escalate"
    elif not api_key:
        out = _dry(kind, key, threshold, mode, h, "TYPESAFE_API_KEY not set")
    else:
        try:
            resp = call_api(build_request(kind, clean, model), api_key, url)
            ans = resp["answers"][kind]
        except Exception as e:  # auth, network, malformed answer
            if not fail_soft:
                raise
            out = _dry(kind, key, threshold, mode, h, f"Jev call failed ({str(e)[:160]})")
            resp = None
        if resp is not None:
            probs = ans.get("probabilities", {})
            choice = ans.get("choice")
            p = float(probs.get(choice, 0.0))
            out = {"kind": kind, "key": key, "choice": choice, "p_choice": round(p, 4),
                   "jev_confidence": round(float(ans.get("confidence", 0.0)), 4),
                   "probabilities": {k: round(float(v), 4) for k, v in probs.items()},
                   "gated": "auto" if p >= threshold else "escalate", "mode": mode, "threshold": threshold,
                   "model": resp.get("model"), "input_tokens": resp.get("usage", {}).get("input_tokens", 0),
                   "cached": False, "dry_run": False, "input_hash": h,
                   "evidence": f"Jev {resp.get('model')}: {choice} at p={p:.2f} (threshold {threshold})",
                   "decided_on": date}
            if use_cache:
                cache[cache_key] = {k: v for k, v in out.items() if k not in ("cached", "act", "mode")}
                save_cache(cache)
    out["act"] = bool(mode == "live" and out["gated"] == "auto" and not out.get("dry_run"))
    if mode == "shadow" and not out.get("dry_run"):
        out["evidence"] = out["evidence"] + " [shadow: not acted on]"
    out["agent"] = agent
    if log:
        log_row(date, out)
    return out


LOG_COLS = ["kind", "key", "choice", "p_choice", "jev_confidence", "gated", "mode", "act", "threshold",
            "cached", "dry_run", "model", "input_tokens", "agent", "evidence"]


def log_row(date, out, path=None):
    """Append one decision to runs/<date>/decisions-<kind>.csv. Header and row go out in ONE
    write on an append-mode handle, so agents running in parallel cannot interleave fields.
    (A duplicate header can appear if two agents open a brand-new file at the same instant;
    scripts/merge_decisions.py drops repeated headers.)"""
    path = path or os.path.join(ROOT, "runs", date, f"decisions-{out['kind']}.csv")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    new = not os.path.exists(path) or os.path.getsize(path) == 0
    buf = io.StringIO()
    w = csv.writer(buf)
    if new:
        w.writerow(LOG_COLS)
    w.writerow([out.get(c, "") for c in LOG_COLS])
    with open(path, "a", newline="", encoding="utf-8") as f:
        f.write(buf.getvalue())


def doctor(date=None):
    """Connectivity check. With a date, the result is also written to runs/<date>/jev-doctor.json
    so every agent in the run can read it instead of re-pinging."""
    api_key = os.environ.get("TYPESAFE_API_KEY")
    res = {"checked_at": datetime.datetime.now().isoformat(timespec="seconds"),
           "rules": "rules/decisions.json" if os.path.exists(RULES_PATH) else "FALLBACK (rules/decisions.json missing)",
           "modes": {k: v["mode"] for k, v in load_rules().items()}}
    if not api_key:
        res.update(ok=False, error="TYPESAFE_API_KEY is not set in this session")
    elif api_key.strip().upper() in ("APIKEY", "YOUR_KEY", "CHANGEME", "XXX"):
        res.update(ok=False, error="TYPESAFE_API_KEY is a placeholder, not a key")
    else:
        body = {"model": os.environ.get("TYPESAFE_MODEL", "jev-latest"), "state": "ping",
                "questions": {"ok": {"type": "noul", "instructions": "Is the state the word ping?"}}}
        try:
            resp = call_api(body, api_key, os.environ.get("TYPESAFE_BASE_URL", DEFAULT_URL), retries=1)
            res.update(ok=True, model=resp.get("model"), noul=resp["answers"]["ok"].get("noul"), usage=resp.get("usage"))
        except Exception as e:
            res.update(ok=False, error=str(e))
    if date:
        p = os.path.join(ROOT, "runs", date, "jev-doctor.json")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=1)
        res["written"] = os.path.relpath(p, ROOT)
    return res


def summary(outs):
    """The one-line 'Decisions' count an agent pastes into its output."""
    n = len(outs)
    c = lambda f: sum(1 for o in outs if f(o))
    return (f"Decisions: {n} made ({c(lambda o: o['cached'])} cached), "
            f"{c(lambda o: o['gated'] == 'auto')} auto, {c(lambda o: o['gated'] == 'escalate')} escalated, "
            f"{c(lambda o: o['mode'] == 'shadow')} shadow (not acted on), "
            f"{c(lambda o: o['dry_run'])} dry-run, "
            f"{sum(int(o.get('input_tokens') or 0) for o in outs)} Jev input tokens")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--doctor", action="store_true")
    ap.add_argument("--kind", choices=sorted(QUESTIONS))
    ap.add_argument("--key", help="cache key, e.g. 'site_code|builder'")
    ap.add_argument("--state-json", help="path to a JSON file with the decision's input state")
    ap.add_argument("--batch", help="JSONL file, one {kind,key,state} per line")
    ap.add_argument("--date", help="run date YYYY-MM-DD (default today)")
    ap.add_argument("--agent", default="", help="which agent is asking (logged beside each decision)")
    ap.add_argument("--no-cache", action="store_true")
    ap.add_argument("--no-log", action="store_true")
    ap.add_argument("--fail-hard", action="store_true", help="raise on an API error instead of logging a dry-run row")
    ap.add_argument("--print-request", action="store_true", help="print the request body and exit without calling")
    a = ap.parse_args()

    if a.doctor:
        res = doctor(a.date)
        print(json.dumps(res, indent=1))
        sys.exit(0 if res.get("ok") else 2)
    jobs = []
    if a.batch:
        with open(a.batch) as f:
            jobs = [json.loads(l) for l in f if l.strip()]
    elif a.kind and a.key and a.state_json:
        with open(a.state_json) as f:
            jobs = [{"kind": a.kind, "key": a.key, "state": json.load(f)}]
    else:
        ap.error("give --doctor, --batch, or --kind + --key + --state-json")
    if a.print_request:
        for j in jobs:
            print(json.dumps(build_request(j["kind"], j["state"], os.environ.get("TYPESAFE_MODEL", "jev-latest")), indent=1))
        return
    outs = []
    for j in jobs:
        out = decide(j["kind"], j["key"], j["state"], date=a.date, use_cache=not a.no_cache, log=not a.no_log,
                     agent=a.agent, fail_soft=not a.fail_hard)
        outs.append(out)
        print(json.dumps(out))
    print(summary(outs), file=sys.stderr)


if __name__ == "__main__":
    main()
