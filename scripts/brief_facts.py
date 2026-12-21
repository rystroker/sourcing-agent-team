#!/usr/bin/env python3 -I
"""One brief, two views (Ryan, 2026-12-02: "The two should be the same content and framing. combine the two of them and
align them."). The call sheet is the structure and the source: the brief is the same sections, in the same order, as plain
text, rendered from the very card data the call sheet embeds. The sections are read from the call sheet's own template
(scripts/callsheet_body.html), so a row the Strategist thread adds or renames reaches the brief, or fails the check, the
same day. Openers are never printed in either ("the openers will be used to draft the emails, but do not want them in the
briefss or the details section of the call sheets"); they live only in the email drafts.

    python3 -I scripts/brief_facts.py --sheet runs/2026-11-30/launch/ben.html --sheet ...mike.html --out <dir> [--rough <rough-state.json>]
    python3 -I scripts/brief_facts.py --check-template
    python3 -I scripts/brief_facts.py --sheet <sheet> --check <brief dir>

Stdlib only."""
import argparse, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BODY = os.path.join(ROOT, "scripts", "callsheet_body.html")
OPENER_RX = re.compile(r"\bOpener\b|\bopening line\b|You can say|\$3\s?Bn|3 billion", re.I)
MO = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
NOR = "not on record"


def mon(d):
    return f"{MO[int(d[5:7]) - 1]} {d[:4]}" if re.match(r"\d{4}-\d{2}", d or "") else (d or "")


def usd(n):
    if n in (None, ""):
        return NOR
    n = float(n)
    if n == 0:   # an amount of 0 on the record means none recorded (as the call sheet shows it since 2026-12-02)
        return NOR
    return "$" + (f"{n / 1e6:.1f}".rstrip("0").rstrip(".") + "M" if n >= 1e6 else f"{round(n / 1e3)}K")


def clean(t):
    return re.sub(r"\s*\\n\s*|\s*\n\s*", " / ", str(t))


def strip_tags(t):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t or ""))).strip()


# ---------------------------------------------------------------- one renderer per call-sheet row (mirrors the template)
def r_who(c):
    k = c.get("contacts") or []
    return [f"{p['name']}" + (f", {p['title']}" if p.get("title") else "") + f", {p.get('phone') or 'no phone'}"
            + (f", {p['email']}" if p.get("email") else "") for p in k] or "No contact on record. Finding one is the first step."


def r_addr(c):
    return c.get("addr") or NOR


def r_hubspot(c):
    if not c.get("hs"):
        return "Not in HubSpot yet."
    return (f"HubSpot company: {c['hs_name']}" if c.get("hs_name") else "In HubSpot") + (f" · owner: {c['owner']}" if c.get("owner") else "")


def _last(c):
    sp = c.get("spoke")
    if sp:
        return f"{mon(sp.get('date'))}" + (f" · {sp['who']}" if sp.get("who") else "") + f": {sp.get('gist', '')}"
    if c.get("hist"):
        return "The builder has never replied."
    return "No reply on record." + (f" Last outreach on record: {mon(c['last_outreach'])}." if c.get("last_outreach") else "")


def r_attempt(c):
    a = c.get("attempt")
    return f"{mon(a.get('date'))}, {a.get('kind')} by {a.get('who')}: {a.get('gist')}" if a else "None on record."


def _is_reply(h):
    return h.get("direction") == "in" or h.get("kind") == "meeting" or re.search(r"Connected|Verified", h.get("outcome") or "")


def r_history(c):
    H = c.get("history") or []
    out = []
    sp = c.get("spoke")
    if sp:
        out.append(f"Last reply, {mon(sp.get('date'))}" + (f" · {sp['who']}" if sp.get("who") else "") + f": {sp.get('gist', '')}")
    if not H:
        return out or "Nothing logged in HubSpot for this builder."
    kind = {"call": "Call", "email": "Email", "meeting": "Meeting"}
    out.append(f"{len(H)} logged · {sum(1 for h in H if _is_reply(h))} replies, connected calls or meetings · last {H[0]['date']}")
    for h in H[:8]:
        side = " · from them" if h.get("direction") == "in" else (" · from us" if h.get("direction") == "out" else "")
        out.append(f"{h['date']} · {kind.get(h['kind'], h['kind'])}{side} · {h.get('who') or ''} · {html.unescape(h.get('what') or '').strip()}"
                   + (f" · {h['outcome']}" if h.get("outcome") else ""))
    if len(H) > 8:
        out.append(f"+{len(H) - 8} older entries on the call sheet")
    return out


def r_know(c):
    return " ".join(x for x in (c.get("heads"), c.get("note")) if x) or "Nothing on record."


def r_fund_old(c):
    return c.get("fund") or NOR


