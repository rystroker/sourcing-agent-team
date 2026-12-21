#!/usr/bin/env python3
"""The builder registry: one id per builder (Ryan, 2026-12-08, the systems-engineer plan step 1: "one identity").

data/registry/builders.csv holds one row per builder:
  builder_id, name, aliases (|), hubspot_company_ids (|), sheet_names (|), parent_builder_id, status, sources, merged_from,
  entities (|, "elementix_entity_id:source": recorded owners tied to the builder by the address check; kept on every build)
Names are matched here and only here. Every other script joins on builder_id via resolve().

Build (merges, never renumbers: an id once given is kept; a merge keeps the older id and lists the other in merged_from):
  python3 -I scripts/registry.py --build [--date 2026-12-08]
Sources, all already on disk:
  - Keenan's Builders and Projects tabs (newest data/sheet-*/builders.csv, projects.csv)
  - Keenan's lead tabs (newest data/sheet-*/raw/*-leads-*.json): builder + its HubSpot link
  - the Radar's HubSpot matches (High confidence only)
  - the board's HubSpot pull (runs/*/launch/board-hubspot.json)
  - every Rough (runs/*/rough-state.json: slots, exits, removals with company ids)
A name and a HubSpot id seen together in one source belong to one builder. Two HubSpot ids under one name are NOT
proof of a duplicate (2026-12-08: 4 of 5 such pairs were different companies with different domains); --dupes lists
them as "same name, two records: check the domain" and the name stays ambiguous until a person settles it.

  python3 -I scripts/registry.py --test

Not theirs (Ryan, 2026-12-10: "one identity, fixed once"): when a rep says a listed project is not the builder's, the pair
(builder_id, site_code) goes in data/registry/not-theirs.csv and every reader skips it (not_theirs(), is_not_theirs()).
A row goes in only on a rep's saved answer (Quick check "Not theirs") or Ryan's word, named in "source" (Ryan, 2026-12-11:
"Ben did not confirm It was not theirs, he just did not ask about It").
One writer: --not-theirs ingests that day's rep rows (runs/D/launch/engage-checks.json: kind not_theirs, and Quick checks
with project_ok "Not theirs") into the file, deduped, keeping the rows already there (manual rows included).
  python3 -I scripts/registry.py --not-theirs --date 2026-12-10
"""
import argparse, csv, glob, hashlib, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # sibling modules (facts, rep_inputs) when run as a script
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = os.path.join(ROOT, "data", "registry", "builders.csv")
# Ryan, 2026-12-09: "the missing HubSpot IDs Is problematic, It tells me that the seamless Integration does not work."
# The daily company lookup (scripts/pull_company_match.py) writes what HubSpot itself says about builders we could not
# link: one row per (builder, company) seen, with the owner and last activity used to pick the record a rep works.
LOOKUP = os.path.join(ROOT, "data", "registry", "hubspot-lookup.csv")
LOOKUP_COLS = ["builder", "company_id", "company_name", "domain", "owner_id", "created", "last_activity", "verdict", "checked_on", "source", "state"]
NOT_THEIRS = os.path.join(ROOT, "data", "registry", "not-theirs.csv")
NT_COLS = ["builder_id", "builder", "site_code", "project", "source", "decided_on"]
VERDICTS = os.path.join(ROOT, "data", "registry", "dupe-verdicts.csv")   # a person's verdict on (builder, company): final
COLS = ["builder_id", "name", "aliases", "hubspot_company_ids", "sheet_names", "parent_builder_id", "status", "sources", "merged_from",
        "entities"]


LEGAL = re.compile(r"\s+(llc|l l c|inc|incorporated|lp|llp|ltd|limited|corp|corporation|pllc)$")


STATE = re.compile(r"\s+of\s+(north carolina|south carolina|nc|sc|texas|tx|georgia|ga|alabama|virginia|florida|tennessee)$")


def norm(s):
    """The one name normalizer: lower case, parentheses dropped, punctuation to spaces, trailing legal suffixes off
    ("NEW HOME INC LLC" = "New Home Inc" = "new home"; the entity keeps its suffix on the record)."""
    s = re.sub(r"\(.*?\)", " ", (s or "").lower())
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    while LEGAL.search(s):
        s = LEGAL.sub("", s).strip()
    s = STATE.sub("", s).strip()   # "JR HOMES OF NORTH CAROLINA LLC" = "JR Homes"
    return s


def paren(s):
    m = re.search(r"\((.*?)\)", s or "")
    return norm(m.group(1)) if m else ""


def hs_from_link(v):
    m = re.search(r"/record/0-2/(\d+)", v or "")
    return m.group(1) if m else ""


