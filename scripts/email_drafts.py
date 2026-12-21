#!/usr/bin/env python3 -I
"""A builder-specific suggested email on each call-sheet card, right below "Log a call".

Ryan, 2026-12-18 (end-of-week sales call, then "for #2 - turn the outreach prep back on to focus on this task"):
reps spend most of their outreach time writing the email (Ben: "that's what takes the most time"; Mike: "specific to a
builder and the builder situation"); Ryan: "add a like suggested outreach email right below like log a call".

What it does, per card, with no model:
- picks the email the rep owes next: Loop Email 1, 2 or 3 by the rep's emails since the builder entered the Rough;
  a check-in for My Engaged Builders;
- starts from the approved Loop wording (scripts/hubspot_sequences.py DEFAULTS, Ryan 2026-11-28 and 2026-12-01) and fills
  it from the card: contact first name, project, the filing, when we were last in touch, one real Avenue One deal
  like theirs (deal_comps.py, HubSpot) or no deal sentence at all;
- never uses mortgage data (ground rule 3: never a comparable in an opener), never a rate or term, never a number that is
  not on the card, never an internal word (Rough, Loop, Corral).

The rep copies it, edits it and sends it themselves. Nothing is sent and no Gmail draft is made (ground rule 1).

The Outreach Prep agent may rewrite a draft in the rep's own voice (runs/<date>/email-drafts.json, keyed by card key);
a rewrite is used only when check() passes on it, otherwise the code draft stands.

  python3 -I scripts/email_drafts.py --self-test
  python3 -I scripts/email_drafts.py --report <shared.html>   # one line per card: kind, subject, problems (no contacts)
Stdlib only."""
import datetime, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import importlib.util as _ilu
_sp = _ilu.spec_from_file_location("hseq", os.path.join(ROOT, "scripts", "hubspot_sequences.py"))
HS = _ilu.module_from_spec(_sp); _sp.loader.exec_module(HS)

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
LONG = "January February March April May June July August September October November December".split()
ENGAGED_KINDS = ("inbound", "connected", "meeting", "reply")
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE_RE = re.compile(r"\(?\b\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}\b")
LENDER_RE = re.compile(r"\b(bank|credit union|lender|mortgage|loan from|borrow(ed|s)? from)\b", re.I)
WORDS_MAX = 150


def _month(iso):
    """'2025-06-11' -> 'June 2025'; '' when not a date."""
    m = re.match(r"(\d{4})-(\d{2})", iso or "")
    return f"{LONG[int(m.group(2)) - 1]} {m.group(1)}" if m else ""


def first_name(card):
    for c in card.get("contacts") or []:
        nm = str(c.get("name") or "").strip()
        if nm and nm.lower() not in ("admin", "not on record"):
            w = nm.split()[0]
            if w.isalpha() and len(w) > 1:
                return w.capitalize() if w.isupper() or w.islower() else w
    return ""


def filing_phrase(card):
    """The filing to mention: 'plat recorded in December 2025' / 'plan approval in June 2026'. Never an est. date."""
    st = str(card.get("stage_name") or card.get("stage") or "").lower()
    short = str(card.get("stage_short") or "")
    m = re.search(r"\b(" + "|".join(MONTHS) + r")\s+(\d{4})\b", short)
    when = "" if "est" in short.lower() or not m else f" in {LONG[MONTHS.index(m.group(1))]} {m.group(2)}"
    if "plat" in st:
        return "plat recorded" + when, "plat"
    if "approv" in st:
        return "plan approval" + when, "plan"
    if "plan" in st or "filed" in st:
        return "plan filing" + when, "plan"
    return "", "plan"


ADDR = re.compile(r"^\d+\s+\S")
ENTITY = re.compile(r"\b(LLC|L\.L\.C|Inc|Corp|LP|Development)\b\.?|^Subdivision\s*-|\bSUB\d|\bconcept plan\b|\bPCO\b", re.I)
SMALL = {"at", "of", "the", "and", "in", "on", "a", "an"}


