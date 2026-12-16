#!/usr/bin/env python3
"""One set of checks a builder must pass to be offered on the Allocation Pool and to load into a Rough (D-047).

Ryan, 2026-12-16: "stop asking me to make a call on individual builders ... Otherwise assume you should not allow it to
progress". The Pool board (make_launch_sheets.py) and the loader (load_picks.py) both call gate(), so a builder the
loader would refuse is never offered for a pick, and nobody asks Ryan about it.

  company   registry.best_company (merged ids, this team's creates), never the call list's column alone
  contact   a phone or email on record: the live HubSpot board pull, the call list's phones.csv, or Keenan's leads tab
  loan      a project marked "not loan-screened" waits for the screen
  one slot  a HubSpot company already in a Rough under another name is not loaded twice

  python3 -I scripts/pick_gates.py --test
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))


class Gates:
    def __init__(self, run_dir, state=None):
        import facts as F
        self.F = F
        self.on = F.contacts_on_record(os.path.join(run_dir, "phones.csv"))
        self.leads = F.lead_contacts()
        p = os.path.join(run_dir, "launch", "board-hubspot.json")
        b = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
        self.hs_name, self.hs_id = {}, {}
        for k, v in b.items():
            if k.startswith("_") or not isinstance(v, dict):
                continue
            ok = any((c.get("phone") or c.get("email")) for c in (v.get("contacts") or []))
            self.hs_name[F.bkey(k)] = self.hs_name.get(F.bkey(k), False) or ok
            cid = str(v.get("hubspot_company_id") or v.get("company_id") or "")
            if cid:
                self.hs_id[cid] = self.hs_id.get(cid, False) or ok
        self.state = state

    def company(self, builder, hint=""):
        try:
            import registry as REG
            return REG.best_company(name=builder, hubspot_id=hint or None) or hint or ""
        except Exception:
            return hint or ""

    def contact(self, builder, cid):
        F = self.F
        return bool(self.hs_id.get(str(cid)) or self.hs_name.get(F.bkey(builder)) or F.reachable(cid, self.on)
                    or any(self.leads.get(F.bkey(builder), (False, False))))

    def reason(self, builder, hint="", flag=""):
        """'' when the builder may be offered and loaded, else the plain reason it may not."""
        cid = self.company(builder, hint)
        if not cid:
            return "no HubSpot company on record"
        if not self.contact(builder, cid):
            return "no phone or email on record"
        if "not loan-screened" in str(flag or ""):
            return "project not loan-screened yet"
        if self.state:
            for tag, rep in (self.state.get("reps") or {}).items():
                for s in rep.get("slots") or []:
                    if s.get("status") == "filled" and str(s.get("company_id") or "") == str(cid) and s.get("builder") != builder:
                        return f"its HubSpot company is already in {tag}'s Rough as {s.get('builder')}"
        return ""


def self_test():
    import tempfile
    d = tempfile.mkdtemp(); os.makedirs(os.path.join(d, "launch"))
    json.dump({"_date": "x", "Alpha Homes": {"hubspot_company_id": "1", "contacts": [{"phone": "[phone:x]", "email": ""}]},
               "Beta Homes": {"hubspot_company_id": "2", "contacts": [{"phone": "", "email": ""}]}},
              open(os.path.join(d, "launch", "board-hubspot.json"), "w"))
    g = Gates(d, {"reps": {"ben": {"slots": [{"status": "filled", "company_id": "1", "builder": "Alpha Homes LLC"}]}}})
    g.company = lambda b, h="": {"Alpha Homes": "1", "Beta Homes": "2"}.get(b, h)
    ok = g.reason("Beta Homes") == "no phone or email on record"
    ok &= g.reason("Gamma Homes") == "no HubSpot company on record"
    ok &= g.reason("Alpha Homes").startswith("its HubSpot company is already in ben")
    g.state = None
    ok &= g.reason("Alpha Homes") == "" and g.reason("Alpha Homes", flag="stale; not loan-screened (tier 4)").startswith("project not")
    print("pick_gates self-test:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(self_test() if "--test" in sys.argv else 0)
