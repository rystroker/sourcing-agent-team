from playwright.sync_api import sync_playwright
SP='/tmp/claude-0/-home-user-sourcing-agent-team/46f9640a-16a9-5aef-b30e-7ff348e665f4/scratchpad/'
F='file:///home/user/sourcing-agent-team/runs/2026-11-28/rep-dashboard/frameworks.html'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1440,'height':900}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(F); pg.wait_for_timeout(300); pg.keyboard.press('2')
    for i,n in ((0,'garman'),(1,'hopper'),(14,'peachtree')):
        pg.click('#wsB .row[data-i="%d"]'%i); pg.wait_for_timeout(150); pg.screenshot(path=SP+'r4-%s.png'%n)
    print(pg.inner_text('#wsB #pa')[:400])
    m=b.new_page(viewport={'width':390,'height':844}); m.on('pageerror',lambda e:errs.append(str(e))); m.goto(F); m.wait_for_timeout(300)
    m.keyboard.press('2'); m.click('#wsB .row[data-i="1"]'); m.wait_for_timeout(200); m.screenshot(path=SP+'r4-m.png'); print(m.evaluate('document.documentElement.scrollWidth'),errs)
