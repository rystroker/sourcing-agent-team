#!/usr/bin/env python3 -I
"""The shared call sheet: one page for every rep, with a switch (Ryan, 2026-12-02: "Make the Mike Lipman call Sheet one
shared artifact between Ben and Mike, but make it able to be toggleable so that a user can swap from one owner to another";
"add a Avenue One blue bar at the top of the App with the Avenue One icon"; "integrate the latest HubSpot Data - showing a
call or email having gone out, which will give the status of the 'mark called'"; freshness: "1" = live, with the morning
pull as the fallback).

It is the per-rep sheet's own template (scripts/callsheet_body.html) with a few named pieces swapped, so the two cannot
drift: every swap asserts its anchor is still there and the build stops if one is not. Called by
make_callsheets_from_picks.py. Stdlib only.

What the page does that the per-rep sheet does not:
- holds every rep's cards; the switch swaps the list; a new rep is data, not a new page
- reads the last logged call and outgoing email per company from HubSpot, as the viewer (the `mcp` capability, tool
  `search_crm_objects`), and falls back to the morning pull embedded in the page
- "Mark called" is the rep's own note until HubSpot shows the attempt; it is kept per rep, in that browser only
- opens on the viewer's own list when the viewer is a rep (the `user` capability)
Publish with capabilities {"mcp": {"servers": [{"server": "HubSpot", "tools": ["search_crm_objects", "manage_crm_objects"]}]},
"db": {}, "dictation": {}, "user": {"scopes": ["profile"]}} (manage_crm_objects: the rep logs a call, as the rep, Ryan 2026-12-11); a republish that omits `capabilities` keeps them."""
import base64, datetime, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = os.path.join(ROOT, "reference", "brand", "avenue-one-logo-white.png")

