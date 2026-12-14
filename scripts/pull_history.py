#!/usr/bin/env python3 -I
"""Daily HubSpot history pull for the call sheets (Ryan, 2026-12-02: "yes add the daily history pull").

The call sheets' History row, the "days since last connection" chip and the shared page's morning fallback for "Mark
called" read runs/<date>/builder-history.csv. This keeps it current every morning, in two steps around the Strategist's
HubSpot reads (read-only; no script calls HubSpot itself, the connector does):

  1. python3 -I scripts/pull_history.py --plan --date <today>
     Reads today's rough-state.json, maps each Rough builder to its HubSpot company, and writes
     runs/<today>/raw/history/plan.json with three SQL queries (emails, calls, meetings): companies already pulled get
     only activity since the last pull; builders new to a Rough get their whole history. Prints the queries.
  2. The Strategist runs each query with the HubSpot connector's query_crm_data (verbosityLevel LOW) and saves the
     "Dataset TSV" block of each result, header line included, verbatim to runs/<today>/raw/history/<name>.tsv
     (emails.tsv, calls.tsv, meetings.tsv). An empty result is saved as the header line only.
  3. python3 -I scripts/pull_history.py --build --date <today>
     Merges the newest earlier builder-history.csv with today's rows (no duplicate ids) into runs/<today>/builder-history.csv
     and writes plan.json's "pulled" list, so tomorrow pulls only what is new.
If step 2 cannot run (connector down), --build still writes today's file from the newest earlier one and says so:
the sheets then show yesterday's history, never an empty one. Stdlib only."""
import argparse, csv, datetime as dt, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COLS = ["builder", "company_id", "date", "kind", "direction", "who", "what", "outcome", "id"]
# hs_call_disposition ids (reference/hubspot.md; the rest read from the 2026-12-02 pull)
DISP = {"f240bbac-87c9-4f6e-bf70-924b57d47db7": "Connected", "734d1a5e-3aee-47cf-97fc-d5abbaafb056": "Verified Contact",
        "b2cf5968-551e-4856-9783-52b3da59a7d0": "Left voicemail", "73a0d17f-1163-4015-bdd5-ec830791da20": "No answer",
        "96643d3f-e3ca-4ffb-803f-adbbfe5731fb": "Texted", "04cf9847-df73-4de3-9ba0-5162918c2ed2": "Voice message confirmed",
        "17b47fee-58de-441e-a44c-c6300d46f273": "Wrong number", "a4c4c377-d246-4b32-a13b-75a56a4cd0ff": "Left live message",
        # HubSpot's other standard outcomes (read 2026-12-14; Mike logged a "Busy" call on SHAIL): touches, never connected
        "9d9162e7-6cf3-4944-bf63-4dff82258764": "Busy", "a6e08046-02cf-4fff-9dbe-a1c93c8a2b68": "Number not in service"}
SQL = {
    "emails": "SELECT hs_object_id, hs_timestamp, hs_email_direction, hs_email_subject, hubspot_owner_id, COMPANY.hs_object_id FROM EMAIL WHERE COMPANY.hs_object_id IN ({ids}){since} ORDER BY hs_timestamp DESC LIMIT 1000",
    "calls": "SELECT hs_object_id, hs_timestamp, hs_call_direction, hs_call_title, hubspot_owner_id, hs_call_disposition, COMPANY.hs_object_id FROM CALL WHERE COMPANY.hs_object_id IN ({ids}){since} ORDER BY hs_timestamp DESC LIMIT 1000",
    "meetings": "SELECT hs_object_id, hs_timestamp, hs_meeting_title, hubspot_owner_id, hs_meeting_outcome, COMPANY.hs_object_id FROM MEETING WHERE COMPANY.hs_object_id IN ({ids}){since} ORDER BY hs_timestamp DESC LIMIT 1000",
}


def rd(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def earlier(name, date):
    """Newest runs/<d>/<name> with d before date."""
    c = [p for p in sorted(glob.glob(os.path.join(ROOT, "runs", "*", name))) if os.path.basename(os.path.dirname(p)) < date]
    if not c:   # plan.json lives one level deeper
        c = [p for p in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "raw", "history", name)))
             if p.split(os.sep)[-4] < date]
    return c[-1] if c else None


