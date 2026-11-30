const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1 });
await p.goto('file://' + __dirname + '/../allocation.html'); await p.waitForTimeout(1200);
for (const i of [0,1,3,5,23]) { await p.click(`.item[data-i="${i}"]`); await p.waitForTimeout(150);
  const el = await p.$('#file'); const box = await el.boundingBox();
  await p.screenshot({ path: `${__dirname}/b${i}.png`, clip: { x: box.x, y: box.y, width: box.width, height: Math.min(box.height, 470) } }); }
await b.close(); })();