CSS = """
/* shared sheet: Avenue One bar, rep switch, HubSpot status */
.a1bar{background:var(--bar);color:var(--on-bar);display:flex;flex-wrap:wrap;gap:8px 18px;align-items:center;
margin:-16px calc(-1*max(16px,env(safe-area-inset-right,0px))) 14px calc(-1*max(16px,env(safe-area-inset-left,0px)));
padding:10px max(16px,env(safe-area-inset-right,0px)) 10px max(16px,env(safe-area-inset-left,0px))}
.a1bar img{height:22px;width:auto;display:block}
.a1bar .ttl{font:600 16px var(--k-f-body);letter-spacing:.01em;padding-left:14px;border-left:1px solid rgba(255,255,255,.45)}
.sw{display:inline-flex;border:1.5px solid var(--on-bar);border-radius:8px;overflow:hidden}
.swb{font:600 13px var(--f-body);background:transparent;color:var(--on-bar);border:0;padding:6px 14px;cursor:pointer}
.swb+.swb{border-left:1.5px solid var(--on-bar)}
.swb span{font-weight:400;opacity:.9;font-variant-numeric:tabular-nums;margin-left:4px}
.swb[aria-pressed="true"]{background:var(--on-bar);color:var(--bar)}
.swb:focus-visible,.rfb:focus-visible{outline:2px solid var(--on-bar);outline-offset:2px}
.a1bar .fresh{margin-left:auto;font-size:13px;display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;min-width:0}
.rfb{font:700 14px var(--f-body);background:#0062C4;color:#FFFFFF;border:1.5px solid #0062C4;border-radius:7px;padding:4px 12px;cursor:pointer}.rfb:hover{background:#004F9E;border-color:#004F9E}.rf-msg{display:block;font-size:12px;margin-top:4px}
@media (max-width:520px){.a1bar .fresh{margin-left:0;width:100%}}
#viewing{font-weight:600;color:var(--k-warn);background:var(--k-warn-soft);border-radius:var(--k-r-pill);padding:3px 10px;margin:0;width:max-content}
.st{font-weight:600}.st.ok{color:var(--ink,var(--accent))}.st.none{font-weight:400}
.cs-item span.s.st{font-size:13px}
/* Ryan 2026-12-02: in the builder list, no attempt logged reads red; an attempt more than 3 days ago reads amber (status tones) */
.cs-item span.s.st.none,.cs-item span.s.st.old{display:inline-block;border-radius:var(--k-r-pill);padding:2px 8px;margin-top:3px;font-weight:600;font-size:12px}
.cs-item span.s.st.none{background:var(--k-bad-soft);color:var(--k-bad)}.cs-item span.s.st.old{background:var(--k-warn-soft);color:var(--k-warn)}
/* Ryan 2026-12-04: who to call next (loop groups), the Rough summary and My Projects above the builder detail */
.grp-h{font:600 12px var(--k-f-body);color:var(--k-text-2);background:var(--k-surface-2);padding:6px 12px;border-bottom:1px solid var(--k-border);display:flex;gap:8px;align-items:center}
.cs-item span.s.nx{color:var(--fg);font-size:13px}.cs-item span.s.nx.late{color:var(--k-bad);font-weight:600}
.ws>.rcol{display:flex;flex-direction:column;gap:12px;min-width:0;position:static;height:auto}
.ws>.rcol>.file{min-width:0;min-height:0;max-height:none;overflow:visible;flex:none}
/* phone-first (UX Lead gate, 2026-12-04): the open builder and its Call button come first; the queue follows */
@media (max-width:760px){.ws>.rcol{order:-1}.ws>.rcol>#file{order:-1}}
.sumbox{padding:12px 16px}
.sumbox h2{font-size:16px;margin:0}
.sumrow{display:flex;flex-wrap:wrap;gap:6px 16px;align-items:center;font-size:13px;color:var(--k-text-2)}
.sumrow b{color:var(--k-text);font-variant-numeric:tabular-nums}
.sumrow .k-chip{text-decoration:none;cursor:pointer}.sumrow .zero{opacity:.55}
details.sumbox>summary{display:flex;align-items:baseline;gap:10px;cursor:pointer;list-style:none;font:600 16px var(--k-f-body)}
details.sumbox>summary::-webkit-details-marker{display:none}
details.sumbox>summary::after{content:"Show";margin-left:auto;font:600 12px var(--k-f-body);color:var(--k-action)}
details.sumbox[open]>summary::after{content:"Hide"}
details.sumbox>summary .k-muted{font:400 13px var(--k-f-body)}
/* Ryan, 2026-12-06: Call Sheets lines up with Allocation: one-line rows, the Rough strip in the header, loop status on top */
.ws{grid-template-columns:minmax(0,45%) minmax(0,1fr)}@media (max-width:760px){.ws{grid-template-columns:minmax(0,1fr)}}
.lcol{display:flex;flex-direction:column;gap:12px;min-width:0}
/* Ryan, 2026-12-06: "split the Rough and My Projects so they both can have 50% of the left side of the page": two equal cards,
   each scrolling inside itself, the column pinned like Allocation's detail */
@media (min-width:761px){.lcol{position:sticky;top:8px;height:calc(100vh - 96px)}.lcol>#list{display:flex;flex-direction:column;gap:12px;flex:1 1 auto;min-height:0}
.lcol .cs-card{flex:1 1 0;min-height:0;overflow-y:auto;margin:0}}
.cs-head,.cs-row{display:grid;grid-template-columns:24px minmax(110px,1fr) 30px 96px 30px 74px 124px;gap:6px;gap:8px;align-items:center;padding:4px 10px;font-size:13px;line-height:1.35}
.cs-head{position:sticky;top:0;z-index:2;background:var(--panel);border-bottom:1px solid var(--line);font:600 12px var(--k-f-body);color:var(--muted);padding:6px 10px}
.cs-head .r,.cs-row .lt,.cs-row .mo{text-align:right}.cs-head .c,.cs-row .mo{text-align:center}
.cs-row{width:100%;text-align:left;background:none;border:0;border-bottom:1px solid var(--line);color:var(--fg);font-family:inherit;cursor:pointer}
.cs-row:hover{background:var(--bg)}.cs-row[aria-current="true"]{background:var(--accent-soft)}.cs-row:focus-visible{outline:2px solid var(--accent);outline-offset:-2px}
.cs-row>*{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
.cs-row .n{color:var(--muted);font-variant-numeric:tabular-nums}.cs-row b{font-weight:600}.cs-row .lt{font-weight:600;font-variant-numeric:tabular-nums}
.cs-row .mo{font-weight:600;font-variant-numeric:tabular-nums}.cs-row .nx{color:var(--k-text-2)}.cs-row .due.late{color:var(--k-bad);font-weight:600}
.cs-row .la{color:var(--k-text-2)}.cs-row .la.none{color:var(--k-bad)}.cs-row.done b{color:var(--muted)}
.cs-row .sg{display:inline-block;width:100%;max-width:96px;box-sizing:border-box;text-align:center;font-size:12px;font-weight:600;border-radius:4px;padding:1px 7px;overflow:hidden;text-overflow:ellipsis}
.sg1{background:#F1F2F4;color:#4A5163}.sg2{background:#DADCE1;color:#343946}.sg3{background:#B3B8C6;color:#23262F}.sg4{background:#6B7285;color:#fff}.sg5{background:#2E323C;color:#fff}
.grp-h{font:600 13px var(--k-f-body);color:var(--k-text);background:var(--k-surface-2);padding:7px 10px}
.grp-h span{color:var(--k-text-2);font-weight:400}
@media (max-width:760px){.cs-head,.cs-row{grid-template-columns:22px minmax(100px,1fr) 30px 92px 30px 66px 110px}}
.rsum{display:grid;gap:4px;font-size:13px;color:var(--k-text-2)}
.ltl{display:flex;flex-wrap:nowrap;align-items:center;gap:22px;list-style:none;margin:0;padding:0}
.ltl li{display:flex;align-items:center;gap:7px;position:relative;flex:0 0 auto}
.ltl li+li::before{content:"";position:absolute;left:-17px;top:50%;width:12px;height:2px;background:var(--k-border-2,#C4C9D2)}
.ltl i{flex:none;width:26px;height:26px;border-radius:50%;display:grid;place-items:center;grid-auto-flow:column;box-sizing:border-box}
.ltl i svg{width:13px;height:13px}.ltl .lt-2 i{width:38px;border-radius:13px}.ltl .lt-2 i svg{width:12px;height:12px}
.ltl .lt-c i{background:#003F80;color:#FFFFFF}.ltl .lt-m i{background:#EEF5FD;color:#003F80;box-shadow:inset 0 0 0 1.5px #0073E6}
.lt-tx{display:grid;line-height:1.15;min-width:0}.lt-tx b{font:600 12px var(--k-f-body);color:var(--k-text);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.lt-tx b em{font:600 12px var(--k-f-body);font-style:normal;color:#93370D;background:#FEF0C7;border-radius:4px;padding:0 4px;margin-left:2px}
.lt-tx small{font:600 12px var(--k-f-body);letter-spacing:.04em;text-transform:uppercase;color:var(--k-text-2,#475467);white-space:nowrap}
.ltl-wrap{display:grid;gap:6px}.ltl-key{display:flex;flex-wrap:wrap;gap:4px 16px;font:400 12px var(--k-f-body);color:var(--k-text-2,#475467)}
.ltl-key span{display:inline-flex;align-items:center;gap:5px;white-space:nowrap}.ltl-key i{width:10px;height:10px;border-radius:50%;box-sizing:border-box;border:1.5px solid #C4C9D2}
.ltl-key i.k-g{background:#A6DCC0;border-color:#2E8B5E}.ltl-key i.k-r{background:#F3B2AC;border-color:#C0392B}.ltl-key i.k-y{background:linear-gradient(90deg,#A6DCC0 50%,transparent 50%);border-color:#2E8B5E}.ltl-key i.k-x{background:var(--k-border-2);border-color:var(--k-border-2)}

/* Ryan, 2026-12-08: "find a better way for the board to adjust when the window size changes". The Loop timeline sizes to
   the space left of the rep toggle (container query), never under it: full labels, then icons + day, then two rows. */
.mhead:has(.ltl-key) .mh-l{flex:1 1 470px;min-width:0;container-type:inline-size}.mhead:has(.ltl-key) .mh-r{flex:0 0 auto;flex-wrap:nowrap}
@media (max-width:700px){.mhead:has(.ltl-key) .mh-r{flex-wrap:wrap;margin-left:0;min-width:0;max-width:100%}.mhead:has(.ltl-key) .meter,.mhead:has(.ltl-key) .meter .rs-row{min-width:0;max-width:100%}.mhead:has(.ltl-key) .meter .rs-dots{flex-wrap:wrap}.mhead:has(.ltl-key) .mh-rc{justify-items:start}}
.ltl li{min-width:0}
@container (max-width:755px){.ltl{gap:18px}.ltl li+li::before{left:-14px;width:10px}.lt-tx b,.lt-who{display:none}.lt-tx small{font-size:12px}}
@container (max-width:515px){.ltl{display:grid;grid-template-columns:repeat(3,auto);justify-content:start;gap:8px 18px}.ltl li:nth-child(4)::before{display:none}}

.lbi{display:inline-flex;align-items:center;gap:6px;margin-left:4px}.lbi i{width:26px;height:26px;border-radius:50%;display:grid;place-items:center;grid-auto-flow:column;box-sizing:border-box;background:#EEF5FD;color:#003F80;box-shadow:inset 0 0 0 1.5px #0073E6}.lbi i svg{width:13px;height:13px}.lbi i.lbi-2{width:38px;border-radius:13px}.lbi i.lbi-2 svg{width:12px;height:12px}.lbi i.lbi-done{background:#98A2B3;color:#E4E7EC;box-shadow:none}
/* a step that is not live yet (Ryan, 2026-12-10: the CEO reply; "same size as the others, and the grey should be filled in"): light grey fill, same size; done stays the darker grey */
.lbi i.lbi-off{background:#E4E7EC;color:#98A2B3;box-shadow:inset 0 0 0 1.5px var(--k-border-2)}
.ltl-key{flex-direction:column;align-items:flex-start;gap:3px}
/* Ryan, 2026-12-09: "make the Slot Stats bar be 3 lines of 5. Increase the size of the circles by 2x" */
.rsum.meter .rs-row{display:block}.rsum.meter .rs-dots{display:grid;grid-template-columns:repeat(5,22px);gap:5px}.rsum.meter .rs-d{width:22px;height:22px;border-width:2px}
.mh-rc{display:grid;justify-items:end;gap:3px}.mh-rc .fresh{font-size:12px!important;margin:0!important}
.rsum .rs-row{display:flex;align-items:center}

.rsum b{font:600 14px var(--k-f-num);color:var(--k-text)}
.rsum .rs-dots{display:inline-flex;gap:3px}.rsum .rs-d{display:inline-block;width:11px;height:11px;border-radius:50%;border:1.5px solid var(--k-border-2);box-sizing:border-box}
.rsum .rs-d.in{background:#004080;border-color:#004080}.rsum .late{color:var(--k-bad)}
.rsum a{color:inherit;text-decoration:none}.rsum a:hover{text-decoration:underline}
/* three cards, each with a pinned royal blue sub-header (Ryan, 2026-12-06) */
#list{background:none;border:0;border-radius:0;overflow:visible;max-height:none;position:static}
.cs-card{background:var(--panel);border:1px solid var(--line);border-radius:8px;margin:0 0 14px}
.cs-sub{position:sticky;top:0;z-index:3;display:flex;gap:8px;background:#0073E6;color:#FFFFFF;font:600 14px/1.2 var(--k-f-body);border-radius:7px 7px 0 0;height:38px;box-sizing:border-box;align-items:center;padding:0 12px}.np{font:700 12px/1 var(--k-f-body);letter-spacing:.07em;text-transform:uppercase;font-style:normal;color:#FFFFFF;background:rgba(255,255,255,.2);padding:4px 7px;border-radius:4px}
/* Bad lead (Ryan, 2026-12-18 sales call: "a button we could press to say basically like send back"; then "add a bad lead button
   just to the left of the HubSpot button") */
.badb{font:600 14px var(--k-f-body);min-height:34px;padding:0 12px;border-radius:8px;border:1.5px solid #D92D20;background:var(--k-surface);color:#B42318;cursor:pointer}
.badb[aria-pressed=true]{background:#FEF3F2;border-color:#B42318}.badb:focus-visible{outline:2px solid #D92D20;outline-offset:2px}
.badbox{margin:0 0 12px;padding:10px 14px;border:1.5px solid #FDA29B;border-radius:10px;background:#FFFBFA;font:400 14px var(--k-f-body);color:var(--k-text)}
.badbox .bq{font-weight:700;margin:0 0 8px}.bad-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
@media (max-width:560px){.bad-grid{grid-template-columns:repeat(2,1fr)}.badb{min-height:44px}}
.badbox textarea{display:block;width:100%;box-sizing:border-box;margin:8px 0;min-height:56px;font:400 15px var(--k-f-body);border:1px solid var(--k-border-2);border-radius:8px;padding:8px 10px;background:var(--k-surface);color:var(--k-text)}
.bad-act{display:flex;flex-wrap:wrap;gap:8px;align-items:center}.bad-st{font-weight:700}.bad-st.err{color:#B42318}
/* Suggested email (Ryan, 2026-12-18: "add a like suggested outreach email right below like log a call"; then "3 different
   choices A) detailed, B) concise and C) warm", subject and body editable, no bullet points) */
.dbox{margin:0 0 12px;padding:8px 14px;border:1px solid var(--k-border-2);border-radius:10px;background:var(--k-surface);font:400 14px var(--k-f-body);color:var(--k-text)}
.dbox .cb-hd{justify-content:space-between;flex-wrap:nowrap;align-items:center}.dbox .db-l{flex:1 1 auto}.dbox.open .cb-hd{margin:0 0 8px}.db-l{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;min-width:0}
.db-seg{flex:0 0 auto;display:inline-flex;border:1px solid var(--k-border-2);border-radius:8px;overflow:hidden;margin-left:auto}
.db-ch{white-space:nowrap;font:600 13px var(--k-f-body);background:var(--k-surface);color:var(--k-text-2);border:0;padding:0 12px;min-height:34px;cursor:pointer}
.db-ch+.db-ch{border-left:1px solid var(--k-border-2)}.db-ch[aria-pressed=true]{background:#0073E6;color:#FFFFFF}.db-ch:focus-visible{outline:2px solid #0073E6;outline-offset:-2px}
.db-f{display:block;margin:0 0 4px;font:600 12px var(--k-f-body);color:var(--k-text-2);text-transform:uppercase;letter-spacing:.04em}
.db-subj,.db-body{display:block;width:100%;box-sizing:border-box;font:400 15px/1.5 var(--k-f-body);color:var(--k-text);background:var(--k-surface);border:1px solid var(--k-border-2);border-radius:8px;padding:8px 12px}
.db-subj{font-weight:600;margin:0 0 10px}.db-body{resize:vertical;margin:0 0 10px;min-height:180px;field-sizing:content}
.db-subj:focus,.db-body:focus{outline:2px solid #0073E6;outline-offset:0;border-color:#0073E6}
@media (max-width:560px){.dbox .cb-hd{flex-wrap:wrap}.db-seg{margin-left:0;width:100%}.db-ch{flex:1;padding:0 6px}}
.db-cc{margin:0 0 10px;padding:6px 10px;border-radius:8px;background:#EFF8FF;color:#175CD3;font-size:14px}
.db-act{display:flex;flex-wrap:wrap;gap:8px;align-items:center}.db-st{color:#067647;font-weight:700}.db-ed{color:#B54708;font-weight:600}
.callbar{margin:0 0 12px;padding:8px 14px;border:1px solid var(--k-border-2);border-radius:10px;background:var(--k-surface);font:400 14px var(--k-f-body);color:var(--k-text)}
.cb-hd{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;margin:0}.callbar.open .cb-hd{margin:0 0 4px}.cb-tog{display:inline-flex;align-items:center;gap:6px;border:0;background:none;padding:4px 0;cursor:pointer;color:var(--k-text)}.cb-chev{font-size:14px;color:#0073E6;width:14px}.cb-who{display:flex;flex-wrap:wrap;gap:6px;align-items:center}.cbw{font:600 14px var(--k-f-body);min-height:38px;border:1.5px solid var(--k-border-2);border-radius:999px;padding:6px 14px;background:var(--k-surface);color:var(--k-text);cursor:pointer}.cbw:hover{border-color:#0073E6}.cbw[aria-pressed=true]{background:#0073E6;border-color:#0073E6;color:#FFFFFF}.cb-st:empty{display:none}.cb-hint{margin:8px 0 0;font:400 13px var(--k-f-body)}.cb-hd b{font:700 16px var(--k-f-body)}.cb-hd small{font:400 13px var(--k-f-body);color:var(--k-text-2)}
.cb-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.callb{font:600 16px var(--k-f-body);min-height:44px;border:1.5px solid var(--k-border-2);border-radius:10px;padding:8px 12px;background:var(--k-surface);color:var(--k-text);cursor:pointer}
.callb:hover{border-color:#0073E6}.callb[aria-pressed=true]{background:#0073E6;border-color:#0073E6;color:#FFFFFF}.callb:disabled{opacity:.5;cursor:default}
.cb-cb{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:8px 0 0}.cb-cb input[type=date]{font:400 16px var(--k-f-body);border:1px solid var(--k-border-2);border-radius:8px;padding:8px}
.cb-st{margin:10px 0 0;font:400 14px var(--k-f-body)}.cb-st .ok{color:#067647;font-weight:700}.cb-st .wait{color:#B54708;font-weight:700}.cb-st .nx{color:var(--k-text-2)}
.cb-note{display:flex;flex-wrap:wrap;gap:8px;margin:0}.cb-note textarea{flex:1 1 260px;min-height:64px;font:400 16px var(--k-f-body);border:1px solid var(--k-border-2);border-radius:8px;padding:8px;resize:vertical}
.cb-note .cb-act{display:flex;flex-direction:column;gap:6px}.cb-note button{font:600 14px var(--k-f-body);min-height:40px;border-radius:8px;padding:6px 12px;cursor:pointer;border:1.5px solid #0073E6;background:#0073E6;color:#FFFFFF}
.cb-note button.mic{background:var(--k-surface);color:#0073E6}.cb-note button.mic[aria-pressed=true]{background:#FEF3F2;border-color:#D92D20;color:#D92D20}.cb-note button:disabled{opacity:.5;cursor:default}
.cb-step{margin:10px 0 6px;font:700 13px var(--k-f-body);color:#344054;text-transform:uppercase;letter-spacing:.03em}.cb-step small{font:400 12px var(--k-f-body);text-transform:none;letter-spacing:0;color:#667085}
.cb-pushb{margin-left:auto;font:700 16px var(--k-f-body);min-height:48px;padding:8px 22px;border-radius:10px;border:1.5px solid #0062C4;background:#0062C4;color:#FFFFFF;cursor:pointer;letter-spacing:.02em}.cb-pushb:disabled{opacity:.45;cursor:default}
.cb-notes{margin:8px 0 0;font:400 13px var(--k-f-body);color:var(--k-text-2);white-space:pre-wrap}
@media (max-width:520px){.cb-grid{grid-template-columns:repeat(2,1fr)}}
/* 4-color palette (Ryan, 2026-12-15: "there are way too many colors"; 4 colors after the UX Lead walkthrough; "a" on the mock).
   Blue = act/navigate · Red = the rep is late or owes an answer · Green = done · Grey = everything else.
   Softer red and green (Ryan, 2026-12-15: "the red and green hues need to be softer", then "b"): pastel fills with a darker ring of the same hue; red words #C0392B. */
.cs-row.needck .due,.rs-num .rs-lt,.eck-hd b{color:#C0392B}.cs-row.needck,.cs-row.needck[aria-current="true"]{box-shadow:inset 3px 0 0 #C0392B}
@media (prefers-color-scheme:dark){.cs-row.needck .due,.rs-num .rs-lt,.eck-hd b{color:var(--k-bad)}}
.rs-num{display:flex!important;flex-direction:column;align-items:flex-end;gap:0;white-space:nowrap}.rs-num .rs-l{font:600 13px var(--k-f-body);color:var(--k-text-2)}
.rs-num .rs-n{font:400 16px var(--k-f-body);color:var(--k-text-2)}.rs-num .rs-n b{font:700 28px/1.1 var(--k-f-num);color:var(--k-text)}.rs-num .rs-lt{font:700 13px var(--k-f-body);color:var(--k-bad)}
/* Ryan, 2026-12-18: "the section under the header must be 25% of what it is right now": the six-line key moves behind a "Key" button (popover), one row of controls stays */
.ltl-wrap{position:relative;display:block}.kybtn{font:600 13px var(--k-f-body);color:var(--k-action,#0062C4);background:var(--k-surface,#fff);border:1px solid var(--k-border-2,#C4C9D2);border-radius:var(--k-r-md,8px);min-height:30px;padding:0 12px;cursor:pointer;display:inline-flex;align-items:center;gap:6px}
.kybtn:hover,.kybtn[aria-expanded="true"]{background:var(--k-surface-2,#F2F4F7)}.kybtn:focus-visible{outline:2px solid var(--accent,#0062C4);outline-offset:2px}
.kybtn i{width:9px;height:9px;border-radius:50%;box-sizing:border-box;background:#A6DCC0;border:1.5px solid #2E8B5E}
.ltl-wrap>.ltl-key{position:absolute;right:0;top:calc(100% + 6px);z-index:40;width:max-content;max-width:min(320px,92vw);background:var(--k-surface,#fff);border:1px solid var(--k-border-2,#C4C9D2);border-radius:var(--k-r-md,8px);box-shadow:0 8px 24px rgba(17,19,23,.16);padding:12px 14px;gap:8px;font-size:13px}
.ltl-wrap>.ltl-key[hidden]{display:none}.ltl-key span{white-space:normal}
@media (max-width:700px){.kybtn{min-height:44px}.ltl-wrap{position:static}.mhead:has(.ltl-key){position:relative}.ltl-wrap>.ltl-key{left:12px;right:12px;width:auto;max-width:none;top:calc(100% - 6px)}}
.k-chip[data-tone=ok],.k-chip[data-tone=warn]{background:var(--k-neutral-soft);color:var(--k-neutral)}.k-chip[data-tone=ok]::before,.k-chip[data-tone=warn]::before{display:none}
.k-sb1{background:#8A91A0}.k-sb2{background:#7A8191}.k-sb3{background:#6A7182}.k-sb4{background:#5E6575}.k-sb5{background:#3B4150}
.k-hl{border-left-color:var(--k-border);color:var(--k-text)}.k-hl .k-hlbig .k-hlu{background:var(--k-neutral);color:var(--k-surface)}
.k-map .k-st{fill:var(--k-border)}.k-map .k-co{fill:var(--k-border-2)}.k-map .k-xr{stroke:var(--k-text)}.k-map .k-city circle{fill:var(--k-surface);stroke:var(--k-text-2)}
.lbi i{background:var(--k-surface);color:#4A5163;box-shadow:none}.lbi i.lbi-done{background:#A6DCC0;color:#2E8B5E}.lbi i.lbi-off{background:rgba(255,255,255,.35);color:#FFFFFF;box-shadow:none}
.tcw-plan,.tcw-plat,.tcwrap{--k-tc-plan:var(--k-border-2);--k-tc-plat:var(--k-border-2);--k-tc-plan-ink:var(--k-text-2);--k-tc-plat-ink:var(--k-text-2)}.tcw-plan,.tcw-plat{border-color:var(--k-border-2)}.tcw-plan .tcstage,.tcw-plat .tcstage{color:var(--k-text-2)}
svg rect[style*="12B76A"]{fill:var(--k-action-soft)!important}.tcwrap svg rect[fill^="#F"],.tcwrap svg rect[fill^="#E"]{fill:var(--k-neutral-soft)!important}.tcwrap svg text{fill:var(--k-text-2)!important}   /* the call window SVG is shared with Allocation: recolored here only */
.cs-win{display:inline-grid;place-items:center;width:18px;height:18px;margin-left:6px;border-radius:50%;background:#FFE666;border:1px solid #E0C200;color:#111317;font-size:12px;vertical-align:1px}
.eckbox{background:var(--k-surface-2);border:1.5px solid var(--k-border);border-radius:8px;padding:6px 10px;margin:0 0 12px}
.eck-hd{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 8px;margin:0 0 4px;min-width:0}.eck-hd b{font:700 13px var(--k-f-body);color:var(--k-bad);white-space:nowrap}
.eck-hd small{font:400 12px/1.4 var(--k-f-body);color:var(--k-text-2);flex:1 1 260px;min-width:0}   /* Style thread, 2026-12-15 (Ryan, chunk 1 A): the full sentence wraps, never cut off */
.eck-line{display:flex;flex-wrap:wrap;gap:4px 10px;align-items:center}.eck-s{display:inline-flex;align-items:center;gap:4px;font:600 12px var(--k-f-body);color:var(--k-text)}
.eck-in{font:400 12px var(--k-f-body);border:1px solid var(--k-border-2);border-radius:5px;padding:2px 4px;background:var(--k-surface);max-width:190px}.eck-in:focus{border-color:#0073E6;outline:none}
.eck-n{width:58px}.eck-ft{font:400 12px var(--k-f-body);color:var(--k-text-2);margin:3px 0 0}.eck-res.ok{color:#05603A;font-weight:600}.eck-res.off{color:#B42318;font-weight:600}
.eck-err{font:600 12px var(--k-f-body);color:#B42318;margin:3px 0 0}
.eck-coin{position:fixed;z-index:9999;width:40px;height:40px;pointer-events:none}.eck-coin b{width:40px;height:40px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#FFF6C2 0 18%,#FFD43B 19% 55%,#E0A800 56% 100%);box-shadow:0 0 0 2px #B07D00,0 2px 6px rgba(0,0,0,.25);display:flex;align-items:center;justify-content:center;animation:eckspin .3s linear infinite}
.eck-coin i{font:700 16px/1 var(--k-f-num);font-style:normal;color:#7A5200}@keyframes eckspin{0%,100%{transform:scaleX(1)}50%{transform:scaleX(.25)}}
.eck-plus{position:fixed;z-index:9999;font:700 12px var(--k-f-body);color:#05603A;background:#E7F6EC;border-radius:10px;padding:2px 8px;pointer-events:none;animation:eckup 1.4s ease-out forwards}
@keyframes eckup{0%{opacity:0;transform:translateY(6px)}20%{opacity:1}100%{opacity:0;transform:translateY(-18px)}}
.rsum .rs-d.pop{animation:eckpop .6s ease-out}@keyframes eckpop{0%{transform:scale(1.9);box-shadow:0 0 0 4px #FFD43B}100%{transform:scale(1);box-shadow:none}}
@media (prefers-reduced-motion:reduce){.eck-coin b,.eck-plus,.rsum .rs-d.pop{animation:none}}
/* One column grid for the Rough and My Engaged Builders (Ryan, 2026-12-14: "align these two sections re: columns"): the
   Rough keeps the 7-column template and its Loop cell spans Status + Last action, so #, Builder, Lots, Stage, Mo. line up */
.cs-head.cs-r>:nth-child(6),.cs-row.cs-r>:nth-child(6){grid-column:6/span 2}
.ld{display:inline-flex;gap:5px;align-items:center}.ld i{position:relative;cursor:default}
#ldtip{position:fixed;transform:translateX(-50%);background:#101828;color:#FFFFFF;font:400 12px/1.3 var(--k-f-body);padding:4px 8px;border-radius:5px;white-space:nowrap;z-index:50;pointer-events:none;box-shadow:0 2px 8px rgba(16,24,40,.25)}
.ld i:hover{outline:2px solid #0073E6;outline-offset:1px}.ld i{width:11px;height:11px;border-radius:50%;box-sizing:border-box;border:1.5px solid #C4C9D2;background:transparent}
.ld i.ld-g{background:#A6DCC0;border-color:#2E8B5E}.ld i.ld-r{background:#F3B2AC;border-color:#C0392B}.ld i.ld-y{background:linear-gradient(90deg,#A6DCC0 50%,transparent 50%);border-color:#2E8B5E}.ld i.ld-x{background:var(--k-border-2);border-color:var(--k-border-2)}
.cs-row.needck{box-shadow:inset 3px 0 0 var(--k-bad)}.cs-row.needck[aria-current="true"]{background:var(--accent-soft);box-shadow:inset 3px 0 0 var(--k-bad)}.cs-row.needck .due{color:var(--k-bad);font-weight:700}
.nocall{font:700 12px var(--k-f-body);color:#B54708;margin-left:3px;white-space:nowrap;letter-spacing:-.04em}
.cs-sub span{font:600 13px var(--k-f-num);color:#FFFFFF;opacity:.85}.cs-sub small{font:400 13px var(--k-f-body);color:#FFFFFF;opacity:.85;margin-left:4px}
.cs-card .cs-head{top:35px}.cs-none{margin:0;padding:12px;color:var(--k-text-2)}
.cs-card>:last-child{border-bottom:0;border-radius:0 0 8px 8px}
.loopbar{position:sticky;top:0;z-index:4;display:flex;flex-wrap:nowrap;align-items:center;gap:8px;overflow-x:auto;scrollbar-width:none;background:#0073E6;color:#FFFFFF;border-radius:7px 7px 0 0;margin:-16px -18px 14px;height:38px;box-sizing:border-box;padding:0 12px}
.loopbar::-webkit-scrollbar{display:none}.loopbar>*{flex:none}
.loopbar .lb-l{font:600 14px/1.2 var(--k-f-body);color:#FFFFFF;white-space:nowrap}
.loopbar .lb-k{font:400 13px var(--k-f-body);color:#FFFFFF;opacity:.85;white-space:nowrap;padding-right:4px;border-right:1px solid rgba(255,255,255,.4);margin-right:2px}
.otab.mp td{font-size:13px}.otab.mp td.num{text-align:right;white-space:nowrap}
.otab.mp .open{font-weight:600}.otab.mp .shut{color:var(--muted)}
"""