class _UF:
    def __init__(self):
        self.p = {}

    def find(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[max(ra, rb)] = min(ra, rb)


def _newest(pattern, date=None):
    xs = sorted(glob.glob(os.path.join(ROOT, pattern)))
    if date:
        xs = [x for x in xs if re.search(r"\d{4}-\d{2}-\d{2}", x) and re.search(r"\d{4}-\d{2}-\d{2}", x).group(0) <= date]
    return xs[-1] if xs else None


def observations(date=None):
    """-> list of (display name, hubspot id or "", source). One tuple = one sighting that ties a name to an id."""
    obs = []
    bp = _newest("data/sheet-*/builders.csv", date)
    if bp:
        for r in csv.DictReader(open(bp, encoding="utf-8")):
            obs.append((r["builder"], "", "sheet:builders"))
    pp = _newest("data/sheet-*/projects.csv", date)
    if pp:
        for r in csv.DictReader(open(pp, encoding="utf-8")):
            obs.append((r["builder"], "", "sheet:projects"))
        import facts as _F   # D-087: rows on Keenan's other tabs are project rows too
        for r in _F.extra_project_rows(os.path.dirname(pp), set()):
            obs.append((r["builder"], "", "sheet:projects"))
    groups_ = {}
    for p in sorted(glob.glob(os.path.join(ROOT, "data", "sheet-*", "raw", "*-leads-*.json"))):   # chunks after -00 carry no header
        groups_.setdefault((os.path.dirname(p), os.path.basename(p).rsplit("-", 1)[0]), []).append(p)
    for _k, ps in sorted(groups_.items()):
            rows = [x for p in ps for x in json.load(open(p, encoding="utf-8"))]
            if not rows:
                continue
            head = rows[0]
            if "builder" not in head:
                continue
            bi, hi = head.index("builder"), head.index("in_hubspot") if "in_hubspot" in head else None
            for r in rows[1:]:
                if len(r) > bi and str(r[bi]).strip():
                    obs.append((r[bi], hs_from_link(r[hi]) if hi is not None and len(r) > hi else "", "sheet:leads"))
    hm = os.path.join(ROOT, "dashboards", "gtm-strategist", "radar", "data", "hubspot_matches.json")
    if os.path.exists(hm):
        d = json.load(open(hm, encoding="utf-8"))
        for x in (d["rows"] if isinstance(d, dict) else d):
            if x.get("match_confidence") == "High" and x.get("hubspot_record_id"):
                obs.append((x["builder"], str(x["hubspot_record_id"]), "hubspot:radar-match"))
    for p in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "launch", "board-hubspot.json"))):
        for name, x in json.load(open(p, encoding="utf-8")).items():
            if isinstance(x, dict) and x.get("hubspot_company_id"):
                obs.append((name, str(x["hubspot_company_id"]), "hubspot:board"))
    dp = _newest("data/hubspot/builder-deals-*.csv", date)   # Builder Deal Pipeline companies (Lead Ledger chunk 2: deal events key by id)
    if dp:
        for r in csv.DictReader(open(dp, encoding="utf-8")):
            if r.get("company_id") and r.get("company_name"):
                obs.append((r["company_name"], str(r["company_id"]), "hubspot:deals"))
    for r in load_lookup():   # what HubSpot says (daily lookup): a match ties the name to that company
        if r.get("verdict") in ("match", "chosen") and r.get("company_id"):
            obs.append((r["builder"], r["company_id"], "hubspot:lookup"))
    import facts as _RF   # every Rough, replayed from the funnel log (the record; systems plan step 6)
    for _d, _st in _RF.rough_history(date):
        for rep in (_st.get("reps") or {}).values():
            for s in rep.get("slots", []) + rep.get("exited", []) + rep.get("removed", []):
                if s.get("builder"):
                    obs.append((s["builder"], str(s.get("company_id") or ""), "rough"))
    return obs


def load(path=REG):
    return list(csv.DictReader(open(path, encoding="utf-8"))) if os.path.exists(path) else []