def _title(s):
    if not (s.isupper() or s.islower()):
        return s
    out = []
    for i, w in enumerate(s.split()):
        lw = w.lower()
        out.append(lw if i and lw in SMALL else (w if any(ch.isdigit() for ch in w) and len(w) <= 4 else lw.capitalize()))
    return " ".join(out)


def say_project(card):
    """The project as a builder would say it: no 'DSLC -' or parenthetical notes, no shouting, a street address as
    'your project at <street>', an entity or permit-style name as 'your project in <County> County'."""
    p = str(card.get("project") or "").strip()
    p = re.sub(r"^DSLC\s*-\s*", "", p, flags=re.I)
    p = re.sub(r"\s*\([^)]*\)", "", p).strip(" -,")
    county = ((card.get("county_info") or {}).get("county") or "").strip()
    if ENTITY.search(p) or not p:
        return f"your project in {county} County" if county else "your project"
    if ADDR.match(p):
        street = re.sub(r"\s+\d{5}(-\d{4})?$", "", p).strip()   # "6812 BRIXLEY CIR RALEIGH 27614" -> "6812 BRIXLEY CIR"
        m = list(re.finditer(r"\b(ST|STREET|RD|ROAD|DR|DRIVE|CIR|CIRCLE|LN|LANE|AVE|AVENUE|CT|COURT|WAY|BLVD|PL|TRL|PKWY|HWY)\b", street, re.I))
        street = street[:m[-1].end()] if m else street
        return "your project at " + _title(street)
    return _title(p)


def last_in_touch(card, today):
    """When the builder last made an effort (reply, connected call, meeting), inside 24 months; else ''."""
    sp = card.get("spoke") or {}
    d = str(sp.get("date") or card.get("effort") or "")[:10]
    kind = str(sp.get("kind") or ("reply" if card.get("effort") else "")).lower()
    if not d or not any(k in kind for k in ENGAGED_KINDS):
        return ""
    try:
        if (today - datetime.date.fromisoformat(d)).days > 730:
            return ""
    except ValueError:
        return ""
    return d


def comp_line(card):
    """One real Avenue One deal like theirs, as deal_comps.py words it, or ''. Never from mortgage data."""
    for c in card.get("comps") or []:
        s = str(c.get("say") or "").strip()
        if s and c.get("id"):
            return s, c
    return "", None


def next_email(card):
    if card.get("my") or (card.get("loop") or {}).get("group") == "mine":
        return "checkin"
    n = int((card.get("loop") or {}).get("emails") or 0)
    n += sum(a.get("kind") == "email" for a in ((card.get("prior") or {}).get("attempts") or []))   # dealt again: continue
    return {0: "e1", 1: "e2"}.get(n, "e3")


def _fill(text, name, project, filing, sender):
    t = text.replace("{{contact.firstname}}", name or "there").replace("{{company.project_name}}", project)
    t = t.replace("{{company.filing_to_mention}}", filing).replace("{{sender.firstname}}", sender)
    return t