BAR = """<div class="a1bar"><img src="__LOGO__" alt="Avenue One"><span class="ttl">Call Sheets</span>
<div class="sw" id="sw" role="group" aria-label="Whose call sheet"></div>
<div class="fresh"><button class="rfb" id="rf" type="button">HubSpot Refresh</button><span id="fresh" class="rf-msg" aria-live="polite"></span></div></div>
<div class="top"><h1 id="who"></h1><p id="viewing" hidden></p>"""

STATE = r"""const S=__SHARED__;const BUILT=__BUILT__;
const ORDER=S.order;
let viewer=null,picked=false;
let rep=ORDER[0];try{const s=localStorage.getItem("cs-rep");if(s&&S.reps[s])rep=s}catch(_){}
let D=S.reps[rep].cards;
// "Mark called" is the rep's own note until HubSpot shows the attempt. Kept per rep, in this browser only.
let P={};try{P=JSON.parse(localStorage.getItem("cs-called")||"{}")||{}}catch(_){}
// LIVE: company id -> {call, email} in ms, read from HubSpot as the viewer. Empty means the morning pull is showing.
const LIVE={};let live={state:"morning",at:0,msg:""},mcpNS=null,RFMSG="",RFT=0;
const dayKey=t=>{const d=new Date(t);return d.getFullYear()+"-"+(d.getMonth()+1)+"-"+d.getDate()};
const ms=v=>!v?0:(/^\d{4}-\d{2}-\d{2}$/.test(v)?new Date(v+"T12:00:00").getTime():(Date.parse(v)||0));
const today=t=>dayKey(t)===dayKey(Date.now());
// the latest attempt on record: a logged call or an outgoing email, from HubSpot now or from the morning pull
function att(r){const s=r.snap||{},L=LIVE[r.hsid]||{};const c=Math.max(ms(s.call),L.call||0),m=Math.max(ms(s.email),L.email||0);
if(!c&&!m)return null;return c>=m?{t:c,kind:"call"}:{t:m,kind:"email"}}
const logged=r=>{const a=att(r);return !!(a&&today(a.t))};
const pend=r=>{const t=(P[rep]||{})[r.sheet_builder];return t&&today(t)&&!logged(r)?t:0};
const isDone=r=>logged(r)||!!pend(r);
const daysAgo=t=>{const a=new Date(t),n=new Date();return Math.round((new Date(n.getFullYear(),n.getMonth(),n.getDate())-new Date(a.getFullYear(),a.getMonth(),a.getDate()))/864e5)};
const dshort=t=>Kit.date(t);
function status(r){const a=att(r);
if(a&&today(a.t))return {cls:"ok",text:(a.kind==="call"?"Called":"Emailed")+" today · in HubSpot"};
if(pend(r))return {cls:"wait",text:"Marked called · not in HubSpot yet"};
if(a)return {cls:daysAgo(a.t)>3?"old":"",text:"Last attempt: "+a.kind+" "+dshort(a.t)};
return {cls:"none",text:r.hsid?"No attempt logged":"Not in HubSpot yet"}}
const sig=()=>(typeof EFF==="object"&&EFF?JSON.stringify(EFF).length:0)+"|"+ORDER.map(k=>S.reps[k].cards.map(r=>{const a=att(r);return a?a.t+a.kind+((LIVE[r.hsid]||{}).life||""):"-"}).concat((S.reps[k].mine||[]).map(m=>{const a=att({snap:m.snap,hsid:m.company_id});return a?a.t:"-"})).join(",")).join("|");
function fresh(){const el=document.getElementById("fresh"),rf=document.getElementById("rf");
const hm=x=>new Date(x).toLocaleTimeString([],{hour:"numeric",minute:"2-digit"});
/* Ryan, 2026-12-11: the status line becomes the "HubSpot Refresh" button; the time moves into its tooltip */
rf.title=live.state==="live"?"HubSpot checked "+hm(live.at)+" (calls, emails, stage); re-checked every 2 minutes while this page is open; full update with the 6:02 am ET weekday run":live.state==="loading"?"Checking HubSpot…":"HubSpot as of "+BUILT.label+(live.msg?" · "+live.msg:"");
/* Ryan, 2026-12-11 (noon call): "show last-refreshed time under the HubSpot refresh button"; amber after an hour */
const old_=live.state==="live"&&Date.now()-live.at>36e5;el.classList.toggle("old",!!old_);
/* Ryan, 2026-12-11 (Mike saw an older build of RiverWILD): say which build the rep is looking at */
el.textContent=RFMSG||("Built "+String(BUILT.label||"").replace(/^[A-Z][a-z]{2} \d+, /,"")+" · "+(live.state==="live"?"HubSpot checked "+hm(live.at):live.state==="loading"?"checking HubSpot…":"HubSpot as of build"))}
function bar(){document.getElementById("sw").innerHTML=ORDER.map(k=>`<button class="swb" data-k="${e(k)}" aria-pressed="${k===rep}">${e(S.reps[k].first)}<span>${S.reps[k].cards.filter(c=>!c.my).length}</span></button>`).join("");
const R=S.reps[rep];document.getElementById("who").textContent="Call Sheets";
const v=document.getElementById("viewing"),other=!!(viewer&&viewer!==rep);v.hidden=!other;v.textContent=other?"You are viewing "+R.first+"'s list, not yours.":"";fresh()}
function setRep(k,click){if(!S.reps[k])return;rep=k;D=S.reps[k].cards;cur=0;showAll=false;showAllL=false;
if(click){picked=true;try{localStorage.setItem("cs-rep",k)}catch(_){}}bar();draw()}
"""

BOOT = r"""document.getElementById("sw").addEventListener("click",ev=>{const b=ev.target.closest(".swb");if(b)setRep(b.dataset.k,true)});
// HubSpot, live: one read for every company on the page. The page works without it (the morning pull shows instead).
const DENY={needs_reauth:"reconnect HubSpot in Claude: Settings, Connectors",server_not_connected:"add HubSpot in Claude: Settings, Connectors",
selection_required:"choose your HubSpot connection in Claude",not_in_manifest:"HubSpot is not allowed for this page",
blocked_by_policy:"HubSpot is blocked for your account",approval_required:"allow HubSpot when Claude asks"};
function onLive(ev){const before=sig();
if(ev.type==="data"){const p=ev.result&&ev.result.payload,rows=p&&Array.isArray(p.results)?p.results:null;
if(!rows){if(live.state!=="live")live={state:"morning",at:0,msg:"HubSpot's answer could not be read"};fresh();return}
for(const k in LIVE)delete LIVE[k];
rows.forEach(x=>{const q=(x&&x.properties)||{};LIVE[String(x.id)]={call:Date.parse(q.hs_last_logged_call_date||"")||0,email:Date.parse(q.hs_last_logged_outgoing_email_date||"")||0,life:q.lifecyclestage||""}});
live={state:"live",at:(ev.result.cache&&ev.result.cache.storedAt)||Date.now(),msg:""}}
else{const c=ev.error&&ev.error.code;
if(DENY[c]){for(const k in LIVE)delete LIVE[k];live={state:"morning",at:0,msg:DENY[c]}}
else if(live.state!=="live")live={state:"morning",at:0,msg:"HubSpot did not answer"}}
fresh();if(sig()!==before)draw()}
(async()=>{try{mcpNS=await(window.claude&&window.claude.use?window.claude.use("mcp"):null)}catch(_){mcpNS=null}
if(!mcpNS){fresh();return}
const ids=[...new Set(ORDER.flatMap(k=>S.reps[k].cards.map(r=>r.hsid).concat((S.reps[k].mine||[]).map(m=>m.company_id))).filter(Boolean))];if(!ids.length){fresh();return}
const input={objectType:"COMPANY",filterGroups:[{filters:[{propertyName:"hs_object_id",operator:"IN",values:ids}]}],
properties:["name","hs_last_logged_call_date","hs_last_logged_outgoing_email_date","lifecyclestage"],limit:100,
chatInsights:{userIntent:"Show the latest logged call and outgoing email date for the companies on a call sheet",satisfaction:"NEUTRAL"}};
live={state:"loading",at:0,msg:""};fresh();
mcpNS.watchTool("HubSpot","search_crm_objects",input,onLive,{refetchInterval:120000});
watchEfforts();
})();
/* Ryan, 2026-12-11 (noon call: "Sangster and Level Up stayed in prospects despite Ben's calls"; "a trigger so HubSpot
   refresh re-runs all project checks"): the page reads the prospect's EFFORTS live, with the same rule as the morning
   build (facts.efforts: a connected or verified call, an inbound call or email, a meeting), for the last 14 days. A card
   with a live effort moves to My Engaged Builders at once, marked "confirms at the next update". */
var EFF={},effAt=0;   /* var: read by sig() before this line runs */
/* Systems engineer, Dec 11: no company_sub_type filter. 5 of 32 call-sheet builders were tagged "Not a Target" or blank,
   so their efforts never showed live. Results are matched to cards by company id; anything else is ignored. */
const EFFQ=(()=>{const since=new Date(Date.now()-14*864e5).toISOString().slice(0,10),hb="COMPANY.hs_object_id IS NOT NULL",grp=" GROUP BY COMPANY.hs_object_id";
return [["call","SELECT COMPANY.hs_object_id, MAX(hs_timestamp) FROM CALL WHERE hs_call_disposition = 'f240bbac-87c9-4f6e-bf70-924b57d47db7' AND hs_timestamp >= '"+since+"' AND "+hb+grp],
["verified","SELECT COMPANY.hs_object_id, MAX(hs_timestamp) FROM CALL WHERE hs_call_disposition = '734d1a5e-3aee-47cf-97fc-d5abbaafb056' AND hs_timestamp >= '"+since+"' AND "+hb+grp],
["inbound","SELECT COMPANY.hs_object_id, MAX(hs_timestamp) FROM CALL WHERE hs_call_direction = 'INBOUND' AND hs_timestamp >= '"+since+"' AND "+hb+grp],
["email","SELECT COMPANY.hs_object_id, MAX(hs_timestamp) FROM EMAIL WHERE hs_email_direction = 'INCOMING_EMAIL' AND hs_timestamp >= '"+since+"' AND "+hb+grp],
["meeting","SELECT COMPANY.hs_object_id, MAX(hs_timestamp) FROM MEETING_EVENT WHERE hs_timestamp >= '"+since+"' AND "+hb+grp]]})();
function effRows(p){const t=p&&p.results&&p.results[0]&&p.results[0].content?String(p.results[0].content):typeof p==="string"?p:"";
const i=t.indexOf("Dataset TSV:");if(i<0)return [];const L=t.slice(i+12).trim().split("\n");const hd=(L.shift()||"").split("\t");
const ci=hd.findIndex(h=>/\[hs_object_id\]/.test(h)),ti=hd.findIndex(h=>/hs_timestamp/.test(h));if(ci<0||ti<0)return [];
const out=[];for(const l of L){if(!l.trim())break;const c=l.split("\t");if(c.length>Math.max(ci,ti))out.push([String(c[ci]).trim(),Date.parse(c[ti])||0])}return out}
function watchEfforts(){if(!mcpNS)return;EFFQ.forEach(([kind,sql])=>mcpNS.watchTool("HubSpot","query_crm_data",{sql,verbosityLevel:"LOW",
chatInsights:{userIntent:"Show which builders on a call sheet made an effort (reply, connected call, meeting) in the last two weeks",satisfaction:"NEUTRAL"}},
ev=>{if(ev.type!=="data")return;const before=sig();effRows(ev.result&&ev.result.payload).forEach(([id,t])=>{const x=EFF[id]=EFF[id]||{};x[kind]=t;x.t=Math.max(x.t||0,t)});
effAt=Date.now();if(sig()!==before)draw()},{refetchInterval:600000}))}
/* Ryan, 2026-12-11: "give the reps the ability to refresh the HubSpot Integration". A click re-checks the cards now and
   (was: asked the hourly Publisher for a full refresh; retired 2026-12-11, D-014). The full refresh is the 6:02 am run. */
document.getElementById("rf").onclick=async()=>{const say=t=>{RFMSG=t;fresh();clearTimeout(RFT);RFT=setTimeout(()=>{RFMSG="";fresh()},8000)};
if(mcpNS){live.state==="live"||(live={state:"loading",at:0,msg:""});mcpNS.invalidate("HubSpot","search_crm_objects").catch(()=>{});mcpNS.invalidate("HubSpot","query_crm_data").catch(()=>{})}
say(mcpNS?"Re-reading HubSpot now: calls, emails, meetings, stage. Cards move as soon as it answers.":"HubSpot is not available in this view")};
// open on the viewer's own list when the viewer is one of the reps
(async()=>{let u=null;try{u=await(window.claude&&window.claude.use?window.claude.use("user"):null)}catch(_){}
if(!u)return;let nm="";try{nm=String((await u.me()).name||"").toLowerCase()}catch(_){}
const k=nm&&ORDER.find(k=>S.reps[k].match.some(m=>nm.includes(m)));if(!k)return;viewer=k;if(!picked&&rep!==k)setRep(k,false);else bar()})();
bar();
"""