def build(date=None, path=REG, obs=None):
    obs = observations(date) if obs is None else obs
    old = load(path)
    uf, names, srcs = _UF(), {}, {}
    sheet_keys = {"n:" + norm(nm) for nm, _, sr in obs if sr == "sheet:builders" and norm(nm)}
    fuzzy = []   # Radar name matches are fuzzy: applied last, and never to join two builders Keenan lists separately
    for name, hs, src in obs:
        if src == "hubspot:radar-match" and hs and norm(name):
            fuzzy.append(("n:" + norm(name), "h:" + hs))
            names.setdefault("n:" + norm(name), set()).add(name.strip())
            srcs.setdefault("n:" + norm(name), set()).add(src)
            uf.find("n:" + norm(name))
            continue
        n = norm(name)
        if not n:
            continue
        keys = ["n:" + n] + (["h:" + hs] if hs else [])
        pn = paren(name)
        if pn and src.startswith("sheet:leads"):
            names.setdefault("n:" + pn, set()).add(re.search(r"\((.*?)\)", name).group(1).strip())
        for k in keys[1:]:
            uf.union(keys[0], k)
        uf.find(keys[0])
        names.setdefault("n:" + n, set()).add(name.strip())
        srcs.setdefault("n:" + n, set()).add(src)
    def _sheet_names_in(root):
        return {k for k in sheet_keys if uf.find(k) == root}
    for a_, b_ in fuzzy:
        ra, rb = uf.find(a_), uf.find(b_)
        if ra == rb:
            continue
        sa, sb = _sheet_names_in(ra), _sheet_names_in(rb)
        if sa and sb and sa != sb:
            continue   # e.g. Keenan's "Classic Homes" fuzzy-matched to Classica Homes' HubSpot record: two builders, kept apart
        uf.union(a_, b_)
    for r in old:   # keep every old tie (aliases and ids) so a builder never loses an id it had
        ks = ["n:" + norm(a) for a in r["aliases"].split("|") if norm(a)] + ["h:" + h for h in r["hubspot_company_ids"].split("|") if h]
        for k in ks[1:]:
            uf.union(ks[0], k)
        for a in r["aliases"].split("|"):
            if norm(a):
                names.setdefault("n:" + norm(a), set()).add(a)
    groups = {}
    for k in list(uf.p):
        groups.setdefault(uf.find(k), set()).add(k)
    old_by_key = {}
    for r in old:
        for a in r["aliases"].split("|"):
            old_by_key.setdefault("n:" + norm(a), r["builder_id"])
        for h in r["hubspot_company_ids"].split("|"):
            if h:
                old_by_key.setdefault("h:" + h, r["builder_id"])
    sheet_names = set()
    for name, _, src in obs:
        if src == "sheet:builders":
            sheet_names.add(name.strip())
    out = []
    prev_e = {r["builder_id"]: r.get("entities") or "" for r in old}   # ties learned by the address check survive every build
    for g in groups.values():
        olds = sorted({old_by_key[k] for k in g if k in old_by_key})
        seed = sorted(g)[0]
        bid = olds[0] if olds else "B" + hashlib.sha1(seed.encode()).hexdigest()[:8]
        als = sorted({a for k in g if k.startswith("n:") for a in names.get(k, {k[2:]})})
        hss = sorted(k[2:] for k in g if k.startswith("h:"))
        sh = sorted(a for a in als if a in sheet_names)
        src = sorted({s for k in g for s in srcs.get(k, ())})
        name = (sh or sorted(als, key=lambda a: (-sum(1 for o in obs if o[0].strip() == a), len(a))))[0] if als else seed
        out.append({"builder_id": bid, "name": name, "aliases": "|".join(als), "hubspot_company_ids": "|".join(hss),
                    "sheet_names": "|".join(sh), "parent_builder_id": "", "status": "", "sources": "|".join(src),
                    "merged_from": "|".join(olds[1:]), "entities": "|".join(sorted({e for o in olds for e in
                                                                                       (prev_e.get(o) or "").split("|") if e}))})
    prev = {r["builder_id"]: r for r in old}
    for r in out:   # keep hand-set fields
        p = prev.get(r["builder_id"])
        if p:
            r["parent_builder_id"], r["status"] = p.get("parent_builder_id", ""), p.get("status", "")
            r["merged_from"] = "|".join(sorted(set(filter(None, (p.get("merged_from", "") + "|" + r["merged_from"]).split("|")))))
    out.sort(key=lambda r: r["builder_id"])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(out)
    return out


class Registry:
    """resolve(name, hubspot_id) -> builder_id. HubSpot id wins; then the name (normalized once, here)."""
    def __init__(self, path=REG):
        self.rows = load(path)
        self.by_h, self.by_n, self.by_id, self.by_e = {}, {}, {}, {}
        for r in self.rows:
            self.by_id[r["builder_id"]] = r
            for e in (r.get("entities") or "").split("|"):
                if e:
                    self.by_e.setdefault(e.split(":")[0], r["builder_id"])
            for h in r["hubspot_company_ids"].split("|"):
                if h:
                    self.by_h[h] = r["builder_id"]
            for a in r["aliases"].split("|"):
                if norm(a):
                    self.by_n.setdefault(norm(a), r["builder_id"])

    def resolve(self, name=None, hubspot_id=None):
        if hubspot_id and str(hubspot_id) in self.by_h:
            return self.by_h[str(hubspot_id)]
        n = norm(name)
        if n in self.by_n:
            return self.by_n[n]
        pn = paren(name)
        return self.by_n.get(pn) if pn else None

    def get(self, bid):
        return self.by_id.get(bid, {})

    def owner_of(self, entity_id):
        """The builder an Elementix entity is tied to, or None."""
        return self.by_e.get(entity_id or "")

    def entities(self, bid):
        return {e.split(":")[0] for e in (self.get(bid).get("entities") or "").split("|") if e}


def tie(builder_id, entity_id, source, path=REG):
    """Record that an Elementix entity belongs to a builder (the address check found the builder owns the parcel through
    it). Adds to the entities column only; never moves or renumbers a builder. -> True if added."""
    rows = load(path)
    hit = [r for r in rows if r["builder_id"] == builder_id]
    if not hit or not entity_id:
        return False
    have = [e for e in (hit[0].get("entities") or "").split("|") if e]
    if entity_id in {e.split(":")[0] for e in have}:
        return False
    hit[0]["entities"] = "|".join(sorted(have + [f"{entity_id}:{source}"]))
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows({c: r.get(c) or "" for c in COLS} for r in rows)
    return True


def load_lookup(path=None):
    path = path or LOOKUP
    return list(csv.DictReader(open(path, encoding="utf-8"))) if os.path.exists(path) else []


MERGED = os.path.join(ROOT, "data", "registry", "merged-ids.csv")   # old_id,new_id,seen_on: HubSpot's own merge list
_MERGED = {}