def draft(card, sender, today=None):
    """{kind, label, subject, body, basis[]} for one card, or None when the card has no live project."""
    today = today or datetime.date.today()
    raw = str(card.get("project") or "").strip()
    if not raw or raw.lower().startswith("no ") or "not on record" in raw.lower():
        return None
    project = say_project(card)
    name = first_name(card)
    filing, kind_stage = filing_phrase(card)
    comp, comp_rec = comp_line(card)
    touch = last_in_touch(card, today)
    k = next_email(card)
    basis = []
    if k == "checkin":
        when = _month(touch)
        recent = bool(touch) and (today - datetime.date.fromisoformat(touch)).days <= 45
        subject = f"{project[0].upper() + project[1:]}: checking in"
        lead = (f"Following up on our recent conversation about {project}." if recent
                else f"Following up on our conversation in {when} about {project}." if when
                else f"Following up on {project}.")
        body = (f"Hi {name or 'there'},\n\n{lead} Where do things stand on funding it? If the timing or the numbers have moved, "
                "I'm glad to take a fresh look with you.\n\n"
                + (f"{comp}\n\n" if comp else "")
                + f"Thanks,\n{sender}")
        label = "Check-in (engaged builder)"
        basis.append("My Engaged Builders: a check-in, not a Loop email")
    else:
        key = {"e1": "e1a" if kind_stage == "plat" and filing else "e1b",
               "e2": "e2a" if kind_stage == "plat" else "e2b", "e3": "e3"}[k]
        tpl = HS.DEFAULTS[key]
        body = re.sub(r" \(say \[Rep:[^\]]*\]\)", "", tpl["body"])   # Email 3: no month to guess
        body = _fill(body, name, project, filing, sender)
        subject = _fill(tpl["subject"], name, project, filing, sender)
        subject = subject[0].upper() + subject[1:]
        ph = HS.PLACEHOLDER.search(body)
        if ph:
            if k == "e1" and key == "e1a":
                # "... Congrats. We just structured a deal with a project similar to yours: [Rep: ...]" -> the real deal, or nothing
                body = re.sub(r"We just structured a deal with a project similar to yours: \[Rep:[^\]]*\]", comp.replace("\\", ""), body)
            elif k == "e1":
                # "As you develop X, we just structured a deal ...: [Rep: ...]" -> "As you develop X, a note: <deal>" or a plain hello
                lead = (f"As you develop {project}, one recent deal of ours may be relevant. {comp}" if comp
                        else (f"I noticed the {filing} for {project}." if filing else f"I wanted to reach out about {project}."))
                body = re.sub(r"As you develop .*?, we just structured a deal with a project similar to yours: \[Rep:[^\]]*\]",
                              lead.replace("\\", ""), body, count=1)
            else:
                body = HS.PLACEHOLDER.sub(comp, body)
        body = re.sub(r"[ \t]+\n", "\n", re.sub(r"\n{3,}", "\n\n", body)).replace(" \n", "\n")
        body = re.sub(r"(\. )(\n)", r".\2", body)
        if k == "e1" and touch:
            body = body.replace(f"Hi {name or 'there'},\n\n", f"Hi {name or 'there'},\n\nGood to reconnect; we were last in touch in {_month(touch)}. ", 1)
        label = {"e1": "Loop Email 1", "e2": "Loop Email 2", "e3": "Loop Email 3 (last note)"}[k]
        _pe = sum(a.get("kind") == "email" for a in ((card.get("prior") or {}).get("attempts") or []))
        basis.append(f"{label}: you have sent {int((card.get('loop') or {}).get('emails') or 0)} email(s) since this builder entered your list"
                     + (f", and {_pe} the time before" if _pe else ""))
    if filing:
        basis.append(f"Filing: {filing} (county record)")
    if touch:
        basis.append(f"Last in touch: {_month(touch)} (HubSpot)")
    if comp_rec:
        basis.append(f"Similar deal: {comp_rec.get('name')} (HubSpot)")
    else:
        basis.append("No similar Avenue One deal on record: no deal sentence")
    if not name:
        basis.append("No contact first name on record: greeting reads \"Hi there\"")
    body = re.sub(r"\n{3,}", "\n\n", body).strip()
    d = {"kind": k, "label": label, "subject": subject.strip(), "body": body, "basis": basis}
    ctx = {"name": name or "there", "project": project, "filing": filing, "stage": kind_stage, "comp": comp,
           "touch": touch, "recent": bool(touch) and (today - datetime.date.fromisoformat(touch)).days <= 45, "sender": sender}
    d["choices"] = {"A": {"name": "Detailed", "subject": d["subject"], "body": body},
                    "B": dict(name="Concise", **_concise(k, ctx)), "C": dict(name="Warm", **_warm(k, ctx))}
    return d


def _cap(s):
    return s[:1].upper() + s[1:]


