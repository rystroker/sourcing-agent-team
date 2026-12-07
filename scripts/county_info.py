#!/usr/bin/env python3 -I
"""County recorder notes for the Call Sheets (Ryan, 2026-12-07: "add a section to project details that gives Important
Inside Information about the county recorder process In the county where the filings are being pulled from. It should be
a small section, In smaller font In a section at the bottom of the Call Sheets project detail window ... a grey box").

Two kinds of notes, each with its source:
  process  research/county-process/*.json   who approves a plat, where it is recorded, timing (official county pages)
  our data reference/keenan-sheet.md        what our county data can and cannot show for this county

    python3 -I scripts/county_info.py --test
Stdlib only."""
import glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEENAN = "Keenan's sheet notes (reference/keenan-sheet.md)"
# Known gaps in Keenan's county data (reference/keenan-sheet.md, "Known gaps")
NO_MORTGAGES = {"Wake"}
FEW_PERMITS = {"Chatham", "Franklin", "York", "Union"}
_CACHE = None


def _load():
    global _CACHE
    if _CACHE is None:
        _CACHE = {}
        for p in sorted(glob.glob(os.path.join(ROOT, "research", "county-process", "*.json"))):
            d = json.load(open(p, encoding="utf-8"))
            for name, c in (d.get("counties") or {}).items():
                c = dict(c)
                c["researched_on"] = d.get("researched_on", "")
                _CACHE[name.replace(" County", "").strip()] = c
    return _CACHE


def info(county):
    """{county, state, recorder, notes:[{text, source}], data:[{text, source}], researched_on} or None."""
    k = (county or "").replace(" County", "").strip()
    if not k:
        return None
    c = _load().get(k, {})
    notes = [{"text": n["text"].strip(), "source": n.get("source_url", "")} for n in c.get("notes", [])
             if (n.get("text") or "").strip() and str(n.get("source_url", "")).startswith("https://")]
    data = []
    if k in NO_MORTGAGES:
        data.append({"text": "Our data has no recorded mortgages for this county: the loan screen cannot run, so ask how they fund.", "source": KEENAN})
    if k in FEW_PERMITS:
        data.append({"text": "The county publishes few building permits: our stage is read from home sales, so it can lag.", "source": KEENAN})
    if not (notes or data):
        return None
    return {"county": k, "state": c.get("state", ""), "recorder": c.get("recorder", ""), "notes": notes[:3], "data": data,
            "researched_on": c.get("researched_on", "")}


def _test():
    global _CACHE
    _CACHE = {"Wake": {"state": "NC", "recorder": "Wake County Register of Deeds", "researched_on": "2026-12-07",
                       "notes": [{"text": "A", "source_url": "https://x"}, {"text": "B", "source_url": "http://bad"}]}}
    w = info("Wake County")
    assert w["recorder"].startswith("Wake") and len(w["notes"]) == 1 and len(w["data"]) == 1, w
    assert info("Union")["data"][0]["text"].startswith("The county publishes few"), info("Union")
    assert info("Nowhere") is None and info("") is None
    _CACHE = None
    print("county_info self-test: PASS")


if __name__ == "__main__":
    if "--test" in sys.argv:
        _test()
    else:
        print(json.dumps({k: info(k) for k in sorted(_load())}, indent=1)[:4000])
