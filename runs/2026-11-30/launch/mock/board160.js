const { chromium } = require('playwright');
const first = require(process.argv[2]);
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1 });
const errs=[]; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type()==='error') errs.push(m.text()); });
await p.goto('file://' + __dirname + '/../allocation.html'); await p.waitForTimeout(1200);
await p.screenshot({ path: __dirname + '/board160-full.png', fullPage: false });
let n = 0;
for (const i of first) { n++;
  while (await p.$(".bandbtn[aria-expanded=\"false\"]")) { await p.click(".bandbtn[aria-expanded=\"false\"]"); await p.waitForTimeout(80); }
  await p.click(`.item[data-i="${i}"]`); await p.waitForTimeout(150);
  const el = await p.$('#file'); const box = await el.boundingBox();
  await p.screenshot({ path: `${__dirname}/board160-${n}.png`, clip: { x: box.x, y: box.y, width: box.width, height: Math.min(box.height, 760) } }); }
await p.keyboard.press('b'); await p.waitForTimeout(100);
console.log('errors:', JSON.stringify(errs)); console.log(await p.$eval('#bar', e => e.innerText.replace(/\n/g,' | ')));
await b.close(); })();