def merged_ids(path=None):
    """{merged-away id: surviving id} from data/registry/merged-ids.csv, written from HubSpot's hs_merged_object_ids on the
    surviving record (scripts/pull_company_match.py --build). Only HubSpot's list moves an id: an id that is merely
    missing from a day's lookup is not treated as merged (Sullivan Brothers and Blackburn: still live, 2026-12-13)."""
    p = path or MERGED
    if p not in _MERGED:
        _MERGED[p] = {r["old_id"]: r["new_id"] for r in (csv.DictReader(open(p, encoding="utf-8")) if os.path.exists(p) else [])
                      if r.get("old_id") and r.get("new_id")}
    return _MERGED[p]


def add_merges(pairs, seen_on, path=None):
    """Adds (old id, new id) pairs to the merge map; the one writer."""
    p = path or MERGED
    cur = {r["old_id"]: r for r in (csv.DictReader(open(p, encoding="utf-8")) if os.path.exists(p) else [])}
    for old, new in pairs:
        if old and new and old != new:
            cur[old] = {"old_id": old, "new_id": new, "seen_on": (cur.get(old) or {}).get("seen_on") or seen_on}
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["old_id", "new_id", "seen_on"]); w.writeheader(); w.writerows(sorted(cur.values(), key=lambda r: r["old_id"]))
    _MERGED.pop(p, None)


def live_id(name=None, hubspot_id=None, state=None, lookup=None):
    """A HubSpot company id HubSpot still holds: a merged-away id (HubSpot's merge list, merged_ids) is swapped for the
    surviving record, following chains; any other id is kept as given. -> (id, newest lookup row for it or {}).
    Ryan, 2026-12-13 (Mike's RiverWILD, follow-up): the Longleaf Village card and the Radar match still carried the
    merged-away 31952098156 with its old owner after the Rough slot was relinked."""
    hid = str(hubspot_id or "").strip()
    m, seen = merged_ids(), set()
    new = hid
    while new in m and new not in seen:
        seen.add(new); new = m[new]
    rows = [r for r in (load_lookup() if lookup is None else lookup) if r.get("company_id") == new]
    rows.sort(key=lambda r: r.get("checked_on") or "")
    return new, (rows[-1] if rows else {})


ID_KEYS = ("hubspot_company_id", "hubspot_record_id", "company_id")
OWNER_KEYS = ("current_owner", "owner", "hubspot_owner")
_HSURL = re.compile(r"(app\.hubspot\.com/contacts/\d+/(?:company|record/0-2)/)(\d+)")


def relink(obj, merged=None):
    """THE relink step (Ryan, 2026-12-13, "single relink step"): walks any loaded input (dicts, lists, HubSpot URLs) and
    moves every company id HubSpot merged away (merged_ids, from hs_merged_object_ids) to the surviving record. In a
    record whose id moved, the owner fields take the surviving record's owner from the newest lookup, and merged_from
    keeps the old id. Earlier runs' files are never rewritten: every reader calls this on what it loads. -> obj."""
    m = merged_ids() if merged is None else merged
    if not m:
        return obj
    def fix(v):
        seen, n = set(), str(v)
        while n in m and n not in seen:
            seen.add(n); n = m[n]
        return n
    def walk(o):
        if isinstance(o, dict):
            moved = None
            for k in ID_KEYS:
                v = o.get(k)
                if isinstance(v, (str, int)) and str(v) in m:
                    moved = (str(v), fix(v)); o[k] = moved[1]
            if moved:
                import team as _TM
                row = live_id(None, moved[1])[1]
                oid = (row.get("owner_id") or "").strip()
                name = {r["owner_id"]: r["hubspot_name"] for r in _TM.reps()}.get(oid) or (f"HubSpot owner {oid}" if oid else "No owner")
                for k in OWNER_KEYS:
                    if k in o and not isinstance(o[k], (dict, list)):
                        o[k] = name
                for k in ("hubspot_status", "lifecycle_label", "lifecyclestage", "lifecycle"):
                    if k in o and isinstance(o[k], str):
                        o[k] = ""   # the old record's stage; the surviving record's comes from today's pulls
                o["merged_from"] = moved[0]
            for k, v in list(o.items()):
                if isinstance(v, str) and "hubspot.com" in v:
                    o[k] = _HSURL.sub(lambda x: x.group(1) + fix(x.group(2)), v)
                elif isinstance(v, (dict, list)):
                    walk(v)
        elif isinstance(o, list):
            for i, v in enumerate(o):
                if isinstance(v, (dict, list)):
                    walk(v)
                elif isinstance(v, str) and "hubspot.com" in v:
                    o[i] = _HSURL.sub(lambda x: x.group(1) + fix(x.group(2)), v)
        return o
    return walk(obj)