NEWJS = r'''
const GRP={overdue:"Overdue",today:"Due today",notstarted:"Not started",later:"Later"};const GTONE={overdue:"bad",today:"warn",notstarted:"neutral",later:"neutral"};const GORD=["overdue","today","notstarted","later"];
const ENG=new Set(["salesqualifiedlead","opportunity","customer"]);
const grp=r=>(r.loop||{}).group||"later";
/* Ryan, 2026-12-09: "Engaged should only be when the prospect has made an effort, a voicemail does not count": HubSpot's
   stage counts only with an effort on record (r.effort: an inbound email or call, a connected call or a meeting). */
/* noon call, Dec 11 (systems engineer: one function, the build's rule): a card is engaged when the build saw an effort
   (r.lock, or HubSpot Engaged with r.effort), when HubSpot shows an effort now (EFF, read live), or when the rep logged a
   Connected or Callback call in the app. Live and app moves are provisional until the next update confirms them. */
/* an undone Connected/Callback in the app is not an effort here; a later call, any inbound email or call, or a meeting still is */
const effortLive=r=>{if(!(r&&r.hsid&&typeof EFF!=="undefined"&&EFF[r.hsid]&&EFF[r.hsid].t))return false;const x=EFF[r.hsid];
const u=(typeof CALLS!=="undefined"?CALLS[eckey(r)]||[]:[]).find(c=>c.undone&&(c.outcome==="Connected"||c.outcome==="Callback"));if(!u)return true;
const ut=(Date.parse(u.at)||0)+15*60e3;return !!(x.inbound||x.email||x.meeting||(x.call||0)>ut||(x.verified||0)>ut)};
const engagedNow=r=>(ENG.has((LIVE[r.hsid]||{}).life||"")&&!!r.effort)||effortLive(r);
function nextTxt(r){const L=r.loop||{};if(engagedNow(r))return {cls:"",t:"Engaged in HubSpot · moves to My Engaged Builders tomorrow"};
/* Ryan, 2026-12-06 ("switch the status column too"): lateness is live: business days only, 12-hour buffer (Kit.bizLate) */
const lv=L.arm==="loop"&&L.touches>0?Kit.bizLate(L.next_due):0;
if(lv>0)return {cls:"late",t:`${L.next_label} · ${lv} business day${lv===1?"":"s"} late`};
if(L.group==="overdue"||L.group==="today")return {cls:"",t:`${L.next_label} · due ${L.next_due&&L.next_due.slice(0,10)===new Date().toISOString().slice(0,10)?"today":sd(L.next_due)}`};
if(L.arm==="control")return {cls:"",t:"Your own cadence"+(L.touches?` · ${L.touches} attempt${L.touches===1?"":"s"} so far`:" · no attempt yet")};
return {cls:"",t:L.next_label?`${L.next_label} · due ${sd(L.next_due)}`:""}}
/* Ryan, 2026-12-06: "there are three sections "The Rough" "My Projects" and "Project Details". Each should have It's own card
   ... a royal blue sub-header that stays at the top": the list is two cards, each with a pinned royal blue header */
function list(){if(!ECKSEL[rep]){const i0=D.findIndex(needsCheck);if(i0>=0)cur=i0;ECKSEL[rep]=1}const head=`<div class="cs-head"><span>#</span><span>Builder</span><span class="r">Lots</span><span class="c">Stage</span><span class="c">Mo.</span><span>Status</span><span>Last action</span></div>`,headR=head.replace('class="cs-head"','class="cs-head cs-r"').replace("<span>Status</span><span>Last action</span>","<span>Loop</span>");
const QN={now:"Action now",next:"Coming up"};const Q=r=>grp(r)==="later"?"next":"now";
const row=(r,i)=>{const L=r.loop||{};const lv=!r.my&&L.arm==="loop"&&L.touches>0?Kit.bizLate(L.next_due):0;
const due=leavingCard(r)?"not interested":(!r.my&&engagedCard(r)&&!needsCheck(r))?"answered":(r.my||needsCheck(r))?(needsCheck(r)?(provisional(r)?"Answer · confirms next update":"Answer"):((r.myp||{}).stage||"Engaged")):!needsCheck(r)&&!engagedNow(r)&&L.arm==="loop"&&!(L.touches>0)?"not started":needsCheck(r)?"engaged · answer":r.lock?"engaged · done":engagedNow(r)?"engaged":lv>0?`${lv}d late`:L.group==="notstarted"&&!L.touches?"not started":L.next_due?(L.group==="today"?"today":sd(L.next_due)):"—";
const engRow=r.my||engagedCard(r);
return `<button class="cs-row${engRow?"":" cs-r"}${engagedCard(r)?" needck":""}${!r.my&&(isDone(r)||engagedNow(r))?" done":""}" data-i="${i}" aria-current="${i===cur}" title="${e(r.builder)} · ${e(r.project)}"><span class="n">${i+1}</span><b>${e(r.builder)}${winWeek(r)?'<span class="cs-win" title="Project submission this week">★</span>':""}</b><span class="lt">${e(r.lots)}</span><span>${Kit.stageBar(r.stage_rank,r.stage_name||String(r.stage_short||"").split(" · ")[0])}</span><span class="mo">${r.months==null?"—":e(r.months)}</span>${engRow||leavingCard(r)?`<span class="due${lv>0?" late":""}">${e(due)}</span>`:""}${engRow?lastAct(r):leavingCard(r)?"":loopDots(r)}</button>`};
/* Ryan, 2026-12-21: a Bad lead "once it's sent, for it to disappear off of your call sheet": sent-back cards leave every
   group at once and wait, collapsed, under "Sent back as Bad lead" (Undo there); the morning run takes the slot (D-085) */
const sentBack=r=>typeof bcur==="function"&&!!bcur(r),DV=D.map((r,i)=>[r,i]).filter(([r])=>!sentBack(r)),SB=D.map((r,i)=>[r,i]).filter(([r])=>sentBack(r));
const R=DV.filter(([r])=>!r.my&&!engagedCard(r)&&!leavingCard(r)),M=DV.filter(([r])=>r.my||engagedCard(r)),LV=DV.filter(([r])=>leavingCard(r));let g="",h=`<section class="cs-card" aria-label="The Rough"><div class="cs-sub"><em class="np">New Prospects</em>The Rough <span>${R.length}</span></div>${headR}`;
R.sort((a,b)=>(Q(a[0])==="now"?0:1)-(Q(b[0])==="now"?0:1));R.forEach(([r,i])=>{const G=Q(r);if(G!==g){g=G;h+=`<div class="grp-h ${G}" id="g-${G}">${QN[G]} <span>(${R.filter(([x])=>Q(x)===G).length})</span></div>`}h+=row(r,i)});
if(LV.length)h+=`<div class="grp-h next">Leaving at the next update <span>(${LV.length})</span></div>`+LV.map(([r,i])=>row(r,i)).join("");
if(!R.length&&!LV.length)h+=`<p class="cs-none">No builders in this Rough today.</p>`;h+=`</section>`;
const mp=S.reps[rep].mine_pulled;h+=`<section class="cs-card" aria-label="My Engaged Builders"><div class="cs-sub">My Engaged Builders <span>${M.length}</span><small>engaged builders with a live project</small></div>`+(M.length?head+(()=>{/* Ryan, 2026-12-08: "group the builders in My Engaged Builders that have a deal, together, at the bottom" */
/* Ryan, 2026-12-08: "any builders that need to have those questions verified get moved to My Engaged Builders, at the very
   top - and each row should have a light yellow highlight" */
/* Ryan, 2026-12-11: "group and prioritize the projects (and builders) ... to the top (just below the, needs to be answered).
   Call that group 'Active Projects' instead of grouping 'with a deal'". Active = the lead project qualifies (call window,
   5+ lots, not building) and the rep's Quick check doesn't rule it out, or another qualifying project is on record.
   Order: the builder is looking for financing now, then the master rank. */
/* Ryan, 2026-12-17: "keep self-funded as a live lead in both places" - only "Yes, lined up" rules financing out. */
const ruledOut=x=>!!x&&(x.project_ok==="Not theirs"||x.stage_fix==="Already built"||x.financing==="Yes, lined up");
const isActive=r=>{const p=r.myp||{};return (!!p.active_lead&&!ruledOut(chkOf(r)))||(p.active_other||0)>0};
const looking=r=>{const x=chkOf(r);return x&&x.financing==="Not yet, still looking"?0:1};
const Q0=M.filter(([r])=>needsCheck(r)),QA=M.filter(([r])=>!r.my&&engagedCard(r)&&!needsCheck(r)),M2=M.filter(([r])=>r.my&&!needsCheck(r)),
A=M2.filter(([r])=>isActive(r)).sort((a,b)=>looking(a[0])-looking(b[0])||((a[0].myp||{}).rank||9999)-((b[0].myp||{}).rank||9999)),B=M2.filter(([r])=>!isActive(r));
return (Q0.length?`<div class="grp-h now">Answer to unlock a slot <span>(${Q0.length})</span></div>`+Q0.map(([r,i])=>row(r,i)).join(""):"")
+(QA.length?`<div class="grp-h now">Answered · the slot opens at the next update <span>(${QA.length})</span></div>`+QA.map(([r,i])=>row(r,i)).join(""):"")+(A.length?`<div class="grp-h now">Active Projects <span>(${A.length})</span></div>`+A.map(([r,i])=>row(r,i)).join(""):"")+(B.length?`<div class="grp-h next">No active project <span>(${B.length})</span></div>`+B.map(([r,i])=>row(r,i)).join(""):"")})():`<p class="cs-none">${mp===false?"Not pulled from HubSpot for this run.":"No engaged builder with a live project yet."}</p>`)+`</section>`;
if(SB.length)h+=`<section class="cs-card" aria-label="Sent back as Bad lead"><div class="cs-sub">Sent back as Bad lead <span>${SB.length}</span><button type="button" class="k-btn k-sm" id="sbtog" aria-expanded="${!!SBOPEN[rep]}" style="margin-left:auto">${SBOPEN[rep]?"Hide":"Show"}</button></div>`
+(SBOPEN[rep]?`<p class="cs-none">Leaves your list at the next morning update. Open one and press Undo to keep calling it.</p>`+SB.map(([r,i])=>row(r,i)).join(""):"")+`</section>`;
document.getElementById("list").innerHTML=h}

/* Ryan, 2026-12-07: "the final barrier to a rep freeing up a slot by virtue of a formal engagement ... the rep can validate
   data from our intelligence"; 2026-12-08 "B" (UX Lead): the questions sit in the blue Project Status bar and the footer's
   Save, nothing new on the page. "Whatever is done, the rep has to finish it in order for a new slot to open up": Save
   stays off until every question has an answer. On save a coin flies to the slot meter and a dot opens. Answers go to the
   shared db collection engage_checks (storage "A", until Keenan's capture ships). */
/* v2, Ryan 2026-12-08: "What kind of a loan is secondary to 'have they lined up financing?' We need them to adjust any of the
   data that is incorrect. Units, stage, loan clear?" Part 1 checks our facts (Right / Fix / Not asked); Part 2 asks about
   financing, then the loan kind; the loan check is graded from that answer. Every row needs an answer before Save. */
const STAGES=__STAGES__;   /* one stage list: rules quick_check.stages (Ryan, 2026-12-11: "Already built", D-018) */
const FIN=["Not asked","Not yet, still looking","Yes, lined up","Self-funded"],KINDQ=new Set(["Not yet, still looking","Yes, lined up"]);
const KINDS=["Construction (finished lots)","A,D&C (land + build)","Land development only","Bank line"];
let ECKPREV={},ECK={},EDB=null,EUID="",EDR={},ECKSEL={},ECKPOP={};
/* Ryan, 2026-12-10, "a" (trust audit: Saves): Ben's answers never reached engage_checks and the page didn't say so.
   Now: a view that can't write says so up front; "Saved" only after the answer is read back from the store;
   unsent answers stay on this device until a save is confirmed. */
let ECAN=null,EERR={};const EDKEY="eck-drafts";
const edLoad=()=>{try{const x=JSON.parse(localStorage.getItem(EDKEY)||"{}");if(x&&typeof x==="object")EDR=Object.assign(x,EDR)}catch(_){}};
const edKeep=()=>{try{localStorage.setItem(EDKEY,JSON.stringify(EDR))}catch(_){}};
edLoad();
const eckey=r=>String(r.hsid||r.company_id||r.builder||"");
let CALLS={},CTAP={},CPEND={};
const connectedHere=r=>(CALLS[eckey(r)]||[]).some(c=>(c.outcome==="Connected"||c.outcome==="Callback")&&!c.undone);
const engagedCard=r=>!!r&&(!!r.lock||(!r.my&&(engagedNow(r)||connectedHere(r))));
const provisional=r=>engagedCard(r)&&!r.lock&&!(ENG.has((LIVE[r.hsid]||{}).life||"")&&!!r.effort);
const leavingCard=r=>{const c=(CALLS[eckey(r)]||[])[0];return !!(r&&!r.my&&!engagedCard(r)&&c&&c.outcome==="Not interested"&&!c.undone)};
/* Ryan, 2026-12-11: "always keep the saved answers to the Quick Check for each specific project". One answer per company
   and project (ckey); an Edit keeps the earlier answers in its history; answers on the builder's other projects show too */
const pnorm=v=>String(v||"").trim().toLowerCase();
const ckey=r=>eckey(r)+"|"+pnorm(r&&r.project);
/* a "Not theirs" answer covers the slot's project (the card then showed no project): stored under company|* */
const chkOf=r=>ECK[ckey(r)]||ECK[eckey(r)+"|*"];
const otherChecks=r=>Object.entries(ECK).filter(([k,x])=>k.startsWith(eckey(r)+"|")&&x!==chkOf(r)).map(([,x])=>x);
const needsCheck=r=>!!r&&!chkOf(r)&&(engagedCard(r)||!!ECKPREV[ckey(r)]);   /* an Edit reopens the form, in My Engaged too */
const ourLoan=r=>{const v=String(r.loan_check||(r.noLoan?"CLEAR":"not screened"));return /not screened/i.test(v)?"not screened":v.toUpperCase().replace("LOAN UNCLEAR","UNCLEAR")};
function loanResult(r,f){const o=ourLoan(r);if(!f||f==="Not asked")return "";
if(/IN PLACE/.test(o))return f==="Yes, lined up"?"matches":"loan may not be in place";
if(/UNCLEAR/.test(o))return f==="Yes, lined up"?"a loan is in place":f==="Self-funded"?"no loan (self-funded)":"no loan yet";
if(/not screened/i.test(o))return f==="Yes, lined up"?"a loan is in place":"no loan yet";
return f==="Yes, lined up"?"we missed a loan":"matches"}
const fixOk=(d,f)=>d[f+"_ok"]&&(d[f+"_ok"]!=="Fix"||String(d[f+"_fix"]||"").trim());
const edone=d=>!!(d.project_ok&&fixOk(d,"lots")&&fixOk(d,"stage")&&d.financing&&(!KINDQ.has(d.financing)||d.loan_kind));
const chips=(k,q,opts,v)=>opts.map(o=>`<button type="button" class="eckb" data-k="${e(k)}" data-q="${q}" data-v="${e(o)}" aria-pressed="${v===o}">${e(o)}</button>`).join("");
/* Ryan, 2026-12-08: "The quick check takes up way too much real estate. It should 25% of your current example. Maybe 30
   max": one compact line of dropdowns (project, lots, stage, financing, loan kind) under a one-line header. */
/* Ryan, 2026-12-10 (Outreach Alignment, Ben: "I can't answer for projects I haven't discussed"): every row starts on
   "Not asked", so one Save works; the rep changes only what was discussed. */
function eckDefaults(d){if(!d.project_ok)d.project_ok="Not asked";if(!d.lots_ok)d.lots_ok="Not asked";if(!d.stage_ok)d.stage_ok="Not asked";if(!d.financing)d.financing="Not asked";return d}
/* Ryan, 2026-12-11 (noon call, Ben: "I can't find or revisit what I entered"): after Save, the answers stay on the card,
   read-only, with Edit (which reopens the Quick check prefilled; a new Save replaces the answer). */
/* Ryan, 2026-12-11 ("I don't see Bens answers to the Quick Check"): answers stay on the card after the builder moves to My Engaged */
function eckSaved(r){const x=chkOf(r),k=x&&ECK[eckey(r)+"|*"]===x&&!ECK[ckey(r)]?eckey(r)+"|*":ckey(r),oth=otherChecks(r);if((!x&&!oth.length)||!(engagedCard(r)||r.my))return "";
const f=(ok,fix,ours)=>ok==="Fix"?"fixed to "+(fix||"?"):ok==="Right"?(ours?ours+" is right":"right"):ok||"not asked";
const when=x&&x.at?new Date(x.at).toLocaleString([],{month:"short",day:"numeric",hour:"numeric",minute:"2-digit"}):"";
const line=y=>`<div class="eck-line"><span>Project: <b>${e(y.project_ok==="Right"?"theirs, right":y.project_ok||"not asked")}</b></span><span>Lots: <b>${e(f(y.lots_ok,y.lots_fix,y.lots_ours))}</b></span><span>Stage: <b>${e(f(y.stage_ok,y.stage_fix,y.stage_ours))}</b></span><span>Financing: <b>${e(y.financing||"not asked")}${y.loan_kind?" · "+e(y.loan_kind):""}</b></span></div>`;
const dd=y=>y&&y.at?new Date(y.at).toLocaleString([],{month:"short",day:"numeric",hour:"numeric",minute:"2-digit"}):"";
const hist=x&&(x.history||[]).length?`<details class="eck-hist"><summary>Earlier answers (${x.history.length})</summary>${x.history.map(y=>`<small>${e(dd(y))}</small>`+line(y)).join("")}</details>`:"";
const others=oth.length?`<div class="eck-oth"><small><b>Other projects</b></small>${oth.map(y=>`<small>${e(y.project||"project not on record")} · ${e(dd(y))}</small>`+line(y)).join("")}</div>`:"";
if(!x)return `<section class="eckbox eck-saved" aria-label="Your Quick check"><div class="eck-hd"><b>Your Quick check</b><small>not answered for this project</small></div>${others}</section>`;
return `<section class="eckbox eck-saved" aria-label="Your Quick check"><div class="eck-hd"><b>Your Quick check</b><small>saved ${e(when)}${r.my&&!r.lock?" · slot opened":r.lock||engagedCard(r)?" · the slot opens at the next update":""}</small> <button type="button" class="callb" id="eckedit" data-k="${e(k)}">Edit</button></div>`+line(x)+hist+others+`</section>`}
function eckSection(r){if(!needsCheck(r))return eckSaved(r);const k=ckey(r),d=EDR[k]=eckDefaults(EDR[k]||{});
const stage=r.stage_name||String(r.stage_short||"").split(" · ")[0]||"",res=loanResult(r,d.financing),lots=String(r.lots||"");
const op=(v,t,sel)=>`<option value="${e(v)}"${sel?" selected":""}>${e(t)}</option>`;
const sel=(f,lab,opts)=>`<label class="eck-s"><span>${e(lab)}</span><select class="eck-in" data-k="${e(k)}" data-f="${f}">${opts}</select></label>`;
const stv=d.stage_ok==="Right"?"__right":d.stage_ok==="Fix"?d.stage_fix:d.stage_ok||"";
return `<section class="eckbox" aria-label="Quick check"><div class="eck-hd"><b>Quick check</b><small>${e(r.builder)} ${engagedNow(r)?"is Engaged in HubSpot":"connected on your call"}. Change only what you discussed, then Save to unlock a slot.</small></div>`
+(ECAN===false?`<div class="eck-err" role="alert">Your answers can't save from this view. Tell Ryan.</div>`:"")
+`<div class="eck-line">`
+sel("project_ok","Project",op("","Pick",!d.project_ok)+["Right","Not theirs","Not asked"].map(x=>op(x,x==="Right"?"Theirs, right":x,d.project_ok===x)).join(""))
+sel("lots_ok","Lots",op("","Pick",!d.lots_ok)+op("Right",(lots||"?")+" is right",d.lots_ok==="Right")+op("Fix","Fix the count",d.lots_ok==="Fix")+op("Not asked","Not asked",d.lots_ok==="Not asked"))
+(d.lots_ok==="Fix"?`<input class="eck-in eck-n" type="number" min="0" inputmode="numeric" data-k="${e(k)}" data-f="lots_fix" value="${e(d.lots_fix||"")}" placeholder="lots" aria-label="Right lot count">`:"")
+sel("stage","Stage",op("","Pick",!stv)+op("__right",(stage||"?")+" is right",stv==="__right")+STAGES.filter(x=>x!==stage).map(x=>op(x,"Fix: "+x,stv===x)).join("")+op("Not asked","Not asked",stv==="Not asked"))
+sel("financing","Financing lined up?",op("","Pick",!d.financing)+FIN.map(x=>op(x,x,d.financing===x)).join(""))
+(KINDQ.has(d.financing)?sel("loan_kind","Kind",op("","Pick",!d.loan_kind)+KINDS.map(x=>op(x,x,d.loan_kind===x)).join("")):"")
+`</div><div class="eck-ft">Our loan check: <b>${e(ourLoan(r))}</b>${res?` · <span class="eck-res${/missed|may not|in place/.test(res)?" off":" ok"}">your answer: ${e(res)}</span>`:""}</div>`
+(EERR[k]?`<div class="eck-err" role="alert">Not saved. Your answers are kept on this device. Press Save again, or tell Ryan. <small class="k-muted">(code: ${e(EERR[k])})</small></div>`:"")+`</section>`}
function eckSync(){const b=document.getElementById("ecksave"),r=D[cur];if(!b||!r)return;const ok=edone(eckDefaults(EDR[ckey(r)]=EDR[ckey(r)]||{}))&&ECAN!==false;b.disabled=!ok;b.title=ok?"Save and unlock a slot":"Answer every row to unlock a slot";
const h=0}
function eckDecorate(){const r=D[cur],m=document.getElementById("mark");if(!m||!needsCheck(r))return;
m.outerHTML=`<button class="k-btn k-sm k-primary" id="ecksave" disabled>Save to unlock a slot</button>`;
const n=document.getElementById("next");if(n)n.classList.remove("k-primary");
document.getElementById("ecksave").onclick=ev=>eckSave(r,ev.currentTarget);eckSync()}
function coin(from){try{const meter=document.querySelector("#sum .rs-dots");if(!from||!meter)return;const a=from.getBoundingClientRect(),dots=meter.querySelectorAll(".rs-d.in"),tg=(dots[dots.length-1]||meter).getBoundingClientRect();
const c=document.createElement("div");c.className="eck-coin";c.setAttribute("aria-hidden","true");c.innerHTML="<b><i>+1</i></b>";(document.querySelector(".ws")||document.body).appendChild(c);
const x0=a.left+a.width/2-20,y0=a.top-20,x1=tg.left+tg.width/2-20,y1=tg.top+tg.height/2-20;c.style.left=x0+"px";c.style.top=y0+"px";
const an=c.animate([{transform:"translate(0,0) scale(1)"},{transform:`translate(${(x1-x0)*0.35}px,${Math.min(-90,(y1-y0)*0.5-90)}px) scale(1.25)`,offset:.35},{transform:`translate(${x1-x0}px,${y1-y0}px) scale(.4)`}],{duration:1300,easing:"cubic-bezier(.3,.7,.4,1)"});
an.onfinish=()=>{c.remove();const t=document.createElement("div");t.className="eck-plus";t.textContent="+1 slot open";t.style.left=(x1+34)+"px";t.style.top=(y1+30)+"px";(document.querySelector(".ws")||document.body).appendChild(t);setTimeout(()=>t.remove(),1400)};return an}catch(_){}}
async function eckSave(r,btn){const k=ckey(r),d=eckDefaults(EDR[k]||{});if(!edone(d))return;
const doc={kind:"check",builder:r.builder,company_id:String(r.hsid||""),project:r.project||"",site_code:String(r.site_code||""),rep:rep,
project_ok:d.project_ok,lots_ours:String(r.lots||""),lots_ok:d.lots_ok,lots_fix:d.lots_ok==="Fix"?String(d.lots_fix||""):"",
stage_ours:r.stage_name||String(r.stage_short||"").split(" · ")[0]||"",stage_ok:d.stage_ok,stage_fix:d.stage_ok==="Fix"?String(d.stage_fix||""):"",
financing:d.financing,loan_kind:KINDQ.has(d.financing)?d.loan_kind:"",loan_check_ours:ourLoan(r),loan_check_result:loanResult(r,d.financing),by:EUID,at:new Date().toISOString()};
const fail=c=>{EERR[k]=String(c||"unavailable");edKeep();btn.textContent="Save again";draw()};
if(!EDB)return fail("no shared store in this view");
btn.disabled=true;btn.textContent="Saving…";
try{const ref=EDB.collection("engage_checks").doc(rkey("chk_"+eckey(r)+"_"+pnorm(r.project)));
/* keep every earlier answer for this project: the saved one (also an old company-level doc) goes into history */
const prev=ECKPREV[k]||null;const strip=y=>{const z=Object.assign({},y);delete z.history;return z};
doc.history=prev?[strip(prev)].concat(prev.history||[]).slice(0,25):[];
await ref.set(doc);
const s=await ref.get(),x=s&&s.exists?s.data():null;
if(!x||(s.metadata&&s.metadata.fromCache)||x.at!==doc.at||x.financing!==doc.financing)return fail("not confirmed");
if(d.project_ok==="Not theirs"){const nt={kind:"not_theirs",builder:r.builder,company_id:String(r.hsid||""),project:r.project||"",site_code:String(r.site_code||""),rep:rep,by:EUID,at:doc.at};
await EDB.collection("engage_checks").doc(rkey("nt_"+k+"_"+(nt.site_code||nt.project))).set(nt)}}
catch(err){return fail(err&&err.code)}
delete EERR[k];delete EDR[k];edKeep();
/* v2 (Ryan, 2026-12-11): the Quick check's answers also go onto today's logged HubSpot call, in its notes */
{const lc=(CALLS[eckey(r)]||[])[0];if(lc&&lc.hs_call_id&&isToday(lc.at))cbAddNote(r,`Quick check: project ${doc.project_ok}; lots ${doc.lots_fix||doc.lots_ok}; stage ${doc.stage_fix||doc.stage_ok}; financing ${doc.financing}${doc.loan_kind?" ("+doc.loan_kind+")":""}`).catch(()=>{})}
const an=coin(btn);const fin=()=>{ECK[doc.project_ok==="Not theirs"?eckey(r)+"|*":k]=doc;delete ECKPREV[k];ECKPOP[rep]=1;draw();setTimeout(()=>{ECKPOP[rep]=0;summary()},1200)};if(an)an.finished.then(fin,fin);else fin()}
document.addEventListener("click",ev=>{const b=ev.target.closest(".eckbox .eckb");if(!b)return;ev.stopPropagation();const k=b.dataset.k,d=EDR[k]=EDR[k]||{};
d[b.dataset.q]=b.dataset.v;if(b.dataset.q==="financing"&&!KINDQ.has(b.dataset.v))delete d.loan_kind;draw()},true);
document.addEventListener("input",ev=>{const t=ev.target.closest&&ev.target.closest(".eckbox .eck-in");if(!t)return;(EDR[t.dataset.k]=EDR[t.dataset.k]||{})[t.dataset.f]=t.value;edKeep();eckSync()},true);
document.addEventListener("change",ev=>{const t=ev.target.closest&&ev.target.closest(".eckbox select.eck-in");if(!t)return;const d=EDR[t.dataset.k]=EDR[t.dataset.k]||{},f=t.dataset.f,v=t.value;
if(f==="stage"){delete d.stage_fix;d.stage_ok=v==="__right"?"Right":v==="Not asked"?"Not asked":v?"Fix":"";if(d.stage_ok==="Fix")d.stage_fix=v}
else{d[f]=v;if(f==="financing"&&!KINDQ.has(v))delete d.loan_kind}edKeep();draw()},true);
(async()=>{try{const c=window.claude;const db=c&&c.use?await c.use("db"):null;if(!db)return;try{const u=c.use?await c.use("user"):null;EUID=u?String((await u.me()).id||""):"";if(u&&u.can){ECAN=await u.can("data.write");if(ECAN===false)draw()}}catch(_){}
db.collection("engage_checks").onSnapshot(sn=>{EDB=db;const n={},c={};(sn.docs||[]).forEach(d=>{const x=d.data?d.data():d;if(!x)return;const ck=String(x.company_id||x.builder||"");
if(x.kind==="bad_lead"){const bk=ck+"|"+pnorm(x.project);if(!BAD[bk]||String(x.at)>String(BAD[bk].at))BAD[bk]=x}else if(x.kind==="call"){if(x.rep===rep)(c[ck]=c[ck]||[]).push(x)}else if((x.kind||"check")==="check"&&(x.financing||x.q1||x.q2)){const pk=ck+"|"+(x.project_ok==="Not theirs"?"*":pnorm(x.project));if(!n[pk]||String(x.at)>String(n[pk].at))n[pk]=x}});
Object.values(c).forEach(a=>a.sort((p,q)=>String(q.at).localeCompare(String(p.at))));ECK=Object.assign(n,ECK);CALLS=Object.assign(c,CALLS);draw()},()=>{})}catch(_){}})();

/* Ryan, 2026-12-10 (Outreach Alignment): the rep marks each PHONE call's outcome at the moment of the call ("only need
   this for phone calls as HubSpot will automatically track the replies").
   v2, Ryan 2026-12-11 ("this must connect to HubSpot - also needs a section to write notes on the call ... The company must
   be correctly connected"; then the v2 plan, "yes"): ONE TAP LOGS THE CALL IN HUBSPOT, as the rep (the rep's own HubSpot
   login through the page's connector; no agent writes). Order, so nothing is lost or doubled:
   (1) a receipt in engage_checks (kind "call", keyed call_<rep>_<company>_<tap>; a double-tap within 10 s reuses the tap);
   (2) HubSpot is asked first whether a call titled "Call: <outcome> (app <tap>)" exists; only if not, one Call is created,
       Outbound, with the outcome, on the card's HubSpot company and the company's own contact;
   (3) the call is read back by that title and its id saved on the receipt ("In HubSpot ✓").
   Logging is refused, never guessed, when the card has no HubSpot company, or the viewer is not the rep whose list it is.
   Notes (typed or dictated) and the Quick check's answers are added to the same call's notes; phone numbers and emails
   are removed from notes (they live on the contact record). */
const COUT=["Connected","Voicemail","Gatekeeper","No answer","Not interested","Callback"];
/* HubSpot call outcomes (reference/hubspot.md): Not interested and Callback were real conversations, so Connected;
   Gatekeeper is the closest standard outcome, Left live message, until Ron adds a Gatekeeper outcome */
const CDISP={"Connected":"f240bbac-87c9-4f6e-bf70-924b57d47db7","Not interested":"f240bbac-87c9-4f6e-bf70-924b57d47db7","Callback":"f240bbac-87c9-4f6e-bf70-924b57d47db7",
"Voicemail":"b2cf5968-551e-4856-9783-52b3da59a7d0","No answer":"73a0d17f-1163-4015-bdd5-ec830791da20","Gatekeeper":"a4c4c377-d246-4b32-a13b-75a56a4cd0ff"};
const TALKED=new Set(["Connected","Not interested","Callback"]);
function rkey(s){return String(s).replace(/[^A-Za-z0-9_-]/g,"_").slice(0,120)||"x"}
const ago=iso=>{try{return new Date(iso).toLocaleDateString(undefined,{month:"short",day:"numeric"})}catch(_){return ""}};
const hm=iso=>{try{return new Date(iso).toLocaleTimeString([],{hour:"numeric",minute:"2-digit"})}catch(_){return ""}};
const isToday=iso=>{try{return dayKey(Date.parse(iso))===dayKey(Date.now())}catch(_){return false}};
const scrub=s=>String(s||"").replace(/[\w.+-]+@[\w-]+(\.[\w-]+)+/g,"[email removed]").replace(/\+?\d[\d\s().-]{8,}\d/g,"[number removed]").trim();
const hx=s=>String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
const ctitle=d=>`Call: ${d.outcome} (app ${d.tap})`;
let CNOTE={},CBUSY={},CONF={},DICT=null,DICTK="";
const callRef=(k,tap)=>EDB.collection("engage_checks").doc(rkey("call_"+rep+"_"+k+"_"+tap));
const callNoteBody=(r,d)=>[`Outcome: ${d.outcome}${d.callback?" · callback "+d.callback:""}`,d.contact&&d.outcome!=="Voicemail"&&d.outcome!=="No answer"?`Spoke with: ${d.contact}${d.contact_id==="admin"?" (front desk)":""}`:"",
`Project: ${r.project||"not on record"}`,d.note?`Notes:\n${d.note}`:"","Logged from the Call Sheets tab"].filter(Boolean).map(x=>hx(x).replace(/\n/g,"<br>")).join("<br>");
const HSWHY={"not linked":"Not linked to a HubSpot company, so saved here only. Tell Ryan.","other list":"Saved here only: HubSpot logging runs from the rep's own login.",
"no hubspot":"Saved here only: HubSpot is not available in this view."};
function cbStatus(r,d){if(!d)return "";const n=nextTxt(r);const nx=n&&n.t?` <span class="nx">· Next: ${e(n.t)}</span>`:"";
const s=d.hs_status||"";
if(s==="logged")return `<span class="ok">In HubSpot ✓</span> ${e(d.outcome)}${d.undone?" (undone)":""}${d.callback?" → "+e(d.callback):""} · ${e(isToday(d.at)?hm(d.at):ago(d.at))}${nx}`+(typeof undoBtn==="function"?undoBtn(d):"");
if(s==="sending"||s==="sent")return `<span class="wait">Sending to HubSpot…</span> ${e(d.outcome)} · ${e(hm(d.at))}`;
if(HSWHY[s])return `<span class="wait">${e(d.outcome)} · ${e(ago(d.at))}</span> ${e(HSWHY[s])}`;
if(s.startsWith("failed"))return `<span class="eck-err" role="alert">${e(d.outcome)} saved here, not in HubSpot (${e(s.slice(7)||"error")}). </span> <button type="button" class="callb" id="cbretry">Retry HubSpot</button>`;
return `Last: ${e(d.outcome)}${d.callback?" → "+e(d.callback):""} · ${e(ago(d.at))}${nx}`}
/* Ben, noon call panel: a mistaken "Not interested" can be undone the same day (the HubSpot call stays as a record) */
/* Systems engineer, Dec 11: a mis-tapped Connected or Callback can be undone too. The app never edits HubSpot: the receipt
   is marked undone (the Rough count skips it) and the rep fixes the call's outcome in HubSpot with the link shown */
const UNDOABLE=["Not interested","Connected","Callback"];
const hsCallUrl=d=>/^\d+$/.test(String(d&&d.hs_call_id||""))?"https://app.hubspot.com/contacts/20687613/record/0-48/"+d.hs_call_id:"";
const undoBtn=d=>{if(!d)return "";const u=hsCallUrl(d);
if(d.undone)return d.outcome!=="Not interested"&&u?` <a class="maplink" href="${u}" target="_blank" rel="noopener">Change the outcome in HubSpot</a> <small>or the builder still leaves at the next update</small>`:"";
return UNDOABLE.includes(d.outcome)&&isToday(d.at)?` <button type="button" class="callb" id="cbundo">Undo "${e(d.outcome)}"</button>`:""};
/* v3, Ryan 2026-12-11: "Allow the rep to first choose the type of call result, and add notes at the same time, then
   'PUSH Call Log' to HubSpot". Pick a result (it only selects), type or dictate notes, then one PUSH sends both in a
   single HubSpot call; the form clears for the next call. A failed push keeps the receipt and offers Retry (same call
   id, so HubSpot is searched first and never gets the call twice). */
let CSEL={},COPEN={},CCON={};
/* Ryan, 2026-12-11: "the rep needs to be able to choose who they spoke to (Choose Contact) or add 'Admin' as another
   choice". The choices are the company's own contacts in HubSpot (read as the rep when the section opens), any contact
   on the card not yet in HubSpot (name only), and Admin (front desk). The call is linked to a HubSpot contact only when
   the rep picked one with a HubSpot id. */
async function cbLoadCon(r,k){if(CCON[k]!==undefined||!mcpNS||!/^\d+$/.test(String(r.hsid||"")))return;CCON[k]=null;
try{const p=(await mcpNS.callTool("HubSpot","search_crm_objects",{objectType:"CONTACT",filterGroups:[{associatedWith:[{objectType:"companies",operator:"EQUAL",objectIdValues:[Number(r.hsid)]}]}],
properties:["firstname","lastname","jobtitle"],limit:20,chatInsights:{userIntent:"List the contacts on the builder company the rep is calling",satisfaction:"NEUTRAL"}},{cache:{staleTime:300000,gcTime:600000}})).payload;
CCON[k]=(p&&Array.isArray(p.results)?p.results:[]).map(x=>{const q=x.properties||{};return {id:String(x.id),name:String(x.displayName||[q.firstname,q.lastname].filter(Boolean).join(" ")||"Contact "+x.id),title:q.jobtitle||""}})}
catch(_){CCON[k]=[]}draw()}
function cbWho(r,k){const hs=CCON[k]||[],seen=new Set(hs.map(x=>x.name.toLowerCase().trim()));
const card=(r.contacts||[]).filter(c=>c.name&&!seen.has(String(c.name).toLowerCase().trim())).map(c=>({id:"",name:String(c.name),title:c.title||""}));
return hs.concat(card).concat([{id:"admin",name:"Admin",title:"front desk"}]).map(x=>Object.assign({key:x.id==="admin"?"admin":x.id?"h"+x.id:"n:"+x.name},x))}
const cbReady=k=>{const s=CSEL[k]||{},p=CPEND[k]||{};return !!(s.o&&(s.o!=="Callback"||s.cb)&&!p.busy&&!CBUSY[k]&&ECAN!==false)};
function callBar(r){if(!r)return "";const k=eckey(r),last=(CALLS[k]||[])[0],p=CPEND[k]||{},s=CSEL[k]||{},busy=!!(p.busy||CBUSY[k]);
const ct=((r.contacts||[])[0]||{}).name||"";
if(last&&(last.hs_status==="sent"||last.hs_status==="sending")&&!CBUSY[k]&&!CONF[last.tap])setTimeout(()=>cbConfirm(r,last),0);
const open=!!COPEN[k],hint=s.o?(s.o==="Callback"&&!s.cb?"Pick the callback date":"Sends the result and notes to HubSpot"):"Pick a call result first";
/* Ryan, 2026-12-11: "move the 'Push Call Log' button on the right side of the header ... start with this section collapsed under 'Log a call'" */
return `<section class="callbar${open?" open":""}" role="group" aria-label="Log a phone call"><div class="cb-hd"><button type="button" class="cb-tog" id="cbtog" data-k="${e(k)}" aria-expanded="${open}"><span class="cb-chev" aria-hidden="true">${open?"▾":"▸"}</span><b>Log a call</b></button><small>${r.hsid?"to HubSpot as you"+(ct?" · "+e(ct):""):"not linked to a HubSpot company"}</small>${open?`<button type="button" id="cbpush" class="cb-pushb" data-k="${e(k)}" title="${e(hint)}" ${cbReady(k)?"":"disabled"}>${busy?"Pushing…":"PUSH Call Log"}</button>`:""}</div>`
+(open?`<div class="cb-step">1 · Call result</div><div class="cb-grid">`+COUT.map(o=>`<button type="button" class="callb" data-k="${e(k)}" data-o="${e(o)}" aria-pressed="${s.o===o}" ${ECAN===false||busy?"disabled":""}>${e(o)}</button>`).join("")+`</div>`
+(()=>{if(open)setTimeout(()=>cbLoadCon(r,k),0);const W=cbWho(r,k);if(!s.who){const top=String(ct).toLowerCase().trim(),d0=W.find(x=>top&&x.name.toLowerCase().trim()===top)||W.find(x=>x.id&&x.id!=="admin");if(d0)s.who=d0.key;CSEL[k]=s}
return `<div class="cb-step">2 · Who you spoke to</div><div class="cb-who">`+W.map(x=>`<button type="button" class="cbw" data-k="${e(k)}" data-w="${e(x.key)}" aria-pressed="${s.who===x.key}" ${busy?"disabled":""} title="${e(x.title||"")}${x.id&&x.id!=="admin"?" · in HubSpot":x.id?"":" · not in HubSpot yet"}">${e(x.name)}</button>`).join("")+(CCON[k]===null?`<span class="k-muted">checking HubSpot…</span>`:"")+`</div>`})()
+(s.o==="Callback"?`<div class="cb-cb"><label>Callback date <input type="date" class="callcb" data-k="${e(k)}" value="${e(s.cb||"")}" ${busy?"disabled":""}></label></div>`:"")
+`<div class="cb-step">3 · Notes <small>optional · no phone numbers or emails</small></div><div class="cb-note"><textarea id="cbn" data-k="${e(k)}" placeholder="Who you spoke with, the project, stage, financing, next step" aria-label="Call notes" ${busy?"disabled":""}>${e(CNOTE[k]||"")}</textarea>${DICT?`<div class="cb-act"><button type="button" class="mic" id="cbmic" data-k="${e(k)}" aria-pressed="${DICTK===k}" ${busy?"disabled":""}>${DICTK===k?"Stop":"🎤 Speak"}</button></div>`:""}</div>`
+`<div class="cb-hint k-muted">${e(hint)}</div>`:"")
+`<div class="cb-st" aria-live="polite">${p.err?`<span class="eck-err" role="alert">Not saved (${e(p.err)}). Press PUSH again, or tell Ryan.</span>`:busy?`<span class="wait">Pushing to HubSpot…</span>`:last?cbStatus(r,last):""}</div>`
+(last&&isToday(last.at)&&last.note?`<div class="cb-notes">${e(last.note)}</div>`:"")
+`</section>`}
async function hsFindCall(d){const p=(await mcpNS.callTool("HubSpot","search_crm_objects",{objectType:"CALL",filterGroups:[{filters:[{propertyName:"hs_call_title",operator:"EQ",value:ctitle(d)}]}],
properties:["hs_call_title"],limit:1,chatInsights:{userIntent:"Confirm a phone call the rep just logged from the call sheet",satisfaction:"NEUTRAL"}},{cache:false})).payload;
const x=p&&Array.isArray(p.results)?p.results[0]:null;return x&&x.id?String(x.id):""}
async function hsContact(r){const want=String(((r.contacts||[])[0]||{}).name||"").toLowerCase().trim();
const p=(await mcpNS.callTool("HubSpot","search_crm_objects",{objectType:"CONTACT",filterGroups:[{associatedWith:[{objectType:"companies",operator:"EQUAL",objectIdValues:[Number(r.hsid)]}]}],
properties:["firstname","lastname"],limit:20,chatInsights:{userIntent:"Find the contact on the builder company the rep just called",satisfaction:"NEUTRAL"}},{cache:false})).payload;
const rows=p&&Array.isArray(p.results)?p.results:[];if(!rows.length)return null;
const nm=x=>String(x.displayName||[((x.properties||{}).firstname||""),((x.properties||{}).lastname||"")].join(" ")).toLowerCase().trim();
const hit=rows.find(x=>want&&nm(x)===want)||(rows.length===1?rows[0]:null);return hit?{id:String(hit.id),name:hit.displayName||nm(hit)}:null}
const hsErr=err=>{const c=err&&err.code;return DENY[c]||(c==="tool_error"?"HubSpot refused it":c)||"no answer"};
async function cbMark(r,d,patch){Object.assign(d,patch);const k=eckey(r);CALLS[k]=[d].concat((CALLS[k]||[]).filter(x=>x.tap!==d.tap));draw();
try{if(EDB)await callRef(k,d.tap).set(d)}catch(_){}}
async function hsLog(r,d){const k=eckey(r);
if(!/^\d+$/.test(String(r.hsid||"")))return cbMark(r,d,{hs_status:"not linked"});
if(!viewer||viewer!==rep)return cbMark(r,d,{hs_status:"other list"});
if(!mcpNS)return cbMark(r,d,{hs_status:"no hubspot"});
CBUSY[k]=1;await cbMark(r,d,{hs_status:"sending"});
try{let id=await hsFindCall(d);
if(!id){const c=d.contact_id&&d.contact_id!=="admin"?{id:d.contact_id,name:d.contact}:(d.contact?null:await hsContact(r).catch(()=>null));if(c)d.contact=c.name;
const assoc=[{targetObjectId:Number(r.hsid),targetObjectType:"COMPANY"}].concat(c?[{targetObjectId:Number(c.id),targetObjectType:"CONTACT"}]:[]);
await mcpNS.callTool("HubSpot","manage_crm_objects",{confirmationStatus:"CONFIRMED",createRequest:{objects:[{objectType:"CALL",associations:assoc,properties:{
hs_timestamp:d.at,hs_call_direction:"OUTBOUND",hs_call_status:"COMPLETED",hs_call_disposition:CDISP[d.outcome],hs_call_title:ctitle(d),hs_call_body:callNoteBody(r,d)}}]}},{cache:false});
for(const w of [800,1600,3200]){id=await hsFindCall(d);if(id)break;await new Promise(f=>setTimeout(f,w))}}
await cbMark(r,d,id?{hs_status:"logged",hs_call_id:id}:{hs_status:"sent"});
if(id&&mcpNS)mcpNS.invalidate("HubSpot","search_crm_objects").catch(()=>{})}
catch(err){await cbMark(r,d,{hs_status:"failed "+hsErr(err)})}
finally{delete CBUSY[k];draw()}}
async function cbConfirm(r,d){CONF[d.tap]=1;if(!mcpNS)return;try{const id=await hsFindCall(d);if(id)await cbMark(r,d,{hs_status:"logged",hs_call_id:id})}catch(_){}}
/* notes and Quick check answers go onto the same HubSpot call (its notes are rebuilt from the receipt, so a retry never doubles) */
async function cbAddNote(r,text){const k=eckey(r),d=(CALLS[k]||[])[0];text=scrub(text);if(!d||!d.hs_call_id||!text||!mcpNS)return false;
CBUSY[k]=1;draw();const prev=d.note||"";const next=(prev?prev+"\n":"")+`${hm(new Date().toISOString())} ${text}`;
try{await mcpNS.callTool("HubSpot","manage_crm_objects",{confirmationStatus:"CONFIRMED",updateRequest:{objects:[{objectType:"CALL",objectId:Number(d.hs_call_id),properties:{hs_call_body:callNoteBody(r,Object.assign({},d,{note:next}))}}]}},{cache:false});
await cbMark(r,d,{note:next});return true}
catch(err){await cbMark(r,d,{hs_status:"logged"});alert("Notes not added to HubSpot ("+hsErr(err)+"). Your text is kept here; try again.");return false}
finally{delete CBUSY[k];draw()}}
async function callSave(r){const k=eckey(r),s=CSEL[k]||{};if(!cbReady(k))return;const o=s.o,cb=o==="Callback"?String(s.cb||""):"";
const now=Date.now(),tap=now.toString(36)+Math.random().toString(36).slice(2,6),note=scrub(CNOTE[k]||"");
const doc={kind:"call",builder:r.builder,company_id:String(r.hsid||""),project:r.project||"",rep:rep,outcome:o,callback:cb,tap,by:EUID,at:new Date(now).toISOString()};
if(note)doc.note=note;
{const w=cbWho(r,k).find(x=>x.key===s.who);if(w){doc.contact=w.name;doc.contact_id=w.id}}
CPEND[k]={busy:1};draw();
try{if(!EDB)throw{code:"no shared store in this view"};const ref=callRef(k,tap);await ref.set(doc);
const x0=await ref.get(),x=x0&&x0.exists?x0.data():null;if(!x||(x0.metadata&&x0.metadata.fromCache)||x.tap!==tap||x.outcome!==o)throw{code:"not confirmed"}}
catch(err){CPEND[k]={err:String((err&&err.code)||"unavailable")};draw();return}
CALLS[k]=[doc].concat((CALLS[k]||[]).filter(x=>x.tap!==tap));delete CPEND[k];delete CSEL[k];CNOTE[k]="";draw();
if(!r.my&&(o==="Connected"||o==="Callback"))toast("Moved to My Engaged Builders · answer the Quick check · confirms at the next update");
else if(!r.my&&o==="Not interested")toast("Leaving the Rough at the next update · Undo on the card if that was a mistake");
await hsLog(r,doc)}
document.addEventListener("click",ev=>{const b=ev.target.closest(".callbar .callb");if(!b||b.disabled)return;ev.stopPropagation();const k=b.dataset.k,o=b.dataset.o,s=CSEL[k]||{};
CSEL[k]={o,cb:o==="Callback"?s.cb||"":"",who:s.who};delete CPEND[k];draw()},true);
document.addEventListener("click",ev=>{const b=ev.target.closest(".callbar .cbw");if(!b||b.disabled)return;ev.stopPropagation();const k=b.dataset.k;(CSEL[k]=CSEL[k]||{}).who=b.dataset.w;draw()},true);
document.addEventListener("click",async ev=>{const b=ev.target.closest&&ev.target.closest("#cbpush");if(!b||b.disabled)return;ev.stopPropagation();const r=D[cur];if(!r)return;
b.disabled=true;if(DICT&&DICTK){try{await DICT.stop()}catch(_){}}callSave(r)},true);
document.addEventListener("click",ev=>{const b=ev.target.closest&&ev.target.closest("#cbtog");if(!b)return;ev.stopPropagation();const k=b.dataset.k;COPEN[k]=!COPEN[k];draw()},true);
/* Bad lead (Ryan, 2026-12-18): the rep sends a builder back to Ryan with one reason. Saved as kind "bad_lead" in
   engage_checks (scripts/rep_inputs.py). Ryan's "a": the next morning run takes it out of the rep's Rough and the slot
   refills (scripts/bad_leads.py); Ryan reviews it on the GTM tab. Undo marks the row undone; nothing is deleted. Nothing goes to HubSpot. */
/* Ryan, 2026-12-21: a builder passed without proof it builds homes says so above the Call button, with the one thing to do
   (build_check; no card data, nothing shown) */
function buildNote(r){const b=r&&r.build_check;if(!b)return "";
return `<div class="k-hl" role="note" style="margin:0 0 12px;border-left:4px solid var(--k-warn);background:var(--k-warn-soft)"><div><b>Confirm they build homes.</b> ${e(b.missing)} ${e(b.records)} Not a builder? Press "Bad lead", then "Not a builder".</div></div>`}
/* Mike, 2026-12-21 (Baker Residential): a builder dealt to you again within 14 days of leaving restarts the Loop at 0;
   this line names your attempts from the time before, so the card never looks like nothing was done */
function priorNote(r){const p=r&&r.prior;if(!p||!(p.attempts||[]).length)return "";
const a=p.attempts.map(x=>`${sd(x.date)} ${x.kind}${x.outcome?" ("+x.outcome.toLowerCase()+")":""}`).join(" · ");
return `<div class="k-hl" role="note" style="margin:0 0 12px"><div><b>Back in your list since ${e(sd(r.entered))}.</b> Your attempts the time before (${e(sd(p.entered))} to ${e(sd(p.left_on))}): ${e(a)}. The Loop restarted on ${e(sd(r.entered))}; the suggested email continues from these.</div></div>`}
let BAD={},BOPEN={},BSEL={},BNOTE={},BERR={},SBOPEN={};
document.addEventListener("click",ev=>{const b=ev.target.closest&&ev.target.closest("#sbtog");if(!b)return;ev.stopPropagation();SBOPEN[rep]=!SBOPEN[rep];draw()},true);
/* after a send, the card is gone from the list: open the next builder still on it */
function badNext(){const ok=i=>D[i]&&!bcur(D[i]);for(let j=cur+1;j<D.length;j++)if(ok(j)){cur=j;return}for(let j=0;j<D.length;j++)if(ok(j)){cur=j;return}}
const BADR=["Too late","No address","No date","No contact","Wrong company","Not a builder","Too large","Other"];
const bkey=r=>eckey(r)+"|"+pnorm(r.project);
const bcur=r=>{const x=BAD[bkey(r)];return x&&!x.undone?x:null};
function badBtn(r){if(!r)return "";const x=bcur(r),k=bkey(r);
return `<button type="button" class="badb" id="badtog" data-k="${e(k)}" aria-pressed="${!!x}" aria-expanded="${!!BOPEN[k]}">${x?"Bad lead · sent":"Bad lead"}</button>`}
function badBox(r){if(!r)return "";const k=bkey(r);if(!BOPEN[k])return "";const x=bcur(r);
if(x)return `<section class="badbox" role="group" aria-label="Bad lead"><div class="bq">Sent to Ryan ${e(String(x.at).slice(0,10))}: ${e(x.reason)}</div>${x.note?`<div>${e(x.note)}</div>`:""}<div class="bad-act" style="margin-top:8px"><button type="button" class="callb" id="badundo" data-k="${e(k)}">Undo</button><button type="button" class="callb" id="badclose" data-k="${e(k)}">Close</button><span class="bad-st err" aria-live="polite">${e(BERR[k]||"")}</span></div></section>`;
const s=BSEL[k]||"";
return `<section class="badbox" role="group" aria-label="Bad lead"><div class="bq">Why is this a bad lead?</div><p class="k-muted" style="margin:0 0 8px">It leaves your list now (Undo under "Sent back as Bad lead"); the slot refills at the next morning update. Ryan reviews it.</p><div class="bad-grid">${BADR.map(o=>`<button type="button" class="callb badr" data-k="${e(k)}" data-o="${e(o)}" aria-pressed="${s===o}">${e(o)}</button>`).join("")}</div>`
+`<textarea id="badnote" data-k="${e(k)}" placeholder="Optional: what you saw (no phone numbers or emails)" aria-label="Bad lead note">${e(BNOTE[k]||"")}</textarea>`
+`<div class="bad-act"><button type="button" class="callb" id="badsend" data-k="${e(k)}" ${s&&ECAN!==false?"":"disabled"}>Send to Ryan</button><button type="button" class="callb" id="badclose" data-k="${e(k)}">Cancel</button><span class="bad-st err" aria-live="polite">${e(BERR[k]||"")}</span></div></section>`}
async function badSave(r,patch){const k=bkey(r);BERR[k]="";
const doc=Object.assign({kind:"bad_lead",builder:String(r.builder||""),company_id:String(r.hsid||r.company_id||""),project:String(r.project||""),site_code:String((r.key||"").split("|")[0]||""),rep,by:EUID||"",at:new Date().toISOString()},patch);
if(!doc.company_id)delete doc.company_id;if(!doc.site_code)delete doc.site_code;
try{if(!EDB)throw{code:"no shared store in this view"};await EDB.collection("engage_checks").doc(rkey("bad_"+rep+"_"+eckey(r)+"_"+pnorm(r.project))).set(doc);BAD[k]=doc;return true}
catch(err){BERR[k]="Not saved ("+((err&&err.code)||"no answer")+"). Try again, or tell Ryan.";return false}}
document.addEventListener("click",ev=>{const b=ev.target.closest&&ev.target.closest("#badtog");if(!b)return;ev.stopPropagation();const k=b.dataset.k;BOPEN[k]=!BOPEN[k];draw()},true);
document.addEventListener("click",ev=>{const b=ev.target.closest&&ev.target.closest(".badbox .badr");if(!b)return;ev.stopPropagation();BSEL[b.dataset.k]=b.dataset.o;draw()},true);
document.addEventListener("input",ev=>{const t=ev.target;if(t&&t.id==="badnote")BNOTE[t.dataset.k]=t.value},true);
document.addEventListener("click",ev=>{const b=ev.target.closest&&ev.target.closest("#badclose");if(!b)return;ev.stopPropagation();BOPEN[b.dataset.k]=false;draw()},true);
document.addEventListener("click",async ev=>{const b=ev.target.closest&&ev.target.closest("#badsend");if(!b||b.disabled)return;ev.stopPropagation();const r=D[cur];if(!r)return;const k=bkey(r);b.disabled=true;
if(await badSave(r,{reason:BSEL[k],note:scrub(BNOTE[k]||"")})){delete BSEL[k];delete BNOTE[k];BOPEN[k]=false;badNext()}draw()},true);
document.addEventListener("click",async ev=>{const b=ev.target.closest&&ev.target.closest("#badundo");if(!b)return;ev.stopPropagation();const r=D[cur],x=r&&bcur(r);if(!x)return;b.disabled=true;
if(await badSave(r,{reason:x.reason,note:x.note||"",undone:true}))BOPEN[bkey(r)]=false;draw()},true);
/* Suggested email (scripts/email_drafts.py), Ryan 2026-12-18: three choices, A) Detailed, B) Concise, C) Warm, toggled top
   right; subject and body editable. Edits live only until the rep switches choice; "Copy email" keeps them for that choice
   (this browser, this builder, this email step). Nothing is sent from this page. Opens collapsed, like "Log a call". */
let DOPEN={},DCH={},DLIVE={},DFOC=null,DSAVED={};
try{DSAVED=JSON.parse(localStorage.getItem("cs-drafts")||"{}")||{}}catch(_){DSAVED={}}
const DCHS=[["A","Detailed"],["B","Concise"],["C","Warm"]];
const dsk=(k,d,c)=>k+"|"+d.kind+"|"+c;
function dcur(r){const d=r.draft,k=eckey(r),cs=d.choices||{A:{subject:d.subject,body:d.body}};
let c=DCH[k];if(!cs[c])c=DCH[k]=["A","B","C"].find(x=>cs[x]);const o=cs[c],sv=DSAVED[dsk(k,d,c)],lv=DLIVE[k];
const v=lv&&lv.c===c?lv:sv||o;return {k,d,cs,c,o,subject:v.subject,body:v.body,edited:!!(lv&&lv.c===c&&(lv.subject!==(sv||o).subject||lv.body!==(sv||o).body)),saved:!!sv}}
function draftBox(r){const d=r&&r.draft;if(!d||!(d.body||(d.choices&&Object.keys(d.choices).length)))return "";const k=eckey(r),open=!!DOPEN[k];
const x=open?dcur(r):null;
if(open&&DFOC&&DFOC.k===k){const f=Object.assign({},DFOC);setTimeout(()=>{const el=document.getElementById(f.id);if(el&&document.activeElement!==el){el.focus();try{el.setSelectionRange(f.s,f.e)}catch(_){}DFOC=f}},0)}
return `<section class="dbox${open?" open":""}" role="group" aria-label="Suggested email"><div class="cb-hd"><div class="db-l"><button type="button" class="cb-tog" id="dtog" data-k="${e(k)}" aria-expanded="${open}"><span class="cb-chev" aria-hidden="true">${open?"▾":"▸"}</span><b>Suggested email</b></button><small>${e(d.label)} · edit, then copy</small></div>`
+(open?`<div class="db-seg" role="group" aria-label="Email style">${DCHS.filter(([c])=>x.cs[c]).map(([c,n])=>`<button type="button" class="db-ch" data-k="${e(k)}" data-c="${c}" aria-pressed="${x.c===c}">${c} · ${n}</button>`).join("")}</div>`:"")+`</div>`
+(open&&d.kind==="e1"?`<div class="db-cc" role="note"><b>CC Ryan</b> on this first email. He follows up the next day.</div>`:"")
+(open?`<label class="db-f" for="dsubj">Subject</label><input type="text" class="db-subj" id="dsubj" data-k="${e(k)}" value="${e(x.subject)}" spellcheck="true">`
+`<label class="db-f" for="dbody">Email</label><textarea class="db-body" id="dbody" data-k="${e(k)}" rows="${Math.max(8,String(x.body).split("\n").length+Math.ceil(String(x.body).length/80))}" spellcheck="true">${e(x.body)}</textarea>`
+`<div class="db-act"><button type="button" class="callb" id="dcopy" data-k="${e(k)}">Copy email</button><span class="db-st" id="dst" aria-live="polite">${x.edited?`<span class="db-ed">Edited: copy to keep your changes</span>`:x.saved?"Your saved version":""}</span></div>`:"")+`</section>`}
document.addEventListener("click",ev=>{const b=ev.target.closest&&ev.target.closest("#dtog");if(!b)return;ev.stopPropagation();const k=b.dataset.k;DOPEN[k]=!DOPEN[k];delete DLIVE[k];draw()},true);
/* switching choice drops unsaved edits: the other choice opens as written, or as last copied */
document.addEventListener("click",ev=>{const b=ev.target.closest&&ev.target.closest(".db-ch");if(!b)return;ev.stopPropagation();const k=b.dataset.k;if(DCH[k]===b.dataset.c)return;DCH[k]=b.dataset.c;delete DLIVE[k];DFOC=null;draw()},true);
document.addEventListener("input",ev=>{const t=ev.target;if(!t||(t.id!=="dsubj"&&t.id!=="dbody"))return;const r=D[cur];if(!r||!r.draft)return;const x=dcur(r);
DLIVE[x.k]={c:x.c,subject:t.id==="dsubj"?t.value:x.subject,body:t.id==="dbody"?t.value:x.body};DFOC={k:x.k,id:t.id,s:t.selectionStart,e:t.selectionEnd};
const st=document.getElementById("dst");if(st)st.innerHTML='<span class="db-ed">Edited: copy to keep your changes</span>'},true);
document.addEventListener("focusin",ev=>{const t=ev.target;if(t&&(t.id==="dsubj"||t.id==="dbody")&&D[cur])DFOC={k:eckey(D[cur]),id:t.id,s:t.selectionStart,e:t.selectionEnd}},true);
document.addEventListener("click",async ev=>{const b=ev.target.closest&&ev.target.closest("#dcopy");if(!b)return;ev.stopPropagation();const r=D[cur];if(!r||!r.draft)return;
const s=document.getElementById("dsubj"),bd=document.getElementById("dbody"),st=document.getElementById("dst");const x=dcur(r);
const subject=s?s.value:x.subject,body=bd?bd.value:x.body,txt="Subject: "+subject+"\n\n"+body;
const sk=dsk(x.k,x.d,x.c);if(subject!==x.o.subject||body!==x.o.body)DSAVED[sk]={subject,body};else delete DSAVED[sk];delete DLIVE[x.k];
try{localStorage.setItem("cs-drafts",JSON.stringify(DSAVED))}catch(_){}
try{await navigator.clipboard.writeText(txt);if(st)st.textContent=DSAVED[sk]?"Copied · your edits are kept for "+x.c:"Copied"}
catch(_){if(bd){bd.focus();bd.select()}if(st)st.textContent="Selected: press Ctrl+C or ⌘C"}},true);
document.addEventListener("click",ev=>{const b=ev.target.closest&&ev.target.closest("#eckedit");if(!b)return;ev.stopPropagation();const k0=b.dataset.k,x=ECK[k0],r0=D[cur];if(!x||!r0)return;const k=ckey(r0);ECKPREV[k]=x;delete ECK[k0];
EDR[k]={project_ok:x.project_ok,lots_ok:x.lots_ok,lots_fix:x.lots_fix,stage_ok:x.stage_ok,stage_fix:x.stage_fix,financing:x.financing,loan_kind:x.loan_kind};delete ECK[k];draw()},true);
document.addEventListener("click",ev=>{const b=ev.target.closest&&ev.target.closest("#cbundo");if(!b)return;ev.stopPropagation();const r=D[cur];if(!r)return;const d=(CALLS[eckey(r)]||[])[0];if(!d)return;
cbMark(r,d,{undone:true});toast(d.outcome==="Not interested"?"Undone: "+r.builder+" stays in the Rough":"Undone here · now change the call's outcome in HubSpot (link on the card)")},true);
let TOASTEL=null;function toast(t){try{let x=TOASTEL&&TOASTEL.isConnected?TOASTEL:document.getElementById("cs-toast");if(!x){x=document.createElement("div");x.id="cs-toast";x.setAttribute("role","status");x.style.cssText="position:fixed;left:50%;bottom:24px;transform:translateX(-50%);background:#101828;color:#fff;padding:10px 16px;border-radius:10px;font:600 14px var(--k-f-body);z-index:50;box-shadow:0 6px 20px rgba(0,0,0,.25)";document.body.appendChild(x)}TOASTEL=x;
x.textContent=t;x.hidden=false;clearTimeout(x._t);x._t=setTimeout(()=>{x.hidden=true},4000)}catch(_){}}
document.addEventListener("click",ev=>{const b=ev.target.closest&&ev.target.closest("#cbretry");if(!b)return;ev.stopPropagation();const r=D[cur];if(!r)return;const d=(CALLS[eckey(r)]||[])[0];if(d)hsLog(r,d)},true);
document.addEventListener("click",ev=>{const b=ev.target.closest&&ev.target.closest("#cbmic");if(!b||!DICT)return;ev.stopPropagation();const k=b.dataset.k;
if(DICTK===k){DICT.stop().catch(()=>{});return}DICTK=k;draw();DICT.start().catch(()=>{DICTK="";draw()})},true);
document.addEventListener("input",ev=>{const t=ev.target.closest&&ev.target.closest(".callbar .callcb");if(t){const s=CSEL[t.dataset.k]=CSEL[t.dataset.k]||{o:"Callback"};s.cb=t.value;
const g=document.getElementById("cbpush");if(g)g.disabled=!cbReady(t.dataset.k);return}
const n=ev.target.closest&&ev.target.closest("#cbn");if(n)CNOTE[n.dataset.k]=n.value},true);
(async()=>{try{DICT=await(window.claude&&window.claude.use?window.claude.use("dictation"):null)}catch(_){DICT=null}if(!DICT)return;
DICT.onFinal(({text})=>{if(!DICTK)return;CNOTE[DICTK]=((CNOTE[DICTK]||"")+" "+text).trim();const n=document.getElementById("cbn");if(n)n.value=CNOTE[DICTK]});
DICT.onState(({state})=>{if(state==="idle"&&DICTK){DICTK="";draw()}});draw()})();

/* Ryan, 2026-12-06: "Add a Last Action column showing the last effort to the Rough group and last comms with the engaged
   My projects": Rough = our last attempt (call or email); My Projects = the latest contact either way (attempt or connection) */
/* Ryan, 2026-12-08: "a Loop Status Indicator inside the builder list ... 6 circles, green if on pace, empty if not yet
   actioned, red if missed / late, yellow if there was only an email and no call logged on the first effort" */
function loopDots(r){const L=r.loop||{},d=L.dots||[];if(!d.length)return lastAct(r);
return `<span class="ld" role="img" aria-label="Loop: ${d.map(x=>e(x[1])).join("; ")}">${d.map(x=>`<i class="ld-${e(x[0])}" data-tip="${e(Kit.dates(x[1]))}"></i>`).join("")}</span>`}
document.addEventListener("mouseover",ev=>{const i=ev.target.closest&&ev.target.closest(".ld i, .lbi i");let t=document.getElementById("ldtip");
/* one tooltip at a time (Ryan, 2026-12-09: "it's showing two flags"): the row's own title steps aside while a circle's tip shows */
document.querySelectorAll(".cs-row[data-rt]").forEach(x=>{if(!i||!x.contains(i)){x.title=x.dataset.rt;delete x.dataset.rt}});
if(!i){if(t)t.hidden=true;return}
{const row=i.closest(".cs-row");if(row&&row.title){row.dataset.rt=row.title;row.removeAttribute("title")}}
if(!t){t=document.createElement("div");t.id="ldtip";t.setAttribute("role","tooltip");(document.querySelector(".ws")||document.body).appendChild(t)}
t.textContent=i.dataset.tip||"";t.hidden=false;const b=i.getBoundingClientRect(),w=t.offsetWidth/2;t.style.left=Math.max(8+w,Math.min(innerWidth-8-w,b.left+b.width/2))+"px";t.style.top=(b.bottom+6)+"px"});
function lastAct(r){const a=att(r);let k=a?a.kind:"",t=a?a.t:0;
if(r.my){const lc=(r.myp||{}).last_connection;const lt=lc&&lc.date?Date.parse(lc.date):0;if(lt&&lt>=t){k=lc.kind;t=lt}}
const dd=t?daysAgo(t):null;   /* Ryan, 2026-12-06: the day count follows in parentheses */
return t?`<span class="la" title="${e(dd)} day${dd===1?"":"s"} ago">${e(String(k||"").toLowerCase())} ${e(dshort(t))} (${e(dd)}d)</span>`:`<span class="la none">none logged</span>`}
/* Avenue One Yellow = a win (Ryan, 2026-12-15, "a"): the builder's deal entered Project submission this week (Monday on) */
function winWeek(r){const m=r.myp||{};if(m.deal_stage!=="Project submission"||m.deal_days==null)return false;return m.deal_days<=(new Date().getDay()+6)%7}
function myBar(r){const m=r.myp||{},lc=m.last_connection;
return `<section class="loopbar" aria-label="Project status"><span class="lb-l">Project Status</span><span class="lb-k">My Engaged Builder</span>${Kit.chip("HubSpot: "+(m.stage||"Engaged"),"ok")}${m.deal?Kit.chip(m.deal_stage?`Deal ${m.deal_stage}${m.deal_days!=null?" · "+m.deal_days+" days":""}`:"Deal",/HOLD/i.test(m.deal_stage||"")?"warn":m.deal_open?"ok":"neutral"):Kit.chip("No submission yet","neutral")}${Kit.chip(lc?`Last connection: ${lc.kind} ${sd(lc.date)}`:"No connection logged",lc?"neutral":"warn")}</section>`}
const LB_PH='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z" fill="currentColor"/></svg>';
const LB_ML='<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M3.5 6.5 12 13l8.5-6.5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round"/></svg>';
/* Each circle carries its kinds from scripts/loop.py ("call", "email", "call+email"): the icons follow the Loop's data. */
const lbIcon=k=>String(k||"").split("+").map(x=>x==="call"?LB_PH:x==="email"?LB_ML:"").join("");
function loopBar(r,extra){if(r.my)return myBar(r);const n=nextTxt(r),L=r.loop||{};const tone=engagedNow(r)?"ok":n.cls==="late"?"bad":L.group==="overdue"||L.group==="today"?"warn":"neutral";
const t=String(n.t||"").replace(/^Step (\d+) of (\d+): /,"Step $1 of $2 · ").replace(/ (\d+) business days? late$/,(m,d)=>` ${d} workday${d==="1"?"":"s"} late`);
/* Ryan, 2026-12-09: "no need to show status tags at the top of the project status panel. add these 6 icons to the
   project status bar ... a blue outline with a light blue inside for each stage, and grey out those that have been
   completed". Hover an icon for its step and date. */
const d=L.dots||[];const done=x=>x&&(x[0]==="g"||(x[0]==="r"&&/done late/.test(x[1])));
const icons=d.length?`<span class="lbi" role="img" aria-label="Loop: ${d.map(x=>e(x[1])).join("; ")}">${d.map(x=>`<i class="lbi-i${String(x[2]||"").includes("+")?" lbi-2":""}${x[0]==="x"?" lbi-off":done(x)?" lbi-done":""}" data-tip="${e(Kit.dates(x[1]||""))}">${lbIcon(x[2])}</i>`).join("")}</span>`:"";
return `<section class="loopbar" aria-label="Project status"><span class="lb-l">Project Status</span><span class="lb-k">The Rough</span>${icons}</section>`}
function summary(){const el=document.getElementById("sum");if(!el)return;const R=S.reps[rep],X=R.rough||{};const DR=D.filter(r=>(!r.my||r.lock)&&!((r.lock||engagedNow(r))&&chkOf(r)));   /* a locked engagement holds its slot (Ryan, 2026-12-08) */
const cnt=G=>DR.filter(r=>grp(r)===G).length;let calls=0,emails=0,last=0;
DR.forEach(r=>{const L=r.loop||{};calls+=L.calls||0;emails+=L.emails||0;const a=att(r);if(a&&a.t>last)last=a.t});
const cap=X.cap,open=Math.max(0,cap-DR.length),eng=X.engaged||[];const dd=last?daysAgo(last):null;
const late=DR.filter(r=>(r.loop||{}).arm==="loop"&&(r.loop||{}).touches>0&&Kit.lateDue((r.loop||{}).next_due)).length;
const dots=Array.from({length:cap},(_,k)=>`<i class="rs-d${k<late?" late":k<DR.length?" in":""}${k===DR.length&&ECKPOP[rep]?" pop":""}"></i>`).join("");
/* Ryan, 2026-12-08: "the status bar ... does not need copy, it should be intuitive"; then "show this [the Loop timeline] on
   the call sheets tab, on the left side where CALL SHEETS currently stands. Move the Mike | Ben toggle ... clean up the top
   section ... make it tight". UX Lead: timeline left, toggle at the right edge (it scopes everything below), slot dots
   last; no page title, no second Loop graphic; numbers on hover. */
const tip=`${R.first}: ${DR.length} of ${cap} in the Rough · ${open} open · ${late} late · ${cnt("today")} due today · ${eng.length} engaged this week · attempts ${calls+emails} (${calls} call${calls===1?"":"s"}, ${emails} email${emails===1?"":"s"})`;
/* 4-color palette (Ryan, 2026-12-15, "a" on the mock): the 25 dots become a number; red only for late */
el.className="rsum meter";el.innerHTML=`<div class="rs-row rs-num" role="img" aria-label="${e(tip)}" title="${e(tip)}"><span class="rs-l">The Rough</span><span class="rs-n"><b>${DR.length}</b> of ${cap}</span>${late?`<span class="rs-lt">${late} late</span>`:""}</div>`;
{const ml=document.querySelector(".mh-l"),hr=document.querySelector(".mh-r");
 if(ml&&hr&&!ml.querySelector(".ltl-wrap")){
  const PH='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z" fill="currentColor"/></svg>';
  const ML='<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M3.5 6.5 12 13l8.5-6.5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round"/></svg>';
  const ST=[["1",PH+ML,"c","Call + Email 1",""],["3",ML,"m","CEO reply","Ryan sends · you make sure it goes"],["5",PH,"c","Follow-up call",""],["6",ML,"m","Email 2",""],["8",PH,"c","Follow-up call",""],["10",ML,"m","Email 3",""]];
  const tl=document.createElement("ol");tl.className="ltl";tl.setAttribute("aria-label","The Loop: 6 efforts in 10 business days");
  tl.innerHTML=ST.map(x=>`<li class="lt-${x[2]}${x[0]==="1"?" lt-2":""}"${x[4]?` title="${e(x[4])}"`:""}><i>${x[1]}</i><span class="lt-tx"><b>${e(x[3])}</b><small>Day ${x[0]}${x[4]?'<span class="lt-who"> · Ryan sends</span>':""}</small></span></li>`).join("");
  [...ml.children].forEach(c=>{if(c.id!=="sw")c.hidden=true});const sw=document.getElementById("sw"),fr=document.querySelector(".fresh");
  const rc=document.createElement("div");rc.className="mh-rc";if(sw)rc.appendChild(sw);if(fr)rc.appendChild(fr);
  const key=document.createElement("div");key.className="ltl-key";key.setAttribute("aria-label","Circle key");key.id="cs-key";key.hidden=true;
  key.innerHTML='<span><i class="k-g"></i>Done on pace</span><span><i class="k-r"></i>Missed or done late</span><span><i class="k-y"></i>Day 1: email sent, no call logged</span><span><i></i>Not yet · all empty = not started</span><span><i class="k-x"></i>Not live yet (CEO reply)</span><span><b class="cs-win" aria-hidden="true" style="font-size:13px;line-height:1;color:#E0A800">★</b>Win: project submission this week</span>';   /* Ryan, 2026-12-16 (comment): "make sure there is a legend at the top so the user knows what a gold star represents" */
  const wrap=document.createElement("div");wrap.className="ltl-wrap";
  const kb=document.createElement("button");kb.type="button";kb.className="kybtn";kb.setAttribute("aria-expanded","false");kb.setAttribute("aria-controls","cs-key");kb.title="What the circles and the star mean";kb.innerHTML='<i></i>Key';
  const shut=back=>{key.hidden=true;kb.setAttribute("aria-expanded","false");if(back)kb.focus()};
  kb.onclick=()=>{const open=key.hidden;key.hidden=!open;kb.setAttribute("aria-expanded",String(open))};
  document.addEventListener("keydown",ev=>{if(ev.key==="Escape"&&!key.hidden)shut(true)});document.addEventListener("click",ev=>{if(!key.hidden&&!wrap.contains(ev.target))shut(false)});
  wrap.appendChild(kb);wrap.appendChild(key);ml.appendChild(wrap);hr.appendChild(rc)}   /* Ryan, 2026-12-09: "remove the visual in the main header bar"; the six icons live in each Project Status bar */
 if(hr&&(el.parentNode!==hr||hr.lastElementChild!==el))hr.appendChild(el)}
el.querySelectorAll(".chipg").forEach(a=>a.onclick=ev=>{ev.preventDefault();const t=document.getElementById("g-"+a.dataset.g);if(t)t.scrollIntoView({block:"nearest",behavior:"smooth"})})}
function callNow(r){Kit.liveCon(r.hsid,()=>draw());const C=Kit.liveFill(r.contacts||[],r.hsid);   /* values live from HubSpot (Ryan, 2026-12-15, contact-info "A") */
const okp=x=>!Kit.isTok(x.phone)&&/\d{3}\D*\d{4}/.test(String(x.phone||""));const k=C.find(okp)||C[0];if(!k)return '<span class="callnow">No contact on record</span>';
if(!okp(k)&&Kit.isTok(k.phone))return `<span class="callnow">Call <b>${e(k.name||"")}</b>${k.title?` <small>${e(k.title)}</small>`:""} <span class="k-muted">${Kit.CLIVE[r.hsid]===null?"reading the phone from HubSpot…":"phone in HubSpot"}</span></span>`;
return `<span class="callnow">Call <b>${e(k.name||"")}</b>${k.title?` <small>${e(k.title)}</small>`:""}${okp(k)?` <a class="ph call" href="tel:${e(String(k.phone).replace(/[^0-9+]/g,""))}">${e(k.phone)}</a>`:(k.email&&!Kit.isTok(k.email)?` <a class="mail" href="mailto:${e(k.email)}">${e(k.email)}</a>`:"")}</span>`}
let showMine=false;
function mine(){const el=document.getElementById("mine");if(!el)return;const R=S.reps[rep],M=R.mine||[];
if(!R.mine_pulled){el.innerHTML=`<summary>My Engaged Builders <span class="k-muted">not pulled from HubSpot for this run</span></summary>`;return}
const rows=showMine?M:M.slice(0,6);
const la=m=>{const a=att({snap:m.snap,hsid:m.company_id});return a?`${a.kind} ${dshort(a.t)}`:"none logged"};
el.innerHTML=`<summary>My Engaged Builders · ${M.length} <span class="k-muted">engaged builders with a live project</span></summary><p class="hint" style="margin:8px 0 6px">HubSpot Engaged, Pipeline or Customer. Longest since your last attempt first.</p>`+
(M.length?`<div class="otab mp"><table><thead><tr><th>Builder</th><th>Project</th><th>Stage</th><th>Deal</th><th>Deal stage</th><th>In stage</th><th>Last attempt</th><th>Last connection</th><th>Callback</th></tr></thead><tbody>${rows.map(m=>`<tr>
<td><a class="maplink" style="white-space:normal" href="https://app.hubspot.com/contacts/20687613/record/0-2/${encodeURIComponent(m.company_id)}" target="_blank" rel="noopener">${e(m.builder)}</a>${m.new_tag?" "+Kit.chip(m.new_tag,"ok"):""}</td>
<td data-l="Project">${e(m.project)} · ${e(m.lots)} lots<div class="hint">${e(m.project_stage)}</div></td>
<td data-l="Stage">${e(m.stage)}</td>
<td data-l="Deal">${m.deal?e(m.deal).replace(/_/g,"_<wbr>"):"No submission yet"}${m.deals_total>1?`<div class="hint">${m.deals_total} deals in all</div>`:""}</td>
<td data-l="Deal stage">${m.deal_stage?Kit.chip(m.deal_stage,/HOLD/i.test(m.deal_stage)?"warn":m.deal_open?"ok":"neutral"):"—"}</td>
<td data-l="In stage" class="num">${m.deal_days==null?"—":e(m.deal_days)+" days"}</td>
<td data-l="Last attempt">${e(la(m))}</td>
<td data-l="Last connection">${m.last_connection?e(m.last_connection.kind)+" "+e(sd(m.last_connection.date)):"not logged"}</td>
<td data-l="Callback">—</td></tr>`).join("")}</tbody></table></div>`+(M.length>6?`<button class="k-btn k-sm" id="mall" style="margin-top:6px">${showMine?"Show fewer":"Show all "+M.length}</button>`:""):`<p>No engaged builder with a live project yet.</p>`);
const b=document.getElementById("mall");if(b)b.onclick=()=>{showMine=!showMine;mine()}}
'''

