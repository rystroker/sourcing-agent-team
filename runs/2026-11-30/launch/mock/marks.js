const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 900 } });
await p.goto('file://' + __dirname + '/../allocation.html'); await p.waitForTimeout(1000);
const shots=[];
for (const name of ['Garman Homes','Hopper Communities','Stoneworks']) {
  const i = await p.evaluate(n => D.findIndex(r => r.builder === n), name);
  await p.click(`.item[data-i="${i}"]`); await p.waitForTimeout(150);
  const el = await p.$('#file'); const bx = await el.boundingBox();
  await p.screenshot({ path: `${__dirname}/mark-${shots.length}.png`, clip: { x: bx.x, y: bx.y, width: bx.width, height: 430 } }); shots.push(name);
}
await p.click('.bandbtn[data-band="3"]'); await p.click('.item[data-i="15"]'); await p.waitForTimeout(150);
const el = await p.$('#file'); const bx = await el.boundingBox();
await p.screenshot({ path: `${__dirname}/mark-3.png`, clip: { x: bx.x, y: bx.y, width: bx.width, height: 480 } });
await b.close(); })();
