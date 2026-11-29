import re
u=open('script.js').read()
def rep(a,b,cnt=1):
    global u
    assert a in u,a[:70]; u=u.replace(a,b) if cnt==0 else u.replace(a,b,cnt)
# 1 collapsed outcomes strip
rep("const head='<div class=\"prev\">Preview, not allocated · Ben, Monday 2026-11-30 · '+N+' builders</div>'+OUT;",
"""let outOpen=false;
document.addEventListener('toggle',e=>{if(e.target.classList&&e.target.classList.contains('outd'))outOpen=e.target.open},true);
const H=()=>'<div class="prev">Preview, not allocated · Ben, Monday 2026-11-30 · '+N+' builders</div><details class="outd"'+(outOpen?' open':'')+'><summary><b>Outcomes:</b> Project submissions 10 a month goal (not on record here) · Capital Review 77% (goal above 80%) · Replied or met, of cold builders attempted, 25.2% (expected 33%) · Gate for +5 slots not on record <span class="mut">(click for detail and sources)</span></summary>'+OUT+'</details>';""")
u=re.sub(r"\bhead\+'","H()+'",u)
# bands
rep("const bandName={Warm:'Warm (builders you know, with a project)',","const bandName={Warm:'Warm (builders you know, with a project)',Unconfirmed:'Not confirmed warm: only an automatic reply is on record',")
# dual who
rep("  return one(cs[0],true)+(cs[1]?one(cs[1],false):'')","""  if(r.dual) return '<div class="dual">'+cs.map(c=>'<div><div class="src">At '+esc((c.em||'').split('@')[1]||'phone only')+'</div>'+one(c,true)+'</div>').join('')+'</div><div class="flag" style="margin-top:4px">Two companies may build this project: confirm which one on the call.</div>';
  return one(cs[0],true)+(cs[1]?one(cs[1],false):'')""")
# cadence unconfirmed
rep("  if(r.b==='Warm') return","  if(r.b==='Unconfirmed') return '<div class=\"cad\"><b>Not confirmed warm.</b> Not in a Loop. '+(r.dial?'Call and log it.':'Waits until there is a phone number.')+'</div>';\n  if(r.b==='Warm') return")
rep("(r.b==='Rough'?'The Rough':r.b==='Callback'?'Warm · callback':'Warm')","(r.b==='Rough'?'The Rough':r.b==='Callback'?'Warm · callback':r.b==='Unconfirmed'?'Not confirmed warm':'Warm')")
rep("(r.b==='Rough'?'':'warm')+'\">'","(r.b==='Rough'||r.b==='Unconfirmed'?'':'warm')+'\">'")
# skip reasons: no 'Can't dial yet' on dialable
rep("SKIPWHY.map((w,k)=>'<button class=\"btn alt\" data-skip=\"'+k+'\">'+esc(w)+'</button>').join('')","SKIPWHY.map((w,k)=>(k===0&&r.dial)?'':'<button class=\"btn alt\" data-skip=\"'+k+'\">'+esc(w)+'</button>').join('')")
# connected banner + details
rep("   banners(r)+cadence(r)+warmWhy(r)+","   (ST.marks[r.k]==='Connected'?'<div class=\"conn\"><b>Connected.</b> If they need capital, start the Project submission below and fill the call fields. <button class=\"btn\" id=\"nx\">Next &rarr;</button></div>':'')+banners(r)+cadence(r)+warmWhy(r)+")
rep("'<div class=\"sec\"><h5>If the call goes well</h5><ol class=\"goals\"><li>'+esc(Q2)+'</li><li>'+esc(Q3)+'</li></ol></div>'+","'<details class=\"sec\"><summary class=\"h5\">If the call goes well</summary><ol class=\"goals\"><li>'+esc(Q2)+'</li><li>'+esc(Q3)+'</li></ol></details>'+")
rep("'<div class=\"sec\"><h5>After the call: set these 5 on the HubSpot call</h5><div class=\"after\">'","'<details class=\"sec\" id=\"aftc\"'+(ST.marks[r.k]===\"Connected\"?' open':'')+'><summary class=\"h5\">After the call: set these 5 on the HubSpot call</summary><div class=\"after\">'")
rep("Submission fields go in the deal.</div></div>'+","Submission fields go in the deal.</div></details>'+")
# bindFile with disp and next
rep("save();after(ST.marks[r.k]===d)}));\n}","save();after(ST.marks[r.k]===d,d)}));\n  const nx=el.querySelector('#nx');if(nx&&nextFn)nx.addEventListener('click',nextFn);\n}\nfunction toSub(el){const pa=el.querySelector('#pa'),sub=el.querySelector('.sec.sub');if(pa&&sub)pa.scrollTop=sub.getBoundingClientRect().top-pa.getBoundingClientRect().top+pa.scrollTop-8}\nconst nextDial=(from)=>B.findIndex((x,j)=>j>from&&x.dial);")
rep("function bindFile(el,r,after){","function bindFile(el,r,after,nextFn){")
# Next Up
rep("bindFile(el,r,adv=>{if(adv)go(i+1);else draw()});","bindFile(el,r,(adv,d)=>{if(adv&&d!=='Connected')go(i+1);else{draw();if(adv)toSub(el)}},()=>go(i+1));")
# Day sheet
rep("bindFile(el,B[I()],adv=>{if(adv){const k=B.findIndex((x,j)=>j>I()&&x.dial);if(k>=0){ST.pos.b=k;save()}}draw();if(innerWidth<=900)el.querySelector('#pa').scrollIntoView()});",
"""const goNext=()=>{const k=nextDial(I());if(k>=0){ST.pos.b=k;save()}draw();if(innerWidth<=900)el.querySelector('#pa').scrollIntoView()};
    bindFile(el,B[I()],(adv,d)=>{if(adv&&d!=='Connected')goNext();else{draw();if(adv)toSub(el)}},goNext);""")
