#!/usr/bin/env python3
"""The filing registry: one row per filing from Keenan's sheet tabs (Lead Ledger chunk 3; Source Repoint chunk 2).

Ryan approved the Source Repoint plan on 2026-12-15 (research/source-repoint/plan-2026-12-15.md) and said "go chunk 2".
SHADOW ONLY for now: everything goes to --out (default runs/<date>/dryruns/repoint/). Today's snapshot files, the funnel
log and the builder registry are never written.

What it reads, per snapshot data/sheet-<d>/ (replayed from 2026-11-27, so first_seen is real):
  Projects & land   projects.csv
  lead tabs         raw/tab-held-leads.json, raw/tab-just-new-project-leads.json (older: raw/held-leads-NN.json,
                    raw/new-leads-NN.json)
  Projects tab      consolidated.csv (the Signal Explorer Projects tab), only in --mode registry
Field names follow data/source-map.json (renamed columns are mapped to the tab's names; phones and emails are carried
through untouched from the lead tabs and never read).

Keys (nothing here changes a builder_id or a Radar lead id):
  filing_id   Projects & land row  S:<site_code>:<hash of builder|project|builder_entity>, land L:<parcel_apn>:<hash>
              lead row             F:<lead_id> (Keenan's own filing record id, pi:/pi_raleigh:/pi_dfw:)
                                   else X:<lead_triage.lid()>, the same id the Radar already uses
              Dallas row, no id    D:<hash of county|project|builder>
  builder_id  scripts/registry.py Registry.resolve(); blank when the name is not registered or no builder is named
  project_id  funnel.py formula: builder_id|site, site = site_code, else lead id, else the filing's own hash id

Verdict per filing per snapshot (received = new + repeat + updated + probable_duplicate + rejected):
  new                 first time this filing_id is seen
  repeat              seen before, no tracked field changed
  updated             a tracked field changed (stage, a dated step, lots, permits, sold, builder)
  probable_duplicate  a lead filing whose parcel or address + builder matches another lead filing under another id,
                      with no "different" verdict in data/registry/filing-dupe-verdicts.csv (pending pairs are listed)
  rejected            nothing to key it on (no lead id, site, parcel, and no project with a county)
A lead on a site that Projects & land already lists is a new filing on that site (the 38 rows of 2026-12-15), not a
duplicate.

Outputs in --out:
  registry/filings.csv        one row per filing: ids, current values, first_seen, last_seen, times_seen, source_ids,
                              field_sources (which tab gave a value the filing's own tab did not have)
  ingest-counts.csv           per snapshot: received and each verdict (the sum is checked)
  ingested-events.csv         the `ingested` events the live run would append (funnel.py columns), only for filings
                              with a registry builder_id; filings without one are counted in ingest-report.md
  dupe-pairs.csv              probable-duplicate pairs waiting for one decision each
  project-crosswalk.csv       lead filings that also carry a site code: old project_id (lead id) -> new (site code)
  emit/projects.csv, emit/builders.csv, emit/raw/tab-held-leads.json, emit/raw/tab-just-new-project-leads.json,
  emit/raw/new-leads-00.json  today's files rebuilt from the registry, in today's columns, for the shadow pipeline
  ingest-report.md            counts, parity, what the Projects tab added

  python3 -I scripts/ingest_filings.py --date 2026-12-15 [--mode registry|sheet] [--out DIR] [--since 2026-11-27]
  python3 -I scripts/ingest_filings.py --test
In --mode sheet the emitted files must equal the snapshot's own (the parity check); --mode registry adds the Projects tab.
"""
import argparse, collections, csv, glob, hashlib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import registry as RG  # noqa: E402  the one builder identity
import source_map as SM  # noqa: E402  date_or_blank, number_or_blank

MAP = os.path.join(ROOT, "data", "source-map.json")
VERDICTS_FILE = os.path.join(ROOT, "data", "registry", "filing-dupe-verdicts.csv")
SINCE = "2026-11-27"
OUTCOMES = ["new", "repeat", "updated", "probable_duplicate", "rejected"]
TRACKED = ["stage", "type", "entered_stage_on", "plan_filed_on", "plan_approved_on", "plat_review_on", "plat_recorded_on",
           "signal_date", "lots", "homes_permitted", "homes_sold", "builder"]