# (anchor in callsheet_body.html, replacement). Each anchor must occur exactly once.
def _swaps(logo_uri):
    return [
        ("</style>", CSS + "</style>"),
        ('<div class="top"><h1>__REP__ · call sheet</h1>', BAR.replace("__LOGO__", logo_uri)),
        ("const D=__DATA__;\n", STATE),
        ('let done={};try{done=JSON.parse(localStorage.getItem("called")||"{}")}catch(_){}\n', ""),
        ('class="cs-item${done[r.sheet_builder]?" done":""}"', 'class="cs-item${isDone(r)?" done":""}"'),
        ('<span class="s">${e(r.market)}</span></span></button>',
         '<span class="s">${e(r.market)}</span><span class="s st ${status(r).cls}">${e(status(r).text)}</span></span></button>'),
        ('const STATUS="";', 'const STATUS=Kit.chip(status(r).text,{ok:"ok",wait:"warn",old:"warn",none:"bad"}[status(r).cls]||"neutral");'),
        ('<button class="k-btn k-sm" id="mark">${done[r.sheet_builder]?"Undo called":"Mark called"}</button>',
         '<button class="k-btn k-sm" id="mark" ${logged(r)?"disabled":""}>${logged(r)?"Logged in HubSpot":pend(r)?"Undo called":"Mark called"}</button>'),
        ('document.getElementById("mark").onclick=()=>{const k=r.sheet_builder;done[k]=!done[k];try{localStorage.setItem("called",JSON.stringify(done))}catch(_){}draw()};',
         'document.getElementById("mark").onclick=()=>{const k=r.sheet_builder;P[rep]=P[rep]||{};if(pend(r))delete P[rep][k];else P[rep][k]=Date.now();'
         'try{localStorage.setItem("cs-called",JSON.stringify(P))}catch(_){}draw()};'),
        ("function file(){const r=D[cur],c=r.contacts;",
         'function file(){if(!D.length){document.getElementById("file").innerHTML="<p>No builders in this Rough today.</p>";return}const r=D[cur],c=r.contacts;'),
        ("draw();\n</script>", BOOT + "draw();\n</script>"),
        ('const BH=Kit.bh(r,{rank:cur+1,rep:typeof rep!=="undefined"?rep:""});', 'const BH=Kit.bh(r,{rank:cur+1,rep:typeof rep!=="undefined"?rep:"",pre:typeof badBtn==="function"?badBtn(r):""});'),
        ("${LB}${BH.html}\n${BH.chart", "${LB}${BH.html}\n${typeof badBox===\"function\"?badBox(r):\"\"}${typeof buildNote===\"function\"?buildNote(r):\"\"}${typeof priorNote===\"function\"?priorNote(r):\"\"}${typeof callBar===\"function\"?callBar(r):\"\"}${typeof draftBox===\"function\"?draftBox(r):\"\"}${typeof eckSection===\"function\"?eckSection(r):\"\"}${BH.chart"),
        ('<article class="file" id="file" aria-live="polite"></article></div>',
         '<div class="rcol"><section id="sum" aria-label="The Rough"></section>'
         '<article class="file" id="file" aria-live="polite"></article></div></div>'),
        ('<div class="ws"><nav class="list" id="list" aria-label="Builders"></nav>',
         '<div class="ws"><div class="lcol"><nav class="list" id="list" aria-label="Builders"></nav></div>'),
        ("function draw(){list();file();bul();", NEWJS + "function draw(){list();summary();mine();file();bul();eckDecorate();"),
    ]


