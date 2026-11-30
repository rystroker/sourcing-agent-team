const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 800, height: 900 }, deviceScaleFactor: 2 });
await p.goto('file://' + __dirname + '/timechart.html'); await p.waitForTimeout(1200);
await p.screenshot({ path: __dirname + '/timechart.png', fullPage: true }); await b.close(); })();
