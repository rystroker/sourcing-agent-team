#!/usr/bin/env python3 -I
"""The Sourcing app's one component set (Ryan, 2026-12-04: "this is critical"; "I care about format. Look at the colors,
the font, the visual consistency, the organization of the intel groupings, considering how a user works and what they
need"). Every page builder imports this file; a look changes here, once, and every tab follows.

    import ui_kit as UI
    page = UI.head("Allocation") + UI.style() + "<style>/* page layout only */</style>" + body + "<script>" + UI.script() + ...

What is here, and nowhere else:
  1. Tokens: color, type scale, spacing, radius. Blue only for navigation and actions; green, amber and red only for
     status; reps get neutral identity chips. Inter for text and data, Montserrat (the Avenue One typeface) for titles and display numbers (Ryan, 2026-12-15, "A").
  2. Builder header (name; project · lots · market; headline box; window chip; HubSpot link): Kit.bh() in JS.
  3. Status chip: Kit.chip(label, tone) / chip(); tones ok, warn, bad, neutral.
  4. Rep chip: Kit.rep(name) / rep().
  5. Stat tile: Kit.tile() / tile().
  6. Section card: Kit.card() / card().
  7. Data table: the .k-table class.
  8. Buttons: .k-btn (secondary) and .k-btn.k-primary; Kit.btn().
  9. One date formatter: "Dec 4" this year, "Jul 2025" otherwise (a month alone is always "Jul 2025"): Kit.date() / date().

The app shell (scripts/make_app.py) lifts the kit out of each page (between the KIT markers) and emits it once,
unscoped, so a module's own CSS holds layout only. A page opened on its own carries its own copy. Stdlib only.

    python3 -I scripts/ui_kit.py --test      self-test of the date formatter and the helpers
"""
import datetime as _dt, html as _html, re, sys

FONTS = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700'
         '&family=Montserrat:wght@400;600;700&family=Press+Start+2P&display=swap">')   # Press Start 2P: the Scoreboard's arcade band (Ryan, 2026-12-15)
CSS_START, CSS_END = "/*KIT-CSS-START*/", "/*KIT-CSS-END*/"
JS_START, JS_END = "/*KIT-JS-START*/", "/*KIT-JS-END*/"

# ---- 1. Tokens --------------------------------------------------------------------------------------------------
LIGHT = {
    "bg": "#F4F5F7", "surface": "#FFFFFF", "surface-2": "#F7F8FA", "zebra": "#F7F8FA",
    "text": "#111317", "text-2": "#4A5163", "text-3": "#6B7285", "border": "#DADDE3", "border-2": "#B3B8C6",
    # blue: navigation and actions only
    "brand": "#0073E6", "brand-2": "#0062C4", "action": "#0062C4", "action-hover": "#004F9E", "action-soft": "#E8F1FC",
    # status only. "ok" is Avenue One Dark Blue on Blue 50 (Ryan, 2026-12-06: "the green color does not work with the
    # Avenue One system, change the greens to an appropriate hue of blue"); a status is a pale pill with a dot, a button
    # a solid or outlined Primary Blue rectangle, so the two still read apart.
    "ok": "#004080", "ok-soft": "#E5F2FF", "warn": "#8A5300", "warn-soft": "#FEF3C7", "warn-line": "#F0B429",
    "bad": "#B42318", "bad-soft": "#FDECEA",
    "neutral": "#343946", "neutral-soft": "#EEF0F3",
    # the one accent: Avenue One Yellow, as a bar on the builder's headline box, never a fill (brand guide; Ryan,
    # 2026-12-06: the filled box was "not crisp"). "highlight" stays a pale fill for the data-health fix line only.
    "highlight": "#FFF6CC", "highlight-line": "#FFE666", "brand-ink": "#004080",
    # call window track (Ryan, 2026-12-09): plan stage purple, plat stage blue; zone grey and LATE ink
    "tc-plan": "#7A5AF8", "tc-plan-ink": "#5925DC", "tc-plat": "#1570EF", "tc-plat-ink": "#175CD3", "tc-zone": "#E4E7EC", "tc-late-ink": "#93370D",
}
DARK = {
    "bg": "#111317", "surface": "#1B1E25", "surface-2": "#23262F", "zebra": "#20232B",
    "text": "#F3F4F6", "text-2": "#B3B8C6", "text-3": "#8C93A3", "border": "#343946", "border-2": "#4A5163",
    "brand": "#0073E6", "brand-2": "#0062C4", "action": "#6CB4FF", "action-hover": "#9CCBFF", "action-soft": "#0E2A48",
    "ok": "#80C0FF", "ok-soft": "#002952", "warn": "#F5C451", "warn-soft": "#3A2E0E", "warn-line": "#8A6A12",
    "bad": "#FF8A80", "bad-soft": "#45191A",
    "neutral": "#D0D3DC", "neutral-soft": "#2A2E37",
    "highlight": "#3A3414", "highlight-line": "#FFE666", "brand-ink": "#B3D8FF",
    "tc-plan": "#9B8AFB", "tc-plan-ink": "#B692F6", "tc-plat": "#528BFF", "tc-plat-ink": "#84ADFF", "tc-zone": "#343946", "tc-late-ink": "#FEDF89",
}
SCALE = {"fs-xs": "12px", "fs-sm": "13px", "fs-md": "14px", "fs-lg": "16px", "fs-xl": "20px", "fs-2xl": "28px",
         "sp-1": "4px", "sp-2": "8px", "sp-3": "12px", "sp-4": "16px", "sp-5": "24px", "sp-6": "32px",
         "r-sm": "4px", "r-md": "8px", "r-lg": "12px", "r-pill": "999px",
         "f-body": "Inter,system-ui,-apple-system,'Segoe UI',sans-serif",
         "f-num": "Montserrat,Inter,system-ui,sans-serif"}
# The names each page used before the kit, pointed at the tokens, so no page keeps a palette of its own.
LEGACY = {"bg": "bg", "panel": "surface", "fg": "text", "muted": "text-2", "line": "border", "accent": "action",
          "accent-soft": "action-soft", "warm": "warn-line", "warm-soft": "surface-2", "on-warm": "text", "ink": "text",
          "hl-bg": "highlight", "zebra": "zebra", "bad": "bad", "ok": "ok", "att-none": "bad-soft", "bar": "brand",
          "on-bar": "surface", "f-head": "f-num", "f-body": "f-body"}


def _vars(d):
    return ";".join(f"--k-{k}:{v}" for k, v in d.items())


