from playwright.sync_api import sync_playwright
SP='/tmp/claude-0/-home-user-sourcing-agent-team/46f9640a-16a9-5aef-b30e-7ff348e665f4/scratchpad/'
F='file:///home/user/sourcing-agent-team/runs/2026-11-28/rep-dashboard/frameworks.html'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':1440,'height':900}); pg=ctx.new_page(); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(F); pg.wait_for_timeout(300); pg.screenshot(path=SP+'r5-1.png')
    pg.click('#wsA button[data-disp="Connected"]'); pg.wait_for_timeout(200)
    print('NextUp after Connected:',pg.inner_text('#wsA .logrow .mut'),'| conn banner',pg.is_visible('#wsA .conn'),'| after-call open',pg.get_attribute('#wsA #aftc','open') is not None)
    pg.screenshot(path=SP+'r5-1b.png')
    pg.click('#wsA #nx'); print('after Next:',pg.inner_text('#wsA .logrow .mut'))
    pg.click('#wsA button[data-disp="No answer"]'); print('after No answer:',pg.inner_text('#wsA .logrow .mut'))
    pg.keyboard.press('2'); pg.click('#wsB .row[data-i="3"]'); pg.click('#wsB button[data-disp="Connected"]'); print('DaySheet sel after Connected',pg.get_attribute('#wsB .row.cur','data-i'))
    pg.click('#wsB #nx'); print('DaySheet after Next',pg.get_attribute('#wsB .row.cur','data-i'))
    pg.screenshot(path=SP+'r5-2.png')
    pg.keyboard.press('3'); pg.wait_for_timeout(200)
    pg.click('#wsC .tile.rough >> nth=0'); pg.click('#wsC button[data-disp="Left voicemail"]'); pg.wait_for_timeout(100)
    print('slot after VM sel',pg.get_attribute('#wsC .tile.cur','data-i'))
    print('pips done on 1st rough tile:',pg.eval_on_selector('#wsC .tile.rough','e=>[...e.querySelectorAll(".pips i")].map(i=>i.className)'))
    pg.keyboard.press('n'); print('N ->',pg.inner_text('#wsC .fh h4'))
    pg.evaluate("""()=>{const l=document.querySelector('#wsC #pl');return 0}""")
    print('slot tiles scroll',pg.evaluate("(()=>{const l=document.querySelector('#wsC #pl');return [l.scrollHeight,l.clientHeight]})()"))
    print('sub block top in pane (y):',pg.evaluate("(()=>{const a=document.querySelector('#wsC #pa').getBoundingClientRect(),s=document.querySelector('#wsC .sec.sub').getBoundingClientRect();return [s.top-a.top,a.height]})()"))
    pg.screenshot(path=SP+'r5-3.png')
    m=b.new_context(viewport={'width':390,'height':844}); q=m.new_page(); q.on('pageerror',lambda e:errs.append(str(e)))
    q.goto(F); q.wait_for_timeout(300)
    for k in '23':
        q.keyboard.press(k); q.wait_for_timeout(150)
        ws='#ws'+'ABC'[int(k)-1]
        print('390 tab',k,'file top from ws',q.evaluate("document.querySelector('%s #pa').getBoundingClientRect().top-document.querySelector('%s').getBoundingClientRect().top"%(ws,ws)),'sw',q.evaluate('document.documentElement.scrollWidth'))
        q.evaluate("document.querySelector('%s').scrollIntoView()"%ws); q.screenshot(path=SP+'r5-m%s.png'%k)
    print('errors',errs)