def r_fund(c):
    L, M, out = c.get("lenders"), c.get("lend_meta"), []
    if L:
        for x in L:
            out.append(f"{x['lender']}: {x.get('loan_count')} loans, total {usd(x.get('total_amount'))}, latest {mon(x.get('latest_date'))}"
                       + (f" ({usd(x['latest_amount'])})" if x.get("latest_amount") else "")
                       + f", {str(x.get('counties') or '').replace(';', ', ')}, still open {x.get('still_open_count') or NOR}")
    elif L is not None:
        out.append(f"No recorded loans since Dec 2024 for {(M or {}).get('entity') or 'the builder'} (Elementix). Loans recorded to other entities may not show here.")
    if M:
        out.append(f"Recorded mortgages since Dec 2024 (Elementix), borrower on record: {M.get('entity')}"
                   + (f" · the {M['partial']} loans" if M.get("partial") else "") + ". A credit line re-recorded counts once per recording.")
    if c.get("fund"):
        out.append(c["fund"])
    return out or NOR


def r_deals(c):
    comps = c.get("comps") or []
    if not comps:
        return "No similar Avenue One deal on record. Don't cite one."
    out = [f"{x['name']}: {x['units']} homes, {x['place']}, {x['product']}" + (f", lender {x['lender']}" if x.get("lender") else "")
           + f", {x['stage']} (LOI {mon(x.get('loi'))})" + (f", {x['flags']}" if x.get("flags") else "") + f", loan {usd(x.get('loan'))}"
           + (f"; {x['why']}" if x.get("why") else "") for x in comps]
    out.append(f"This project is about a {usd(c.get('implied'))} loan ({c.get('lots')} homes × $435K × 75%; the $435K home price is a placeholder).")
    return out


def r_others(c):
    o = c.get("others") or []
    return [f"{clean(x['name'])}: {x['lots']} lots · {x['stage']} · {x['date']} · call window {x['window']}" for x in o] or "None on record."


def r_must(c):
    m = c.get("must") or []
    return (list(m) + ["The Capital Team needs these before it can take the project."]) if m else "Nothing missing on record."


# Labels as the template prints them. Both the 2026-12-01 and the 2026-12-02 call-sheet layouts are covered; a label with
# no renderer fails the check, so a new row cannot silently drop out of the brief.
RENDER = {"Who to call": r_who, "Project address": r_addr, "HubSpot": r_hubspot, "Last time they replied": _last,
          "Our last attempt": r_attempt, "History": r_history, "Know this": r_know, "Funding today": r_fund_old,
          "How they fund today": r_fund, "Deals like this one": r_deals, "Their other projects": r_others,
          "Get on this call to submit": r_must}


def template_labels():
    """The call sheet's sections, in its order. Rows are read by their label; two blocks are not rows (Ryan, 2026-12-06):
    the project's address sits in the headline box (BH.html; the "The project" heading was removed 2026-12-06), and Who to call closes the detail."""
    body = open(BODY, encoding="utf-8").read()
    out = []
    for m in re.finditer(r'<div class="row"><div>([^<]+)</div>|(\$\{BH\.html\})|(<div class="k-whoend">)', body):
        out.append(m.group(1).replace("&#x27;", "'") if m.group(1) else "Project address" if m.group(2) else "Who to call")
    return out


SECTIONS = template_labels()


def why_now(c):
    t = c.get("chart") or ""
    if not t:
        return [c["group_label"]] if c.get("group_label") else []
    pill = re.search(r'class="tcpill[^"]*">(.*?)</div>', t, re.S)
    out = [strip_tags(pill.group(1))] if pill else []
    for kind, txt in re.findall(r'<p class="tc(v|cap|note)">(.*?)</p>', t, re.S):
        b = bullets(strip_tags(txt))
        out += [b] if isinstance(b, str) else [f"- {x}" for x in b]
    return out


def bullets(text):
    """Ryan, 2026-11-30: copy longer than two sentences is bullets (the call sheet's split rule, simplified)."""
    parts, depth, buf = [], 0, ""
    for i, ch in enumerate(text):
        buf += ch
        if ch in "([":
            depth += 1
        elif ch in ")]" and depth:
            depth -= 1
        nxt = text[i + 1:i + 3]
        if not depth and nxt[:1] == " " and (ch == ";" or (ch in ".!?" and len(nxt) == 2 and nxt[1].isupper())):
            parts.append(buf[:-1] if ch == ";" else buf)
            buf = ""
    if buf.strip():
        parts.append(buf)
    parts = [p.strip()[:1].upper() + p.strip()[1:] for p in parts if p.strip()]
    return parts if len(parts) >= 3 else text


