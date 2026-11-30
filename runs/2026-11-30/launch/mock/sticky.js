const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 800 } });
await p.goto('file://' + __dirname + '/../allocation.html'); await p.waitForTimeout(1000);
await p.click('.bandbtn[data-band="3"]'); await p.click('.item[data-i="40"]'); await p.waitForTimeout(200);
await p.mouse.wheel(0, 1500); await p.waitForTimeout(300);
await p.screenshot({ path: __dirname + '/sticky.png' }); await b.close(); })();
