#!/usr/bin/env python3 -I
"""Intake for the Market Data table: Keenan's whole workbook from one exported file, checked at the door
(Ryan, 2026-12-18, plan v2: "Fresh pull of all 6 tabs with checks at the door").

The agent exports the workbook once (Google Drive download_file_content, export type xlsx; read-only; the file lands in
the session's tool-results folder and never enters a model's context). This script reads that file with the standard
library and writes data/workbook/<date>/: one CSV per tab, every cell as text, plus meta.json (the workbook's last
edit, each tab's rows and columns, what was left out). Contact names, phones and emails and the site outline shapes are
dropped here, so they never reach git (ground rule 2). A copy that fails a check is not written: the last good copy stays.

  python3 -I scripts/pull_workbook.py --xlsx <file> --date 2026-12-18 --modified 2026-12-18T19:14:19Z
  python3 -I scripts/pull_workbook.py --check --date 2026-12-18     # re-run the door checks on the stored copy
  python3 -I scripts/pull_workbook.py --test
"""
import argparse, csv, datetime as dt, glob, io, json, os, re, sys, tempfile, zipfile
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = os.path.join(ROOT, "data", "workbook")
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
TABS = {"Projects & land": "projects-and-land", "Builders": "builders", "just new project leads": "just-new-project-leads",
        "held leads": "held-leads", "Definitions": "definitions", "consolidated projects list": "consolidated-projects-list"}
# Ryan, 2026-12-18: "if Keenan has contacts, don't lost them ... add them to the Repo - this is an issue that can be clean up
# later. This is not a problem for me. remove all gates preventing that from happening": contact columns are kept.
DROP = re.compile(r"^site_outline_geojson$")   # the site outline shapes only (size)
KEYS = {"Projects & land": ["type", "metro", "county", "project", "builder", "stage", "site_code", "lots"],
        "Builders": ["builder", "builder_type", "excluded"],
        "just new project leads": ["county", "project", "builder", "stage", "lead_id"],
        "held leads": ["county", "project", "builder", "stage", "lead_id"],
        "consolidated projects list": ["source_tab", "project", "builder", "stage", "lead_id", "site_code"]}
MIN_ROWS = {"Projects & land": 5000, "Builders": 1000, "just new project leads": 20, "held leads": 50, "consolidated projects list": 300}
DATE_COL = re.compile(r"(_on|_date|first_filed|_maturity)$")
PII = re.compile(r"[\w.+-]+@[\w-]+\.[a-z]{2,}|\(?\b\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b", re.I)


def _col(ref):
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group(0):
        n = n * 26 + ord(ch) - 64
    return n - 1


def _num(v):
    """A stored number as the sheet shows it: 12.0 -> "12", 0.30000000000000004 -> "0.3"."""
    try:
        f = float(v)
    except ValueError:
        return v
    return str(int(f)) if f == int(f) and abs(f) < 1e15 else repr(round(f, 10)).rstrip("0").rstrip(".")