def headline(c):
    h2 = c.get("h2") or ""
    hide = re.search(r"permit history not checked|^no identified building permits yet|^building permits are not on record for this county\.$", h2, re.I)
    tag = {"new": "New", "warm": "Warm"}.get(c.get("rel"), "")
    lines = [f"{c['builder']} · {c.get('project')}, {c.get('market')}" + (f" · {tag}" if tag else ""),
             f"{c.get('project')} · {c.get('lots')} lots · {c.get('market')}", c.get("h1") or ""]
    if h2 and not hide:
        lines.append(h2)
    lines.append(f"Topic: {c.get('ask') or NOR}")
    b = c.get("build_check")
    if b:   # the card's own words (callsheet_shared.build_check), first under the title
        lines.insert(1, " ".join(x for x in ("**Confirm they build homes.**", b["missing"], b["records"]) if x))
    return [l for l in lines if l] + why_now(c)


def sections(c):
    return [(lab, RENDER[lab](c)) for lab in SECTIONS]


def render(c, rep):
    h = headline(c)
    out = [f"# {h[0]}", ""] + [x if x.startswith("- ") else f"{x}  " for x in h[1:]] + [""]
    for label, val in sections(c):
        if isinstance(val, str):
            val = bullets(val)
        if isinstance(val, list):
            out += [f"**{label}**"] + [f"- {v}" for v in val] + [""]
        else:
            out += [f"**{label}:** {val}", ""]
    out.append(f"_Rep: {rep}._")
    return "\n".join(out) + "\n"


def slug(s):
    return re.sub(r"-+", "-", re.sub(r"[^A-Za-z0-9]+", "-", s.replace("&", "and"))).strip("-")


def cards_of(sheet_path):
    s = open(sheet_path, encoding="utf-8").read()
    i = s.find("const D=")
    if i < 0:
        raise SystemExit(f"{sheet_path}: no card data")
    d, _ = json.JSONDecoder().raw_decode(s[i + 8:])
    rep = re.search(r"<h1>(.+?) · call sheet</h1>", s)
    return d, (rep.group(1) if rep else "")


def check_template():
    bad = [f"call sheet row '{l}' has no brief renderer in scripts/brief_facts.py" for l in SECTIONS if l not in RENDER]
    if not SECTIONS:
        bad.append("no rows found in scripts/callsheet_body.html")
    return bad


def check_pair(sheet_path, brief_dir):
    cards, rep = cards_of(sheet_path)
    bad = []
    for c in cards:
        p = os.path.join(brief_dir, slug(c["builder"]) + ".md")
        if not os.path.exists(p):
            bad.append(f"{c['builder']}: on the call sheet, no brief"); continue
        text = open(p, encoding="utf-8").read()
        if text != render(c, rep):
            bad.append(f"{c['builder']}: the brief differs from the call sheet's content")
        if OPENER_RX.search(text):
            bad.append(f"{c['builder']}: an opener is printed (Ryan, 2026-12-02: openers only in the email drafts)")
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--sheet", action="append", default=[])
    ap.add_argument("--out")
    ap.add_argument("--rough", help="rough-state.json: Rough builders with no call sheet are listed in INDEX.md as not briefed")
    ap.add_argument("--check-template", action="store_true")
    ap.add_argument("--check", help="brief folder to compare with --sheet")
    a = ap.parse_args()
    if a.check_template or a.check:
        bad = check_template() + [b for s in a.sheet for b in (check_pair(s, a.check) if a.check else [])]
        print("\n".join(bad) or "brief and call sheet aligned: 0 findings")
        return 1 if bad else 0
    if not (a.sheet and a.out):
        ap.error("--sheet and --out, or --check-template")
    bad = check_template()
    if bad:
        print("\n".join(bad)); return 1
    os.makedirs(a.out, exist_ok=True)
    index = ["# Briefs: the call sheet's content, as text (no openers; they are only in the email drafts)", "",
             "| Builder | Rep | Brief |", "|---|---|---|"]
    seen = set()
    for sp in a.sheet:
        cards, rep = cards_of(sp)
        for c in cards:
            f = slug(c["builder"]) + ".md"
            open(os.path.join(a.out, f), "w", encoding="utf-8").write(render(c, rep))
            index.append(f"| {c['builder']} | {rep} | {f} |")
            seen |= {c["builder"].lower(), (c.get("sheet_builder") or "").lower()}
    n = len(index) - 4
    if a.rough and os.path.exists(a.rough):
        st = json.load(open(a.rough, encoding="utf-8"))
        for tag, r in (st.get("reps") or {}).items():
            for s in r.get("slots", []):
                if s.get("status") == "filled" and s["builder"].lower() not in seen:
                    index.append(f"| {s['builder']} | {tag} | not briefed: no call sheet yet |")
    open(os.path.join(a.out, "INDEX.md"), "w", encoding="utf-8").write("\n".join(index) + "\n")
    print(f"wrote {n} briefs to {a.out}; {len(index) - 4 - n} Rough builders listed as not briefed (no call sheet yet)")


if __name__ == "__main__":
    sys.exit(main())