def board_ids():
    """HubSpot company id per sheet builder, from the board cards the call sheets read."""
    out = {}
    for p in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "launch", "allocation.html"))):
        s = open(p, encoding="utf-8").read()
        i = s.find("const D=")
        if i < 0:
            continue
        for c in json.JSONDecoder().raw_decode(s[i + 8:])[0]:
            m = re.search(r"/company/(\d+)", c.get("hs") or "")
            if m:
                out[c["sheet_builder"]] = m.group(1)
    return out


def plan(date):
    sys.path.insert(0, os.path.join(ROOT, "scripts")); import facts as _RF   # the Rough through facts.py (step 6)
    st = _RF.rough_state(date)
    if st is None:
        raise SystemExit(f"no Rough view for {date} (runs/{date}/rough-state.json): run rough.py first")
    builders = sorted({sl["builder"] for r in st.get("reps", {}).values() for sl in r.get("slots", []) if sl.get("builder")})
    ids = board_ids()
    prev_hist = earlier("builder-history.csv", date)
    for h in (rd(prev_hist) if prev_hist else []):
        if h.get("company_id"):
            ids.setdefault(h["builder"], h["company_id"])
    prev_plan = earlier("plan.json", date)
    pulled = set(json.load(open(prev_plan, encoding="utf-8")).get("pulled", [])) if prev_plan else set()
    if not prev_plan:   # bootstrap: the 2026-12-02 hand pull covered every builder then in a Rough
        bst = _RF.rough_state("2026-12-02")
        if bst and date > "2026-12-02":
            pulled = {sl["builder"] for r in bst["reps"].values() for sl in r["slots"] if sl.get("builder")}
    since = (dt.date.fromisoformat(os.path.basename(os.path.dirname(prev_hist))) - dt.timedelta(days=3)).isoformat() if prev_hist else ""
    inc = [ids[b] for b in builders if b in ids and b in pulled]
    full = [ids[b] for b in builders if b in ids and b not in pulled]
    missing = [b for b in builders if b not in ids]
    q = {}
    for kind, tpl in SQL.items():
        if inc:
            q[kind + "-new"] = tpl.format(ids=",".join(f"'{i}'" for i in inc), since=f" AND hs_timestamp >= '{since}'" if since else "")
        if full:
            q[kind + "-full"] = tpl.format(ids=",".join(f"'{i}'" for i in full), since="")
    out = {"date": date, "since": since, "builders": {b: ids.get(b, "") for b in builders}, "incremental": inc, "full": full,
           "no_hubspot_company": missing, "queries": q, "previous_history": os.path.relpath(prev_hist, ROOT) if prev_hist else ""}
    d = os.path.join(ROOT, "runs", date, "raw", "history")
    os.makedirs(d, exist_ok=True)
    json.dump(out, open(os.path.join(d, "plan.json"), "w", encoding="utf-8"), indent=1)
    print(f"{len(builders)} Rough builders: {len(inc)} since {since or '-'}, {len(full)} full history, {len(missing)} with no HubSpot company"
          + (f" ({', '.join(missing)})" if missing else ""))
    for name, s in q.items():
        print(f"\n[{name}] save the Dataset TSV to runs/{date}/raw/history/{name}.tsv\n{s}")


def owner(v):
    m = re.match(r"(.*?)\s*\((\d+)\)\s*$", v or "")
    return m.group(1).strip() if m else ("" if (v or "").strip() in ("", "Unassigned") else v.strip())


def code(v):
    m = re.search(r"\(([A-Z_]+)\)\s*$", v or "")
    return m.group(1) if m else (v or "").strip()