DATE_FIELDS = {"entered_stage_on", "plan_filed_on", "plan_approved_on", "plat_review_on", "plat_recorded_on", "signal_date",
               "first_filed", "latest_signal_on", "data_loaded_on"}
LEAD_TABS = {"held leads": "held", "just new project leads": "new"}
PL = "Projects & land"
CONS = "consolidated"
STEP_DATE = {"Plan in review": "plan_filed_on", "Plan approved": "plan_approved_on", "Plat in review": "plat_review_on",
             "Platted": "plat_recorded_on"}
REG_COLS = ["filing_id", "project_id", "builder_id", "builder", "project", "kind", "origin_tab", "type", "stage", "step",
            "stage_date", "stage_date_basis", "county", "metro", "lots", "site_code", "parcel_apn", "lead_id", "address",
            "first_seen", "last_seen", "times_seen", "source_ids", "field_sources", "conflicts", "last_verdict"]


def norm(s):
    return re.sub(r"\s+", " ", (s or "").strip().lower())


def h(*parts, n=8):
    return hashlib.md5("|".join(norm(p) for p in parts).encode()).hexdigest()[:n]


def lid(l, tab):
    """Exactly lead_triage.lid(): the Radar's id for a lead row (tab is 'new' or 'held'). Checked in --test."""
    k = (l.get("lead_id") or "").strip()
    return k or "x" + hashlib.md5((tab + "|" + l.get("county", "") + "|" + l.get("project", "") + "|" + l.get("builder", "")).encode()).hexdigest()[:10]