def best_company(name=None, hubspot_id=None, owner_id=None, reg=None, lookup=None, state=None):
    """The HubSpot company a rep works for this builder, or "". One builder can hold 2+ company ids (Impression Homes:
    an ownerless LLC record and the rep's record). Order: a lookup row marked "chosen"; then the company the rep owns;
    then the latest logged activity; then the given id; then the first registered id."""
    reg = reg or _registry()
    bid = reg.resolve(name, hubspot_id)
    ids = [h for h in (reg.get(bid).get("hubspot_company_ids") or "").split("|") if h] if bid else []
    if hubspot_id and str(hubspot_id) not in ids:
        ids.append(str(hubspot_id))
    rows = [r for r in (load_lookup() if lookup is None else lookup)
            if r.get("company_id") in ids or (bid and reg.resolve(r.get("builder")) == bid)]
    info = {r["company_id"]: r for r in rows if r.get("company_id") and r.get("verdict") != "wrong"}
    wrong = {r["company_id"] for r in rows if r.get("verdict") == "wrong"} | wrong_ids(bid, reg=reg)
    ids = [h for h in ids if h not in wrong] + [h for h in info if h not in ids]
    # Ryan, 2026-12-11 (Mike's RiverWILD, Ben's Impression Homes): after Ron's merges an old id no longer comes back from
    # HubSpot, and a merge survivor can be another builder of the same name in another state (Impression Homes TX vs NC).
    # When the builder has a record in its own state, records in another state are set aside (builders do work across
    # states: one record in another state is kept). Prefer ids HubSpot still returns (a lookup row today).
    if state and any((info.get(h) or {}).get("state") == state for h in ids):
        ids = [h for h in ids if not (info.get(h) or {}).get("state") or info[h]["state"] == state]
    if any(h in info for h in ids):
        ids = [h for h in ids if h in info]
    if not ids:
        return ""
    chosen = [h for h in ids if (info.get(h) or {}).get("verdict") == "chosen"]
    if chosen:
        return chosen[0]
    if owner_id:
        own = [h for h in ids if (info.get(h) or {}).get("owner_id") == str(owner_id)]
        if len(own) > 1:
            # Ryan, 2026-12-10 (Concept 8, Weaver: the rep owns two records and logs on the newer one): the rep's record
            # with the latest logged activity wins; the given id breaks a tie.
            own.sort(key=lambda h: ((info.get(h) or {}).get("last_activity") or "", h == str(hubspot_id or "")), reverse=True)
        if own:
            return own[0]
    act = sorted((h for h in ids if (info.get(h) or {}).get("last_activity")), key=lambda h: info[h]["last_activity"], reverse=True)
    if act:
        return act[0]
    return str(hubspot_id) if hubspot_id and str(hubspot_id) in ids else ids[0]


def wrong_ids(bid, reg=None, path=None):
    """HubSpot company ids a person said are NOT this builder (data/registry/dupe-verdicts.csv, verdict "different").
    Final: the daily lookup re-grades its own rows, never these (JR Homes NC vs JR Homes of Alabama 31650454351, 2026-12-10)."""
    path = path or VERDICTS
    if not bid or not os.path.exists(path):
        return set()
    reg = reg or _registry()
    return {r["company_id"] for r in csv.DictReader(open(path, encoding="utf-8"))
            if r.get("verdict") == "different" and r.get("company_id") and (r["builder"] == bid or reg.resolve(r["builder"]) == bid)}


def is_wrong_company(name, company_id, reg=None):
    """True when a person marked this HubSpot company as not this builder: no card links to it."""
    reg = reg or _registry()
    return bool(company_id) and str(company_id) in wrong_ids(reg.resolve(name) or reg.resolve(name, company_id), reg=reg)


def drop_wrong_matches(rows, name_key="builder", id_key="hubspot_record_id"):
    """Radar name-match rows without any whose company a person marked "different" for that builder (dupe-verdicts.csv).
    Ryan, 2026-12-11: WEAVER HOMES matched the Mars PA record by name; the Fayetteville NC record is the builder."""
    keep = [dict(x) for x in rows if not (x.get(id_key) and is_wrong_company(x.get(name_key), x.get(id_key)))]
    return relink(keep)   # the one relink step: merged-away ids move to the surviving record (Keenan's file is untouched)


# ------------------------------------------------------------------ not theirs (Ryan, 2026-12-10)
def _pn(s):
    return "p:" + re.sub(r"[^a-z0-9]+", " ", (s or "").replace("\\n", " ").lower()).strip()


def _bk(name, hubspot_id=None, reg=None):
    """The key facts.bkey gives: the registry's builder_id, else "n:" + the normalized name."""
    reg = reg or _registry()
    return reg.resolve(name, hubspot_id) or "n:" + norm(name)


def load_not_theirs(path=None):
    path = path or NOT_THEIRS
    return list(csv.DictReader(open(path, encoding="utf-8"))) if os.path.exists(path) else []


def not_theirs(path=None, reg=None, as_of=None):
    """-> set of (builder key, site code) a rep said are not the builder's. Each row is held under its builder_id and under
    "n:" + the normalized name (facts.bkey's fallback), so any reader's join finds it. A row with no site code is held as
    (key, "p:<project name>"); every row is also held by its project name, for a reader that carries no site code (the
    same builder, so a name clash can only be its own two projects). Every card, board and Rough reader skips these pairs."""
    reg = reg or _registry()
    out = set()
    for r in load_not_theirs(path):
        if as_of and (r.get("decided_on") or "") > as_of:
            continue   # decided after that day: an older run is checked against what was known then
        keys = {k for k in (r.get("builder_id"), _bk(r.get("builder"), reg=reg), "n:" + norm(r.get("builder"))) if k and k != "n:"}
        tags = {t for t in ((r.get("site_code") or "").strip(), _pn(r.get("project"))) if t and t != "p:"}
        out |= {(k, t) for k in keys for t in tags}
    return out