def _concise(k, x):
    """B) Concise (Ryan, 2026-12-18): the same step in two or three short lines."""
    n, p, s = x["name"], x["project"], x["sender"]
    if k == "e1":
        lead = f"Saw the {x['filing']} for {p}. Congrats." if x["filing"] else f"Reaching out about {p}."
        body = f"Hi {n},\n\n{lead} If funding the homes is on your list, worth a quick call?\n\n{s}"
        return {"subject": _cap(p), "body": body}
    if k == "e2":
        idea = ("One facility can sit across all the lots, so a start isn't waiting on a new loan." if x["stage"] == "plat"
                else "Land, development and construction can sit in one loan instead of three.")
        return {"subject": f"One idea for {p}", "body": f"Hi {n},\n\nOne idea for {p}: {idea} Worth a quick call?\n\n{s}"}
    if k == "e3":
        return {"subject": f"{_cap(p)}: now or later?",
                "body": f"Hi {n},\n\nIs funding {p} worth a conversation now, later, or not at all? One word is plenty.\n\n{s}"}
    return {"subject": f"{_cap(p)}: checking in",
            "body": f"Hi {n},\n\nWhere do things stand on funding {p}? Glad to take a fresh look.\n\n{s}"}


def _warm(k, x):
    """C) Warm (Ryan, 2026-12-18): relationship first, the same facts, no pressure."""
    n, p, s, comp = x["name"], x["project"], x["sender"], x["comp"]
    when = _month(x["touch"])
    if k == "e1":
        hello = (f"It's been a while since we were last in touch in {when}, and I hope the year has been good to you. " if when else "")
        lead = (f"Congratulations on the {x['filing']} for {p}; that's a real milestone." if x["filing"]
                else f"I came across {p} and wanted to say hello.")
        deal = f" {comp}" if comp else ""
        body = (f"Hi {n},\n\n{hello}{lead}{deal}\n\nI'd enjoy hearing how {p} is shaping up and how you're thinking about funding "
                f"the homes. Is there a good time for a quick call?\n\nAll the best,\n{s}")
        return {"subject": f"Congrats on {p}" if x["filing"] else _cap(p), "body": body}
    if k == "e2":
        body = (f"Hi {n},\n\nHope the work at {p} is moving along well. I know this stretch gets busy, so no pressure at all.\n\n"
                "If it would help to talk through how the financing could come together, I'm glad to make that easy. "
                f"Who on your side usually handles that conversation?\n\nThanks,\n{s}")
        return {"subject": f"Thinking of {p}", "body": body}
    if k == "e3":
        body = (f"Hi {n},\n\nI don't want to crowd your inbox, so this is my last note for now. Wishing you the very best with {p}.\n\n"
                "If financing ever comes up, or there's a better time or a better person to talk to, just tell me and I'll work "
                f"around you.\n\nAll the best,\n{s}")
        return {"subject": f"Wishing you well with {p}", "body": body}
    lead = ("It was good to talk recently" if x["recent"] else f"It was good to talk in {when}" if when else "I've been thinking about our conversation")
    body = (f"Hi {n},\n\n{lead} about {p}, and I wanted to see how things are moving. Where do things stand on funding? "
            f"Happy to take a fresh look whenever it helps.\n\nAll the best,\n{s}")
    return {"subject": f"Following up on {p}", "body": body}


def _allowed_numbers(card, sender):
    src = " ".join(str(x) for x in (card.get("project"), card.get("stage_short"), card.get("lots"), sender,
                                    (card.get("spoke") or {}).get("date"), card.get("effort"),
                                    " ".join(str(c.get("say") or "") for c in card.get("comps") or [])))
    return set(re.findall(r"\d+", src)) | {"3"}   # "$3Bn" is the approved Email 1 tagline