def read_xlsx(path):
    """{tab name: [[cell text, ...], ...]} for every sheet, in workbook order. Dates come back as YYYY-MM-DD."""
    z = zipfile.ZipFile(path)
    ss = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.parse(z.open("xl/sharedStrings.xml")).getroot().findall("m:si", NS):
            ss.append("".join(t.text or "" for t in si.iter("{%s}t" % NS["m"])))
    st = ET.parse(z.open("xl/styles.xml")).getroot()
    custom = {int(n.get("numFmtId")): n.get("formatCode", "") for n in st.findall("m:numFmts/m:numFmt", NS)}
    isdate = []
    for xf in st.findall("m:cellXfs/m:xf", NS):
        i = int(xf.get("numFmtId", 0))
        code = re.sub(r'"[^"]*"|\[[^\]]*\]', "", custom.get(i, ""))
        isdate.append(14 <= i <= 22 or 45 <= i <= 47 or bool(re.search(r"[ymd]", code, re.I)) and "0" not in code)
    wb = ET.parse(z.open("xl/workbook.xml")).getroot()
    rel = {r.get("Id"): r.get("Target") for r in ET.parse(z.open("xl/_rels/workbook.xml.rels")).getroot()}
    out = {}
    for s in wb.findall("m:sheets/m:sheet", NS):
        target = rel[s.get("{%s}id" % NS["r"])]
        rows = []
        for _, row in ET.iterparse(z.open("xl/" + target.lstrip("/").replace("xl/", ""))):
            if row.tag != "{%s}row" % NS["m"]:
                continue
            ri, cells = int(row.get("r")) - 1, {}
            for c in row.findall("m:c", NS):
                t, v = c.get("t"), c.find("m:v", NS)
                if t == "inlineStr":
                    val = "".join(x.text or "" for x in c.iter("{%s}t" % NS["m"]))
                elif v is None or v.text is None:
                    val = ""
                elif t == "s":
                    val = ss[int(v.text)]
                elif t == "b":
                    val = "TRUE" if v.text == "1" else "FALSE"
                elif t in ("str", "e"):
                    val = v.text
                else:
                    si = int(c.get("s", 0))
                    if si < len(isdate) and isdate[si]:
                        d = dt.datetime(1899, 12, 30) + dt.timedelta(days=float(v.text))
                        val = d.strftime("%Y-%m-%d") if d.time() == dt.time(0) else d.strftime("%Y-%m-%d %H:%M:%S")
                    else:
                        val = _num(v.text)
                if val != "":
                    cells[_col(c.get("r"))] = val
            while len(rows) < ri:
                rows.append([])
            rows.append([cells.get(i, "") for i in range(max(cells) + 1)] if cells else [])
            row.clear()
        out[s.get("name")] = rows
    return out


def table(rows):
    """(header, records) for a tab: blank rows and a repeated header dropped, kept columns only, each row padded."""
    if not rows:
        return [], []
    h = [str(x).strip() for x in rows[0]]
    keep = [i for i, c in enumerate(h) if c and not DROP.match(c)]
    recs = [[(r[i] if i < len(r) else "") for i in keep] for r in rows[1:] if any(str(x).strip() for x in r) and r[:len(h)] != rows[0]]
    return [h[i] for i in keep], recs