TOKENS_CSS = (
    ":root{color-scheme:light;" + _vars(LIGHT) + ";" + _vars(SCALE) + ";"
    + ";".join(f"--{old}:var(--k-{new})" for old, new in LEGACY.items()) + "}"
    + '@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){color-scheme:dark;' + _vars(DARK) + "}}"
    + ':root[data-theme="dark"]{color-scheme:dark;' + _vars(DARK) + "}"
)

# ---- 2-8. Components ----------------------------------------------------------------------------------------------
COMPONENT_CSS = r"""
body{background:var(--k-bg);color:var(--k-text);font:400 var(--k-fs-md)/1.5 var(--k-f-body);-webkit-font-smoothing:antialiased}
h1,h2,h3{font-family:var(--k-f-body);font-weight:600;letter-spacing:-.01em;color:var(--k-text);margin:0}
.k-num{font-family:var(--k-f-num);font-variant-numeric:tabular-nums}
.k-label{font:600 var(--k-fs-xs)/1.3 var(--k-f-body);color:var(--k-text-2);letter-spacing:0;text-transform:none}
.k-muted{color:var(--k-text-2)}
a.k-link,.k-link{color:var(--k-action);text-decoration:none;font-weight:600}
a.k-link:hover{text-decoration:underline}
:where(a,button,[tabindex]):focus-visible{outline:2px solid var(--k-action);outline-offset:2px}
/* 3. status chip: green, amber, red only mean status; neutral is a plain label */
.k-chip{display:inline-flex;align-items:center;gap:6px;font:600 var(--k-fs-xs)/1 var(--k-f-body);letter-spacing:0;text-transform:none;
 border-radius:var(--k-r-pill);padding:4px 9px;white-space:nowrap;vertical-align:middle;background:var(--k-neutral-soft);color:var(--k-neutral);border:0}
.k-chip::before{content:"";width:6px;height:6px;border-radius:50%;background:currentColor;flex:none}
.k-chip[data-tone=neutral]::before,.k-chip:not([data-tone])::before{display:none}
.k-chip[data-tone=ok]{background:var(--k-ok-soft);color:var(--k-ok)}
.k-chip[data-tone=warn]{background:var(--k-warn-soft);color:var(--k-warn)}
.k-chip[data-tone=bad]{background:var(--k-bad-soft);color:var(--k-bad)}
.k-chip.k-lg{font-size:var(--k-fs-sm);padding:6px 12px}
/* stage bar: a 96px track, the fill grows by step, the short name sits inside it (white on the blue scale) */
.k-sb{display:inline-block;width:96px;height:18px;border-radius:4px;background:var(--k-neutral-soft);vertical-align:middle;overflow:hidden}
.k-sb>i{display:block;height:18px;border-radius:4px;font:700 12px/18px var(--k-f-body);font-style:normal;color:#FFFFFF;padding:0 4px;box-sizing:border-box;white-space:nowrap;letter-spacing:0;text-align:left}
.k-sb1{background:#4A8FDB}.k-sb2{background:#2F7FD8}.k-sb3{background:#1A6FCC}.k-sb4{background:#0058B3}.k-sb5{background:#003F80}
.k-sb.k-sb0{background:none;font:400 12px/18px var(--k-f-body);color:var(--k-text-2);text-align:center}
/* 4. rep chip: a neutral identity, the same for every rep */
.k-rep{display:inline-flex;align-items:center;gap:6px;font:600 var(--k-fs-xs)/1 var(--k-f-body);color:var(--k-text);
 background:var(--k-surface);border:1px solid var(--k-border);border-radius:var(--k-r-pill);padding:2px 9px 2px 2px;white-space:nowrap;vertical-align:middle}
.k-rep i{display:inline-grid;place-items:center;width:18px;height:18px;border-radius:50%;background:var(--k-neutral);color:var(--k-surface);font:700 12px/1 var(--k-f-body);font-style:normal}
/* 5. stat tile: a number to read, never a button */
.k-tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:var(--k-sp-3)}
.k-tile{background:var(--k-surface-2);border-radius:var(--k-r-md);padding:var(--k-sp-3) var(--k-sp-4);min-width:0}
.k-tile .k-tl{font:600 var(--k-fs-sm)/1.3 var(--k-f-body);color:var(--k-text-2)}
.k-tile .k-tv{font:600 var(--k-fs-2xl)/1.15 var(--k-f-num);font-variant-numeric:tabular-nums;margin:6px 0 2px;color:var(--k-text)}
.k-tile .k-ts{font-size:var(--k-fs-xs);color:var(--k-text-2)}
.k-tile.k-sm .k-tv{font-size:var(--k-fs-xl);margin:2px 0 0}
.k-meter{height:6px;background:var(--k-border);border-radius:3px;overflow:hidden;margin-top:8px}.k-meter>i,.k-meter>div{display:block;height:100%;background:var(--k-neutral)}
/* 6. section card: one titled block of intel */
.k-card{background:var(--k-surface);border:1px solid var(--k-border);border-radius:var(--k-r-lg);padding:var(--k-sp-4) var(--k-sp-5);margin:0 0 var(--k-sp-4);min-width:0}
.k-card>.k-ch{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 12px;margin:0 0 var(--k-sp-3)}
.k-card>.k-ch h2{font:600 var(--k-fs-lg)/1.3 var(--k-f-body);margin:0}
.k-card>.k-ch .k-cn{flex:1 0 100%;color:var(--k-text-2);font-size:var(--k-fs-sm);margin:0}
.k-card>.k-ch .k-ca{margin-left:auto}
.k-card>h2{font:600 var(--k-fs-lg)/1.3 var(--k-f-body);margin:0 0 2px}
.k-card>h3{font:600 var(--k-fs-md)/1.3 var(--k-f-body);margin:var(--k-sp-4) 0 4px}
.k-card>.k-cn,.k-cn{color:var(--k-text-2);font-size:var(--k-fs-sm);margin:0 0 var(--k-sp-3)}
.k-card.k-tight{padding:var(--k-sp-3) var(--k-sp-4)}
details.k-card>summary{cursor:pointer;list-style:none;display:flex;align-items:center;gap:8px;font:600 var(--k-fs-lg)/1.3 var(--k-f-body)}
details.k-card>summary::-webkit-details-marker{display:none}
details.k-card>summary::after{content:"";width:8px;height:8px;border-right:2px solid var(--k-text-2);border-bottom:2px solid var(--k-text-2);transform:rotate(45deg);margin:0 4px 3px auto;transition:transform .15s}
details.k-card[open]>summary{margin-bottom:var(--k-sp-3)}
details.k-card[open]>summary::after{transform:rotate(-135deg);margin-bottom:-3px}
details.k-card>summary .k-cn{font:400 var(--k-fs-sm)/1.3 var(--k-f-body);color:var(--k-text-2)}
/* a list of items that need someone: one line each, a chip in front */
.k-list{list-style:none;margin:0;padding:0}
.k-list>li{display:flex;gap:10px;align-items:baseline;padding:8px 0;border-top:1px solid var(--k-border)}
.k-list>li:first-child{border-top:0;padding-top:0}
.k-list>li>.k-chip{flex:none}
/* 7. data table */
.k-tw{overflow-x:auto;position:relative}  /* relative: an absolute child (.k-sr) stays inside the scroller, never widens a phone page (2026-12-18) */
.k-table{width:100%;border-collapse:collapse;font-size:var(--k-fs-sm)}
.k-table th{font:600 var(--k-fs-xs)/1.3 var(--k-f-body);color:var(--k-text-2);text-align:left;text-transform:none;letter-spacing:0;padding:6px 10px 6px 0;border-bottom:1px solid var(--k-border);white-space:nowrap;vertical-align:bottom}
.k-table td{padding:7px 10px 7px 0;border-bottom:1px solid var(--k-border);vertical-align:top}
.k-table tr:last-child td{border-bottom:0}
.k-table .n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
/* 8. buttons: secondary by default, one primary per screen */
.k-btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;min-height:36px;padding:0 14px;border-radius:var(--k-r-md);
 font:600 var(--k-fs-sm)/1 var(--k-f-body);text-decoration:none;cursor:pointer;white-space:nowrap;
 background:var(--k-surface);color:var(--k-action);border:1px solid var(--k-border-2)}
.k-btn:hover{border-color:var(--k-action);background:var(--k-action-soft)}
.k-btn.k-primary,.k-btn[aria-pressed=true]{background:var(--k-action);border-color:var(--k-action);color:#fff}
.k-btn.k-primary:hover{background:var(--k-action-hover);border-color:var(--k-action-hover)}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .k-btn.k-primary,:root:not([data-theme="light"]) .k-btn[aria-pressed=true]{color:#111317}}:root[data-theme="dark"] .k-btn.k-primary,:root[data-theme="dark"] .k-btn[aria-pressed=true]{color:#111317}   /* dark text on the light dark-mode blue (UX gate, 2026-12-15: white was 2.2:1) */
.k-btn[disabled]{opacity:.45;cursor:default;pointer-events:none}
.k-btn.k-sm{min-height:30px;padding:0 10px;font-size:var(--k-fs-xs)}
@media (pointer:coarse){.k-btn{min-height:44px}}
/* segmented control: a switch between views (rep, period) */
.k-seg{display:inline-flex;border:1px solid var(--k-border);border-radius:var(--k-r-md);background:var(--k-surface-2);padding:2px;gap:2px}
.k-seg button{font:600 var(--k-fs-sm)/1 var(--k-f-body);color:var(--k-text-2);background:none;border:0;border-radius:6px;padding:0 12px;min-height:30px;cursor:pointer;white-space:nowrap}
.k-seg button[aria-pressed=true]{background:var(--k-surface);color:var(--k-text);box-shadow:0 0 0 1px var(--k-border),0 1px 2px rgba(17,19,23,.06)}
.k-seg button span{font-weight:400;color:var(--k-text-3);margin-left:4px;font-variant-numeric:tabular-nums}
/* 2. builder header: identical on Allocation and Call Sheets */
.k-bh{margin:0 0 var(--k-sp-3)}
.k-bh .k-bh-top{display:flex;align-items:flex-start;gap:8px 12px;flex-wrap:wrap}
.k-bh h2{font:600 var(--k-fs-xl)/1.25 var(--k-f-body);margin:0;flex:1 1 auto;min-width:0;overflow-wrap:anywhere}
.k-bh h2 .k-rank{color:var(--k-text-3);font-weight:400;margin-right:4px;font-variant-numeric:tabular-nums}
.k-bh .k-bh-sub{color:var(--k-text-2);font-size:var(--k-fs-sm);margin:2px 0 0}
.k-bh .k-bh-chips{display:flex;flex-wrap:nowrap;gap:6px;margin:var(--k-sp-2) 0 0;overflow-x:auto;scrollbar-width:none}
.k-bh .k-bh-chips::-webkit-scrollbar{display:none}
.k-hl{background:var(--k-surface);border:1px solid var(--k-border);border-left:4px solid var(--k-highlight-line);border-radius:var(--k-r-md);padding:12px 16px;margin:var(--k-sp-3) 0 0;color:var(--k-brand-ink)}
.k-hl .k-hlbig{font:600 var(--k-fs-xl)/1.25 var(--k-f-num);margin:0 0 4px}
.k-hl div{font-weight:600;font-size:var(--k-fs-md);line-height:1.4}
.k-hl.k-hlx{display:flex;align-items:center;gap:16px}.k-hl .k-hlt{flex:1 1 auto;min-width:0}
/* Ryan, 2026-12-07: "move the Unit Count Bubble so that Its In the same position for all projects. the project headline window
   needs to be the same size for all projects": the lots tag leads the line, the box has one height, long text ends in "..." */
.k-hl.k-hlx{box-sizing:border-box;height:146px;overflow:hidden;align-items:flex-start}
.k-hl.k-hlx .k-hlbig{display:flex;align-items:center;gap:10px;white-space:nowrap}
.k-hl.k-hlx .k-hlbig .k-hln{overflow:hidden;text-overflow:ellipsis;min-width:0}
.k-hl.k-hlx .k-hlt>*{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
@media (max-width:520px){.k-hl.k-hlx{height:auto;min-height:146px}.k-hl.k-hlx .k-hlt>*{white-space:normal}}
.k-hl .k-hlbig .k-hlu{flex:none;display:inline-block;vertical-align:middle;padding:3px 10px;border-radius:var(--k-r-pill);background:#0073E6;color:#FFFFFF;font:600 16px/1.2 var(--k-f-body);white-space:nowrap}   /* Ryan, 2026-12-06 ("larger by 25%"): lots as an inverse tag, royal blue with white text */
.k-hl .k-hlw{color:var(--k-text);font-weight:600;margin-bottom:8px}.k-hl .k-hlp{color:var(--k-text-2);font-weight:400}
.k-hl .k-map{flex:none;width:200px;height:auto;max-height:110px}
.k-hl .k-mapw{flex:none;display:flex;flex-direction:column;align-items:center;gap:4px;text-decoration:none}
.k-hl .k-mapw a{font:600 12px var(--k-f-body);color:var(--k-action);text-decoration:none;white-space:nowrap}
.k-hl .k-mapw a:hover{text-decoration:underline}.k-hl .k-mapw .k-noaddr{font:400 12px var(--k-f-body);color:var(--k-text-2);white-space:nowrap}.k-hl .k-mapw a.k-mapa{display:block;line-height:0}
.k-map .k-st{fill:#80C0FF;stroke:#FFFFFF;stroke-width:.6}.k-map .k-co{fill:#0073E6;stroke:#FFFFFF;stroke-width:.4}
.k-map .k-x path{fill:none;stroke-linecap:round}.k-map .k-xh{stroke:#FFFFFF}.k-map .k-xr{stroke:#D92D20}
.k-map .k-city circle{fill:#FFE666;stroke:#004080}.k-map .k-city text{font-family:Inter,system-ui,sans-serif;font-weight:700;fill:#111317;paint-order:stroke;stroke:#FFFFFF;stroke-linejoin:round}
@media (max-width:520px){.k-hl .k-map{width:110px;max-height:80px}}
.tcv{margin:0 0 6px;font-size:var(--k-fs-md);line-height:1.45;color:var(--k-text)}.tcv b{font-weight:700}
/* call window track (Ryan, 2026-12-09, mocks v9/v10): one track per card, plan stage purple, plat stage blue; words on hover only */
.tcw{border-left:6px solid;padding:2px 0 0 12px;margin:4px 0}.tcw .tcv{display:none}.tcw-plan{border-color:var(--k-tc-plan)}.tcw-plat{border-color:var(--k-tc-plat)}
.tcstage{display:inline-block;font:700 12px/1 var(--k-f-body);letter-spacing:.06em}.tcw-plan .tcstage{color:var(--k-tc-plan-ink)}.tcw-plat .tcstage{color:var(--k-tc-plat-ink)}
.tcw .tcp-s{display:none}
@media (max-width:520px){.tcw .tcp-l{display:none}.tcw .tcp-s{display:inline}.tcw .tcp{font-size:20px}.tcw .tcz{font-size:20px}.tcw .tct{font-size:20px}}
.k-hl small{display:block;color:var(--k-text-2);font-weight:400;margin-top:4px}
/* a builder's detail reads as one story (Ryan, 2026-12-06): The project, The builder, Our history, then Who to call */
.k-sec{font:600 var(--k-fs-md)/1.3 var(--k-f-body);color:var(--k-text);margin:var(--k-sp-5) 0 var(--k-sp-2);padding-top:var(--k-sp-3);border-top:1px solid var(--k-border)}
.k-sec.k-sec-gap{min-height:1.3em}
.k-sec.k-sec0{margin-top:var(--k-sp-3);padding-top:0;border-top:0}
.k-whoend{margin-top:0}
/* long tables and lists show their first 3 rows; "Show all" opens the rest */
.k-cut:not(.k-open) tbody tr:nth-child(n+4),.k-cut:not(.k-open)>div:nth-child(n+4){display:none}
.k-showall{margin-top:4px}
.k-who{display:grid;gap:8px;margin:var(--k-sp-3) 0 0}
.k-who .k-wp{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 12px;align-items:center;padding:10px 12px;border:1px solid var(--k-border);border-radius:var(--k-r-md);background:var(--k-surface)}
.k-who .k-wp b{font-weight:600}.k-who .k-wp .k-wt{color:var(--k-text-2);font-size:var(--k-fs-sm)}
.k-who .k-wp .k-wm{grid-column:1/-1;font-size:var(--k-fs-sm);overflow-wrap:anywhere}
.k-who .k-wa{display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end}
@media (max-width:520px){.k-who .k-wp{grid-template-columns:minmax(0,1fr)}.k-who .k-wa{justify-content:stretch}.k-who .k-wa .k-btn{flex:1}}

/* Montserrat, the Avenue One typeface, on titles, card headers and display numbers; Inter stays on data (Ryan, 2026-12-15, "A").
   !important: module styles set these elements' font shorthand with Inter at a higher specificity; this changes the family only. */
small{font-size:max(12px,.85em)}   /* nothing under 12 px (Ryan, 2026-12-15, fonts "A"); the browser default for small is 83% */
h1,h2,h3,.k-bh h2,.k-card>h2,.k-ch h2,.k-hlbig,.k-hln,.k-tv,.al-sub,.loopbar .lb-l,.band,.bandbtn,.mh-l h1,.at-tile b,.rs-n b,.appbar .prod{font-family:Montserrat,Inter,system-ui,sans-serif!important}
"""


