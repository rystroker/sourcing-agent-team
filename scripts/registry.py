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
"""
import argparse, csv, glob, hashlib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = os.path.join(ROOT, "data", "registry", "builders.csv")
# Ryan, 2026-12-09: "the missing HubSpot IDs Is problematic, It tells me that the seamless Integration does not work."
# The daily company lookup (scripts/pull_company_match.py) writes what HubSpot itself says about builders we could not
# link: one row per (builder, company) seen, with the owner and last activity used to pick the record a rep works.
LOOKUP = os.path.join(ROOT, "data", "registry", "hubspot-lookup.csv")
LOOKUP_COLS = ["builder", "company_id", "company_name", "domain", "owner_id", "created", "last_activity", "verdict", "checked_on", "source"]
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


def best_company(name=None, hubspot_id=None, owner_id=None, reg=None, lookup=None):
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
    wrong = {r["company_id"] for r in rows if r.get("verdict") == "wrong"}
    ids = [h for h in ids if h not in wrong] + [h for h in info if h not in ids]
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
    lk = [{"builder": "Impression Homes", "company_id": "17254236760", "owner_id": "", "last_activity": "", "verdict": "match"},
          {"builder": "Impression Homes", "company_id": "44952823968", "owner_id": "404745642", "last_activity": "2026-12-03", "verdict": "match"},
          {"builder": "South Creek Construction", "company_id": "56020387354", "verdict": "wrong"},
          {"builder": "South Creek Construction", "company_id": "62247134311", "owner_id": "81820750", "verdict": "match"}]
    out3 = build(obs=obs + [("Impression Homes", "17254236760", "rough"), ("Impression Homes", "44952823968", "hubspot:lookup"),
                            ("South Creek Construction", "56020387354", "rough"), ("South Creek Construction", "62247134311", "hubspot:lookup")], path=p)
    R3 = Registry(p)
    assert best_company("Impression Homes", owner_id="404745642", reg=R3, lookup=lk) == "44952823968", "the rep's own record wins"
    assert best_company("Impression Homes", reg=R3, lookup=lk) == "44952823968", "else the one with logged activity"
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
    print("registry self-test: 13 passed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", action="store_true"); ap.add_argument("--date"); ap.add_argument("--dupes", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--tie", nargs=3, metavar=("BUILDER_ID", "ENTITY_ID", "SOURCE"))
    a = ap.parse_args()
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