def is_not_theirs(builder, site_code="", project="", hubspot_id=None, pairs=None, reg=None):
    """True when (builder, project) is excluded, by site code or by project name."""
    pairs = not_theirs(reg=reg) if pairs is None else pairs
    if not pairs:
        return False
    reg = reg or _registry()
    keys = {_bk(builder, hubspot_id, reg), _bk(builder, None, reg), "n:" + norm(builder)}
    tags = {t for t in ((site_code or "").strip(), _pn(project) if project else "") if t and t != "p:"}
    return any((k, t) in pairs for k in keys for t in tags)


def drop_not_theirs(rows, pairs=None, reg=None):
    """The rows (dicts with builder, site_code, project, and company_id or hubspot_company_id) minus every excluded pair.
    One call for any list: candidates.csv rows, Call List rows, Rough candidates. -> a new list, order kept."""
    rows = list(rows)
    pairs = not_theirs(reg=reg) if pairs is None else pairs
    if not pairs:
        return rows
    return [r for r in rows if not is_not_theirs(r.get("builder") or "", r.get("site_code") or "", r.get("project") or "",
                                                 str(r.get("company_id") or r.get("hubspot_company_id") or "").strip() or None,
                                                 pairs=pairs, reg=reg)]


def _sites(date):
    """[(builder, site_code, project)] from runs/D/candidates.csv and the newest sheet projects.csv on or before D."""
    out = []
    for p in (os.path.join(ROOT, "runs", date, "candidates.csv"), _newest("data/sheet-*/projects.csv", date)):
        if p and os.path.exists(p):
            for r in csv.DictReader(open(p, encoding="utf-8")):
                out.append((r.get("builder", ""), (r.get("site_code") or "").strip(), r.get("project", "")))
    return out


def ingest_not_theirs(date, path=None, checks_path=None, sites=None, reg=None, rep_names=None):
    """The one writer of data/registry/not-theirs.csv. Rows already in the file stay (manual rows included); the day's rep
    rows are added once each, keyed by builder_id + site code (the project name when no site code is found). -> added rows."""
    path = path or NOT_THEIRS
    reg = reg or _registry()
    checks_path = checks_path or os.path.join(ROOT, "runs", date, "launch", "engage-checks.json")
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import rep_inputs as RI
    # Ryan, 2026-12-11 (leads call; D-018): a project the rep says is "Already built" leaves every card, board and Rough the
    # same way, through this one exclusion list (its source names the reason)
    _built = set(json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8")).get("quick_check", {}).get("excludes_project", []))
    rows = RI.by_kind(checks_path, "not_theirs") + [r for r in RI.by_kind(checks_path, "check")
                                                     if r.get("project_ok") == "Not theirs"
                                                     or (r.get("stage_ok") == "Fix" and r.get("stage_fix") in _built)]
    sites = _sites(date) if sites is None else sites
    if rep_names is None:
        import team as _T
        rep_names = {k: v.split()[0] for k, v in _T.field("display_name").items()}
    have = load_not_theirs(path)
    seen = {(r["builder_id"], (r.get("site_code") or "").strip() or _pn(r.get("project"))) for r in have}
    added = []
    for x in rows:
        b, cid = (x.get("builder") or "").strip(), str(x.get("company_id") or "").strip() or None
        if not b and not cid:
            continue
        bid = _bk(b, cid, reg)
        sc, proj = (x.get("site_code") or "").strip(), (x.get("project") or "").strip()
        if not sc and proj:   # the app row named the project only: its site code for this builder, when exactly one
            hits = sorted({s for nb, s, pj in sites if s and _pn(pj) == _pn(proj) and _bk(nb, None, reg) == bid})
            sc = hits[0] if len(hits) == 1 else ""
        if not proj and sc:
            proj = next((pj for _nb, s, pj in sites if s == sc), "")
        k = (bid, sc or _pn(proj))
        if k in seen or k[1] == "p:":
            continue
        seen.add(k)
        rep = rep_names.get(x.get("rep") or "", (x.get("rep") or "rep").title())
        day = (x.get("at") or date)[:10]
        added.append({"builder_id": bid, "builder": b or reg.get(bid).get("name", ""), "site_code": sc, "project": proj,
                      "source": f"rep: {rep}, {day}" + (" (already built)" if x.get("stage_fix") in _built and x.get("project_ok") != "Not theirs" else ""),
                      "decided_on": day})
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=NT_COLS)
        w.writeheader()
        w.writerows({c: r.get(c) or "" for c in NT_COLS} for r in have + added)
    return added


_REG = None


def _registry():
    global _REG
    if _REG is None:
        _REG = Registry()
    return _REG


def resolve(name=None, hubspot_id=None):
    global _REG
    if _REG is None:
        _REG = Registry()
    return _REG.resolve(name, hubspot_id)


