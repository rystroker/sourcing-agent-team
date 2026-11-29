const B=/*B_JSON*/;
const TODAY='2026-11-30';
const EMAIL1='https://claude.ai/artifact/5cTTpHWve51cP6koESj4Aq';
const HS='https://app.hubspot.com/contacts/20687613/record/0-2/';
const $=s=>document.querySelector(s);
const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const nice=n=>{const x=(n===n.toUpperCase()&&n.length>4)?n.toLowerCase().replace(/\b\w/g,c=>c.toUpperCase()).replace(/\b(Llc|Lp|Of)\b/g,m=>m==='Of'?'of':m.toUpperCase()).replace(/ Hl\b/,' HL'):n;return x.replace(/\b(Eht|Hch)\b/g,m=>m.toUpperCase()).replace(/\bOf\b/g,'of')};
const N=B.length;
const Q1="Congrats on [project]. I saw it moving through the county. How's it coming along? Are roads and utilities in yet?";
const Q2="How do you usually fund the land work and the homes? If you could change one thing about it, what would it be?";
const Q3="What would it take for you to start more homes next year?";
const DISP=['Connected','Verified Contact','Left voicemail','No answer','Texted'];
const LOOP=[[1,'call'],[3,'email'],[6,'call'],[8,'email'],[11,'call'],[14,'email']];
const SKIPWHY=["Can't dial yet","Do it later today","Not today"];
/* per-viewer convenience only: progress kept in this browser, never the record (HubSpot is the record) */
const SKEY='loop-frameworks-ben-2026-11-30';
let ST={marks:{},opened:{},skips:{},pos:{a:0,b:0,c:0}};
try{const s=localStorage.getItem(SKEY);if(s){const o=JSON.parse(s);if(o&&typeof o==='object'){ST.marks=o.marks||{};ST.opened=o.opened||{};ST.skips=o.skips||{};ST.pos=Object.assign({a:0,b:0,c:0},o.pos||{})}}}catch(e){}
const save=()=>{try{localStorage.setItem(SKEY,JSON.stringify(ST))}catch(e){}};
const clamp=v=>Math.max(0,Math.min(N-1,+v||0));
['a','b','c'].forEach(k=>{ST.pos[k]=clamp(ST.pos[k])});
/* one reused named HubSpot tab */
const openHS=r=>{if(r&&r.id){window.open(HS+r.id,'hubspot');ST.opened[r.k]=1;save()}};
document.addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('a[data-open]');if(!a)return;e.preventDefault();const r=B.find(x=>x.k===a.dataset.open);openHS(r);redrawAll()});
const bandName={Warm:'Warm (builders you know, with a project)',Unconfirmed:'Not confirmed warm: only an automatic reply is on record',Rough:'The Rough: find your diamonds',Callback:'Callbacks: a call you offered for Dec 1 or Dec 2'};
function gauge(label,pct,marks,max,val,note){
  return '<div class="g"><b>'+label+'</b><div>'+val+'</div><div class="tr">'+(pct!=null?'<em style="width:'+(100*pct/max)+'%"></em>':'')+marks.map(m=>'<i style="left:'+(100*m/max)+'%"></i>').join('')+'</div><div class="mut">'+note+'</div></div>';
}
const OUT='<div class="out">'+
 gauge('Project submissions this month',null,[10],10,'Not on record in this preview','Goal: 10 a month.')+
 gauge('Capital Review, of Project submissions',77,[80],100,'<b>77%</b> (20 of 26)','Ben, Mar to Nov 2026, HubSpot. Goal: above 80%.')+
 gauge('Replied or met, of cold builders attempted',25.2,[33,40],50,'<b>25.2%</b> (100 of 397)','Ben, May 2025 to Nov 2026; team 23%, same definition. Source: HubSpot, conversion read of 2026-11-27. Expected 33%, gold 40%.')+
 '<div class="gate"><b>Gate for +5 Rough slots</b><br>Every call logged, 90% of plays on time, 15 business days. Not on record yet.<div class="ladder">'+'<i></i>'.repeat(15)+'</div></div></div>';