def style():
    """The kit as one <style> block; make_app.py lifts it out of each module and emits it once."""
    return "<style>" + CSS_START + TOKENS_CSS + COMPONENT_CSS + CSS_END + "</style>"


# ---- JS helpers (the same names as the Python ones below) ---------------------------------------------------------
import json as _json, os as _os
_GEO = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "reference", "geo", "county-shapes.json")
GEO_JSON = _json.dumps({k: v for k, v in _json.load(open(_GEO, encoding="utf-8")).items() if not k.startswith("_")}) if _os.path.exists(_GEO) else "{}"

KIT_JS = r"""
var Kit=(function(){
const MO=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const e=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
/* 9. one date formatter: "Dec 4" this year, "Jul 2025" otherwise; a month alone is "Jul 2025" */
function date(v,o){if(v==null||v==="")return (o&&o.none)||"";let y,m,d;
 if(typeof v==="number"||v instanceof Date){const t=new Date(v);if(isNaN(t))return "";y=t.getFullYear();m=t.getMonth()+1;d=t.getDate()}
 else{const s=String(v),x=/^(\d{4})-(\d{2})(?:-(\d{2}))?/.exec(s);if(!x)return s;y=+x[1];m=+x[2];d=x[3]?+x[3]:null}
 const now=(o&&o.now)?new Date(o.now):new Date();
 return d&&y===now.getFullYear()?MO[m-1]+" "+d:MO[m-1]+" "+y}
/* a moment, in Eastern time: "Dec 4, 6:09 am ET" */
function stamp(v){const t=new Date(v);if(isNaN(t))return "";const p={};new Intl.DateTimeFormat("en-US",{timeZone:"America/New_York",year:"numeric",month:"2-digit",day:"2-digit",hour:"numeric",minute:"2-digit",hour12:true}).formatToParts(t).forEach(x=>p[x.type]=x.value);
 return `${date(`${p.year}-${p.month}-${p.day}`)}, ${p.hour}:${p.minute} ${String(p.dayPeriod||"").toLowerCase()} ET`}
/* every ISO date inside a sentence, through the same formatter */
const dates=s=>String(s??"").replace(/\b\d{4}-\d{2}-\d{2}\b/g,x=>date(x));
const chip=(label,tone,cls)=>`<span class="k-chip${cls?" "+cls:""}"${tone&&tone!=="neutral"?` data-tone="${tone}"`:""}>${e(label)}</span>`;
/* stage bar, 11px label from 2026-12-15 (Ryan, chunk 1 A: "9px and cryptic"; the fill starts at 52px so "Plan (r)" fits) (Ryan, 2026-12-08: "use the length of the label to convey a timeline ... Plan (r) or Plan (a), Plat (r) Plat (a)
   ... the smaller text is fine bc the bar is intuitive"): length = how far along, short name inside, full name on hover */
const SB=[null,["Plan (r)","Plan in review"],["Plan (a)","Plan approved"],["Plat (r)","Plat in review"],["Plat (a)","Platted"],["Building","Building"]];
const stageBar=(rank,name)=>{const s=SB[rank];if(!s)return `<span class="k-sb k-sb0" title="${e(name||"")}">${name==="No live project"?"No live project":"—"}</span>`;
 return `<span class="k-sb" title="${e(s[1])} · step ${rank} of 5"><i class="k-sb${rank}" style="width:${56+(rank-1)*10}px">${e(s[0])}</i></span>`};
const rep=n=>{const s=String(n||"").trim();return s?`<span class="k-rep"><i aria-hidden="true">${e(s[0].toUpperCase())}</i>${e(s.split(/\s+/)[0])}</span>`:""};
const tile=(label,value,sub,o)=>`<div class="k-tile${o&&o.sm?" k-sm":""}"><div class="k-tl">${label}</div><div class="k-tv">${value}</div>${sub?`<div class="k-ts">${sub}</div>`:""}${o&&o.meter!=null?`<div class="k-meter" aria-hidden="true"><i style="width:${Math.max(0,Math.min(100,o.meter))}%"></i></div>`:""}</div>`;
const card=(title,body,o)=>{o=o||{};const h=`<div class="k-ch"><h2>${title}</h2>${o.action?`<span class="k-ca">${o.action}</span>`:""}${o.note?`<p class="k-cn">${o.note}</p>`:""}</div>`;
 return `<section class="k-card${o.cls?" "+o.cls:""}"${o.id?` id="${o.id}"`:""}>${title?h:""}${body}</section>`};
const btn=(label,o)=>{o=o||{};const c="k-btn"+(o.primary?" k-primary":"")+(o.sm?" k-sm":"");
 return o.href?`<a class="${c}" href="${e(o.href)}"${/^https?:/.test(o.href)?' target="_blank" rel="noopener"':""}>${label}</a>`:`<button type="button" class="${c}"${o.id?` id="${o.id}"`:""}${o.disabled?" disabled":""}>${label}</button>`};
/* window chip: the call-window status the chart states, as a status chip */
function windowTone(t){t=String(t||"");return /^In the window|open|Call window/i.test(t)?"ok":/past|late|closed|passed/i.test(t)?"warn":"neutral"}
function splitChart(html){const m=/<div class="tcpill[^"]*">([\s\S]*?)<\/div>/.exec(html||"");
 return m?{pill:m[1].replace(/&amp;/g,"&").replace(/&lt;/g,"<").replace(/&gt;/g,">").replace(/&quot;/g,'"').replace(/&#39;/g,"'"),chart:(html||"").replace(m[0],"")}:{pill:"",chart:html||""}}
/* 2. builder header: name; project · lots · market; chips; headline box; HubSpot link. One home for both tabs. */
const GEO=__GEO__;
const STAGE={"PLATS":"Platted","LOTS IN PLAT REVIEW":"Plat in review","LOTS · PLAN APPROVED":"Plan approved","LOTS · PLAN IN REVIEW":"Plan in review"};
/* Ryan, 2026-12-06: a yellow dot for each focus market, labelled with its airport code (CLT, RDU, IAH, AUS, ATL) */
function map(county,st,ll){const G=GEO[st];if(!G)return "";const c=String(county||"").split(/,\s*/).find(n=>G.counties[n]);
 const C=G.cities||[],w=+G.w,h=+G.h,u=1/Math.min(200/(w+12),110/(h+16));   /* svg units per screen px: same dot and label size on every state */
 const pins=C.map(([k,x,y,sd])=>{const R=4.5*u,f=11*u,g=R+3*u,L=sd==="l"?[x-g,y+f*.36,"end"]:sd==="b"?[x,y+R+f,"middle"]:sd==="t"?[x,y-R-3*u,"middle"]:[x+g,y+f*.36,"start"];
  return `<g class="k-city"><circle cx="${x}" cy="${y}" r="${R.toFixed(2)}" stroke-width="${(1.2*u).toFixed(2)}"/><text x="${L[0].toFixed(1)}" y="${L[1].toFixed(1)}" text-anchor="${L[2]}" font-size="${f.toFixed(2)}" stroke-width="${(3*u).toFixed(2)}">${e(k)}</text></g>`}).join("");
 /* Ryan, 2026-12-06: no county shading; a red X at the project (its coordinates, else the county's centre), drawn on top of the airport dots and codes */
 let X=null;const pj=G.proj;if(pj&&ll&&isFinite(ll[0])&&isFinite(ll[1])){const px=pj[0]*ll[1]+pj[1],py=pj[2]*ll[0]+pj[3];if(px>-6&&px<w+6&&py>-8&&py<h+8)X=[px,py]}
 if(!X&&c&&G.cc&&G.cc[c])X=G.cc[c];
 const a=5*u,xm=X?`<g class="k-x"><path d="M${(X[0]-a).toFixed(1)},${(X[1]-a).toFixed(1)}L${(X[0]+a).toFixed(1)},${(X[1]+a).toFixed(1)}M${(X[0]+a).toFixed(1)},${(X[1]-a).toFixed(1)}L${(X[0]-a).toFixed(1)},${(X[1]+a).toFixed(1)}" class="k-xh" stroke-width="${(5.5*u).toFixed(2)}"/><path d="M${(X[0]-a).toFixed(1)},${(X[1]-a).toFixed(1)}L${(X[0]+a).toFixed(1)},${(X[1]+a).toFixed(1)}M${(X[0]+a).toFixed(1)},${(X[1]-a).toFixed(1)}L${(X[0]-a).toFixed(1)},${(X[1]+a).toFixed(1)}" class="k-xr" stroke-width="${(2.6*u).toFixed(2)}"/></g>`:"";
 return `<svg class="k-map" viewBox="-6 -8 ${w+12} ${h+16}" overflow="visible" role="img" aria-label="${e((c?"Project in "+c+" County, ":"")+st+(C.length?" · "+C.map(x=>x[0]).join(", "):""))}"><path class="k-st" d="${G.state}"/>${pins}${xm}</svg>`}
/* Ryan, 2026-12-06: "the name of the project as the header, then the # of Units. Then the next line shows the date and #
   of months ago"; the state in light blue with the county in royal blue to the right */
/* the project on Google: satellite view by default (are roads and lots in?), Street View at the county's map point */
function mapLinks(r){const q=(/[?&]query=([^&]+)/.exec(r.map||"")||[])[1];if(!q)return null;const qq=decodeURIComponent(q);
 const kind=r.map_kind||(/^Not on record/.test(r.addr||"")?"search":/^-?\d+\.\d+,\s*-?\d+\.\d+$/.test(qq)?"pin":"address");
 return {kind,sat:"https://www.google.com/maps?t=k&q="+encodeURIComponent(qq),
  sv:kind==="pin"?"https://www.google.com/maps/@?api=1&map_action=pano&viewpoint="+encodeURIComponent(qq.replace(/\s/g,"")):""}}
function hlx(r,o){o=o||{};const m=/^(\S+) (.+?) \| (.+)$/.exec(r.hl4[0]||"");if(!m)return "";
 const lots=m[1],stage=STAGE[m[2]]||m[2].toLowerCase(),ago=m[3].toLowerCase();
 const when=String(r.hl4[1]||"").replace(/ \(plat review\)$/,"");const nodate=/^No date/i.test(when);
 const pm=/^(.*?)\s*\(([^)]*)\)\s*$/.exec(r.project||"");const name=pm?pm[1]:r.project,addr=pm?pm[2]:"";
 const st=(/,\s*([A-Z]{2})$/.exec(r.hl4[3]||"")||[])[1]||"",county=String(r.market||"").split(" / ").pop();
 return `<div class="k-hl k-hlx"><div class="k-hlt"><div class="k-hlbig"><span class="k-hlu">${e(lots)} lots</span><span class="k-hln" title="${e(name)}">${e(name)}</span></div>
<div class="k-hlw">${e(stage)} ${nodate?"· date not on record":e(dates(when))+" · "+e(ago)}</div>
${place(r,addr,county)}</div>${mapBlock(r,county,st,o)}</div>`}
/* Ryan, 2026-12-06: "put the county and city on the same line, after the address line" and a space after the date line */
const SFX=/^(DR|DRIVE|LN|LANE|LOOP|RD|ROAD|ST|STREET|AVE|AVENUE|CT|COURT|WAY|BLVD|PKWY|TRL|TRAIL|CIR|CIRCLE|PL|PLACE|HWY|TER|PT|RUN|PASS|XING|SQ|BND|CV|PATH|ROW|SE|SW|NE|NW|N|S|E|W)$/i;
function place(r,addr,county){const raw=String(r.addr_street||r.addr||"");let city="";
 const st=street(r,addr,"");const a=st&&/,\s*[A-Z]{2}\b/.test(raw)?raw.split(",")[0].trim().split(/\s+/):[];   /* no street on record: no town to read */
 if(a.length>2){let k=-1;a.forEach((w,i)=>{if(i>0&&i<a.length-1&&SFX.test(w))k=i});if(k>0)city=a.slice(k+1).join(" ")}
 const tc=title(city),t2=String(r.hl4[2]||"");const cty=/County$/.test(t2)?t2:(county?county+" County":"");
 const town=tc||(!/County$/.test(t2)?t2:"");let line1=st;if(line1&&String(r.project||"").toUpperCase().startsWith(line1.toUpperCase()))line1="";   /* a project name is not an address */if(tc&&line1.toUpperCase().endsWith(" "+tc.toUpperCase()))line1=line1.slice(0,-tc.length-1);
 const line2=[town,cty,r.hl4[3]].filter(Boolean).filter((x,i,A)=>A.indexOf(x)===i);
 return `${line1?`<div class="k-hlp k-hla">${e(line1)}</div>`:""}<div class="k-hlp">${line2.map(e).join(" · ")}</div>`}
function title(s){return String(s||"").replace(/\b([A-Z])([A-Z]+)\b/g,(m,x,y)=>x+y.toLowerCase())}
function street(r,addr,town){if(addr)return addr;const a=String(r.addr_street||r.addr||"");if(!a||/^(Not on record|No street)/.test(a))return "";
 const p=/\(([^)]*)\)/.exec(a);let s=(p?p[1]:a.split(",")[0]).trim();
 const t=String(town||"").trim();if(t&&s.toUpperCase().endsWith(" "+t.toUpperCase()))s=s.slice(0,-t.length-1);   /* the town is on the same line */
 return s.replace(/\b([A-Z])([A-Z]+)\b/g,(m,x,y)=>x+y.toLowerCase())}
/* Ryan, 2026-12-06: "If there is no exact address, there don't link to anything, Instead clarify there Is no current address".
   An exact address or the county's map point links; a search never does. */
function mapBlock(r,county,st,o){const svg=map(county,st,r.ll);const L=mapLinks(r);
 /* Ryan, 2026-12-09: "the 'no address on file' should only be for when we would expect that": before the plat is recorded
    (plan in review or approved, plat in review: stage_rank 1-3) no street address exists yet, so the map says nothing */
 const expect=!(+r.stage_rank>=1&&+r.stage_rank<=3);
 if(!L||L.kind==="search")return `<div class="k-mapw">${svg}${expect?`<span class="k-noaddr">No address on record yet</span>`:""}</div>`;
 const tap=k=>` data-maptap="${k}" data-b="${e(r.sheet_builder||r.builder)}" data-rep="${e(o.rep||"")}" target="_blank" rel="noopener"`;
 return `<div class="k-mapw">${svg?`<a class="k-mapa" href="${e(L.sat)}"${tap("open")} aria-label="Open the project on Google Maps">${svg}</a>`:""}
<a href="${e(L.sat)}"${tap("open")}>Open map ↗</a>${L.sv?`<a href="${e(L.sv)}"${tap("streetview")}>Street View ↗</a>`:""}</div>`}
function bh(r,o){o=o||{};const sc=splitChart(r.chart);
 const hl=r.hl4&&hlx(r)?hlx(r,o):r.hl4?`<div class="k-hl"><div class="k-hlbig">${e(r.hl4[0])}</div><div>${e(dates(r.hl4[1]))}</div><div>${e(r.hl4[2])}</div><div>${e(r.hl4[3])}</div></div>`
  :`<div class="k-hl"><div>${e(r.h1)}</div>${!r.h2||/permit history not checked|^no identified building permits yet|^building permits are not on record for this county\.$/i.test(r.h2)?"":`<div>${e(r.h2)}</div>`}${r.ask?`<small>Topic: ${e(r.ask)}</small>`:""}</div>`;
 const chips=o.chips||"";   /* the call-window chip is gone: the timeline under the header shows it (Ryan, 2026-12-06) */
 const why=sc.chart&&sc.chart.trim()?`<div class="k-sec k-sec-gap" aria-hidden="true"></div>${sc.chart}`:"";   /* Ryan, 2026-12-06: no "Why now" words, keep the row */   /* Ryan, 2026-12-06: Why now right after the project box */
 return {html:`<header class="k-bh"><div class="k-bh-top"><h2>${o.rank!=null?`<span class="k-rank">${o.rank}.</span>`:""}${e(r.builder)}</h2>${o.pre||""}${r.hs?btn("HubSpot ↗",{href:r.hs,sm:true}):""}</div>
${r.hl4&&hlx(r)?"":`<div class="k-bh-sub">${e(r.project)} · ${e(r.lots)} lots · ${e(r.market)}</div>`}${chips?`<div class="k-bh-chips">${chips}</div>`:""}${hl}</header>`,chart:why}}
function datesIn(root){if(!root)return;const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);let n;while((n=w.nextNode()))if(/\b\d{4}-\d{2}-\d{2}\b/.test(n.nodeValue))n.nodeValue=dates(n.nodeValue)}
function tel(p){const m=String(p||"").match(/\+?\(?\d[\d\s().-]{6,}\d/);if(!m)return "";let d=m[0].replace(/[^\d+]/g,"");if(!d.startsWith("+"))d=(d.length===10?"+1":"+")+d;return d}
/* Contact values live in HubSpot only (Ryan, 2026-12-15, contact-info plan "A"): a page carries a token
   ([phone:<hash>] / [email:<domain>:<hash>], lib/pii.py), never the value. Kit.who reads the company's contacts live, as
   the viewer, through the page's mcp capability, and fills phone and email by contact name. No mcp or no answer: the
   rep sees "in HubSpot" with the company link. */
const isTok=v=>/\[(email|phone):/.test(String(v||""));
const CLIVE={};let MCPK;
async function liveCon(hsid,redraw){if(!/^\d+$/.test(String(hsid||""))||CLIVE[hsid]!==undefined)return;CLIVE[hsid]=null;
 try{if(MCPK===undefined)MCPK=await(window.claude&&window.claude.use?window.claude.use("mcp"):null)}catch(_){MCPK=null}
 if(!MCPK){CLIVE[hsid]=[];if(typeof redraw==="function")redraw();return}
 try{const p=(await MCPK.callTool("HubSpot","search_crm_objects",{objectType:"CONTACT",filterGroups:[{associatedWith:[{objectType:"companies",operator:"EQUAL",objectIdValues:[Number(hsid)]}]}],
  properties:["firstname","lastname","jobtitle","phone","mobilephone","email"],limit:20,chatInsights:{userIntent:"Show the rep the phone and email of the builder contacts they are about to call",satisfaction:"NEUTRAL"}},{cache:{staleTime:300000,gcTime:600000}})).payload;
  CLIVE[hsid]=(p&&Array.isArray(p.results)?p.results:[]).map(x=>{const q=x.properties||{};return {id:String(x.id),name:String(x.displayName||[q.firstname,q.lastname].filter(Boolean).join(" ")||""),title:q.jobtitle||"",phone:q.phone||q.mobilephone||"",email:q.email||""}})}
 catch(_){CLIVE[hsid]=[]}
 if(typeof redraw==="function")redraw()}
function liveFill(c,hsid){const L=CLIVE[hsid];if(!L||!L.length)return c;const nm=s=>String(s||"").toLowerCase().replace(/\s+/g," ").trim();
 const used=new Set();const out=c.map(k=>{const h=L.find(x=>!used.has(x.id)&&nm(x.name)&&nm(x.name)===nm(k.name));if(!h)return k;used.add(h.id);
  return Object.assign({},k,{phone:(!k.phone||isTok(k.phone))&&h.phone?h.phone:k.phone,email:(!k.email||isTok(k.email))&&h.email?h.email:k.email})});
 return out.concat(L.filter(x=>!used.has(x.id)&&(x.phone||x.email)))}
/* Who to call: name, title, tap-to-call, email. o.primary=false keeps Call secondary where another action leads (Allocation's pick).
   o.hsid + o.redraw: read the values live (above); o.hs: the company's HubSpot link for the "in HubSpot" fallback */
function who(c,o){o=o||{};let first=o.primary!==false;
 if(o.hsid){liveCon(o.hsid,o.redraw);c=liveFill(c||[],o.hsid)}
 const wait=o.hsid&&CLIVE[o.hsid]===null;
 const inHs=w=>wait?`<span class="k-muted" style="font-size:13px">Reading ${w} from HubSpot…</span>`:o.hs?`<a class="k-btn" href="${e(o.hs)}" target="_blank" rel="noopener">${w==="phone"?"Phone":"Email"} in HubSpot ↗</a>`:`<span class="k-muted" style="font-size:13px">${w==="phone"?"Phone":"Email"} in HubSpot</span>`;
 const person=k=>{const tp=isTok(k.phone),te=isTok(k.email);const h=k.phone&&!tp?tel(k.phone):"";const p=h&&first;if(p)first=false;
  return `<div class="k-wp"><div><b>${e(k.name)}</b>${k.title?` <span class="k-wt">${e(k.title)}</span>`:""}</div><div class="k-wa">${h?`<a class="k-btn${p?" k-primary":""} ph" href="tel:${e(h)}">Call ${e(k.phone)}</a>`:tp?inHs("phone"):`<span class="k-muted" style="font-size:13px">No phone on record</span>`}${k.email&&!te?`<a class="k-btn" href="mailto:${e(k.email)}">Email</a>`:te&&!tp?inHs("email"):""}</div>${k.email&&!te?`<div class="k-wm k-muted">${e(k.email)}${k.email_note?` <span class="k-chip" data-tone="warn">${e(k.email_note)}</span>`:""}</div>`:te&&k.email_note?`<div class="k-wm k-muted"><span class="k-chip" data-tone="warn">${e(k.email_note)}</span></div>`:""}</div>`};
 return `<section class="k-who" aria-label="Who to call"><h3 class="k-sec">Who to call</h3>${c&&c.length?c.slice(0,2).map(person).join("")+(c.length>2?`<details><summary class="k-link" style="cursor:pointer;font-size:13px">${c.length-2} more contact${c.length===3?"":"s"}</summary><div class="k-who">${c.slice(2).map(person).join("")}</div></details>`:""):`<p class="k-muted" style="margin:0">${e(o.empty||"No contact on record. Finding one is the first step.")}</p>`}</section>`}
/* the first 3 rows of a table or list, and a button for the rest */
function top3(html,n){if(!(n>3))return html;return `<div class="k-cut">${html}</div><button type="button" class="k-btn k-sm k-showall" data-n="${n}">Show all ${n}</button>`}
document.addEventListener("click",ev=>{const b=ev.target.closest&&ev.target.closest(".k-showall");if(!b)return;const c=b.previousElementSibling;if(!c)return;
 const o=c.classList.toggle("k-open");b.textContent=o?"Show the top 3":"Show all "+b.dataset.n});
/* Ryan, 2026-12-06: a loop builder is late once its play's due day has passed plus a 12-hour buffer, weekends not counted:
   the deadline is noon of the next business day after the due date (due Friday: late after Monday noon) */
function bizLate(due,now){const m=/^(\d{4})-(\d{2})-(\d{2})/.exec(String(due||""));if(!m)return 0;const d=new Date(+m[1],+m[2]-1,+m[3]),t=now||Date.now();let n=0;
 for(let i=0;i<400;i++){do{d.setDate(d.getDate()+1)}while(d.getDay()===0||d.getDay()===6);d.setHours(12,0,0,0);if(t>d.getTime())n++;else break}return n}   /* business-day noons passed since the due day */
function lateDue(due,now){return bizLate(due,now)>0}
return {stageBar,bizLate,top3,map,lateDue,mapLinks,hlx,who,tel,isTok,liveCon,liveFill,CLIVE,datesIn,MO,e,date,stamp,dates,chip,rep,tile,card,btn,bh,windowTone,splitChart}})();
"""


