#!/usr/bin/env python3 -I
"""One brief, two views (Ryan, 2026-12-02: "The two should be the same content and framing. combine the two of them and
align them."). The call sheet is the structure; the brief is the same sections, in the same order, as plain text, rendered
from the very card data the call sheet embeds. Openers are never printed in either ("the openers will be used to draft the
emails, but do not want them in the briefss or the details section of the call sheets"); they live only in the email drafts.

    python3 -I scripts/brief_facts.py --sheet runs/2026-11-30/launch/ben.html --out <dir>   # one .md per builder + INDEX.md
    python3 -I scripts/brief_facts.py --check-template                                      # call-sheet rows == SECTIONS

Stdlib only."""
import argparse, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BODY = os.path.join(ROOT, "scripts", "callsheet_body.html")

# The one list of sections. scripts/callsheet_body.html prints exactly these rows, in this order (checked by code).
SECTIONS = ["Project address", "Who to call", "HubSpot", "Last time they replied", "Our last attempt", "Know this",
            "Funding today", "Lenders they've used", "Deals like this one", "Their other projects", "Get on this call to submit"]

# Words that mark an opener or a scripted first line. Neither view may carry one.
OPENER_RX = re.compile(r"\bOpener\b|\bopening line\b|You can say|\$3\s?Bn|3 billion", re.I)

MO = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
NOR = "not on record"


def mon(d):
    return f"{MO[int(d[5:7]) - 1]} {d[:4]}" if re.match(r"\d{4}-\d{2}-\d{2}", d or "") else (d or "")


def usd(n):
    if n is None:
        return NOR
    return "$" + (f"{n / 1e6:.1f}".rstrip("0").rstrip(".") + "M" if n >= 1e6 else f"{round(n / 1e3)}K")


def clean(t):
    return re.sub(r"\s*\\n\s*|\s*\n\s*", " / ", str(t))


LENDER_TAIL = "Recorded loans only: a talking point, never a reason a builder is on your list."


def _fold(name):
    return re.sub(r"^the\s+", "", name.strip(), flags=re.I).lower()


def lenders_text(card):
    """The builder's recorded lenders (Elementix), outreach intel only (CLAUDE.md ground rule 3 b). Never a ranking input.
    Same text on the call sheet and in the brief (UX Lead gate, 2026-12-02: one spelling per lender, top 3, caveats)."""
    h = card.get("lenders")
    if not h:
        return f"Not checked yet. {LENDER_TAIL}"
    cav = [h["rep_caveat"]] if h.get("rep_caveat") else []
    if re.search(r"no mortgage data", card.get("fund") or "", re.I) and h.get("lenders"):
        cav.append("These loans were recorded in other counties; this project's county has no mortgage records.")
    if h.get("status") == "entity not found":
        return f"No recorded company found for this builder, so no loan history on record. {LENDER_TAIL}"
    merged = {}
    for x in h.get("lenders") or []:
        m = merged.setdefault(_fold(x["lender"]), {"lender": re.sub(r"^The\s+", "", x["lender"]), "loans": 0, "first": x.get("first"), "last": x.get("last")})
        m["loans"] += x["loans"]
        m["first"] = min(filter(None, [m["first"], x.get("first")]), default=None)
        m["last"] = max(filter(None, [m["last"], x.get("last")]), default=None)
    rows = sorted(merged.values(), key=lambda m: (-m["loans"], m["last"] or ""))
    if not rows:
        return " ".join(["No recorded loans since 2021."] + cav + [LENDER_TAIL])
    parts = []
    for x in rows[:3]:
        span = mon(x["first"]) if x["first"] == x["last"] else f"{mon(x['first'])} to {mon(x['last'])}"
        parts.append(f"{x['lender']}: {x['loans']} loan{'s' if x['loans'] != 1 else ''}, {span}")
    more = f" Plus {len(rows) - 3} more." if len(rows) > 3 else ""
    return " ".join(["; ".join(parts) + f".{more}"] + cav + [f"Public records since 2021, may be incomplete, checked {mon(h.get('checked', ''))}.",
                                                              "Ask who funds them now.", LENDER_TAIL])


