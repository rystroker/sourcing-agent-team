const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 860 } });
await p.goto('file://' + __dirname + '/../allocation.html'); await p.waitForTimeout(1200);
await p.click('.bandbtn[data-band="7"]'); await p.waitForTimeout(200);
await p.click('.bandbtn[data-band="7"] ~ .item'); await p.waitForTimeout(200);
await p.screenshot({ path: __dirname + '/band7.png' }); await b.close(); })();