let outOpen=false;
document.addEventListener('toggle',e=>{if(e.target.classList&&e.target.classList.contains('outd'))outOpen=e.target.open},true);
const H=()=>'<div class="prev">Preview, not allocated · Ben, Monday '+TODAY+' · day counts as of that day · '+N+' builders</div><details class="outd"'+(outOpen?' open':'')+'><summary><b>Outcomes:</b> Project submissions 10 a month goal (not on record here) · Capital Review 77% (goal above 80%) · Replied or met, of cold builders attempted, 25.2% (expected 33%) · Gate for +5 slots not on record <span class="mut">(click for detail and sources)</span></summary>'+OUT+'</details>';
function who(r){
  const cs=r.contacts;
  if(!cs.length) return '<div class="miss">Not on record (skip tracing on hold)</div>';
  const one=(c,big)=>{
    const ph=c.ph.length?c.ph.map(p=>'<a href="tel:'+esc(p.h)+'">'+esc(p.t)+'</a>').join(' · '):'<span class="miss">Phone not on record</span>';
    const em=c.em?'<a href="mailto:'+esc(c.em)+'">'+esc(c.em)+'</a>'+(big?' <a class="e1" href="'+EMAIL1+'" target="templates">Email 1 template</a>':''):'<span class="miss">Email not on record</span>';
    const fl=c.fl.map(f=>'<span class="bad">'+esc(f)+'</span>').join('');
    if(big) return '<div class="c1"><b>'+esc(c.n)+'</b><span class="ti">'+esc(c.t||'title not on record')+'</span>'+fl+'<div class="reach"><span>'+ph+'</span><span>'+em+'</span></div></div>';
    return '<div class="c2">Then: <b>'+esc(c.n)+'</b>, '+esc(c.t||'title not on record')+fl+' · '+ph+' · '+em+'</div>';
  };
  if(r.dual) return '<div class="dual">'+cs.map(c=>'<div><div class="src">At '+esc((c.em||'').split('@')[1]||'phone only')+'</div>'+one(c,true)+'</div>').join('')+'</div><div class="flag" style="margin-top:4px">Two companies may build this project: confirm which one on the call.</div>';
  return one(cs[0],true)+(cs[1]?one(cs[1],false):'')+(cs.length>2?'<div class="c2">+'+(cs.length-2)+' more in HubSpot</div>':'');
}
function lastTime(r){
  const l=r.last; let h;
  if(l.none) h='<div>No contact logged.</div>';
  else if(l.who==='Research note') h='<div><b>'+esc(l.date)+'</b> · Research note (ours, not a touch). '+esc(l.gist.replace(/^Research note:\s*/,''))+'</div><div class="src">Source: '+esc(l.src)+'</div>';
  else h='<div><b>'+esc(l.date)+'</b> · '+esc(l.type)+' · '+esc(l.who)+'. '+esc(l.gist)+'</div><div class="src">Source: '+esc(l.src)+'</div>';
  if(r.alt) h+='<div style="margin-top:3px"><b>'+esc(r.alt.date)+'</b> on the other company: '+esc(r.alt.gist)+'</div><div class="src">Source: '+esc(r.alt.src)+'</div>';
  if(r.hist.length) h+='<div style="margin-top:3px"><b>Past deals with us:</b> '+r.hist.map(esc).join('; ')+'</div>';
  return h;
}
function chips(r){
  return '<div class="chips">'+r.chips.map(c=>{
    const tip=c.k+' (deal field: '+(c.fi||'')+'): '+(c.s==='get'?'get this on the call':c.full)+(c.src?' (Source: '+c.src+')':'');
    return '<div class="chip '+c.s+'" tabindex="0" title="'+esc(tip)+'"><small>'+esc(c.k)+'</small><span>'+esc(c.v)+'</span>'+(c.src&&c.s!=='get'?'<em class="fsrc">'+esc(c.src)+'</em>':'')+'<em class="fld">Deal field: '+esc(c.fl||'')+'</em></div>';
  }).join('')+'</div><div class="legend">Check = on record, pre-filled with its source · ~ = partly on record, confirm · arrow = ask on this call</div>';
}
function subBlock(r){
  return '<div class="sec sub"><h5>They need capital &rarr; start the Project submission</h5>'+
   '<ol class="steps"><li>'+(r.id?'On this company in HubSpot, create a deal in the <b>Builder Deal Pipeline</b> at stage <b>New Submission</b>, and associate the contact you spoke with.':'<b>Ron adds the HubSpot company first</b>, then create the deal in the <b>Builder Deal Pipeline</b> at <b>New Submission</b>.')+'</li>'+
   '<li>Fill these on the call. Anything you cannot get yet goes in the deal note, and you set a callback date.</li>'+
   '<li>Then ask for the package: site plan or plat, unit mix, sources and uses, pro forma, draw schedule, sponsor track record.</li></ol>'+chips(r)+
   '<div class="src" title="Source file: runs/2026-11-28/rep-dashboard/submission-facts.md">Deal fields as filled on Avenue One deals in 2026. Current lender has no deal field: type it in the deal note.</div></div>';
}
function cadence(r){
  if(r.b==='Callback') return '<div class="cad">Not in the Monday order: call on the day you offered, then log it.</div>';
  if(r.b==='Unconfirmed') return '<div class="cad"><b>Not confirmed warm.</b> Not in a Loop. '+(r.dial?'Call and log it.':'Waits until there is a phone number.')+'</div>';
  if(r.b==='Warm') return '<div class="cad"><b>Warm:</b> '+(r.dial?'call today, then log it. ':'waits until there is a phone number. ')+'Warm builders are not in a Loop.</div>';
  const cur=r.dayn||1;
  return '<div class="cad"><b>The Loop: 6 touches in 15 business days, at least 3 calls.</b> '+LOOP.map(x=>'<span class="d'+(x[0]===cur&&r.dial?' on':'')+'">Day '+x[0]+' '+x[1]+'</span>').join('')+
    (r.dial?'<span class="mut" title="Cadence source: CLAUDE.md, Option A">Today: Day 1 call. Next: Day 3 email, Wed 2026-12-02.</span>':'<span class="mut">Day 1 waits until there is someone to call.</span>')+'</div>';
}
function warmWhy(r){
  if(r.b==='Rough') return '';
  const w=r.warm; if(!w) return '';
  return '<div class="whywarm"><b>Why warm:</b> '+esc(w.last)+': <i>'+esc(w.said)+'</i> · '+esc(w.lc)+' · '+esc(w.deals)+' <span class="src">Source: '+esc(w.src)+'</span></div>';
}
function banners(r){
  let h='';
  if(r.b==='Callback') h+='<div class="cbbar"><b>Callback, Dec 1 or Dec 2:</b> '+esc(r.cb)+' <span class="src">Source: '+esc(r.last.src)+'</span></div>';
  if(!r.dial) h+='<div class="nodial"><b>Can&#39;t dial yet: '+esc(r.nodial)+'.</b> Next: Ron&#39;s skip trace finds the contact. Skip this card for now; it stays in its place.</div>';
  return h;
}
function logBar(r){
  if(!r.dial) return '<span class="mut">Nothing to log until there is a phone number.</span>';
  const m=ST.marks[r.k];
  return '<span class="lbl">Called and logged in HubSpot as:</span>'+DISP.map(d=>'<button class="btn alt dsp'+(m===d?' on':'')+'" data-disp="'+d+'">'+(m===d?'&#10003; ':'')+d+'</button>').join('');
}
function file(r,extra){
  const hs=r.id?'<a class="btn" href="'+HS+r.id+'" target="hubspot" data-open="'+esc(r.k)+'">Open in HubSpot <kbd>O</kbd></a>':'<span class="btn off">No HubSpot company yet: Ron adds it</span>';
  const opener=Q1.replace('[project]',r.project);
  return '<div class="file"><div class="fh"><span class="tag '+(r.b==='Rough'||r.b==='Unconfirmed'?'':'warm')+'">'+(r.b==='Rough'?'The Rough':r.b==='Callback'?'Warm · callback':r.b==='Unconfirmed'?'Not confirmed warm':'Warm')+'</span><h4>'+esc(nice(r.n))+'</h4><span class="mut">'+esc(r.market)+'</span><div class="act">'+hs+'</div></div>'+
   '<div class="logrow">'+(extra||'')+logBar(r)+'</div>'+
   (ST.marks[r.k]==='Connected'?'<div class="conn"><b>Connected.</b> If they need capital, start the Project submission below and fill the call fields. <button class="btn" id="nx">Next &rarr;</button></div>':'')+banners(r)+cadence(r)+warmWhy(r)+
   r.flags.map(f=>'<div class="flag">'+esc(f)+'</div>').join('')+
   '<div class="cols"><div class="col">'+
     '<div class="sec"><h5>Who to reach</h5>'+who(r)+'</div>'+
     '<div class="sec"><h5>Why now</h5><div class="why">'+esc(r.why)+'</div>'+(r.also?'<div class="also">Also qualifying: '+esc(r.also)+'</div>':'')+'<div class="src">Source: county record via Keenan\'s sheet, snapshot 2026-11-24</div></div>'+
     '<div class="sec"><h5>Last time</h5>'+lastTime(r)+'</div>'+
     '<div class="sec"><h5>Opener (Q1)</h5><div class="opener">'+esc(opener)+'</div></div>'+
     '<div class="sec"><h5>Financing on record</h5><div class="fin">'+esc(r.fin)+'</div>'+(r.finsrc?'<div class="src">Source: '+esc(r.finsrc)+'</div>':'')+'</div>'+
     '<details class="sec"><summary class="h5">If the call goes well</summary><ol class="goals"><li>'+esc(Q2)+'</li><li>'+esc(Q3)+'</li></ol></details>'+
   '</div><div class="col">'+subBlock(r)+
   '</div></div>'+
   '<details class="sec" id="aftc"'+(ST.marks[r.k]==="Connected"?' open':'')+'><summary class="h5">After the call: set these 5 on the HubSpot call</summary><div class="after">'+
     '<div><b>Project stage</b><span>plat recorded, plan filed, building</span></div><div><b>Current lender</b><span>name, or none</span></div><div><b>Homes planned, next 12 months</b><span>a number</span></div><div><b>Call outcome</b><span>needed capital, had a lender, timing off, wrong person, dead</span></div><div><b>Callback date</b><span>the date they asked for</span></div></div>'+
     '<div class="src" style="margin-top:3px">If they need capital, the Project submission block above comes first. Keenan is building these 5 as HubSpot call fields; until they are there, write them in the call note in this order. Submission fields go in the deal.</div></details>'+
  '</div>';
}
function bindFile(el,r,after,nextFn){
  el.querySelectorAll('[data-disp]').forEach(b=>b.addEventListener('click',()=>{const d=b.dataset.disp;if(ST.marks[r.k]===d)delete ST.marks[r.k];else{ST.marks[r.k]=d;delete ST.skips[r.k]}save();after(ST.marks[r.k]===d,d)}));
  const nx=el.querySelector('#nx');if(nx&&nextFn)nx.addEventListener('click',nextFn);
}
function toSub(el){const pa=el.querySelector('#pa'),sub=el.querySelector('.sec.sub');if(pa&&sub)pa.scrollTop=sub.getBoundingClientRect().top-pa.getBoundingClientRect().top+pa.scrollTop-8}
const nextDial=(from)=>B.findIndex((x,j)=>j>from&&x.dial);
const sc=(el,fn)=>{const p=[...el.querySelectorAll('.pane')].map(x=>x.scrollTop);fn();el.querySelectorAll('.pane').forEach((x,i)=>{x.scrollTop=p[i]||0})};
function vis(pane,node){if(!pane||!node)return;const p=pane.getBoundingClientRect(),n=node.getBoundingClientRect();
  if(n.top<p.top+8)pane.scrollTop-=(p.top+8-n.top);else if(n.bottom>p.bottom-8)pane.scrollTop+=n.bottom-(p.bottom-8)}