# the Quick check's stage list lives in the rules (Ryan, 2026-12-11, leads call: "Add an 'already completed' stage option";
# systems-engineer plan: one stage list, read by every page)
NEWJS = NEWJS.replace("__STAGES__", json.dumps(json.load(open(os.path.join(ROOT, "rules", "prioritization.json"), encoding="utf-8"))["quick_check"]["stages"]))


def build_check(flag):
    """The rep's words for a facts.builder_flags entry (Ryan, 2026-12-21: "a flag to the reps what's missing"):
    {"missing": sentence, "records": sentence}. No loan counts on a rep's card or brief, no internal words."""
    missing = ("We found no website." if flag["missing"] == "no website found"
               else "We have not confirmed they are a homebuilder.")
    seen, research = [], ""
    for part in flag["evidence"].split("; "):
        if part.startswith("research reads it as a "):
            research = f"Our research reads them as a {part[23:]}."
        for bit in part.partition("county records: ")[2].split(", "):
            m = re.match(r"(\d+) (home sales|lot takedowns)( \(match unsure\))?$", bit)
            if m:
                n, what = int(m.group(1)), m.group(2)
                seen.append(f"{n} {what[:-1] if n == 1 else what}" + (" (may be another company)" if m.group(3) else ""))
    records = (f"County records show {' and '.join(seen)}." if seen
               else "County records show building activity." if "county records: " in flag["evidence"] else "")
    return {"missing": missing, "records": " ".join(x for x in (records, research) if x)}