def last_text(card):
    sp = card.get("spoke")
    if sp:
        return f"{mon(sp.get('date'))}" + (f" · {sp['who']}" if sp.get("who") else "") + f": {sp.get('gist', '')}"
    if card.get("hist"):
        return "The builder has never replied."
    return "No reply on record." + (f" HubSpot's last-contacted date: {mon(card['last_outreach'])} (not a logged attempt)." if card.get("last_outreach") else "")


def past_deal(card):
    """A plain fact about one similar Avenue One deal; never a scripted line (UX Lead gate, 2026-12-02)."""
    c = (card.get("comps") or [None])[0]
    if not c:
        return ""
    return f"Past deal to mention: {c['product']}, {c['units']} homes, {c['place']}, {'terms issued' if c['stage'] in ('Lost/Dead', 'HOLD') else c['stage']}."


def size_note(card):
    return (f"Rough size only: about a {usd(card.get('implied'))} loan ({card.get('lots')} homes × $435K × 75%; "
            "the $435K home price is a placeholder).")


def others_shown(card):
    o = [dict(x, name=clean(x["name"])) for x in card.get("others") or []]
    return o[:5], max(0, len(o) - 5)


def why_now(card):
    """The call-window block's text (status pill, chart caption, Why now), as the call sheet shows it."""
    t = card.get("chart") or ""
    if not t:
        return [card["group_label"]] if card.get("group_label") else []
    pill = re.search(r'class="[^"]*tcpill[^"]*"[^>]*>(.*?)</', t, re.S)
    out = [re.sub(r"<[^>]+>", "", pill.group(1)).strip()] if pill else []
    w = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<li>", " \u2022 ", t)))
    if "Why now:" in w:
        b = bullets(re.sub(r"\s*\u2022\s*", " ", w[w.index("Why now:"):]).strip())
        out += [b] if isinstance(b, str) else [b[0]] + [f"- {x}" for x in b[1:]]
    return out


def bullets(text):
    """Ryan, 2026-11-30: copy longer than two sentences is bullets (the call sheet's split rule, simplified)."""
    parts, depth, buf = [], 0, ""
    for i, ch in enumerate(text):
        buf += ch
        depth += ch in "([" and 1 or (-1 if ch in ")]" and depth else 0)
        nxt = text[i + 1:i + 3]
        if not depth and (ch == ";" or (ch in ".!?" and len(nxt) == 2 and nxt[0] == " " and nxt[1].isupper())) and nxt[:1] == " ":
            parts.append(buf[:-1] if ch == ";" else buf); buf = ""
    if buf.strip():
        parts.append(buf)
    parts = [p.strip()[:1].upper() + p.strip()[1:] for p in parts if p.strip()]
    return parts if len(parts) >= 3 else text


def sections(card):
    """Plain-text value of every section, from the card the call sheet renders. Mirrors scripts/callsheet_body.html."""
    c = card.get("contacts") or []
    ppl = [f"{k['name']}" + (f", {k['title']}" if k.get("title") else "") + f", {k.get('phone') or 'no phone'}"
           + (f", {k['email']}" if k.get("email") else "") for k in c] or "No contact on record. Finding one is the first step."
    last = last_text(card)
    at = card.get("attempt")
    att = f"{mon(at.get('date'))}, {at.get('kind')} by {at.get('who')}: {at.get('gist')}" if at else "None on record."
    know = " ".join(x for x in (card.get("heads"), card.get("note")) if x) or "Nothing on record."
    if card.get("hs"):
        hs = (f"HubSpot company: {card['hs_name']}" if card.get("hs_name") else "In HubSpot") + (f" · owner: {card['owner']}" if card.get("owner") else "")
    else:
        hs = "Not in HubSpot yet."
    comps = card.get("comps") or []
    if comps:
        deals = [f"{x['name']}: {x['units']} homes, {x['place']}, {x['product']}, {x['stage']}, loan {usd(x.get('loan'))}" for x in comps] + [
            past_deal(card), "Never name the other builder, the amount or a rate.", size_note(card)]
    else:
        deals = "No similar Avenue One deal on record. Don't cite one."
    shown, extra = others_shown(card)
    oth = ([f"{clean(o['name'])}: {o['lots']} lots · {o['stage']} · {o['date']} · call window {o['window']}" for o in shown]
           + ([f"+{extra} older"] if extra else [])) or "None on record."
    must = card.get("must") or []
    get = (list(must) + ["The Capital Team needs these before it can take the project."]) if must else "Nothing missing on record."
    vals = {"Project address": card.get("addr") or NOR, "Who to call": ppl, "HubSpot": hs, "Last time they replied": last,
            "Our last attempt": att, "Know this": know, "Funding today": card.get("fund") or NOR,
            "Lenders they've used": lenders_text(card), "Deals like this one": deals, "Their other projects": oth,
            "Get on this call to submit": get}
    return [(s, vals[s]) for s in SECTIONS]