const mk=r=>ST.marks[r.k]?'<span class="tick" title="Called and logged">&#10003; '+esc(ST.marks[r.k])+'</span>':'';
const handlers={};
/* 1 Next Up */
(function(){
  let skipOpen=false;const el=$('#wsA');
  const I=()=>ST.pos.a;
  const go=n=>{ST.pos.a=Math.max(0,Math.min(N,n));skipOpen=false;save();draw()};
  function draw(){sc(el,()=>{
    const i=I();
    const done=B.filter(r=>ST.marks[r.k]).length,sk=B.filter(r=>ST.skips[r.k]&&!ST.marks[r.k]).length;
    if(i>=N){el.innerHTML=H()+'<div class="body"><div class="file"><h4>End of the list</h4><p>'+done+' called and logged, '+sk+' skipped, of '+N+'. The morning run checks the log in HubSpot.</p><div><button class="btn alt" id="bk">Back <kbd>K</kbd></button></div></div></div>';
      el.querySelector('#bk').addEventListener('click',()=>go(N-1));return}
    const r=B[i],nx=B.slice(i+1,i+6);
    const skipUI=skipOpen?'<span class="lbl">Skip because:</span>'+SKIPWHY.map((w,k)=>(k===0&&r.dial)?'':'<button class="btn alt" data-skip="'+k+'">'+esc(w)+'</button>').join('')+'<button class="btn alt" id="skx">Cancel</button>':'<button class="btn alt" id="sk">Skip <kbd>S</kbd></button>';
    const stat=ST.marks[r.k]?'':(ST.skips[r.k]?'<span class="tag">Skipped: '+esc(ST.skips[r.k])+'</span>':'');
    const extra='<button class="btn alt" id="bk"'+(i===0?' disabled':'')+'>Back <kbd>K</kbd></button>'+skipUI+stat+'<span class="mut">'+(i+1)+' of '+N+'</span><span class="sepv"></span>';
    el.innerHTML=H()+'<div class="body b-next"><div class="pane" id="pa">'+file(r,extra)+'</div>'+
     '<div class="pane side"><h5>Up next (click one to jump)</h5>'+nx.map((x,k)=>'<div class="row" tabindex="0" data-j="'+(i+1+k)+'"><span class="no">'+x.o+'</span><b>'+esc(nice(x.n))+'</b><span class="sub">'+esc(x.project)+(x.b==='Callback'?' · callback Dec 1 or 2':'')+(x.dial?'':' · can&#39;t dial yet')+'</span></div>').join('')+'<div class="mut" style="margin-top:8px">'+done+' logged, '+sk+' skipped so far. Warm first, then the Rough, then callbacks. Your place is remembered in this browser.</div></div></div>';
    bindFile(el,r,(adv,d)=>{if(adv&&d!=='Connected')go(i+1);else{draw();if(adv)toSub(el)}},()=>go(i+1));
    const b=el.querySelector('#bk');if(b)b.addEventListener('click',()=>go(i-1));
    const s=el.querySelector('#sk');if(s)s.addEventListener('click',()=>{skipOpen=true;draw()});
    const x=el.querySelector('#skx');if(x)x.addEventListener('click',()=>{skipOpen=false;draw()});
    el.querySelectorAll('[data-skip]').forEach(q=>q.addEventListener('click',()=>{ST.skips[r.k]=SKIPWHY[+q.dataset.skip];save();go(i+1)}));
    el.querySelectorAll('[data-j]').forEach(q=>{const f=()=>go(+q.dataset.j);q.addEventListener('click',f);q.addEventListener('keydown',e=>{if(e.key==='Enter'){f();e.stopPropagation()}})});
  })}
  handlers[0]=e=>{const k=e.key.toLowerCase(),i=I();
    if(i>=N){if(k==='k'||k==='arrowleft'){go(N-1);return true}return false}
    if(k==='o'){openHS(B[i]);draw();return true}
    if(k==='s'){skipOpen=!skipOpen;draw();return true}
    if(k==='k'||k==='arrowleft'){go(i-1);return true}
    if(k==='j'||k==='arrowright'){go(i+1);return true}
    return false};
  window.drawA=draw;draw();
})();
/* 2 Day Sheet */
(function(){
  const el=$('#wsB');
  const I=()=>ST.pos.b;
  function row(r,idx){
    const first=r.contacts[0];
    const mark=(ST.marks[r.k]?'<span class="tick">&#10003; '+esc(ST.marks[r.k])+'</span>':'')+(ST.opened[r.k]&&!ST.marks[r.k]?'<span class="op" title="Opened in HubSpot, not logged yet">opened</span>':'')+(ST.skips[r.k]&&!ST.marks[r.k]?'<span class="op">skipped: '+esc(ST.skips[r.k])+'</span>':'')+(r.flags.length?'<span class="fg" title="Has a Before you call note">&#9888; note</span>':'')+(r.dial?'':'<span class="nd" title="'+esc(r.nodial)+'">no phone</span>')+(r.b==='Callback'?'<span class="cbm">Dec 1 or 2</span>':'');
    return '<div class="row'+(idx===I()?' cur':'')+(r.dial?'':' nodialrow')+'" tabindex="0" role="button" data-i="'+idx+'"><span class="no">'+r.o+'</span><b>'+esc(nice(r.n))+'</b><span class="sub">'+esc(r.project)+'</span><span class="sub">'+(first?esc(first.n):'No contact on record')+'</span>'+(mark?'<span class="mk">'+mark+'</span>':'')+'</div>'}
  function draw(){sc(el,()=>{
    const bands=['Warm','Unconfirmed','Rough','Callback'].map(b=>'<h5 class="band">'+bandName[b]+'</h5>'+B.map((r,k)=>[r,k]).filter(x=>x[0].b===b).map(x=>row(x[0],x[1])).join('')).join('');
    el.innerHTML=H()+'<div class="body b-day"><div class="pane lft" id="pl">'+bands+'</div><div class="pane" id="pa">'+file(B[I()],'')+'</div></div>';
    el.querySelectorAll('.row[data-i]').forEach(a=>{const f=()=>{ST.pos.b=+a.dataset.i;save();draw();if(innerWidth<=900)el.querySelector('#pa').scrollIntoView()};a.addEventListener('click',f);a.addEventListener('keydown',e=>{if(e.key===' '||e.key==='Enter'){e.preventDefault();f()}})});
    const goNext=()=>{const k=nextDial(I());if(k>=0){ST.pos.b=k;save()}draw();if(innerWidth<=900)el.querySelector('#pa').scrollIntoView()};
    bindFile(el,B[I()],(adv,d)=>{if(adv&&d!=='Connected')goNext();else{draw();if(adv)toSub(el)}},goNext);
    vis(el.querySelector('#pl'),el.querySelector('.row.cur'));
  })}
  function move(d){ST.pos.b=clamp(I()+d);save();draw()}
  handlers[1]=e=>{const k=e.key.toLowerCase();
    if(e.target&&e.target.closest&&e.target.closest('.row')&&(k==='enter')){e.target.blur&&0}
    if(k==='j'||k==='arrowdown'){move(1);return true} if(k==='k'||k==='arrowup'){move(-1);return true}
    if(k==='enter'||k==='o'){openHS(B[I()]);draw();return true} return false};
  window.drawB=draw;draw();
})();
/* 3 Slot Board */
(function(){
  const el=$('#wsC');
  const I=()=>ST.pos.c;
  const pips=r=>{const step=ST.marks[r.k]?1:0;return '<div class="pips" title="The Loop: '+LOOP.map(x=>'Day '+x[0]+' '+x[1]).join(', ')+'">'+LOOP.map((x,n)=>'<i class="'+(n<step?'done':(r.dial&&n===step?'due':''))+'" title="Day '+x[0]+' '+x[1]+'"></i>').join('')+'</div>'};
  function tile(r,idx){
    const m=(ST.marks[r.k]?'&#10003; ':'')+(ST.skips[r.k]&&!ST.marks[r.k]?'skip: ':'')+(ST.opened[r.k]&&!ST.marks[r.k]?'&#8226; ':'');
    const cls='tile'+(idx===I()?' cur':'')+(r.id?'':' nohs')+(r.dial?'':' nd')+(r.b==='Rough'?' rough':' wm');
    if(r.b==='Rough') return '<button class="'+cls+'" data-i="'+idx+'"><b>'+m+esc(nice(r.n))+'</b><span>'+esc(r.project)+(r.dial?'':' · can&#39;t dial yet')+'</span>'+pips(r)+'</button>';
    return '<button class="'+cls+'" data-i="'+idx+'"><b>'+m+esc(nice(r.n))+'</b><span>'+(r.b==='Callback'?'callback Dec 1 or 2':esc(r.project))+(r.dial?'':' · can&#39;t dial yet')+'</span></button>'}
  function draw(){sc(el,()=>{
    const part=b=>B.map((r,k)=>[r,k]).filter(x=>x[0].b===b).map(x=>tile(x[0],x[1])).join('');
    el.innerHTML=H()+'<div class="body b-slot"><div class="pane lft" id="pl"><h5 class="band">Warm (not in a Loop)</h5><div class="tiles">'+part('Warm')+'</div><h5 class="band">Not confirmed warm (automatic reply only)</h5><div class="tiles">'+part('Unconfirmed')+'</div><h5 class="band">The Rough: 15 slots</h5><div class="tiles">'+part('Rough')+'</div><div class="mut lg">Pips are the Loop: '+LOOP.map(x=>'Day '+x[0]+' '+x[1]).join(' · ')+'. Blue = due today. Dashed = can&#39;t dial yet.</div><h5 class="band">Callbacks, Dec 1 or Dec 2</h5><div class="tiles">'+part('Callback')+'</div></div><div class="pane" id="pa">'+file(B[I()],'<button class="btn alt" id="go">Next not opened <kbd>N</kbd></button>')+'</div></div>';
    el.querySelectorAll('.tile').forEach(t=>t.addEventListener('click',()=>{ST.pos.c=+t.dataset.i;save();draw();if(innerWidth<=900)el.querySelector('#pa').scrollIntoView()}));
    const g=el.querySelector('#go');if(g)g.addEventListener('click',next);
    const goNext=()=>{const k=nextDial(I());if(k>=0){ST.pos.c=k;save()}draw();if(innerWidth<=900)el.querySelector('#pa').scrollIntoView()};
    bindFile(el,B[I()],(adv,d)=>{if(adv&&d!=='Connected')goNext();else{draw();if(adv)toSub(el)}},goNext);
    vis(el.querySelector('#pl'),el.querySelector('.tile.cur'));
  })}
  function next(){const ok=r=>!ST.opened[r.k]&&!ST.marks[r.k]&&r.id&&r.dial&&r.b!=='Callback'&&r.k!==B[I()].k;const k=B.findIndex(r=>ok(r));if(k>=0){ST.pos.c=k;save();draw()}}
  function move(d){ST.pos.c=clamp(I()+d);save();draw()}
  handlers[2]=e=>{const k=e.key.toLowerCase();
    if(k==='arrowright'||k==='arrowdown'){move(1);return true} if(k==='arrowleft'||k==='arrowup'){move(-1);return true}
    if(k==='n'){next();return true} if(k==='enter'||k==='o'){openHS(B[I()]);draw();return true} return false};
  window.drawC=draw;draw();
})();
function redrawAll(){[window.drawA,window.drawB,window.drawC][cur]()}
const tabs=[...document.querySelectorAll('.tab')];let cur=0;
function show(i){cur=i;tabs.forEach((t,j)=>{t.setAttribute('aria-selected',j===i);$('#'+t.getAttribute('aria-controls')).hidden=j!==i});if(i<3)redrawAll()}
tabs.forEach((t,i)=>t.addEventListener('click',()=>show(i)));
document.addEventListener('keydown',e=>{
  if(e.metaKey||e.ctrlKey||e.altKey||/INPUT|TEXTAREA|SELECT/.test((e.target.tagName||'')))return;
  if((e.key==='Enter'||e.key===' ')&&e.target.closest&&e.target.closest('button,a,[role=button],[role=tab],[data-j]'))return;
  if(/^[1-4]$/.test(e.key)){show(+e.key-1);return}
  const h=handlers[cur];if(h&&h(e))e.preventDefault();
});