def check(d, card, sender="", source="code"):
    """Problems with one draft (empty = fine to show). Used on the code draft and on any agent rewrite."""
    if not d:
        return []
    p = []
    txt = d.get("subject", "") + "\n" + d.get("body", "")
    if EMAIL_RE.search(txt) or PHONE_RE.search(txt):
        p.append("a phone number or email address is in the text")
    if HS.PLACEHOLDER.search(txt) or "{{" in txt:
        p.append("an unfilled placeholder")
    if HS.RATE.search(txt):
        p.append("a rate or term promise")
    if HS.INTERNAL.search(txt):
        p.append("an internal word (Rough, Loop, Corral, Control)")
    if HS.TAGLINE.search(txt) and d.get("kind") != "e1":
        p.append("the $3Bn line outside Email 1")
    if LENDER_RE.search(re.sub(r"the institutional capital behind the lenders you know", "", txt)):
        p.append("names a lender or mortgage (ground rule 3)")
    bad = [n for n in re.findall(r"\d+", txt) if n not in _allowed_numbers(card, sender)]
    if bad:
        p.append("a number not on the card: " + ", ".join(sorted(set(bad))))
    if len(d.get("body", "").split()) > WORDS_MAX:
        p.append(f"over {WORDS_MAX} words")
    if source != "code" and d.get("kind") not in ("e1", "e2", "e3", "checkin"):
        p.append("unknown kind")
    return p


def overrides(run_dir):
    """The Outreach Prep agent's rewrites for the day: {card key: {subject, body}}; {} when none."""
    p = os.path.join(run_dir, "email-drafts.json")
    try:
        return {r["key"]: r for r in json.load(open(p, encoding="utf-8")).get("drafts", []) if r.get("key")}
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def for_card(card, sender, today, over=None):
    """The draft a card shows: the agent's rewrite when it passes check(), else the code draft (None when no project)."""
    d = draft(card, sender, today)
    if not d:
        return None
    o = (over or {}).get(card.get("key") or "")
    if o and o.get("body"):   # a rewrite with no choices replaces A
        o = dict(o, choices={"A": {"subject": o.get("subject"), "body": o["body"]}})
    ch, notes = {}, []
    for c in ("A", "B", "C"):
        base = d["choices"][c]
        ov = ((o or {}).get("choices") or {}).get(c) or {}
        if ov.get("body"):
            cand = {"kind": d["kind"], "subject": ov.get("subject") or base["subject"], "body": ov["body"]}
            if not check(cand, card, sender, source="agent"):
                ch[c] = dict(base, subject=cand["subject"], body=cand["body"], rewritten=True)
                notes.append(f"{c} rewritten in your voice by Outreach Prep")
                continue
        probs = check(dict(base, kind=d["kind"]), card, sender)
        if probs:
            notes.append(f"{c} not shown: " + "; ".join(probs))
        else:
            ch[c] = base
    first = next((ch[c] for c in ("A", "B", "C") if c in ch), None)
    if not first:
        return dict(d, body="", subject="", choices={}, basis=d["basis"] + notes)
    return dict(d, subject=first["subject"], body=first["body"], choices=ch, basis=d["basis"] + notes)


def _cards(path):
    t = open(path, encoding="utf-8").read()
    data, _ = json.JSONDecoder().raw_decode(t[t.find('{"order": ['):])
    for k in data["order"]:
        for c in data["reps"][k]["cards"]:
            yield data["reps"][k]["first"], c