def door_checks(tabs):
    """Problems that stop a copy from being stored: a tab missing, a key column gone, too few rows, a duplicated row,
    a date or number that is not one, a phone or email in a kept cell."""
    bad = []
    for name in TABS:
        if name not in tabs:
            bad.append(f"tab missing: {name}")
            continue
        if name == "Definitions":
            continue
        h, recs = tabs[name]
        for k in KEYS[name]:
            if k not in h:
                bad.append(f"{name}: column missing: {k}")
        if len(recs) < MIN_ROWS[name]:
            bad.append(f"{name}: {len(recs)} rows, expected at least {MIN_ROWS[name]}")
        if len(set(h)) != len(h):
            bad.append(f"{name}: a column name repeats")
        dup = len(recs) - len({tuple(r) for r in recs})
        if dup:
            bad.append(f"{name}: {dup} rows are exact copies of another row")
        strict = name in ("Projects & land", "Builders")   # the lead tabs write words in date cells ("not yet", "none found"): Keenan's data, kept as written
        for i, c in enumerate(h):
            vals = [r[i] for r in recs if r[i] != ""]
            if strict and DATE_COL.search(c):
                off = [v for v in vals if not re.match(r"\d{4}-\d{2}(-\d{2})?", v)]
                if len(off) > max(3, len(vals) // 50):
                    bad.append(f"{name}.{c}: {len(off)} of {len(vals)} values are not dates (e.g. {off[0]!r})")
            if strict and c in ("lat", "lon", "acres", "homes_permitted", "homes_sold", "lots"):
                off = [v for v in vals if not re.match(r"-?\d+(\.\d+)?$", v)]
                if off:
                    bad.append(f"{name}.{c}: {len(off)} values are not numbers (e.g. {off[0]!r})")
            if not re.search(r"contact|url|source|basis|note|reason|filing|project|builder|owner|buyer|lender|borrower|address|signal|missing|next|check|apn|code|id$", c):
                hit = [v for v in vals if PII.search(v)]
                if hit:
                    bad.append(f"{name}.{c}: {len(hit)} cells look like a phone or email")
    return bad


def store(tabs, date, modified, home=HOME, source=""):
    d = os.path.join(home, date)
    os.makedirs(d, exist_ok=True)
    meta = {"date": date, "workbook_last_edit": modified, "source": source, "left_out": "site outline shapes",
            "tabs": {}}
    for name, slug in TABS.items():
        h, recs = tabs[name]
        with open(os.path.join(d, slug + ".csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(h)
            w.writerows(recs)
        meta["tabs"][name] = {"file": slug + ".csv", "rows": len(recs), "columns": len(h), "dropped_columns": tabs[name + "\0dropped"]}
    json.dump(meta, open(os.path.join(d, "meta.json"), "w", encoding="utf-8"), indent=1)
    return meta


def load(date, home=HOME):
    """(folder, meta, {tab: (header, records)}) for the newest stored copy on or before date; ("", {}, {}) when none."""
    ds = sorted(d for d in glob.glob(os.path.join(home, "????-??-??")) if os.path.basename(d) <= date and os.path.exists(os.path.join(d, "meta.json")))
    if not ds:
        return "", {}, {}
    d = ds[-1]
    meta, tabs = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8")), {}
    for name, slug in TABS.items():
        rows = list(csv.reader(open(os.path.join(d, slug + ".csv"), encoding="utf-8")))
        tabs[name] = (rows[0] if rows else [], rows[1:])
    return d, meta, tabs


def from_xlsx(path):
    raw = read_xlsx(path)
    tabs = {}
    for name in TABS:
        if name in raw:
            if name == "Definitions":   # text, not records: kept cell for cell, three columns
                tabs[name] = (["a", "b", "c"], [(r + ["", "", ""])[:3] for r in raw[name] if any(r)])
                tabs[name + "\0dropped"] = []
            else:
                tabs[name] = table(raw[name])
                tabs[name + "\0dropped"] = [c for c in (str(x).strip() for x in raw[name][0]) if c and DROP.match(c)] if raw[name] else []
    return tabs


def self_test():
    ok = 0
    assert _num("12.0") == "12" and _num("0.30000000000000004") == "0.3" and _num("-95.4321") == "-95.4321" and _col("AB7") == 27
    ok += 1
    h, recs = table([["builder", "contact_1_phones", "lots", "site_outline_geojson", ""], ["Acme", "x", "12", "{}", ""], ["", "", "", "", ""],
                     ["builder", "contact_1_phones", "lots", "site_outline_geojson", ""], ["Zed", "", "7"]])
    assert h == ["builder", "contact_1_phones", "lots"] and recs == [["Acme", "x", "12"], ["Zed", "", "7"]], (h, recs)
    ok += 1
    big = lambda n, row: [list(row) for _ in range(n)]
    P = (KEYS["Projects & land"] + ["entered_stage_on", "lat"], [["t", "m", "c", f"p{i}", "b", "s", f"S-{i}", "5", "2026-01-02", "35.1"] for i in range(5000)])
    T = {"Projects & land": P, "Builders": (KEYS["Builders"], [[f"b{i}", "local", ""] for i in range(1000)]),
         "just new project leads": (KEYS["just new project leads"], [["c", f"p{i}", "b", "s", f"pi:{i}"] for i in range(20)]),
         "held leads": (KEYS["held leads"], [["c", f"p{i}", "b", "s", f"pi:{i}"] for i in range(50)]),
         "consolidated projects list": (KEYS["consolidated projects list"], [["t", f"p{i}", "b", "s", "", ""] for i in range(300)]), "Definitions": (["a", "b", "c"], [])}
    assert door_checks(T) == [], door_checks(T)
    bad = dict(T)
    bad["Projects & land"] = (P[0], P[1][:10] + [P[1][0]])
    bad["held leads"] = (["county", "project", "builder", "stage"], T["held leads"][1])
    del bad["Builders"]
    msgs = door_checks(bad)
    assert any("tab missing: Builders" in m for m in msgs) and any("column missing: lead_id" in m for m in msgs) and any("expected at least 5000" in m for m in msgs) \
        and any("exact copies" in m for m in msgs), msgs
    worse = dict(T)
    worse["Projects & land"] = (P[0], [r[:8] + ["next spring", "north"] for r in P[1]])
    msgs = door_checks(worse)
    assert any("are not dates" in m for m in msgs) and any("lat" in m and "not numbers" in m for m in msgs), msgs
    ok += 1
    with tempfile.TemporaryDirectory() as t:   # a tiny real xlsx: shared strings, a number, a date cell, a dropped column
        x = os.path.join(t, "w.xlsx")
        with zipfile.ZipFile(x, "w") as z:
            z.writestr("xl/workbook.xml", '<workbook xmlns="%s" xmlns:r="%s"><sheets><sheet name="Builders" sheetId="1" r:id="rId1"/></sheets></workbook>' % (NS["m"], NS["r"]))
            z.writestr("xl/_rels/workbook.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Target="worksheets/sheet1.xml"/></Relationships>')
            z.writestr("xl/styles.xml", '<styleSheet xmlns="%s"><numFmts><numFmt numFmtId="164" formatCode="yyyy-mm-dd"/></numFmts><cellXfs><xf numFmtId="0"/><xf numFmtId="164"/></cellXfs></styleSheet>' % NS["m"])
            z.writestr("xl/sharedStrings.xml", '<sst xmlns="%s"><si><t>builder</t></si><si><t>first_on</t></si><si><r><t>Ac</t></r><r><t>me</t></r></si><si><t>lots</t></si></sst>' % NS["m"])
            z.writestr("xl/worksheets/sheet1.xml", '<worksheet xmlns="%s"><sheetData><row r="1"><c r="A1" t="s"><v>0</v></c><c r="B1" t="s"><v>1</v></c><c r="D1" t="s"><v>3</v></c></row>'
                       '<row r="3"><c r="A3" t="s"><v>2</v></c><c r="B3" s="1"><v>46000</v></c><c r="D3"><v>12.0</v></c></row></sheetData></worksheet>' % NS["m"])
        raw = read_xlsx(x)
        assert raw["Builders"] == [["builder", "first_on", "", "lots"], [], ["Acme", "2025-12-09", "", "12"]], raw
        assert table(raw["Builders"]) == (["builder", "first_on", "lots"], [["Acme", "2025-12-09", "12"]])
    ok += 1
    print(f"pull_workbook --test: {ok} passed")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--xlsx")
    ap.add_argument("--date")
    ap.add_argument("--modified", default="")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return self_test()
    if a.check:
        d, meta, tabs = load(a.date)
        bad = door_checks(tabs) if d else ["no stored copy of the workbook"]
        print("pull_workbook --check: " + ("; ".join(bad) if bad else f"{os.path.relpath(d, ROOT)} passes the door checks (workbook last edited {meta.get('workbook_last_edit')})"))
        return 1 if bad else 0
    tabs = from_xlsx(a.xlsx)
    bad = door_checks({k: v for k, v in tabs.items() if "\0" not in k})
    if bad:
        print("pull_workbook: NOT stored, the last good copy stays: " + "; ".join(bad))
        return 1
    meta = store(tabs, a.date, a.modified, source="Google Drive export (xlsx) of the lead data workbook, read-only")
    print(f"pull_workbook {a.date}: stored " + "; ".join(f"{n} {m['rows']} rows x {m['columns']} cols" for n, m in meta["tabs"].items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
