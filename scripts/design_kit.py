#!/usr/bin/env python3
"""Design kit for an outside designer (Ryan, 2026-12-15: "send this to a designer who will make changes to the
format in their own local computer"; picked A: files by email or Drive; real builder details are fine).

  build:    python3 -I scripts/design_kit.py --build <live app html> --out <dir>
            Splits the page's styles into tokens.css (colors, type, spacing) and components.css (everything else),
            links them from index.html. The output holds real builder data: write it OUTSIDE the repo, never commit it.
  compare:  python3 -I scripts/design_kit.py --compare <original kit dir> <returned kit dir>
            Lists every CSS rule the designer added, changed or removed, per file, so we port each change into the
            builders (make_app.py, callsheet_shared.py, ...) instead of retyping. Presentation only.

stdlib only.
"""
import argparse
import os
import re
import sys

STYLE = re.compile(r'<style([^>]*)>(.*?)</style>', re.S)
TOKEN_END = '\nbody{'   # the design tokens (:root light, dark media, data-theme dark) end where the base body rule starts


def build(src, out):
    html = open(src, encoding='utf-8').read()
    blocks = list(STYLE.finditer(html))
    if len(blocks) < 2:
        sys.exit('expected the wrapper style and the app style; found %d style blocks' % len(blocks))
    app = max(blocks, key=lambda m: len(m.group(2)))
    css = app.group(2)
    cut = css.find(TOKEN_END)
    if cut < 0 or '--k-bg' not in css[:cut]:
        sys.exit('could not find the token block (:root ... --k-bg ...) before the body rule')
    tokens, comps = css[:cut].strip(), css[cut:].strip()
    tokens = tokens.replace('}@media', '}\n\n@media').replace('}}:root', '}}\n\n:root').replace(';--', ';\n  --')
    os.makedirs(out, exist_ok=True)
    head = ('/* %s: edit freely. Sent back as a file, then ported into the app builders by the Style thread. */\n\n')
    with open(os.path.join(out, 'tokens.css'), 'w', encoding='utf-8') as f:
        f.write(head % 'tokens.css: colors, type sizes, spacing, radii (light and dark)' + tokens + '\n')
    with open(os.path.join(out, 'components.css'), 'w', encoding='utf-8') as f:
        f.write(head % 'components.css: chips, cards, buttons, tables, app bar, Call Sheets and every tab' + comps + '\n')
    link = ('<link rel="stylesheet" href="tokens.css">\n<link rel="stylesheet" href="components.css">\n'
            '<link rel="stylesheet" href="designer.css">')
    page = html[:app.start()] + link + html[app.end():]
    with open(os.path.join(out, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(page)
    dpath = os.path.join(out, 'designer.css')
    if not os.path.exists(dpath):
        with open(dpath, 'w', encoding='utf-8') as f:
            f.write('/* designer.css: optional. Overrides loaded last; put new rules here if you prefer. */\n')
    print('kit: %s (tokens %d bytes, components %d bytes, page %d bytes)' % (out, len(tokens), len(comps), len(page)))


def rules(css):
    """Flatten CSS to {selector-with-context: body}; @media blocks prefix their selectors."""
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    out = {}
    tok = re.compile(r'([^{}]+)\{|\}')
    stack, pos = [], 0
    while True:
        m = tok.search(css, pos)
        if not m:
            break
        if m.group(0) == '}':
            if stack:
                stack.pop()
            pos = m.end()
            continue
        sel = ' '.join(m.group(1).split())
        if sel.startswith('@'):
            stack.append(sel)
            pos = m.end()
            continue
        end = css.find('}', m.end())
        body = ' '.join(css[m.end():end].split())
        key = ' » '.join(stack + [sel])
        out[key] = (out.get(key, '') + ' ' + body).strip() if key in out else body
        pos = end + 1
    return out


def compare(a_dir, b_dir):
    total = 0
    for name in ('tokens.css', 'components.css', 'designer.css'):
        pa, pb = os.path.join(a_dir, name), os.path.join(b_dir, name)
        if not os.path.exists(pb):
            print('== %s: not returned' % name)
            continue
        a = rules(open(pa, encoding='utf-8').read()) if os.path.exists(pa) else {}
        b = rules(open(pb, encoding='utf-8').read())
        changed = [(k, a[k], b[k]) for k in b if k in a and a[k] != b[k]]
        added = [(k, b[k]) for k in b if k not in a]
        removed = [k for k in a if k not in b]
        print('== %s: %d changed, %d added, %d removed' % (name, len(changed), len(added), len(removed)))
        for k, old, new in changed:
            print('~ %s\n    was: %s\n    now: %s' % (k, old, new))
        for k, new in added:
            print('+ %s { %s }' % (k, new))
        for k in removed:
            print('- %s' % k)
        total += len(changed) + len(added) + len(removed)
    print('total changes: %d' % total)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--build', metavar='LIVE_HTML')
    ap.add_argument('--out')
    ap.add_argument('--compare', nargs=2, metavar=('ORIGINAL_DIR', 'RETURNED_DIR'))
    a = ap.parse_args()
    if a.build:
        if not a.out:
            sys.exit('--out is required with --build')
        if os.path.abspath(a.out).startswith(os.path.abspath(os.path.dirname(os.path.dirname(__file__))) + os.sep):
            sys.exit('refused: the kit holds real builder data; write it outside the repo')
        build(a.build, a.out)
    elif a.compare:
        compare(*a.compare)
    else:
        ap.print_help()
