const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const errs=[];
for(const [w,out] of [[1280,process.argv[3]],[390,process.argv[4]]]){const p=await b.newPage({viewport:{width:w,height:900},deviceScaleFactor:1});
p.on('pageerror',e=>errs.push(String(e)));await p.goto('file://'+process.argv[2]);await p.waitForTimeout(700);
if(w===1280){await p.$$eval('#s-att details',ds=>ds.forEach(d=>d.open=true));console.log('att folds:',(await p.$eval('#s-att',n=>n.innerText)).replace(/\n+/g,' | ').slice(-520));await p.$$eval('#s-att details',ds=>ds.forEach(d=>d.open=false))}
console.log(w,'height',await p.evaluate(()=>document.documentElement.scrollHeight),'overflow-x',await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth));
await p.screenshot({path:out,fullPage:true});await p.close()}
console.log('errors',JSON.stringify(errs.slice(0,4)));await b.close()})();