def headline(card):
    h2 = card.get("h2") or ""
    hide = re.search(r"permit history not checked|^no identified building permits yet|^building permits are not on record for this county\.$", h2, re.I)
    tag = {"new": "New", "warm": "Warm"}.get(card.get("rel"), "")
    lines = [f"{card['builder']} · {card.get('project')}, {card.get('market')}" + (f" · {tag}" if tag else ""),
             f"{card.get('project')} · {card.get('lots')} lots · {card.get('market')}",
             card.get("h1") or ""]
    if h2 and not hide:
        lines.append(h2)
    lines.append(f"Ask about: {card.get('ask') or NOR}")
    lines += why_now(card)
    return [l for l in lines if l]


def render(card, rep):
    h = headline(card)
    out = [f"# {h[0]}", ""] + [x if x.startswith("- ") else f"{x}  " for x in h[1:]] + [""]
    for label, val in sections(card):
        if isinstance(val, str):
            val = bullets(val)
        if isinstance(val, list):
            out += [f"**{label}**"] + [f"- {v}" for v in val] + [""]
        else:
            out += [f"**{label}:** {val}", ""]
    out += [f"_Rep: {rep}._"]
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


def template_labels():
    body = open(BODY, encoding="utf-8").read()
    return re.findall(r'<div class="row"><div>([^<]+)</div>', body)


def check_template():
    got, bad = [x.replace("&#x27;", "'") for x in template_labels()], []
    if got != SECTIONS:
        bad.append(f"call sheet rows {got} differ from SECTIONS {SECTIONS}")
    if OPENER_RX.search(open(BODY, encoding="utf-8").read()):
        bad.append("callsheet_body.html carries an opener")
    return bad


def check_pair(sheet_path, brief_dir):
    """Every card on the sheet has a brief with the same sections and the same values; no opener in either."""
    cards, rep = cards_of(sheet_path)
    bad = []
    for card in cards:
        p = os.path.join(brief_dir, slug(card["builder"]) + ".md")
        if not os.path.exists(p):
            bad.append(f"{card['builder']}: on the call sheet, no brief"); continue
        text = open(p, encoding="utf-8").read()
        if text != render(card, rep):
            bad.append(f"{card['builder']}: the brief differs from the call sheet's content")
        if OPENER_RX.search(text) or OPENER_RX.search(json.dumps(card)):
            bad.append(f"{card['builder']}: an opener is printed (Ryan, 2026-12-02: openers only in the email drafts)")
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--sheet", action="append", default=[])
    ap.add_argument("--out")
    ap.add_argument("--check-template", action="store_true")
    ap.add_argument("--check", help="brief folder to compare with --sheet")
    a = ap.parse_args()
    if a.check_template or a.check:
        bad = check_template() + [b for s in a.sheet for b in (check_pair(s, a.check) if a.check else [])]
        print("\n".join(bad) or "brief and call sheet aligned: 0 findings")
        return 1 if bad else 0
    if not (a.sheet and a.out):
        ap.error("--sheet and --out, or --check-template")
    os.makedirs(a.out, exist_ok=True)
    index = ["# Briefs (same content as the call sheets; openers only in the email drafts)", "", "| Builder | Rep | File |", "|---|---|---|"]
    for sp in a.sheet:
        cards, rep = cards_of(sp)
        for card in cards:
            f = slug(card["builder"]) + ".md"
            open(os.path.join(a.out, f), "w", encoding="utf-8").write(render(card, rep))
            index.append(f"| {card['builder']} | {rep} | {f} |")
    open(os.path.join(a.out, "INDEX.md"), "w", encoding="utf-8").write("\n".join(index) + "\n")
    print(f"wrote {len(index) - 4} briefs to {a.out}")


if __name__ == "__main__":
    sys.exit(main())
