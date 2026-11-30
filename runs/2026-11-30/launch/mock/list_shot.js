const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
await p.goto('file://' + __dirname + '/../allocation.html'); await p.waitForTimeout(1000);
await p.click('.bandbtn[data-band="2"]'); await p.click('.bandbtn[data-band="3"]'); await p.waitForTimeout(200);
await p.screenshot({ path: __dirname + '/list.png' });
await p.setViewportSize({ width: 400, height: 800 }); await p.waitForTimeout(200);
await p.screenshot({ path: __dirname + '/list-phone.png' }); await b.close(); })();