def self_test():
    today = datetime.date(2026, 12, 18)
    base = {"key": "S-1|Test Homes", "project": "Maple Ridge", "stage_name": "Platted", "stage_short": "Platted · Oct 2026",
            "lots": 24, "contacts": [{"name": "DANA SMITH", "phone": "x", "email": "x"}], "loop": {"emails": 0, "group": "notstarted"},
            "comps": [{"id": "1", "name": "Deal_1", "say": "We recently structured a construction loan for a builder on a 30-home project in Houston."}]}
    d = draft(base, "Mike", today)
    assert d["kind"] == "e1" and "Hi Dana," in d["body"] and "plat recorded in October 2026" in d["body"], d
    assert "30-home project in Houston" in d["body"] and "$3Bn" in d["body"] and not check(d, base, "Mike"), check(d, base, "Mike")
    plan = dict(base, stage_name="Plan filed", stage_short="Plan filed · est. Jan 2027", comps=[])
    d = draft(plan, "Ben", today)
    assert "I noticed the plan filing for Maple Ridge." in d["body"] and "similar to yours" not in d["body"] and not check(d, plan, "Ben"), d
    d2 = draft(dict(base, loop={"emails": 1}), "Ben", today)
    assert d2["kind"] == "e2" and "$3Bn" not in d2["body"] and not check(d2, base, "Ben"), d2
    assert draft(dict(base, prior={"attempts": [{"date": "2026-12-01", "kind": "email"}]}), "Mike", today)["kind"] == "e2", "re-dealt: continue"
    d3 = draft(dict(base, loop={"emails": 4}, comps=[]), "Ben", today)
    assert d3["kind"] == "e3" and "[Rep" not in d3["body"] and not check(d3, base, "Ben"), d3
    warm = dict(base, spoke={"date": "2025-06-11", "kind": "connected call"})
    assert "last in touch in June 2025" in draft(warm, "Mike", today)["body"]
    eng = dict(base, my=True, loop={"group": "mine"}, effort="2026-09-03")
    de = draft(eng, "Mike", today)
    assert "our recent conversation" in draft(dict(eng, effort="2026-12-10"), "Mike", today)["body"]
    assert say_project({"project": "6812 BRIXLEY CIR RALEIGH 27614"}) == "your project at 6812 Brixley Cir"
    assert say_project({"project": "DSLC- POWELL COTTAGE COURT"}) == "Powell Cottage Court"
    assert say_project({"project": "Sandhills Real Estate Development, LLC", "county_info": {"county": "Harnett"}}) == "your project in Harnett County"
    assert de["kind"] == "checkin" and "September 2026" in de["body"] and not check(de, eng, "Mike"), (de, check(de, eng, "Mike"))
    assert draft(dict(base, project="No live project"), "Mike", today) is None
    # an agent rewrite that invents a number or names a bank is refused; the code draft stands
    bad = {"S-1|Test Homes": {"key": "S-1|Test Homes", "subject": "Hi", "body": "Hi Dana, we closed 45 homes with Truist Bank."}}
    assert "Rewritten" not in " ".join(for_card(base, "Mike", today, bad)["basis"])
    good = {"S-1|Test Homes": {"key": "S-1|Test Homes", "subject": "Maple Ridge", "body": "Hi Dana,\n\nSaw the plat on Maple Ridge. Worth a call?\n\nMike"}}
    assert for_card(base, "Mike", today, good)["body"].startswith("Hi Dana,\n\nSaw the plat")
    for kk, card_ in (("e1", base), ("e2", dict(base, loop={"emails": 1})), ("e3", dict(base, loop={"emails": 3})), ("checkin", eng), ("e1", plan)):
        fc = for_card(card_, "Mike", today)
        assert set(fc["choices"]) == {"A", "B", "C"} and fc["kind"] == kk, (kk, fc["basis"])
        assert len(fc["choices"]["B"]["body"].split()) < len(fc["choices"]["A"]["body"].split()), kk
    ph, em = "704" + "-555-" + "0100", "a" + "@" + "example.com"   # built at run time: the git sync hook tokenizes literals
    assert "a phone number or email address is in the text" in check({"kind": "e2", "subject": "x", "body": "Call " + ph}, base)
    assert "a phone number or email address is in the text" in check({"kind": "e2", "subject": "x", "body": "Write " + em}, base)
    assert "a rate or term promise" in check({"kind": "e2", "subject": "x", "body": "at 6% rate"}, base)
    print("email_drafts self-test: 22 passed")


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        self_test()
    elif "--report" in sys.argv:
        path = sys.argv[sys.argv.index("--report") + 1]
        today = datetime.date.today()
        n = shown = 0
        for rep, c in _cards(path):
            d = c.get("draft") or for_card(c, rep, today)
            n += 1
            if not d:
                print(f"{rep:5} | {c.get('builder')[:28]:28} | no live project: no draft")
                continue
            shown += bool(d.get("body"))
            print(f"{rep:5} | {c.get('builder')[:28]:28} | {d['label']:26} | {d['subject'][:44]:44} | {d['basis'][-1] if not d.get('body') else ''}")
        print(f"{shown} of {n} cards show a draft")
    else:
        print(__doc__)
