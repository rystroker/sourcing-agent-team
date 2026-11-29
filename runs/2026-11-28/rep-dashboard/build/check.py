from playwright.sync_api import sync_playwright
import json,re
SP='/tmp/claude-0/-home-user-sourcing-agent-team/46f9640a-16a9-5aef-b30e-7ff348e665f4/scratchpad/'
F='file:///home/user/sourcing-agent-team/runs/2026-11-28/rep-dashboard/frameworks.html'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':1440,'height':900}); pg=ctx.new_page(); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(F); pg.wait_for_timeout(400); pg.screenshot(path=SP+'r3-1.png')
    html=pg.content()
    for w in ['0.95','subdivided','( days','HomeTrust Bank (on record','5 lots (2026','construction loans cover']:
        print(w, w in html)
    # Enter on button logs
    n0=len(ctx.pages)
    pg.focus('button[data-disp="Connected"]'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    print('NextUp enter: pages',len(ctx.pages)-n0, pg.inner_text('#wsA .logrow .mut'))
    pg.keyboard.press('2'); pg.wait_for_timeout(200)
    pg.focus('#t3'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    print('tab enter ->', pg.get_attribute('#t3','aria-selected'),'pages',len(ctx.pages)-n0)
    pg.keyboard.press('2')
    pg.click('#wsB .row[data-i="1"]'); 
    pg.focus('#wsB button[data-disp="Connected"]'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    print('daysheet sel after log', pg.get_attribute('#wsB .row.cur','data-i'),'pages',len(ctx.pages)-n0)
    pg.screenshot(path=SP+'r3-2.png')
    pg.click('#wsB .row[data-i="7"]'); pg.wait_for_timeout(100); pg.screenshot(path=SP+'r3-2b.png')
    pg.keyboard.press('3'); pg.wait_for_timeout(200); pg.screenshot(path=SP+'r3-3.png')
    print('slot', pg.evaluate("(()=>{const l=document.querySelector('#wsC #pl');const t=[...document.querySelectorAll('#wsC .tile.rough')];return [l.scrollHeight,l.clientHeight,t.length,Math.max(...t.map(x=>x.getBoundingClientRect().bottom))]})()"), pg.evaluate("document.querySelector('#wsC #pa .file').scrollHeight"))
    pg.evaluate('localStorage.clear()')
    m=b.new_context(viewport={'width':390,'height':844}); q=m.new_page(); q.on('pageerror',lambda e:errs.append(str(e)))
    q.goto(F); q.wait_for_timeout(300)
    for k,name in (('2','ds'),('3','sb')):
        q.keyboard.press(k); q.wait_for_timeout(200)
        ws=q.query_selector('#ws'+'ABC'[int(k)-1]); 
        fy=q.evaluate("document.querySelector('#ws%s #pa').getBoundingClientRect().top+scrollY"%'ABC'[int(k)-1])
        wy=q.evaluate("document.querySelector('#ws%s').getBoundingClientRect().top+scrollY"%'ABC'[int(k)-1])
        print(name,'file top offset from workspace',fy-wy,'scrollW',q.evaluate('document.documentElement.scrollWidth'))
        q.evaluate("window.scrollTo(0,%d)"%(wy)); q.screenshot(path=SP+'r3-m-%s.png'%name)
    print('errors',errs)