KIT_JS = KIT_JS.replace("__GEO__", GEO_JSON)


def script():
    """The kit's JS, for inside a page's <script>; make_app.py lifts it out and runs it once, before every module."""
    return JS_START + KIT_JS + JS_END


def head(title):
    return f'<title>{_html.escape(title)}</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n{FONTS}\n'


# ---- Python helpers (server-rendered pages) ---------------------------------------------------------------------
MO = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def date(v, today=None):
    """'Dec 4' this year, 'Jul 2025' otherwise; a month alone ('2026-07') is 'Jul 2026'."""
    if v in (None, ""):
        return ""
    if isinstance(v, _dt.datetime):
        v = v.date()
    if isinstance(v, _dt.date):
        y, m, d = v.year, v.month, v.day
    else:
        x = re.match(r"(\d{4})-(\d{2})(?:-(\d{2}))?", str(v))
        if not x:
            return str(v)
        y, m, d = int(x.group(1)), int(x.group(2)), (int(x.group(3)) if x.group(3) else None)
    today = today or _dt.date.today()
    return f"{MO[m - 1]} {d}" if d and y == today.year else f"{MO[m - 1]} {y}"


def stamp(t, tz="ET"):
    """A moment: 'Dec 4, 6:09 am ET' (t is already in Eastern time)."""
    return f"{date(t.date())}, {t.hour % 12 or 12}:{t.minute:02d} {'am' if t.hour < 12 else 'pm'} {tz}"