def parse(path, kind, co2b):
    rows = []
    if not os.path.exists(path):
        return rows
    lines = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip()]
    if not lines:
        return rows
    hdr = lines[0].split("\t")
    col = lambda name: next((i for i, h in enumerate(hdr) if f"[{name}]" in h), None)
    i_id, i_ts, i_own = 0, col("hs_timestamp"), col("hubspot_owner_id")
    i_co = len(hdr) - 1   # COMPANY.hs_object_id is the last column
    for l in lines[1:]:
        p = l.split("\t")
        if len(p) < len(hdr):
            continue
        b = co2b.get(p[i_co].strip())
        if not b:
            continue
        r = {"builder": b, "company_id": p[i_co].strip(), "date": p[i_ts][:10], "kind": kind, "who": owner(p[i_own]), "id": p[i_id].strip()}
        if kind == "email":
            r.update(direction="in" if code(p[col("hs_email_direction")]) == "INCOMING_EMAIL" else "out", what=p[col("hs_email_subject")], outcome="")
        elif kind == "call":
            d = code(p[col("hs_call_direction")])
            r.update(direction="in" if d == "INBOUND" else "out", what=p[col("hs_call_title")], outcome=DISP.get(p[col("hs_call_disposition")].strip(), p[col("hs_call_disposition")].strip()))
        else:
            o = code(p[col("hs_meeting_outcome")])
            r.update(direction="", what=p[col("hs_meeting_title")] if p[col("hs_meeting_title")] != "Unassigned" else "(no title)",
                     outcome={"COMPLETED": "Completed", "SCHEDULED": "Scheduled", "NO_SHOW": "No show", "CANCELED": "Canceled", "RESCHEDULED": "Rescheduled"}.get(o, ""))
        rows.append(r)
    return rows


def build(date):
    d = os.path.join(ROOT, "runs", date, "raw", "history")
    pl = json.load(open(os.path.join(d, "plan.json"), encoding="utf-8"))
    co2b = {v: k for k, v in pl["builders"].items() if v}
    prev = rd(os.path.join(ROOT, pl["previous_history"])) if pl.get("previous_history") else []
    # Ryan, 2026-12-11 (JSJ Builders flip-flopped into Ben's Rough): a builder that left the Rough mid-day is no longer
    # read, so its rows from today's earlier pull are carried too, never dropped
    _today = os.path.join(ROOT, "runs", date, "builder-history.csv")
    prev = (rd(_today) if os.path.exists(_today) else []) + prev
    new, read = [], []
    for name in pl["queries"]:
        p = os.path.join(d, name + ".tsv")
        if os.path.exists(p):
            read.append(name)
            new += parse(p, {"emails": "email", "calls": "call", "meetings": "meeting"}[name.split("-")[0]], co2b)
    missing = [n for n in pl["queries"] if n not in read]
    seen, out = set(), []
    for r in new + prev:   # today's copy of a record wins
        k = (r["builder"], r["id"])
        if k in seen:
            continue
        seen.add(k); out.append({c: r.get(c, "") for c in COLS})
    out.sort(key=lambda r: (r["builder"], r["date"]), reverse=True)
    with open(os.path.join(ROOT, "runs", date, "builder-history.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(out)
    pp = earlier("plan.json", date)
    pulled = set(json.load(open(pp, encoding="utf-8")).get("pulled", [])) if pp else set()
    for b, i in pl["builders"].items():
        if i in pl["incremental"] or (i in pl["full"] and not [m for m in missing if m.endswith("-full")]):
            pulled.add(b)
    pulled = sorted(pulled)
    pl["pulled"], pl["read"], pl["not_read"], pl["new_rows"] = pulled, read, missing, len(new)
    json.dump(pl, open(os.path.join(d, "plan.json"), "w", encoding="utf-8"), indent=1)
    msg = f"builder-history.csv: {len(out)} rows ({len(new)} read today from {len(read)} of {len(pl['queries'])} queries; rest from {pl.get('previous_history') or 'nothing'})"
    print(msg)
    if missing:
        print("NOT PULLED TODAY: " + ", ".join(missing) + " (history on the sheets is from the previous pull)")
        return 1
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--plan", action="store_true"); g.add_argument("--build", action="store_true")
    a = ap.parse_args()
    if a.plan:
        plan(a.date)
    else:
        sys.exit(build(a.date))