rep("const bands=['Warm','Rough','Callback'].map","const bands=['Warm','Unconfirmed','Rough','Callback'].map")
# Slot board
rep("const pips=r=>'<div class=\"pips\" title=\"The Loop: '+LOOP.map(x=>'Day '+x[0]+' '+x[1]).join(', ')+'\">'+LOOP.map(x=>'<i class=\"'+(r.dial&&x[0]===(r.dayn||1)?'due':'')+'\" title=\"Day '+x[0]+' '+x[1]+'\"></i>').join('')+'</div>';",
"const pips=r=>{const step=ST.marks[r.k]?1:0;return '<div class=\"pips\" title=\"The Loop: '+LOOP.map(x=>'Day '+x[0]+' '+x[1]).join(', ')+'\">'+LOOP.map((x,n)=>'<i class=\"'+(n<step?'done':(r.dial&&n===step?'due':''))+'\" title=\"Day '+x[0]+' '+x[1]+'\"></i>').join('')+'</div>'};")
rep("<h5 class=\"band\">Warm (not in a Loop)</h5><div class=\"tiles\">'+part('Warm')+'</div><h5 class=\"band\">Callbacks","<h5 class=\"band\">Warm (not in a Loop)</h5><div class=\"tiles\">'+part('Warm')+'</div><h5 class=\"band\">Not confirmed warm (automatic reply only)</h5><div class=\"tiles\">'+part('Unconfirmed')+'</div><h5 class=\"band\">Callbacks")
rep("bindFile(el,B[I()],()=>draw());\n    vis(el.querySelector('#pl'),el.querySelector('.tile.cur'));","""const goNext=()=>{const k=nextDial(I());if(k>=0){ST.pos.c=k;save()}draw();if(innerWidth<=900)el.querySelector('#pa').scrollIntoView()};
    bindFile(el,B[I()],(adv,d)=>{if(adv&&d!=='Connected')goNext();else{draw();if(adv)toSub(el)}},goNext);
    vis(el.querySelector('#pl'),el.querySelector('.tile.cur'));""")
rep("const ok=r=>!ST.opened[r.k]&&!ST.marks[r.k]&&r.id&&r.dial&&r.b!=='Callback'&&r.k!==B[I()].k;let k=B.findIndex(r=>r.b==='Rough'&&ok(r));if(k<0)k=B.findIndex(r=>ok(r));","const ok=r=>!ST.opened[r.k]&&!ST.marks[r.k]&&r.id&&r.dial&&r.b!=='Callback'&&r.k!==B[I()].k;const k=B.findIndex(r=>ok(r));")
open('script.js','w').write(u)
b=open('build.py').read()
b=b.replace(".pips i.due{",".pips i.due{") 
open('build.py','w').write(b)