def esc(s):
    return _html.escape(str(s if s is not None else ""), quote=True)


def chip(label, tone="neutral"):
    return f'<span class="k-chip"{"" if tone == "neutral" else f" data-tone={chr(34)}{tone}{chr(34)}"}>{esc(label)}</span>'


def rep(name):
    n = str(name or "").strip()
    return f'<span class="k-rep"><i aria-hidden="true">{esc(n[:1].upper())}</i>{esc(n.split()[0])}</span>' if n else ""


def tile(label, value, sub=""):
    return (f'<div class="k-tile"><div class="k-tl">{label}</div><div class="k-tv">{value}</div>'
            + (f'<div class="k-ts">{sub}</div>' if sub else "") + "</div>")


def card(title, body, note="", id_=""):
    head_ = f'<div class="k-ch"><h2>{title}</h2>' + (f'<p class="k-cn">{note}</p>' if note else "") + "</div>"
    return f'<section class="k-card"{f" id={chr(34)}{id_}{chr(34)}" if id_ else ""}>{head_ if title else ""}{body}</section>'


def lift(page):
    """(page without the kit, found?): make_app.py takes the kit out of a module so the shell emits it once."""
    p = re.sub(r"<style>" + re.escape(CSS_START) + r".*?" + re.escape(CSS_END) + r"</style>", "", page, flags=re.S)
    p = re.sub(re.escape(JS_START) + r".*?" + re.escape(JS_END), "", p, flags=re.S)
    return p, p != page


def _test():
    t = _dt.date(2026, 12, 4)
    cases = [("2026-12-04", "Dec 4"), ("2026-11-30", "Nov 30"), ("2025-07-17", "Jul 2025"), ("2026-07", "Jul 2026"),
             (_dt.date(2027, 1, 2), "Jan 2027"), ("", ""), ("not on record", "not on record")]
    bad = [(v, date(v, t), w) for v, w in cases if date(v, t) != w]
    assert stamp(_dt.datetime(2026, 12, 4, 18, 8)) == "Dec 4, 6:08 pm ET", stamp(_dt.datetime(2026, 12, 4, 18, 8))
    assert chip("CLEAR", "ok") == '<span class="k-chip" data-tone="ok">CLEAR</span>', chip("CLEAR", "ok")
    assert 'class="k-rep"' in rep("Mike Lipman") and ">Mike<" in rep("Mike Lipman")
    assert lift("a" + style() + "<script>" + script() + "x</script>")[0] == "a<script>x</script>"
    for v, got, want in bad:
        print(f"FAIL date({v!r}) = {got!r}, want {want!r}")
    print("ui_kit self-test:", "PASS" if not bad else "FAIL")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(_test() if "--test" in sys.argv else 0)