# ---------------------------------------------------------------- reading a snapshot
def _csv(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _tab_json(paths):
    """Rows of one lead tab from its get_values parts (the first part carries the header). -> (header, rows)."""
    vals = [r for p in paths for r in json.load(open(p, encoding="utf-8"))]
    if not vals:
        return [], []
    head = vals[0]
    return head, [dict(zip(head, (list(r) + [""] * len(head))[:len(head)])) for r in vals[1:] if any(str(c).strip() for c in r)]


def lead_tab_files(sd):
    """{tab name: [paths]} for the lead tabs in a snapshot, newest naming first."""
    raw = os.path.join(sd, "raw")
    out = {}
    for tab, new, old in (("held leads", "tab-held-leads.json", "held-leads-[0-9][0-9].json"),
                          ("just new project leads", "tab-just-new-project-leads.json", "new-leads-[0-9][0-9].json")):
        p = os.path.join(raw, new)
        ps = [p] if os.path.exists(p) else sorted(glob.glob(os.path.join(raw, old)))
        if ps:
            out[tab] = ps
    return out


def renames(m):
    """Lead-tab column -> Projects-tab column, from the source map's renamed entries."""
    return {c: f["column"] for c, f in m["targets"]["leads"].items() if f["kind"] == "renamed"}


def read_snapshot(sd, mode, m):
    """-> list of source rows: dict of fields (Projects-tab names) plus _tab, _src, _raw (the row as the tab gave it)."""
    rows, rn = [], renames(m)
    p = os.path.join(sd, "projects.csv")
    if os.path.exists(p):
        for r in _csv(p):
            rows.append(dict(r, _tab=PL, _src=os.path.relpath(p, ROOT), _raw=r))
    for tab, ps in lead_tab_files(sd).items():
        head, rs = _tab_json(ps)
        for r in rs:
            x = {rn.get(k, k): v for k, v in r.items()}
            x.setdefault("type", "Lead (filing)")   # the lead tabs have no type column; the Projects tab names it so
            rows.append(dict(x, _tab=tab, _src=os.path.relpath(ps[0], ROOT), _raw=r, _head=head))
    p = os.path.join(sd, "consolidated.csv")
    if mode == "registry" and os.path.exists(p):
        for r in _csv(p):
            rows.append(dict(r, _tab=CONS, _origin=r.get("source_tab", ""), _src=os.path.relpath(p, ROOT), _raw=r))
    return rows


# ---------------------------------------------------------------- keys
def origin(r):
    return r.get("_origin") if r["_tab"] == CONS else r["_tab"]


def filing_id(r):
    """-> (filing_id, kind, site) or (None, 'rejected', '')."""
    o = origin(r)
    if o == PL:
        if r.get("site_code"):
            return f"S:{r['site_code']}:{h(r.get('builder'), r.get('project'), r.get('builder_entity'))}", "project", r["site_code"]
        if r.get("parcel_apn"):
            return f"L:{r['parcel_apn']}:{h(r.get('builder'), r.get('project'), r.get('builder_entity'))}", "land", r["parcel_apn"]
        return None, "rejected", ""
    if (r.get("lead_id") or "").strip():
        k = r["lead_id"].strip()
        return "F:" + k, "lead", k
    if o in LEAD_TABS:
        k = lid({c: r["_raw"].get(c, "") for c in ("lead_id", "county", "project", "builder")}, LEAD_TABS[o])
        return "X:" + k, "lead", k
    if r.get("project") and r.get("county"):
        k = "d" + h(r.get("county"), r.get("project"), r.get("builder"), n=10)
        return "D:" + k, "lead", k
    return None, "rejected", ""


def as_of(r):
    return max([SM.date_or_blank(r.get(c, "")) for c in DATE_FIELDS] + [""])


def target_cols(m):
    """Columns the registry keeps: every column of today's files (Projects-tab names) plus the ids."""
    cols = set(m["targets"]["projects"]) | {f["column"] or c for c, f in m["targets"]["leads"].items()}
    return cols | {"lead_id", "source_tab", "signal_date", "first_filed"}


COLS_KEPT = None


def merge(group):
    """One filing's rows from several tabs -> (fields, field_sources). The filing's own tab first; another tab fills a
    blank; a conflicting non-blank value is taken only from a row with a newer dated step."""
    own = [r for r in group if r["_tab"] != CONS] or group
    base = dict(own[0])
    srcs = {}
    for r in group:
        if r is own[0]:
            continue
        for c, v in r.items():
            if c.startswith("_") or not str(v).strip() or (COLS_KEPT and c not in COLS_KEPT):
                continue
            cur = str(base.get(c, "") or "").strip()
            if (c in DATE_FIELDS or c.endswith("_on")) and not SM.date_or_blank(v):
                continue   # a status word ("not yet", "n/a in county") never fills or replaces a date cell
            if c in ("lots", "acres", "homes_permitted", "homes_sold") and not SM.number_or_blank(v):
                continue   # nor does "not on record" or "n/a (raw land)" fill a number cell
            if c == "source_tab":
                continue
            if not cur:
                base[c] = v
                srcs[c] = r["_tab"] if r["_tab"] != CONS else "Projects tab"
            elif cur != str(v).strip():
                # Two tabs disagree on the same filing. Shadow run 2026-12-15: the Projects tab's plat_recorded_on is
                # the latest plat filed anywhere on the site (Bridgeland 2015 -> 2026-11-12 for every builder there),
                # not this builder's own plat. Keep the old tab's value; list the conflict for Keenan.
                srcs["!" + c] = f"{cur[:40]} vs Projects tab {str(v).strip()[:40]}"
    return base, srcs


def step_of(stage, typ, m):
    e = m["stage_map"].get(stage or "")
    if not e:
        return ""
    if typ == "Project (plan filed)" and e["step"] == "Platted":
        return "Plan approved"
    return e["step"]


def stage_date(f, step):
    d = SM.date_or_blank(f.get("entered_stage_on", ""))
    if d:
        return d, "entered_stage_on"
    c = STEP_DATE.get(step)
    if c and SM.date_or_blank(f.get(c, "")):
        return SM.date_or_blank(f[c]), c
    d = SM.date_or_blank(f.get("signal_date", ""))
    return (d, "signal_date") if d else ("", "")


def tracked(f):
    out = {}
    for c in TRACKED:
        v = f.get(c, "")
        out[c] = SM.date_or_blank(v) if c in DATE_FIELDS else (SM.number_or_blank(v) if c in ("lots", "homes_permitted", "homes_sold") else norm(v))
    return out


def load_verdicts(path=VERDICTS_FILE):
    if not os.path.exists(path):
        return {}
    return {tuple(sorted((r["filing_a"], r["filing_b"]))): r["verdict"] for r in _csv(path)}


# ---------------------------------------------------------------- the replay
def run(date, mode="registry", since=SINCE, out=None):
    global COLS_KEPT
    m = json.load(open(MAP, encoding="utf-8"))
    COLS_KEPT = target_cols(m)
    reg = RG.Registry()
    verdicts = load_verdicts()
    snaps = [d for d in sorted(glob.glob(os.path.join(ROOT, "data", "sheet-????-??-??"))) if since <= d[-10:] <= date]
    state, counts, events, pairs, last_rows = {}, [], [], {}, None
    for sd in snaps:
        day = sd[-10:]
        rows = read_snapshot(sd, mode, m)
        groups, rejected = collections.OrderedDict(), 0
        for r in rows:
            fid, kind, site = filing_id(r)
            if not fid:
                rejected += 1
                continue
            groups.setdefault(fid, {"kind": kind, "site": site, "rows": []})["rows"].append(r)
        # probable duplicates: lead filings sharing parcel or address + builder under another id
        by_place = collections.defaultdict(list)
        for fid, g in groups.items():
            if g["kind"] != "lead":
                continue
            f0 = g["rows"][0]
            place = norm(f0.get("parcel_apn")) or norm(f0.get("address"))
            if not re.search(r"\d", place) or "no address" in place or "no house number" in place:
                continue   # a placeholder is not a place
            if place and norm(f0.get("builder")):
                by_place[(place, norm(f0.get("builder")))].append(fid)
        dup_of = {}
        for (place, b), fids in by_place.items():
            fids = sorted(fids, key=lambda x: (state.get(x, {}).get("first_seen", day), x))
            for other in fids[1:]:
                pk = tuple(sorted((fids[0], other)))
                v = verdicts.get(pk, "")
                if v != "different":
                    dup_of[other] = fids[0]
                    if not v:
                        pairs[pk] = {"filing_a": pk[0], "filing_b": pk[1], "place": place, "builder": b, "first_seen": pairs.get(pk, {}).get("first_seen", day)}
        c = collections.Counter(rejected=rejected)
        for fid, g in groups.items():
            f, srcs = merge(g["rows"])
            prev = state.get(fid)
            t = tracked(f)
            if fid in dup_of:
                verdict = "probable_duplicate"
            elif prev is None:
                verdict = "new"
            elif prev["tracked"] != t:
                verdict = "updated"
            else:
                verdict = "repeat"
            c[verdict] += 1
            changed = [k for k in TRACKED if prev and prev["tracked"].get(k) != t.get(k)]
            if verdict == "updated":
                c.update("chg:" + k for k in changed)
            step = step_of(f.get("stage"), f.get("type"), m)
            sdate, basis = stage_date(f, step)
            bid = reg.resolve(f.get("builder")) if (f.get("builder") or "").strip() else ""
            pid = f"{bid}|{g['site']}" if bid else ""
            src_ids = sorted({r["_tab"] if r["_tab"] != CONS else "Projects tab" for r in g["rows"]})
            st = state.setdefault(fid, {"first_seen": day, "times_seen": 0})
            st.update(tracked=t, last_seen=day, times_seen=st["times_seen"] + 1, kind=g["kind"], fields=f, srcs=srcs,
                      bid=bid, pid=pid, step=step, sdate=sdate, basis=basis, src_ids=src_ids, verdict=verdict, site=g["site"],
                      origin=origin(g["rows"][0]))
            if verdict != "repeat" and bid and not (verdict == "probable_duplicate" and prev and prev.get("verdict") == verdict):
                reason = ("changed: " + ", ".join(changed)) if verdict == "updated" else (f"same place + builder as {dup_of[fid]}" if fid in dup_of else "")
                events.append({"ts": day, "builder_id": bid, "project_id": pid, "stage": "ingested", "outcome": verdict,
                               "reason": reason[:200], "rep": "", "actor": "script", "rule_version": "",
                               "source_ref": f"{'+'.join(src_ids)}:{fid}@{day}", "event_id": f"ingested:{fid}:{day}",
                               "builder": (f.get("builder") or "").strip(), "project": (f.get("project") or "").strip(),
                               "event_time": day, "detail": json.dumps({"kind": g["kind"], "step": step})})
        c["received"] = sum(c[k] for k in OUTCOMES)
        counts.append(dict({"date": day, "mode": mode}, **{k: c[k] for k in ["received"] + OUTCOMES},
                           changed=", ".join(f"{k[4:]} {v}" for k, v in c.most_common() if k.startswith("chg:"))))
        last_rows = (sd, rows, groups)
    return {"state": state, "counts": counts, "events": events, "pairs": list(pairs.values()), "last": last_rows, "map": m,
            "date": date, "mode": mode}


# ---------------------------------------------------------------- emitting today's files
def emit(res, out):
    """Rebuild today's projects.csv, builders.csv and lead tabs from the registry state, in today's columns and order."""
    sd, rows, groups = res["last"]
    state = res["state"]
    os.makedirs(os.path.join(out, "emit", "raw"), exist_ok=True)
    fid_of = {}
    for fid, g in groups.items():
        for r in g["rows"]:
            fid_of[id(r)] = fid
    written = {}
    p = os.path.join(sd, "projects.csv")
    if os.path.exists(p):
        head = next(csv.reader(open(p, encoding="utf-8")))
        with open(os.path.join(out, "emit", "projects.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=head, extrasaction="ignore")
            w.writeheader()
            n = 0
            for r in rows:
                if r["_tab"] != PL:
                    continue
                fid = fid_of.get(id(r))
                fields = state[fid]["fields"] if fid else r
                w.writerow({c: emit_value(c, fields.get(c, ""), r.get(c, "")) for c in head})
                n += 1
            written["projects.csv"] = n
    p = os.path.join(sd, "builders.csv")
    if os.path.exists(p):
        open(os.path.join(out, "emit", "builders.csv"), "w", encoding="utf-8").write(open(p, encoding="utf-8").read())
        written["builders.csv"] = sum(1 for _ in open(p, encoding="utf-8")) - 1
    back = {v: k for k, v in renames(res["map"]).items()}
    for tab, ps in lead_tab_files(sd).items():
        head = _tab_json(ps)[0]
        vals = [head]
        for r in rows:
            if r["_tab"] != tab:
                continue
            fid = fid_of.get(id(r))
            fields = state[fid]["fields"] if fid else r
            vals.append([lead_value(c, fields, r, back) for c in head])
        name = "tab-held-leads.json" if tab == "held leads" else "tab-just-new-project-leads.json"
        json.dump(vals, open(os.path.join(out, "emit", "raw", name), "w", encoding="utf-8"))
        if tab == "just new project leads":
            json.dump(vals, open(os.path.join(out, "emit", "raw", "new-leads-00.json"), "w", encoding="utf-8"))
        written[name] = len(vals) - 1
    return written


def emit_value(c, v, original):
    """A Projects & land cell: the registry value, normalized like the old tab (dates, numbers; never a status word)."""
    v = "" if v is None else str(v)
    if c in DATE_FIELDS or c.endswith("_on"):
        return SM.date_or_blank(v) or (original if not SM.date_or_blank(original) and original else "")
    if c in ("lots", "acres", "homes_permitted", "homes_sold") and v and not SM.number_or_blank(v):
        return original
    return v


def lead_value(c, fields, r, back):
    """A lead-tab cell: contacts pass through from the tab untouched; everything else from the registry."""
    if re.match(r"contact_\d_(phones|emails)$", c):
        return r["_raw"].get(c, "")
    src = {v: k for k, v in back.items()}.get(c, c)   # lead column -> Projects-tab name
    v = fields.get(src, fields.get(c, ""))
    return "" if v is None else str(v)


# ---------------------------------------------------------------- writing and checking
def write(res, out):
    os.makedirs(os.path.join(out, "registry"), exist_ok=True)
    rows = []
    for fid, s in sorted(res["state"].items()):
        f = s["fields"]
        rows.append({"filing_id": fid, "project_id": s["pid"], "builder_id": s["bid"], "builder": (f.get("builder") or "").strip(),
                     "project": (f.get("project") or "").strip(), "kind": s["kind"], "origin_tab": s["origin"],
                     "type": f.get("type", ""), "stage": f.get("stage", ""), "step": s["step"], "stage_date": s["sdate"],
                     "stage_date_basis": s["basis"], "county": f.get("county", ""), "metro": f.get("metro", ""),
                     "lots": SM.number_or_blank(f.get("lots", "")), "site_code": f.get("site_code", ""),
                     "parcel_apn": f.get("parcel_apn", ""), "lead_id": f.get("lead_id", ""), "address": f.get("address", ""),
                     "first_seen": s["first_seen"], "last_seen": s["last_seen"], "times_seen": s["times_seen"],
                     "source_ids": "|".join(s["src_ids"]), "field_sources": ";".join(f"{k}={v}" for k, v in sorted(s["srcs"].items()) if not k.startswith("!")),
                     "conflicts": ";".join(f"{k[1:]}: {v}" for k, v in sorted(s["srcs"].items()) if k.startswith("!")),
                     "last_verdict": s["verdict"]})
    _write_csv(os.path.join(out, "registry", "filings.csv"), REG_COLS, rows)
    _write_csv(os.path.join(out, "ingest-counts.csv"), ["date", "mode", "received"] + OUTCOMES + ["changed"], res["counts"])
    import funnel as FN
    _write_csv(os.path.join(out, "ingested-events.csv"), FN.COLS, res["events"])
    _write_csv(os.path.join(out, "conflicts.csv"), ["filing_id", "builder", "project", "conflicts"],
               [r for r in rows if r["conflicts"] and r["last_seen"] == res["date"]])
    _write_csv(os.path.join(out, "dupe-pairs.csv"), ["filing_a", "filing_b", "place", "builder", "first_seen"], res["pairs"])
    # A lead keeps its project_id (builder|lead id: the Radar and the gates key on it). When the lead also names a site,
    # the crosswalk links it to that site's project_id, so a view can join them; no event is re-keyed.
    cw = [{"filing_id": r["filing_id"], "lead_project_id": r["project_id"], "site_project_id": f"{r['builder_id']}|{r['site_code']}"}
          for r in rows if r["kind"] == "lead" and r["site_code"] and r["builder_id"]]
    _write_csv(os.path.join(out, "project-crosswalk.csv"), ["filing_id", "lead_project_id", "site_project_id"], cw)
    if res["mode"] == "registry":
        matched, miss = id_survival(res["last"][2])
        res["survival"] = (matched, miss)
        _write_csv(os.path.join(out, "id-survival.csv"), ["filing_id", "origin", "builder", "project", "lead_id"], miss)
    return rows, cw


def _write_csv(p, cols, rows):
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


ONLY_ON_TAB = {"Dallas (new)"}   # tabs the Projects tab is the only source for (no old tab to match)


def id_survival(groups):
    """The same filing seen in both sources gets the same filing_id (trunk, 2026-12-15). -> (matched, unmatched rows):
    a Projects-tab row whose filing_id no old-tab row shares, outside ONLY_ON_TAB, means ids would churn at cut-over."""
    matched, miss = 0, []
    for fid, g in groups.items():
        tabs = {r["_tab"] for r in g["rows"]}
        for r in g["rows"]:
            if r["_tab"] != CONS or r.get("_origin") in ONLY_ON_TAB:
                continue
            if tabs - {CONS}:
                matched += 1
            else:
                miss.append({"filing_id": fid, "origin": r.get("_origin", ""), "builder": r.get("builder", ""),
                             "project": r.get("project", ""), "lead_id": r.get("lead_id", "")})
    return matched, miss


def sums_ok(counts):
    return [c for c in counts if int(c["received"]) != sum(int(c[k]) for k in OUTCOMES)]


def parity(res, out):
    """--mode sheet: each emitted file must equal the snapshot's own. -> list of differences."""
    sd = res["last"][0]
    bad = []
    pairs = [("projects.csv", "projects.csv"), ("builders.csv", "builders.csv")]
    for a, b in pairs:
        pa, pb = os.path.join(out, "emit", a), os.path.join(sd, b)
        if os.path.exists(pb) and _csv(pa) != _csv(pb):
            bad.append(f"{a}: emitted rows differ from {os.path.relpath(pb, ROOT)}")
    for tab, ps in lead_tab_files(sd).items():
        name = "tab-held-leads.json" if tab == "held leads" else "tab-just-new-project-leads.json"
        head, want = _tab_json(ps)
        got = _tab_json([os.path.join(out, "emit", "raw", name)])[1]
        if got != want:
            bad.append(f"{name}: emitted rows differ from the snapshot's {tab} tab")
    return bad


def event_errors(events):
    import events as EV
    life = EV.lifecycle()
    life["stages"]["ingested"] = dict(life["stages"]["ingested"], outcomes=OUTCOMES)   # trunk's outcome names, live at cut-over
    errs = collections.Counter()
    for e in events:
        for k, _ in EV.validate(dict(e, recorded_time="2026-01-01T00:00:00Z", schema_version="2"), life):
            errs[k] += 1
    return errs


def report(res, rows, cw, out, par=None):
    st, c = res["state"], res["counts"]
    today = c[-1] if c else {}
    lines = [f"# Filing registry, shadow run ({res['date']}, mode {res['mode']})", "",
             "Source Repoint chunk 2 / Lead Ledger chunk 3. Shadow only: nothing live was written.", "",
             "| Snapshot | Received | New | Repeat | Updated | Probable duplicate | Rejected | Fields that changed |",
             "|---|---|---|---|---|---|---|---|"]
    lines += [f"| {x['date']} | {x['received']} | " + " | ".join(str(x[k]) for k in OUTCOMES) + f" | {x.get('changed', '')} |" for x in c]
    bad_sum = sums_ok(c)
    lines += ["", f"Counts add up on every snapshot: {'yes' if not bad_sum else 'NO: ' + ', '.join(x['date'] for x in bad_sum)}"]
    kinds = collections.Counter(r["kind"] for r in rows)
    nobid = collections.Counter(("no builder named" if not r["builder"] else "name not in the registry") for r in rows if not r["builder_id"])
    lines += ["", "| Registry | Filings |", "|---|---|"] + [f"| {k} | {v} |" for k, v in sorted(kinds.items())]
    lines += [f"| without a builder_id: {k} | {v} |" for k, v in sorted(nobid.items())]
    lines += [f"| on the Projects tab | {sum(1 for r in rows if 'Projects tab' in r['source_ids'] and r['last_seen'] == today.get('date'))} |",
              f"| values the Projects tab filled | {sum(1 for r in rows if r['field_sources'])} filings |"]
    filled = collections.Counter(k.split('=')[0] for r in rows for k in r["field_sources"].split(";") if k)
    conf = collections.Counter(k.split(':')[0] for r in rows for k in r["conflicts"].split(";") if k)
    if conf:
        lines += ["", "Conflicts kept at the old tab's value, listed for Keenan in conflicts.csv (filings): "
                  + ", ".join(f"{k} {v}" for k, v in conf.most_common(10))]
    if filled:
        lines += ["", "Fields the Projects tab filled or updated (filings): " + ", ".join(f"{k} {v}" for k, v in filled.most_common(10))]
    errs = event_errors(res["events"])
    lines += ["", f"`ingested` events the live run would append: {len(res['events'])} (contract errors: {sum(errs.values())}"
              + (": " + ", ".join(f"{k} {v}" for k, v in errs.items()) if errs else "") + ")",
              f"Probable-duplicate pairs waiting for a decision: {len(res['pairs'])}",
              f"Lead filings linked to a Projects & land site (crosswalk, no re-key): {len(cw)}"]
    sd = res["last"][0]
    pe, ps = os.path.join(out, "emit", "projects.csv"), os.path.join(sd, "projects.csv")
    if res["mode"] == "registry" and os.path.exists(pe) and os.path.exists(ps):
        diff = collections.Counter(c for a, b in zip(_csv(pe), _csv(ps)) for c in a if a[c] != b[c])
        lines += ["", "Emitted projects.csv vs today's (cells changed, by column): " + (", ".join(f"{k} {v}" for k, v in diff.most_common()) or "none")]
    unreg = collections.Counter(r["builder"] for r in rows if r["builder"] and not r["builder_id"] and r["last_seen"] == today.get("date"))
    if unreg:
        lines += ["", f"Builder names not in the registry yet ({len(unreg)}; registry.build() adds them at cut-over): " + "; ".join(sorted(unreg))]
    if res.get("survival"):
        matched, miss = res["survival"]
        lines += ["", f"Same filing, same id in both sources: {matched} Projects-tab rows match an old-tab row; "
                      f"{len(miss)} do not (listed in id-survival.csv)" + (" (PASS)" if not miss else " (FAIL: ids would churn)")]
    if par is not None:
        lines += ["", "Parity (--mode sheet: emitted files equal the snapshot's): " + ("PASS" if not par else "FAIL: " + "; ".join(par))]
    open(os.path.join(out, "ingest-report.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    return "\n".join(lines)


# ---------------------------------------------------------------- self-test
def selftest():
    ok = []
    import lead_triage as LT
    for l, tab in (({"county": "Wake", "project": "A", "builder": "B"}, "new"), ({"lead_id": "pi:1", "county": "x"}, "held")):
        ok.append((f"lid matches lead_triage.lid ({tab})", lid(l, tab) == LT.lid(l, tab)))
    pl = {"_tab": PL, "site_code": "S-1", "builder": "Acme", "project": "P", "builder_entity": "Acme LLC"}
    ok.append(("a Projects & land row keys on its site", filing_id(pl)[0].startswith("S:S-1:")))
    ok.append(("the same row from the Projects tab gets the same id",
               filing_id(dict(pl, _tab=CONS, _origin=PL))[0] == filing_id(pl)[0]))
    ok.append(("another builder entity on the same site is another filing",
               filing_id(dict(pl, builder_entity="Other LLC"))[0] != filing_id(pl)[0]))
    ld = {"_tab": "held leads", "lead_id": "pi:9", "_raw": {}}
    ok.append(("a lead keys on Keenan's lead id", filing_id(ld)[0] == "F:pi:9"))
    nl = {"_tab": "just new project leads", "lead_id": "", "county": "Wake", "project": "A", "builder": "B",
          "_raw": {"county": "Wake", "project": "A", "builder": "B"}}
    ok.append(("a lead with no id keeps its Radar id", filing_id(nl)[0] == "X:" + LT.lid(nl["_raw"], "new")))
    ok.append(("a row with nothing to key on is rejected", filing_id({"_tab": CONS, "_origin": "Dallas (new)", "_raw": {}})[0] is None))
    a = dict(pl, stage="Plan filed", plat_recorded_on="", _raw={})
    b = dict(pl, _tab=CONS, _origin=PL, stage="Plan filed", plat_recorded_on="2026-07-14", _raw={})
    f, s = merge([a, b])
    ok.append(("the Projects tab fills a blank, and says so", f["plat_recorded_on"] == "2026-07-14" and s.get("plat_recorded_on") == "Projects tab"))
    c = dict(b, stage="Plat recorded", signal_date="2026-07-14")
    f, s = merge([dict(a, plat_recorded_on="2015-10-01"), dict(c, plat_recorded_on="2026-11-12")])
    ok.append(("a conflicting value keeps the old tab's and is listed for Keenan", f["plat_recorded_on"] == "2015-10-01" and "!plat_recorded_on" in s))
    ok.append(("received = the sum of verdicts", not sums_ok([{"received": 3, "new": 1, "repeat": 1, "updated": 1, "probable_duplicate": 0, "rejected": 0}])
               and sums_ok([{"received": 4, "new": 1, "repeat": 1, "updated": 1, "probable_duplicate": 0, "rejected": 0}])))
    m = {"stage_map": {"Lots planned or platted, no homes started": {"step": "Platted", "needs_keenan": True}}}
    ok.append(("a plan-filed project with a lot count is a plan step", step_of("Lots planned or platted, no homes started", "Project (plan filed)", m) == "Plan approved"))
    ok.append(("an emitted date cell never carries a status word", emit_value("plat_recorded_on", "not yet", "") == ""))
    g = {"S:a": {"rows": [dict(pl, _raw={}), dict(pl, _tab=CONS, _origin=PL, _raw={})]},
         "F:pi:7": {"rows": [dict(ld, _tab=CONS, _origin="held leads", lead_id="pi:7")]},
         "D:x": {"rows": [{"_tab": CONS, "_origin": "Dallas (new)"}]}}
    mt, ms = id_survival(g)
    ok.append(("a Projects-tab row with no old-tab twin is caught; Dallas is exempt", mt == 1 and [x["filing_id"] for x in ms] == ["F:pi:7"]))
    ok = [(n, bool(g)) for n, g in ok]
    for name, good in ok:
        print(("PASS " if good else "FAIL ") + name)
    print(f"ingest_filings self-test: {sum(g for _, g in ok)} passed, {sum(not g for _, g in ok)} failed")
    return 0 if all(g for _, g in ok) else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--mode", choices=["registry", "sheet"], default="registry")
    ap.add_argument("--since", default=SINCE)
    ap.add_argument("--out")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        sys.exit(selftest())
    if not a.date:
        sys.exit("--date is required")
    out = a.out or os.path.join(ROOT, "runs", a.date, "dryruns", "repoint" if a.mode == "registry" else "repoint-sheet")
    res = run(a.date, a.mode, a.since, out)
    if not res["last"]:
        sys.exit(f"no snapshot between {a.since} and {a.date}")
    rows, cw = write(res, out)
    emit(res, out)
    par = parity(res, out) if a.mode == "sheet" else None
    print(report(res, rows, cw, out, par))
    bad = sums_ok(res["counts"]) or (par or []) or (res.get("survival") or (0, []))[1]
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