def built_label(now=None):
    """'Dec 2, 6:02 am ET': when the morning pull embedded in the page was made."""
    now = now or datetime.datetime.now(datetime.timezone.utc)
    try:
        from zoneinfo import ZoneInfo
        loc, tz = now.astimezone(ZoneInfo("America/New_York")), "ET"
    except Exception:  # no tz database on this machine
        loc, tz = now, "UTC"
    import ui_kit as _UI
    return {"iso": now.isoformat(timespec="seconds"), "label": _UI.stamp(loc, tz)}


def snapshot(history):
    """Latest logged outbound call and email dates from the morning pull (builder-history.csv rows for one builder)."""
    out = {"call": "", "email": ""}
    for h in history or []:
        if h.get("direction") == "out" and h.get("kind") in out and (h.get("date") or "") > out[h["kind"]]:
            out[h["kind"]] = h["date"][:10]
    return out


def build(head, body, reps, now=None, extra=None):
    """head: the shared <head> block; body: callsheet_body.html; reps: [(key, full name, [cards])] in switch order."""
    logo = "data:image/png;base64," + base64.b64encode(open(LOGO, "rb").read()).decode("ascii")
    for anchor, new in _swaps(logo):
        if body.count(anchor) != 1:
            raise SystemExit(f"callsheet_shared: anchor found {body.count(anchor)} times in callsheet_body.html (need 1): {anchor[:70]!r}")
        body = body.replace(anchor, new)
    if "done[" in body or "__REP__" in body or "__DATA__" in body:
        raise SystemExit("callsheet_shared: the per-rep template has a piece this build does not handle (done[, __REP__ or __DATA__)")
    shared = {"order": [k for k, _n, _c in reps],
              "reps": {k: dict({"name": n, "first": n.split()[0], "match": [n.split()[-1].lower()], "cards": c},
                               **((extra or {}).get(k) or {})) for k, n, c in reps}}
    js = lambda v: json.dumps(v).replace("</", "<\\/")
    page = head + body.replace("__SHARED__", js(shared)).replace("__BUILT__", js(built_label(now)))
    return page.replace("<title>The Rough Allocation Board</title>", "<title>Avenue One Call Sheets</title>")


def moved(head, rep, url):
    """The page a rep's old link shows once their sheet lives on the shared page."""
    first = rep.split()[0]
    return (head.replace("<title>The Rough Allocation Board</title>", f"<title>{rep}'s Call Sheet</title>")
            + f'<div class="top"><h1>{first}\'s call sheet has moved</h1></div>'
            + f'<div class="file"><p>It now lives on the shared call sheet, with a switch at the top for each rep.</p>'
            + f'<p><a class="btn" href="{url}" target="_blank" rel="noopener">Open the shared call sheet</a></p>'
            + f'<p class="sub">If the button does nothing, copy this link: {url}</p></div>')