def self_test():
    import tempfile
    p = os.path.join(tempfile.mkdtemp(), "b.csv")
    obs = [("TruForge Homes", "62139887013", "rough"), ("TruForge Homes (Gaddis Bros Property Holdings)", "", "sheet:leads"),
           ("NEW HOME INC LLC", "19238114686", "rough"), ("New Home Inc", "19238114686", "hubspot:board"),
           ("Weaver Homes", "57101861239", "hubspot:board"), ("WEAVER HOMES", "61859839855", "rough"),
           ("Classica Homes", "", "sheet:builders"), ("Classic Homes", "", "sheet:builders"), ("Classica Homes", "56025948970", "hubspot:board"),
           ("Classic Homes", "56025948970", "hubspot:radar-match")]
    out = build(obs=obs, path=p)
    R = Registry(p)
    assert R.resolve("TruForge Homes (Gaddis Bros Property Holdings)") == R.resolve(hubspot_id="62139887013")
    assert R.resolve("New Home Inc") == R.resolve("NEW HOME INC LLC")
    w = R.get(R.resolve("weaver homes"))
    assert set(w["hubspot_company_ids"].split("|")) == {"57101861239", "61859839855"}, "two records under one name are listed for a check"
    assert R.resolve("Classic Homes") != R.resolve("Classica Homes"), "a fuzzy match never joins two sheet builders"
    ids = {r["builder_id"] for r in out}
    out2 = build(obs=obs + [("Brand New Builder", "", "sheet:projects")], path=p)
    assert ids <= {r["builder_id"] for r in out2}, "ids are never renumbered"
    lk = [{"builder": "Example Twin Homes", "company_id": "90000000001", "owner_id": "", "last_activity": "", "verdict": "match"},
          {"builder": "Example Twin Homes", "company_id": "90000000002", "owner_id": "404745642", "last_activity": "2026-12-03", "verdict": "match"},
          {"builder": "South Creek Construction", "company_id": "56020387354", "verdict": "wrong"},
          {"builder": "South Creek Construction", "company_id": "62247134311", "owner_id": "81820750", "verdict": "match"}]
    out3 = build(obs=obs + [("Example Twin Homes", "90000000001", "rough"), ("Example Twin Homes", "90000000002", "hubspot:lookup"),
                            ("South Creek Construction", "56020387354", "rough"), ("South Creek Construction", "62247134311", "hubspot:lookup")], path=p)
    R3 = Registry(p)
    assert best_company("Example Twin Homes", owner_id="404745642", reg=R3, lookup=lk) == "90000000002", "the rep's own record wins"
    assert best_company("Example Twin Homes", reg=R3, lookup=lk) == "90000000002", "else the one with logged activity"
    assert best_company("South Creek Construction", reg=R3, lookup=lk) == "62247134311", "a record marked wrong is never used"
    assert best_company("Nobody Builders", reg=R3, lookup=lk) == ""
    lk2 = [{"builder": "Concept 8 Llc", "company_id": "29863267955", "owner_id": "404745642", "last_activity": "2026-06-23", "verdict": "match"},
           {"builder": "Concept 8 Llc", "company_id": "39089794103", "owner_id": "404745642", "last_activity": "2026-12-10", "verdict": "match"}]
    build(obs=obs + [("Concept 8 Llc", "29863267955", "rough"), ("Concept 8 Llc", "39089794103", "hubspot:lookup")], path=p)
    R4 = Registry(p)
    assert best_company("Concept 8 Llc", "29863267955", owner_id="404745642", reg=R4, lookup=lk2) == "39089794103", \
        "two records the rep owns: the one with the newest activity wins (Concept 8, 2026-12-10)"
    b = R3.resolve("Weaver Homes")
    assert tie(b, "e-1", "parcel:x", path=p) and not tie(b, "e-1", "parcel:y", path=p), "a tie is added once"
    assert Registry(p).owner_of("e-1") == b and Registry(p).entities(b) == {"e-1"}
    build(obs=obs, path=p)
    assert Registry(p).owner_of("e-1") == b, "a rebuild keeps the ties"
    # not theirs (Ryan, 2026-12-10): one record, every reader skips the pair
    t = os.path.dirname(p)
    nt, ec = os.path.join(t, "nt.csv"), os.path.join(t, "ec.json")
    with open(nt, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=NT_COLS); w.writeheader()
        w.writerow({"builder_id": b, "builder": "Weaver Homes", "site_code": "S-1", "project": "Oak Run", "source": "rep: Ben, 2026-12-10",
                    "decided_on": "2026-12-10"})
    json.dump({"docs": [
        {"id": "a", "data": {"kind": "not_theirs", "builder": "Weaver Homes", "company_id": "57101861239", "site_code": "S-1", "rep": "ben", "at": "2026-12-10T10:00:00Z"}},
        {"id": "b", "data": {"builder": "New Home Inc", "company_id": "19238114686", "project": "Pine Ridge", "project_ok": "Not theirs", "rep": "mike", "at": "2026-12-10T11:00:00Z"}},
        {"id": "c", "data": {"builder": "New Home Inc", "company_id": "19238114686", "project": "Pine Ridge", "project_ok": "Not theirs", "rep": "mike", "at": "2026-12-10T12:00:00Z"}},
        {"id": "d", "data": {"builder": "TruForge Homes", "project": "Elm", "project_ok": "Theirs, right", "rep": "ben"}}]}, open(ec, "w"))
    sites = [("NEW HOME INC LLC", "S-9", "Pine Ridge"), ("NEW HOME INC LLC", "S-8", "Cedar"), ("Weaver Homes", "S-1", "Oak Run")]
    add = ingest_not_theirs("2026-12-10", path=nt, checks_path=ec, sites=sites, reg=R3, rep_names={"ben": "Ben", "mike": "Mike"})
    assert [(a["site_code"], a["source"]) for a in add] == [("S-9", "rep: Mike, 2026-12-10")], add
    assert not ingest_not_theirs("2026-12-10", path=nt, checks_path=ec, sites=sites, reg=R3, rep_names={}), "ingest twice adds nothing"
    assert len(load_not_theirs(nt)) == 2, "the manual row stays; rep rows deduped"
    prs = not_theirs(nt, reg=R3)
    assert is_not_theirs("WEAVER HOMES", "S-1", pairs=prs, reg=R3) and is_not_theirs("New Home Inc", "S-9", pairs=prs, reg=R3)
    assert not is_not_theirs("New Home Inc", "S-8", "Cedar", pairs=prs, reg=R3), "only the named project goes"
    assert not is_not_theirs("TruForge Homes", "S-1", pairs=prs, reg=R3), "the pair is per builder"
    kept = drop_not_theirs([{"builder": "NEW HOME INC LLC", "site_code": "S-9"}, {"builder": "NEW HOME INC LLC", "site_code": "S-8"},
                            {"builder": "Weaver Homes", "site_code": "", "project": "Oak Run"}], pairs=prs, reg=R3)
    assert [k["site_code"] for k in kept] == ["S-8"], "excluded by site code, or by project name when a row has no site code"
    vd = os.path.join(t, "v.csv")
    open(vd, "w").write("builder,company_id,verdict,by,date,note\nWeaver Homes,57101861239,different,Ben,2026-12-10,x\n")
    assert wrong_ids(b, reg=R3, path=vd) == {"57101861239"}, "a person's 'different' verdict marks the company wrong"
    # the one relink step, real cases (2026-12-13): HubSpot merged RiverWILD and Weaver; Sullivan and Blackburn are live
    mg = {"31952098156": "62362749024", "46177026860": "62362749024", "57101861239": "61859839855"}
    cards = [{"builder": "RiverWILD", "hubspot_company_id": "31952098156", "current_owner": "Ben Conte",
              "hs": "https://app.hubspot.com/contacts/20687613/company/31952098156"},
             {"builder": "WEAVER DEV", "hubspot_record_id": "57101861239", "hubspot_status": "3 - Working"},
             {"builder": "Sullivan", "hubspot_record_id": "31380595820"}, {"builder": "Blackburn", "company_id": "39614709028"}]
    out = relink(cards, merged=mg)
    assert out[0]["hubspot_company_id"] == "62362749024" and out[0]["merged_from"] == "31952098156", "RiverWILD moves"
    assert out[0]["current_owner"] != "Ben Conte" and out[0]["hs"].endswith("/62362749024"), "owner and link follow the merge"
    assert out[1]["hubspot_record_id"] == "61859839855" and out[1]["hubspot_status"] == "", "Weaver moves; old stage cleared"
    assert out[2]["hubspot_record_id"] == "31380595820" and out[3]["company_id"] == "39614709028", "live records never move"
    print("registry self-test: 26 passed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", action="store_true"); ap.add_argument("--date"); ap.add_argument("--dupes", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--tie", nargs=3, metavar=("BUILDER_ID", "ENTITY_ID", "SOURCE"))
    ap.add_argument("--not-theirs", dest="not_theirs", action="store_true", help="ingest the day's rep 'not theirs' rows")
    a = ap.parse_args()
    if a.not_theirs:
        if not a.date:
            ap.error("--not-theirs needs --date")
        add = ingest_not_theirs(a.date)
        print(f"not theirs: {len(add)} added from runs/{a.date}/launch/engage-checks.json; "
              f"{len(load_not_theirs())} rows in {os.path.relpath(NOT_THEIRS, ROOT)}")
        for r in add:
            print(f'  + {r["builder"]} x {r["project"]} ({r["site_code"] or "no site code"}) {r["source"]}')
    if a.tie:
        print("tied" if tie(*a.tie) else "already tied, or no such builder")
    if a.test:
        return self_test()
    if a.build:
        out = build(a.date)
        multi = [r for r in out if "|" in r["hubspot_company_ids"]]
        print(f"{len(out)} builders in {os.path.relpath(REG, ROOT)}; {sum(1 for r in out if r['hubspot_company_ids'])} with a HubSpot id; "
              f"{len(multi)} names with more than one HubSpot record (check the domains; not proof of a duplicate)")
    if a.dupes:
        for r in load():
            if "|" in r["hubspot_company_ids"]:
                print(f'{r["builder_id"]}  {r["name"]}: {r["hubspot_company_ids"]}')


if __name__ == "__main__":
    sys.exit(main() or 0)
