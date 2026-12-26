#!/usr/bin/env python3 -I
"""Apply an Elementix loan re-check to the run (Ryan, 2026-12-03: "Check elementix now and update the unclear loan
checks"; the daily refresh is step 1a4 of /daily).

    python3 -I scripts/apply_loan_recheck.py --date 2026-12-03 runs/2026-12-03/raw/elementix-recheck/result-*.jsonl

Each result line (one per project key): decision, confidence, entity fields, site_check_result, loan_kind, still_open,
lots_financed, mortgage_detail, found, meaning, what_would_make_it_clear, document_ids, kind, who, checked_at.
Replaces that key's row in runs/<date>/decisions-loan.csv (the old row is kept in runs/<date>/raw/elementix-recheck/
replaced.csv) and its plain row in runs/<date>/loan-clarity.csv, then rewrites runs/<date>/loan-clarity-list.csv and
runs/<date>/launch/unclear-loan-checks.html (the master list) from them. Rebuild the board afterwards. Stdlib only.
"""
import argparse, csv, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LC_COLS = ["key", "builder", "found", "meaning", "what_would_make_it_clear", "document_ids", "county", "kind", "who"]


def rd(p):
    return list(csv.DictReader(open(p, newline="", encoding="utf-8"))) if os.path.exists(p) else []


def wr(p, rows, cols):
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def board(run):
    p = os.path.join(run, "launch", "allocation.html")
    if not os.path.exists(p):
        return []
    s = open(p, encoding="utf-8").read()
    i = s.find("const D=")
    return json.JSONDecoder().raw_decode(s[i + 8:])[0] if i >= 0 else []


def master_list(run):
    """loan-clarity-list.csv and the master list page: every unsure screen, with what would make it clear."""
    dl = {r["key"]: r for r in rd(os.path.join(run, "decisions-loan.csv"))}
    lc = {r["key"]: r for r in rd(os.path.join(run, "loan-clarity.csv"))}
    grp = {c["sheet_builder"]: c["group_label"] for c in board(run)}
    cand = {r["key"]: r for r in rd(os.path.join(run, "candidates.csv"))}
    out = []
    for k, d in dl.items():
        if d.get("decision") != "unsure":
            continue
        p, pl = cand.get(k, {}), lc.get(k, {})
        no_ent = not (d.get("entity_name_matched") or "").strip()
        out.append({"builder": d["builder"], "project": p.get("project", ""), "metro": p.get("metro", ""),
                    "board_group": grp.get(d["builder"], "not on board"), "result": "NO ENTITY" if no_ent else "UNSURE",
                    "found": pl.get("found") or (d.get("reason") or "")[:160], "meaning": pl.get("meaning", ""),
                    "what_would_make_it_clear": pl.get("what_would_make_it_clear", ""), "document_ids": pl.get("document_ids", ""),
                    "county": pl.get("county") or p.get("county", ""), "kind": pl.get("kind") or "Read loans in Elementix",
                    "who": pl.get("who", ""), "screened": d.get("source", ""), "key": k})
    cols = ["builder", "project", "metro", "board_group", "result", "found", "meaning", "what_would_make_it_clear",
            "document_ids", "county", "kind", "who", "screened", "key"]
    wr(os.path.join(run, "loan-clarity-list.csv"), out, cols)
    tp = os.path.join(ROOT, "scripts", "unclear_loans_template.html")
    with open(os.path.join(run, "loan-clarity-list.csv"), encoding="utf-8") as f:
        csvtxt = f.read()
    J = lambda o: json.dumps(o).replace("<", "\\u003c")
    page = open(tp, encoding="utf-8").read().replace("__DATA__", J(out)).replace("__CSV__", J(csvtxt))
    page = page.replace("Board as of 2026-12-03", "Board as of " + os.path.basename(run))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import facts as F   # the stored loan readings keep their wording; the page reads in the words in force
    open(os.path.join(run, "launch", "unclear-loan-checks.html"), "w", encoding="utf-8").write(F.plain_words(page))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", required=True)
    ap.add_argument("results", nargs="*")
    a = ap.parse_args()
    run = os.path.join(ROOT, "runs", a.date)
    res = {}
    for p in a.results:
        for ln in open(p, encoding="utf-8"):
            if ln.strip():
                x = json.loads(ln)
                res[x["key"].strip()] = x
    dp = os.path.join(run, "decisions-loan.csv")
    dl = rd(dp)
    cols = list(dl[0].keys())
    old, changed = [], []
    for r in dl:
        x = res.get(r["key"].strip())
        if not x:
            continue
        old.append(dict(r))
        was = r["decision"]
        settle = (x.get("what_would_make_it_clear") or "").strip()
        r.update({
            "decision": x.get("decision", r["decision"]), "confidence": str(x.get("confidence", r["confidence"])),
            "entity_name_matched": x.get("entity_name_matched") if x.get("entity_name_matched") is not None else r["entity_name_matched"],
            "entity_id": x.get("entity_id") or r["entity_id"],
            "mortgages_since_count": str(x.get("mortgages_since_count", r["mortgages_since_count"])),
            "site_check_result": x.get("site_check_result") or r["site_check_result"],
            "loan_kind": x.get("loan_kind") or r["loan_kind"], "still_open": x.get("still_open") or r["still_open"],
            "lots_financed": str(x.get("lots_financed") if x.get("lots_financed") not in (None, "") else r["lots_financed"]),
            "mortgage_detail": x.get("mortgage_detail") or r["mortgage_detail"],
            "reason": ". ".join(t.rstrip(".") for t in (x.get("found", ""), x.get("meaning", "")) if t) + "." +
                      (f" Would settle it: {settle}" if settle else ""),
            "source": x.get("checked_at") or f"Elementix, checked {a.date}", "method": "v4 recheck"})
        changed.append((r["builder"], r["key"], was, r["decision"]))
    if old:
        rp = os.path.join(run, "raw", "elementix-recheck", "replaced.csv")
        os.makedirs(os.path.dirname(rp), exist_ok=True)
        wr(rp, rd(rp) + old, cols)
    wr(dp, dl, cols)
    lp = os.path.join(run, "loan-clarity.csv")
    lc = {r["key"]: r for r in rd(lp)}
    for k, x in res.items():
        b = next((r["builder"] for r in dl if r["key"].strip() == k), "")
        row = lc.get(k, {"key": k, "builder": b, "county": ""})
        row.update({"found": x.get("found", ""), "meaning": x.get("meaning", ""),
                    "what_would_make_it_clear": x.get("what_would_make_it_clear", "") if x.get("decision") == "unsure" else "",
                    "document_ids": x.get("document_ids", "") if x.get("decision") == "unsure" else "",
                    "kind": x.get("kind", "") if x.get("decision") == "unsure" else "Settled",
                    "who": x.get("who", "") if x.get("decision") == "unsure" else ""})
        lc[k] = row
    wr(lp, list(lc.values()), LC_COLS)
    out = master_list(run)
    for b, k, w, n in changed:
        print(f"{b} · {k}: {w} -> {n}")
    print(f"{len(changed)} screen(s) updated; {len(out)} still unsure on the master list")
    return 0


if __name__ == "__main__":
    sys.exit(main())
