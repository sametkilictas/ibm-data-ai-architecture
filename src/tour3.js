{
const D=JSON.parse(document.getElementById('dgdata').textContent);
let W=D.W,H=D.H;const NS='http://www.w3.org/2000/svg';
const $=id=>document.getElementById(id);
const svg=$('dg'),cv=$('cv'),cwrap=$('cwrap'),tip=$('tip'),info=$('info'),infoBody=$('infobody');
const chipRow=$('chips'),indRow=$('inds'),exbar=$('exbar'),tbar=$('tourbar'),tname=$('tname'),tstep=$('tstep');
const dots=$('dots'),playBtn=$('play'),card=$('tcard'),stage=$('stage');
const nodeEl={},edgeEl={},kids={};
function readView(){const Q=new URLSearchParams(location.search),L=k=>{const v=Q.get(k);return v?v.split(',').map(x=>x.trim()).filter(Boolean):null};
  return{inds:L('ind'),uc:L('uc'),depth:Q.get('depth')==='exec'?'exec':'arch'}}
let V=readView(),filterOn=!!(V.inds||V.uc);
const okInd=i=>!filterOn||!V.inds||V.inds.includes(D.inds[i].id);
function okUc(k){if(!filterOn||!V.uc)return true;const l=ucs();if(!l.some(u=>V.uc.includes(u.id)))return true;return V.uc.includes(l[k].id)}
svg.querySelectorAll('[data-id]').forEach(el=>nodeEl[el.dataset.id]=el);
svg.querySelectorAll('[data-e]').forEach(el=>edgeEl[el.dataset.e]=el);
for(const [id,n] of Object.entries(D.nodes)){if(n.p)(kids[n.p]=kids[n.p]||[]).push(id)}
const reduce=matchMedia('(prefers-reduced-motion: reduce)');
const beh=()=>reduce.matches?'auto':'smooth';
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let curRegs=[];
let dtab='conn',dmore=false,zoomL=false;
let ind=0,tour=-1,ts=-1,pinned=null,regSel=null,z=1,timer=null,playing=false,anim=null,lastB=null,dragging=false,moved=false,d0=null;
/* in the self-managed views a step that crosses a swapped part uses its own title, text and parts */
const vstep=s=>(window.RUN&&RUN.swap&&(s.sx||s.sn))?Object.assign({},s,{t:s.st||s.t,x:s.sx||s.x,n:s.sn||s.n,l:s.sn?(s.sl||[]):s.l,f:null}):s;
const ucs=()=>(D.inds[ind].tours||D.ucs).map(u=>Object.assign({},u,{steps:u.steps.map(vstep)}));
/* a swapped connection can end at another part */
const ends=e=>{const x=window.RUN&&RUN.edgeAlt(e);return (x&&x.ends)||D.edges[e].a};
const NUMW=['Zero','One','Two','Three','Four','Five','Six','Seven','Eight','Nine','Ten','Eleven','Twelve'];
const samp=e=>{const o=D.inds[ind].samp||{};return e in o?o[e]:D.samples[e]};

/* ---------- relations and focus ---------- */
function related(id){
  const fam=new Set([id]);if(D.nodes[id].p)fam.add(D.nodes[id].p);(kids[id]||[]).forEach(k=>fam.add(k));
  const es=Object.keys(D.edges).filter(e=>ends(e).some(a=>fam.has(a)));
  const ns=new Set([id]);(kids[id]||[]).forEach(k=>ns.add(k));
  if(LN==='det'){const ls=[];D.detail.lines.forEach((l,i)=>{if(fam.has(l.a)||fam.has(l.b)){ls.push(i);ns.add(l.a);ns.add(l.b)}});return {n:[...ns],e:[],l:ls}}
  es.forEach(e=>ends(e).forEach(a=>ns.add(a)));
  return {n:[...ns],e:es};
}
function focus(on,onE,ctx,ctxE,onL,ctxL){
  const N=new Set(on||[]),E=new Set(onE||[]),C=new Set(ctx||[]),CE=new Set(ctxE||[]);
  svg.classList.toggle('focus',!!(N.size||E.size));
  const par=new Set();N.forEach(i=>{const p=D.nodes[i]&&D.nodes[i].p;if(p)par.add(p)});
  for(const [id,el] of Object.entries(nodeEl)){el.classList.toggle('on',N.has(id));el.classList.toggle('ctx',!N.has(id)&&C.has(id));el.classList.toggle('onp',par.has(id))}
  for(const [id,el] of Object.entries(edgeEl)){el.classList.toggle('on',E.has(id));el.classList.toggle('ctx',!E.has(id)&&CE.has(id))}
  /* detailed lines: the ones asked for, or else every line whose two parts are lit */
  if(dlG){const L=onL?new Set(onL):null,CL=ctxL?new Set(ctxL):null,both=(S,l)=>S.has(l.a)&&S.has(l.b);D.detail.lines.forEach((l,i)=>{const on=L?L.has(i):both(N,l);dlEl[i].classList.toggle('on',on);dlEl[i].classList.toggle('ctx',!on&&(CL?CL.has(i):!L&&both(new Set([...N,...C]),l)))})}
}
function ucAll(i){const n=new Set(),e=new Set(),l=new Set();ucs()[i].steps.forEach(s=>{s.n.forEach(x=>n.add(x));s.e.forEach(x=>e.add(x));(s.l||[]).forEach(x=>l.add(x))});return {n:[...n],e:[...e],l:[...l]}}
/* detailed lines: a step or a tour also lights the parts its connections reach */
const lineEnds=ls=>{const o=[];(ls||[]).forEach(i=>{const l=D.detail.lines[i];o.push(l.a,l.b)});return o};
const litN=x=>LN==='det'?[...new Set([...x.n,...lineEnds(x.l)])]:x.n;
function regEdges(ns){const S=new Set(ns);return Object.keys(D.edges).filter(e=>ends(e).filter(a=>S.has(a)).length>=2)}
function restore(){
  if(tour>=0){const u=ucs()[tour],all=ucAll(tour),det=LN==='det';
    if(ts<0||ts>=u.steps.length)focus(litN(all),all.e,null,null,det?all.l:null);
    else{const s=u.steps[ts];focus(litN(s),s.e,litN(all),all.e,det?(s.l||[]):null,det?all.l:null)}return}
  if(pinned){if(pinned.startsWith('e:')){const e=pinned.slice(2);focus(ends(e),[e])}else if(pinned.startsWith('l:')){const i=+pinned.slice(2),l=D.detail.lines[i];focus([l.a,l.b],[],null,null,[i])}else{const r=related(pinned);focus(r.n,r.e,null,null,r.l)}return}
  if(regSel){focus(regSel,regEdges(regSel));return}
  focus();
}
const NN=i=>((window.RUN&&RUN.alt(i))||D.nodes[i]).n;
function names(ids,self){const out=[],skip=new Set([self,D.nodes[self].p,...(kids[self]||[])]);ids.forEach(i=>{if(!skip.has(i)&&!out.includes(NN(i)))out.push(NN(i))});return out.slice(0,8)}
function detail(id,full){
  const n=Object.assign({},D.nodes[id],(window.RUN&&RUN.alt(id))||{}),c=names(related(id).n,id);
  return `<p class="k">${esc(n.t)}</p><h4>${esc(n.n)}</h4><p>${esc(n.d)}</p>`+(n.r?`<p class="r">${esc(n.r)}</p>`:'')+
    (c.length?`<p class="c">Connects to ${esc(c.join(', '))}</p>`:'')+(full&&n.u?`<a href="${esc(n.u)}">Source</a>`:'')+(window.RUN?(full?RUN.info(id):RUN.brief(id)):'');
}
function edgeDetail(e,inTip){
  const ed=D.edges[e],s=samp(e),en=[...new Set(ends(e).map(a=>NN(a)))],EA=window.RUN&&RUN.edgeAlt(e);
  if(EA)return `<p class="k">Connection · self-managed route</p><h4>${esc(EA.title)}</h4><p class="c">Between ${esc(en.join(', '))}</p><p>${esc(EA.text)}</p><p class="runb">Shown instead of: ${esc(ed.t)}. The sample for the cloud service is hidden in this view.</p>`;
  const scr=s&&s.h?`<figure class="scr" aria-label="${esc('Illustrative screen: '+s.ht)}"><div class="scrbar">${esc(s.ht)}</div><div class="scrb">${s.h}</div></figure>`:'';
  return `<p class="k">Connection</p><h4>${esc(ed.t)}</h4><p class="c">Between ${esc(en.join(', '))}</p>`+
    (s?scr+`<p class="fmt">${esc(s.f)}</p><pre class="code${inTip&&scr?' short':''}">${esc(s.c)}</pre><p class="c">${scr?'Illustrative screen and payload, drawn for this page, not captured from a product.':'Illustrative sample.'}${s.n?' '+esc(s.n):''}</p>`+(inTip&&scr?'<p class="pinhint">Click the connection to pin it and read the full payload.</p>':''):'');
}
function productOf(id){const p=D.nodes[id].p||id;return D.nodes[p].n}

/* ---------- hover, click, details ---------- */
function placeTip(ev){const pad=16,w=tip.offsetWidth,h=tip.offsetHeight;let x=ev.clientX+pad,y=ev.clientY+pad;
  if(x+w>innerWidth-8)x=Math.max(8,ev.clientX-w-pad);if(y+h>innerHeight-8)y=Math.max(8,ev.clientY-h-pad);tip.style.left=x+'px';tip.style.top=y+'px'}
svg.addEventListener('pointerover',ev=>{
  if(ev.pointerType!=='mouse'||dragging)return;
  if(ev.target.closest('.mk')){tip.hidden=true;return}
  const ne=ev.target.closest('[data-id]'),ee=ev.target.closest('[data-e]');
  if(ne){const id=ne.dataset.id;if(tour<0&&!pinned){const r=related(id);focus(r.n,r.e,null,null,r.l)}tip.classList.remove('wide');tip.innerHTML=detail(id,false);tip.hidden=false;placeTip(ev)}
  else if(ee){const id=ee.dataset.e;if(tour<0&&!pinned)focus(ends(id),[id]);tip.classList.toggle('wide',!!samp(id));tip.innerHTML=edgeDetail(id,true);tip.hidden=false;placeTip(ev)}
  else{const le=ev.target.closest('[data-dl]');if(le){const i=+le.dataset.dl,l=D.detail.lines[i];if(tour<0&&!pinned)focus([l.a,l.b],[],null,null,[i]);tip.classList.remove('wide');tip.innerHTML=lineDetail(i);tip.hidden=false;placeTip(ev)}}
});
svg.addEventListener('pointermove',ev=>{if(!tip.hidden)placeTip(ev)});
svg.addEventListener('pointerout',ev=>{const to=ev.relatedTarget;if(to&&to.closest&&svg.contains(to)&&(to.closest('[data-id]')||to.closest('[data-e]')||to.closest('[data-dl]')))return;tip.hidden=true;if(tour<0)restore()});
function clearPinMark(){svg.querySelectorAll('.pin').forEach(e=>e.classList.remove('pin'))}
function pin(id){pinned=id;clearPinMark();(id.startsWith('e:')?edgeEl[id.slice(2)]:id.startsWith('l:')?dlEl[id.slice(2)]:nodeEl[id]).classList.add('pin');
  info.classList.toggle('wide',id.startsWith('e:'));infoBody.innerHTML=id.startsWith('e:')?edgeDetail(id.slice(2)):id.startsWith('l:')?lineDetail(+id.slice(2)):detail(id,true);info.hidden=false;tip.hidden=true;restore()}
function unpin(){clearPinMark();pinned=null;info.hidden=true;restore()}
function cardDetail(html,el){
  const box=card.querySelector('.tdetail');
  if(!box)return false;
  clearPinMark();if(el)el.classList.add('pin');
  box.innerHTML=html+'<br><button type="button" class="linkbtn" data-act="hidedetail">Back to the step</button>';box.hidden=false;
  card.querySelectorAll('.parts,.dv').forEach(p=>p.hidden=true);placeCard();return true;
}
function hideCardDetail(){const box=card.querySelector('.tdetail');if(box){box.hidden=true;box.innerHTML=''}card.querySelectorAll('.parts,.dv').forEach(p=>p.hidden=false);clearPinMark();
  if(zoomL){zoomL=false;const u=ucs()[tour],x=u&&u.steps[ts];if(x)frame(litN(x),x.e,true)}placeCard()}
svg.addEventListener('click',ev=>{
  if(moved){moved=false;return}
  const mk=ev.target.closest('.mk');if(mk){goStep(+mk.dataset.mark);return}
  const ne=ev.target.closest('[data-id]'),ee=!ne&&ev.target.closest('[data-e]'),le=!ne&&!ee&&ev.target.closest('[data-dl]');
  if(tour>=0){if(ne){if(!cardDetail(detail(ne.dataset.id,true),nodeEl[ne.dataset.id]))pin(ne.dataset.id)}
    else if(ee){if(!cardDetail(edgeDetail(ee.dataset.e),edgeEl[ee.dataset.e]))pin('e:'+ee.dataset.e)}
    else if(le){if(!cardDetail(lineDetail(+le.dataset.dl),le))pin('l:'+le.dataset.dl)}else hideCardDetail();return}
  if(ne)pin(ne.dataset.id);else if(ee)pin('e:'+ee.dataset.e);else if(le)pin('l:'+le.dataset.dl);else unpin();
});
svg.addEventListener('keydown',ev=>{
  if(ev.key!=='Enter'&&ev.key!==' ')return;
  const mk=ev.target.closest('.mk');if(mk){ev.preventDefault();goStep(+mk.dataset.mark);return}
  const ne=ev.target.closest('[data-id]');if(ne){ev.preventDefault();if(tour<0||!cardDetail(detail(ne.dataset.id,true),ne))pin(ne.dataset.id);return}
  const le=ev.target.closest('[data-dl]');if(le){ev.preventDefault();if(tour<0||!cardDetail(lineDetail(+le.dataset.dl),le))pin('l:'+le.dataset.dl)}
});
$('infox').addEventListener('click',unpin);

/* ---------- camera ---------- */
let full=false;
const fitZ=()=>full?Math.min(cv.clientWidth/W,cv.clientHeight/H):cv.clientWidth/W;
const topH=()=>{const t=document.querySelector('.top');return !full&&t&&getComputedStyle(t).position==='sticky'?t.offsetHeight:0};
const setHH=()=>{const t=document.querySelector('.top'),st=t&&getComputedStyle(t).position==='sticky';document.documentElement.style.setProperty('--hh',(st?t.offsetHeight:0)+'px')};
setHH();addEventListener('resize',setHH);
const clampZ=v=>Math.min(1.6,Math.max(Math.min(fitZ(),1),v));
const docked=()=>cwrap.clientWidth>=760;
function setZ(v){z=v;svg.style.width=(W*z)+'px';svg.style.height=(H*z)+'px'}
function layoutMode(){cv.classList.toggle('scrolly',full||tour>=0||innerWidth<900||z>fitZ()*1.02);card.classList.toggle('dock',docked())}
function applyZ(v,keep){const cx=(cv.scrollLeft+cv.clientWidth/2)/z,cy=(cv.scrollTop+cv.clientHeight/2)/z;setZ(clampZ(v));layoutMode();
  if(keep){cv.scrollLeft=cx*z-cv.clientWidth/2;cv.scrollTop=cy*z-cv.clientHeight/2}}
const defZ=()=>full||innerWidth>=900?fitZ():Math.max(fitZ(),.8);
$('zin').addEventListener('click',()=>applyZ(z*1.25,true));
$('zout').addEventListener('click',()=>applyZ(z/1.25,true));
$('zfit').addEventListener('click',()=>{applyZ(fitZ(),false);if(tour>=0)placeCard()});
cv.addEventListener('pointerdown',ev=>{if(ev.pointerType!=='mouse'||ev.button!==0)return;d0={x:ev.clientX,y:ev.clientY,l:cv.scrollLeft,t:cv.scrollTop};moved=false});
addEventListener('pointermove',ev=>{if(!d0)return;const dx=ev.clientX-d0.x,dy=ev.clientY-d0.y;if(!dragging&&Math.hypot(dx,dy)>5){dragging=true;cv.classList.add('drag');tip.hidden=true}
  if(dragging){cv.scrollLeft=d0.l-dx;cv.scrollTop=d0.t-dy}});
addEventListener('pointerup',()=>{if(dragging)moved=true;dragging=false;d0=null;cv.classList.remove('drag')});
function bbox(ids,eids){
  let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;
  [...ids.map(i=>nodeEl[i]),...(LN==='det'?[]:eids.map(i=>edgeEl[i]))].forEach(el=>{if(!el)return;const b=el.getBBox();x0=Math.min(x0,b.x);y0=Math.min(y0,b.y);x1=Math.max(x1,b.x+b.width);y1=Math.max(y1,b.y+b.height)});
  return x0<1e9?{x0,y0,x1,y1,w:x1-x0,h:y1-y0,cx:(x0+x1)/2,cy:(y0+y1)/2}:null;
}
function camTo(nz,sl,st){
  nz=clampZ(nz);if(anim)cancelAnimationFrame(anim);
  const z0=z,l0=cv.scrollLeft,t0=cv.scrollTop,dur=reduce.matches?0:650,t1=performance.now();
  const f=now=>{const k=dur?Math.min(1,(now-t1)/dur):1,e=k<.5?2*k*k:1-Math.pow(-2*k+2,2)/2;
    setZ(z0+(nz-z0)*e);cv.scrollLeft=l0+(sl-l0)*e;cv.scrollTop=t0+(st-t0)*e;
    if(k<1)anim=requestAnimationFrame(f);else{anim=null;placeCard()}};
  anim=requestAnimationFrame(f);
}
function frame(ids,eids,keep){
  const b=bbox(ids,eids);if(!b)return;lastB=b;
  const pad=46,bw=b.w+pad*2,bh=b.h+pad*2,cw=cv.clientWidth,ch=cv.clientHeight,dk=docked();
  const side=keep&&card.dataset.side?card.dataset.side:(b.cx>W*.56?'left':'right');card.dataset.side=side;
  const aw=dk?Math.max(240,cw-card.offsetWidth-48):cw;
  let nz=Math.min(aw/bw,ch/bh,1.25);if(!dk)nz=Math.max(nz,.55);
  const vx=dk?(side==='right'?aw/2:cw-aw/2):cw/2;
  const zz=clampZ(nz);camTo(zz,b.cx*zz-vx,b.cy*zz-ch/2);
}
function reveal(ids,eids){
  const b=bbox(ids,eids);if(!b)return;
  const head=document.querySelector('.stagehead'),sticky=getComputedStyle(head).position==='sticky',off=(sticky?head.offsetHeight:0)+topH();
  if(cv.scrollHeight>cv.clientHeight+4||cv.scrollWidth>cv.clientWidth+4){
    cv.scrollTo({left:b.cx*z-cv.clientWidth/2,top:b.cy*z-cv.clientHeight/2,behavior:beh()});
    if(!full){const r=cv.getBoundingClientRect();scrollTo({top:Math.max(0,r.top+scrollY-off-60),behavior:beh()})}
  }else if(!full){const r=svg.getBoundingClientRect();scrollTo({top:Math.max(0,scrollY+r.top+b.cy*z-(off+(innerHeight-off)/2)),behavior:beh()})}
}
function placeCard(){
  if(card.hidden||!docked()||!lastB)return;
  const cy=lastB.cy*z-cv.scrollTop,h=card.offsetHeight,max=cv.clientHeight-h-12;
  card.style.top=Math.max(12,Math.min(max,cy-h/2))+'px';
}

/* ---------- industry readings ---------- */
function setHash(h){try{history.replaceState(null,'',h?'#'+h:location.pathname+location.search)}catch(e){}}
function renderChips(){
  chipRow.innerHTML='<button type="button" class="chip" data-u="-1">Explore</button>'+ucs().map((u,k)=>`<button type="button" class="chip" data-u="${k}">${esc(u.name)}${u.acts?'<small>end to end</small>':''}</button>`).join('');
  chipRow.querySelectorAll('.chip').forEach(c=>{const k=+c.dataset.u;c.setAttribute('aria-pressed',String(k===tour));if(k>=0)c.hidden=!okUc(k)&&k!==tour});
  updSum();
  const ac=chipRow.querySelector(`.chip[data-u="${tour}"]`);if(ac)chipRow.scrollTo({left:ac.offsetLeft-chipRow.clientWidth/2+ac.offsetWidth/2});
}
function renderUcCards(){
  const I=D.inds[ind],list=ucs();
  $('uch').textContent=I.id==='cross'?`${NUMW[list.length]||list.length} questions the architecture has to answer`:`Questions the ${I.name.toLowerCase()} tours answer`;
  $('ucs').innerHTML=list.map((u,k)=>`<article class="uc"${okUc(k)?'':' hidden'}><p class="who">${esc(u.who)}</p><h3>${esc(u.q)}</h3><p class="meta">${esc(u.name)}, ${u.steps.length} steps</p><button type="button" class="trace" data-u="${k}">Take the tour</button></article>`).join('');
}
function renderRegs(){
  const I=D.inds[ind],C=window.CTRY,code=C?C.code:'global',where=C&&C.name;
  curRegs=code==='global'?[]:(C?C.cards(I.id):I.regs);
  $('regh').textContent=code==='global'?'Rules that shape this reading, by location':(I.id==='cross'?`Rules in ${where} that shape every reading`:`What shapes the ${I.name.toLowerCase()} reading in ${where}`);
  const rn=$('regnote');let note='';
  if(code==='global')note='Pick a location with the globe in the top bar to see its cyber, central bank, data protection and sector rules here.';
  else if(code==='ae'&&I.note)note=`${esc(I.note[0])} <a href="${esc(I.note[1])}">Source: ${esc(new URL(I.note[1]).hostname.replace(/^www\./,''))}</a>`;
  else if(I.id!=='cross'&&!curRegs.some(r=>r.sec))note=`No ${esc(I.name.toLowerCase())}-specific rule from an official source is listed for ${esc(where)} yet. The rules below reach every sector.`;
  if(C&&C.note()&&code!=='global')note+=(note?' ':'')+esc(C.note());
  rn.hidden=!note;rn.innerHTML=note;
  $('regs').innerHTML=curRegs.map((r,k)=>`<article class="reg${regSel&&regSel.k===k?' on':''}"><p class="sc">${C?C.chip(r):''}${esc(C?C.label:r.sc)}</p><h4>${esc(r.t)}</h4><p>${esc(r.x)}</p><div class="ra"><button type="button" class="btn sm" data-r="${k}" aria-pressed="false">Show on the diagram</button><a href="${esc(r.u)}">Source: ${esc(new URL(r.u).hostname.replace(/^www\./,''))}</a></div></article>`).join('');
  if(C)C.setInd(I.id);
}
function applyLabels(){
  const I=D.inds[ind];
  for(const [id,n] of Object.entries(D.nodes)){
    const lab=I.labels[id];if(n.bt!=null){const t=lab?lab[0]:n.bt,s=lab?lab[1]:n.bs,el=nodeEl[id];
      const t1=el.querySelector('.t1'),t2=el.querySelector('.t2');if(t1)t1.textContent=t;if(t2&&s!=null)t2.textContent=s;
      n.n=t;el.setAttribute('aria-label',t)}
    n.r=(I.roles&&I.roles[id])||n.r0;
  }
}
function setInd(k,quiet){
  if(tour>=0)exitTour(true);unpin();regSel=null;ind=k;
  indRow.querySelectorAll('.ib').forEach(b=>{const i=+b.dataset.i;b.setAttribute('aria-pressed',String(i===ind));b.hidden=!okInd(i)&&i!==ind});
  const ab=indRow.querySelector(`.ib[data-i="${ind}"]`);if(ab)indRow.scrollTo({left:ab.offsetLeft-indRow.clientWidth/2+ab.offsetWidth/2});
  applyLabels();renderChips();renderUcCards();renderRegs();
  exbar.textContent=D.inds[ind].sum+' Hover or tap a part for what it does, or a connection for an example of what flows through it.';
  restore();if(!quiet)setHash(ind?'reading-'+D.inds[ind].id:'');
}
indRow.addEventListener('click',ev=>{const b=ev.target.closest('.ib');if(b&&+b.dataset.i!==ind)setInd(+b.dataset.i)});
$('regs').addEventListener('click',ev=>{const b=ev.target.closest('[data-r]');if(!b)return;const k=+b.dataset.r,r=curRegs[k];if(!r)return;
  if(tour>=0)exitTour(true);unpin();
  if(regSel&&regSel.k===k){regSel=null}else{regSel=r.n.slice();regSel.k=k}
  document.querySelectorAll('.reg').forEach((a,i)=>{a.classList.toggle('on',!!regSel&&regSel.k===i);a.querySelector('[data-r]').setAttribute('aria-pressed',String(!!regSel&&regSel.k===i))});
  restore();if(regSel)reveal(regSel,regEdges(regSel));
});

/* ---------- tour ---------- */
function buildMarks(){
  clearMarks();const u=ucs()[tour],g=document.createElementNS(NS,'g');g.id='marks';const used={};
  u.steps.forEach((s,k)=>{const a=s.n[0],b=nodeEl[a].getBBox(),off=(used[a]=(used[a]||0)+1)-1;
    const m=document.createElementNS(NS,'g');m.setAttribute('class','mk');m.dataset.mark=k;m.setAttribute('tabindex','0');m.setAttribute('role','button');
    m.setAttribute('aria-label',`Step ${k+1}: ${s.t}`);m.setAttribute('transform',`translate(${b.x+off*26},${b.y})`);
    m.innerHTML=`<circle r="11"/><text text-anchor="middle" y="4">${k+1}</text>`;g.appendChild(m)});
  svg.appendChild(g);
}
function clearMarks(){const g=$('marks');if(g)g.remove()}
/* a journey groups its steps into acts: the act is named beside the step number, and the dots leave a gap between acts */
const actOf=(u,k)=>{let a=null;(u.acts||[]).forEach(x=>{if(x.at<=k)a=x});return a};
const stepLabel=(u,k)=>(u.acts?actOf(u,k).n+' \u00b7 ':'')+`Step ${k+1} of ${u.steps.length}`;
function buildDots(){const u=ucs()[tour];dots.innerHTML=u.steps.map((s,k)=>`<button type="button" class="dot${k&&u.acts&&u.acts.some(a=>a.at===k)?' a1':''}" data-k="${k}" aria-label="Step ${k+1}: ${esc(s.t)}"></button>`).join('')}
/* ---------- detailed lines: a step card that goes deeper ----------
   The card swaps its two chip lists for four tabs: every connection the step lights, its parts, where those parts run,
   and the rules of the chosen location that name them. */
const DTABS=[['conn','Connections'],['parts','Parts'],['run','Where it runs'],['rules','Rules']];
function stepRules(s){return curRegs.map((r,k)=>[r,k]).filter(([r])=>{const R=new Set(r.n);return s.n.some(p=>R.has(p)||R.has(D.nodes[p].p)||(kids[p]||[]).some(c=>R.has(c)))})}
function detPanel(s){
  const chip=id=>`<button type="button" class="pchip" data-node="${id}">${esc(NN(id))}</button>`;
  if(dtab==='parts')return `<div class="parts"><span class="pl">Tap a part to learn more</span>${[...new Set(s.n)].map(chip).join('')}</div>`;
  if(dtab==='run'){const g=new Map();[...new Set(s.n)].forEach(id=>{const w=window.RUN&&RUN.where&&RUN.where(id);if(!w)return;const key=w.lead+(w.alt?'. Self-managed route: '+w.alt:'');if(!g.has(key))g.set(key,[]);g.get(key).push(id)});
    if(!g.size)return '<p class="pl">The parts in this step are sources or consumers, so there is no deployment choice to make here.</p>';
    return (window.RUN?RUN.note(s.n):'')+[...g].map(([k,ids])=>`<div class="parts"><span class="pl">${esc(k)}</span>${ids.map(chip).join('')}</div>`).join('')}
  if(dtab==='rules'){const C=window.CTRY,code=C?C.code:'global';
    if(code==='global')return '<p class="pl">Rules differ from place to place. <button type="button" class="linkbtn inl" data-act="pickc">Pick a location</button> in the top bar to see the rules that name the parts in this step.</p>';
    const rs=stepRules(s);if(!rs.length)return `<p class="pl">No rule listed for ${esc(C.name)} names the parts in this step.</p>`;
    return `<span class="pl">${rs.length===1?'One rule':(NUMW[rs.length]||rs.length)+' rules'} in ${esc(C.name)} ${rs.length===1?'names':'name'} parts in this step</span>`+rs.slice(0,dmore?rs.length:4).map(([r,k])=>`<button type="button" class="crow" data-rule="${k}"><i class="k-pol"></i><span>${esc(r.t)}<small>${esc(r.sc||C.label)}</small></span></button>`).join('')+
      (rs.length>4&&!dmore?`<button type="button" class="linkbtn" data-act="morelines">Show all ${rs.length}</button>`:'')}
  const ls=s.l||[],cap=dmore?ls.length:5,X=D.detail;
  if(!ls.length)return '<p class="pl">No connection is drawn between the parts in this step. Tap a part on the diagram to see what it connects to.</p>';
  return `<span class="pl">${ls.length===1?'One connection':(NUMW[ls.length]||ls.length)+' connections'} in this step. Tap one to zoom in and read what moves.</span>`+
    ls.slice(0,cap).map(i=>{const l=X.lines[i];return `<button type="button" class="crow" data-line="${i}"><i class="k-${l.k}"></i><span>${esc(NN(l.a))} \u2192 ${esc(NN(l.b))}<small>${esc(l.l)} \u00b7 ${esc(X.kinds[l.k]||'')}</small></span></button>`}).join('')+
    (ls.length>cap?`<button type="button" class="linkbtn" data-act="morelines">Show all ${ls.length}</button>`:'');
}
function detBody(s){
  /* the note on a swapped part moves into Where it runs, and the tab counts it */
  const cnt={conn:(s.l||[]).length,parts:new Set(s.n).size,run:window.RUN?(RUN.note(s.n).match(/runnote/g)||[]).length:0,rules:stepRules(s).length};
  return `<div class="dv"><div class="dvt" role="tablist" aria-label="More on this step">${DTABS.map(([k,n])=>`<button type="button" role="tab" data-tab="${k}" aria-selected="${k===dtab}">${n}${cnt[k]?`<small>${cnt[k]}</small>`:''}</button>`).join('')}</div><div class="dvp" role="tabpanel">${detPanel(s)}</div></div>`;
}
/* the sample payload of the flow a connection belongs to: the step's own flows first, then any flow with both ends */
function lineSample(i,st){if(V.depth==='exec')return '';const l=D.detail.lines[i],has=e=>{const en=D.edges[e].a;return en.includes(l.a)&&en.includes(l.b)&&samp(e)&&!(window.RUN&&RUN.edgeAlt(e))};
  const e=(st?st.e:[]).find(has)||Object.keys(D.edges).find(has);if(!e)return '';const x=samp(e);
  return `<p class="fmt">${esc(x.f)}</p><pre class="code mini">${esc(x.c)}</pre><p class="c">Illustrative sample.${x.n?' '+esc(x.n):''}</p>`}
/* a step whose point depends on local rules: point to the selector, or count the chosen place's rules that name its parts */
function rulesLine(s){
  if(!s.r)return '';const C=window.CTRY;if(!C)return '';
  if(C.code==='global')return '<p class="rl">Rules differ from place to place. <button type="button" class="linkbtn inl" data-act="pickc">Pick a location</button> to see which apply.</p>';
  const n=stepRules(s).length;
  if(!n)return `<p class="rl">No rule listed here for ${esc(C.name)} names the parts in this step.</p>`;
  return `<p class="rl">In ${esc(C.name)}, ${n===1?'one rule names':(NUMW[n]||String(n)).toLowerCase()+' rules name'} the parts in this step. <button type="button" class="linkbtn inl" data-act="steprules">See ${n===1?'it':'them'}</button></p>`}
function stepRulesList(s){const C=window.CTRY,rs=stepRules(s);
  return `<p class="k">Rules \u00b7 ${esc(C.label)}</p><h4>${rs.length===1?'One rule names':(NUMW[rs.length]||rs.length)+' rules name'} the parts in this step</h4>`+
    rs.map(([r,k])=>`<button type="button" class="crow" data-rule="${k}"><i class="k-pol"></i><span>${esc(r.t)}<small>${esc(r.sc||C.label)}</small></span></button>`).join('')}
function ruleDetail(k){const r=curRegs[k],C=window.CTRY;if(!r)return '';
  return `<p class="k">Rule \u00b7 ${esc(r.sc||(C?C.label:''))}</p><h4>${esc(r.t)}</h4><p>${esc(r.x)}</p><a href="${esc(r.u)}" target="_blank" rel="noopener">Source: ${esc(new URL(r.u).hostname.replace(/^www\./,''))}</a>`}
function cardHTML(){
  const u=ucs()[tour],n=u.steps.length,prog='<div class="tprog"><span></span></div>';
  if(ts<0){const prods=[...new Set(ucAll(tour).n.map(productOf))];
    return `<p class="tk">${u.acts?`End-to-end journey, ${n} steps in ${u.acts.length} acts`:`Guided tour, ${n} steps`}, about ${Math.max(1,Math.round(n*20/60))} min</p><h3>${esc(u.q)}</h3><p>${esc(u.intro)}</p>`+
      `<p class="tw">Asked by ${esc(/^[A-Z]{2,}\b/.test(u.who)?u.who:u.who.charAt(0).toLowerCase()+u.who.slice(1))}. On this tour: ${esc(prods.join(', '))}.</p>`+
      (LN==='det'?'<p class="tw">Detailed lines are on. Each step lists its connections, where its parts run and the rules that name them.</p>':'<p class="tw">Turn on Detailed lines above the diagram to see every connection, where each part runs and the rules that apply, step by step.</p>')+
      `<div class="tnav"><button type="button" class="btn" data-act="exit">Not now</button><button type="button" class="btn pri" data-act="next">Start the tour</button></div>${prog}`}
  if(ts>=n){const all=ucs(),nx=all[(tour+1)%all.length];
    const li=(s,k)=>`<li><button type="button" data-step="${k}">${esc(s.t)}</button></li>`;
    const rec=u.acts?u.acts.map((a,i)=>{const to=i+1<u.acts.length?u.acts[i+1].at:n;return `<p class="actl">${esc(a.n)}</p><ol class="recap" start="${a.at+1}">${u.steps.slice(a.at,to).map((s,k)=>li(s,a.at+k)).join('')}</ol>`}).join(''):`<ol class="recap">${u.steps.map(li).join('')}</ol>`;
    return `<p class="tk">Tour complete</p><h3 class="tq">${esc(u.q)}</h3><p class="ta">${esc(u.a)}</p>${u.acts?'':'<p class="rt">What you traced</p>'}${rec}`+
      `<div class="tnav"><button type="button" class="btn" data-act="restart">Replay</button><button type="button" class="btn" data-act="exit">Explore freely</button><button type="button" class="btn pri" data-act="nexttour">Next tour: ${esc(nx.name)}</button></div>`}
  const s=u.steps[ts],parts=[...new Set(s.n)],flows=V.depth==='exec'?[]:s.e.filter(e=>samp(e)&&!(window.RUN&&RUN.edgeAlt(e)));
  /* a step that states a dated fact links to it on the facts page, in a new tab so the tour keeps its place */
  const srcs=s.f?` <a class="srcl" href="${esc(D.srcpage+(s.f.length>1?'#f='+s.f.join(','):'#fact-'+s.f[0]))}" target="_blank" rel="noopener">${s.f.length>1?'Sources':'Source'}</a>`:'';
  return `<p class="tk">${esc(stepLabel(u,ts))}</p><h3>${esc(s.t)}</h3><p>${esc(s.x)}${srcs}</p>`+(LN==='det'?'':rulesLine(s)+(window.RUN?RUN.note(s.n):''))+
    (LN==='det'?detBody(s):
    `<div class="parts"><span class="pl">In this step, tap a part to learn more</span>${parts.map(id=>`<button type="button" class="pchip" data-node="${id}">${esc(NN(id))}</button>`).join('')}</div>`+
    (flows.length?`<div class="parts"><span class="pl">What flows in this step</span>${flows.map(e=>`<button type="button" class="pchip flow" data-edge="${e}">${esc(samp(e).f)}</button>`).join('')}</div>`:''))+
    `<div class="tdetail" hidden></div>`+
    `<div class="tnav"><button type="button" class="btn" data-act="prev">Back</button><button type="button" class="btn pri" data-act="next">${ts===n-1?'Finish':'Next'}</button></div>${prog}`;
}
function stagger(ids){
  ids.forEach((id,i)=>{const el=nodeEl[id];if(!el)return;el.style.transitionDelay=reduce.matches?'0ms':(i*90)+'ms';el.classList.remove('ping');
    if(!reduce.matches)setTimeout(()=>{el.classList.add('ping');setTimeout(()=>el.classList.remove('ping'),950)},i*90)});
  setTimeout(()=>ids.forEach(id=>{if(nodeEl[id])nodeEl[id].style.transitionDelay=''}),ids.length*90+400);
}
function renderTour(scrollPage){
  const u=ucs()[tour],n=u.steps.length;
  renderChips();exbar.hidden=true;tbar.hidden=false;
  tname.textContent=u.name;tstep.textContent=ts<0?'Introduction':ts>=n?'Summary':stepLabel(u,ts);
  dots.querySelectorAll('.dot').forEach((d,k)=>{d.classList.toggle('cur',k===ts);d.classList.toggle('done',k<ts);d.setAttribute('aria-current',k===ts?'step':'false')});
  svg.querySelectorAll('.mk').forEach((m,k)=>{m.classList.toggle('cur',k===ts);m.classList.toggle('done',k<ts)});
  card.innerHTML=cardHTML();card.hidden=false;info.hidden=true;clearPinMark();
  restore();
  const all=ucAll(tour);
  if(ts>=0&&ts<n)stagger(u.steps[ts].n);
  zoomL=false;layoutMode();
  if(full){}
  else if(scrollPage){const head=document.querySelector('.stagehead'),sticky=getComputedStyle(head).position==='sticky';
    const target=(sticky?stage:head).getBoundingClientRect().top+scrollY-(sticky?head.offsetHeight+8:0)-topH()-(sticky?0:8);
    scrollTo({top:Math.max(0,target),behavior:beh()})}
  else if(!docked()){const r=cwrap.getBoundingClientRect(),hh=topH();if(r.top<hh||r.top>innerHeight*.3)scrollTo({top:Math.max(0,r.top+scrollY-hh-8),behavior:beh()})}
  if(ts<0||ts>=n)frame(litN(all),all.e);else frame(litN(u.steps[ts]),u.steps[ts].e);
  setHash('trace-'+u.id+(ts>=0&&ts<n?'-'+(ts+1):''));
  if(playing)schedule();
}
function startTour(i,k,scrollPage){unpin();regSel=null;document.querySelectorAll('.reg.on').forEach(a=>a.classList.remove('on'));stopPlay();tour=i;ts=(k==null?-1:k);
  document.body.classList.add('touring');svg.classList.add('tour');buildMarks();buildDots();renderChips();renderTour(scrollPage!==false)}
function exitTour(quiet){stopPlay();tour=-1;ts=-1;document.body.classList.remove('touring');svg.classList.remove('tour');clearMarks();card.hidden=true;lastB=null;
  clearPinMark();renderChips();exbar.hidden=false;tbar.hidden=true;restore();applyZ(defZ(),false);cv.scrollTop=0;cv.scrollLeft=0;
  if(!quiet)setHash(ind?'reading-'+D.inds[ind].id:'')}
function goStep(k){if(tour<0)return;const n=ucs()[tour].steps.length;ts=Math.max(-1,Math.min(n,k));dmore=false;renderTour(false)}
/* redraw the card in place, for a tab or a longer list */
function redrawCard(){if(tour<0||card.hidden)return;card.innerHTML=cardHTML();placeCard()}
function schedule(){
  clearTimeout(timer);const u=ucs()[tour],n=u.steps.length;if(ts>=n){stopPlay();return}
  const txt=ts<0?u.intro:u.steps[ts].x,ms=5000+txt.length*40;
  const bar=card.querySelector('.tprog span');if(bar){bar.style.transition='none';bar.style.width='0';void bar.offsetWidth;bar.style.transition=`width ${ms}ms linear`;bar.style.width='100%'}
  timer=setTimeout(()=>goStep(ts+1),ms);
}
function startPlay(){playing=true;playBtn.textContent='Pause';playBtn.setAttribute('aria-pressed','true');schedule()}
function stopPlay(){playing=false;clearTimeout(timer);playBtn.textContent='Play';playBtn.setAttribute('aria-pressed','false');const bar=card.querySelector('.tprog span');if(bar){bar.style.transition='none';bar.style.width='0'}}
playBtn.addEventListener('click',()=>playing?stopPlay():startPlay());
$('exit').addEventListener('click',()=>exitTour());
dots.addEventListener('click',ev=>{const d=ev.target.closest('.dot');if(d)goStep(+d.dataset.k)});
card.addEventListener('click',ev=>{
  const b=ev.target.closest('button');if(!b)return;
  if(b.dataset.node){cardDetail(detail(b.dataset.node,true),nodeEl[b.dataset.node]);return}
  if(b.dataset.edge){cardDetail(edgeDetail(b.dataset.edge),edgeEl[b.dataset.edge]);return}
  if(b.dataset.tab){dtab=b.dataset.tab;redrawCard();const t=card.querySelector(`[data-tab="${dtab}"]`);if(t)t.focus();return}
  if(b.dataset.line){const i=+b.dataset.line,l=D.detail.lines[i];stopPlay();cardDetail(lineDetail(i)+lineSample(i,ucs()[tour].steps[ts]),dlEl[i]);zoomL=true;frame([l.a,l.b],[],true);return}
  if(b.dataset.rule){cardDetail(ruleDetail(+b.dataset.rule),null);return}
  if(b.dataset.step){goStep(+b.dataset.step);return}
  const a=b.dataset.act;
  if(a==='next')goStep(ts+1);else if(a==='prev')goStep(ts-1);else if(a==='exit')exitTour();
  else if(a==='restart')goStep(0);else if(a==='nexttour')startTour((tour+1)%ucs().length,-1,false);else if(a==='hidedetail')hideCardDetail();
  else if(a==='morelines'){dmore=true;redrawCard()}
  else if(a==='steprules'){const st=ucs()[tour].steps[ts],rs=stepRules(st);cardDetail(rs.length===1?ruleDetail(rs[0][1]):stepRulesList(st),null)}
  else if(a==='pickc'){const c=$('ctry');if(c){if(full)setFull(false);c.focus();try{c.showPicker()}catch(e){}}}
});
chipRow.addEventListener('click',ev=>{const c=ev.target.closest('.chip');if(!c)return;const k=+c.dataset.u;if(k<0)exitTour();else startTour(k,-1,true)});
$('ucs').addEventListener('click',ev=>{const b=ev.target.closest('.trace');if(b)startTour(+b.dataset.u,-1,true)});
addEventListener('keydown',ev=>{
  if(ev.target.closest&&ev.target.closest('input,textarea,select'))return;
  if(ev.key==='Escape'){if(full&&!document.fullscreenElement){setFull(false);return}if(tour>=0)exitTour();else unpin();return}
  if(tour<0)return;
  if(ev.key==='ArrowRight'){ev.preventDefault();goStep(ts+1)}else if(ev.key==='ArrowLeft'){ev.preventDefault();goStep(ts-1)}
});
cv.addEventListener('scroll',()=>{if(!anim)placeCard()},{passive:true});
/* Reframe only when the canvas itself changes width. Its own scrollbar coming or going changes clientWidth but not
   offsetWidth; reframing on that made the zoom flip the scrollbar back, and the diagram never settled. */
let lastW=0;
new ResizeObserver(()=>{if(Math.abs(cv.offsetWidth-lastW)<=2)return;lastW=cv.offsetWidth;
  if(tour>=0){layoutMode();const u=ucs()[tour],n=u.steps.length,all=ucAll(tour);if(ts<0||ts>=n)frame(all.n,all.e);else frame(u.steps[ts].n,u.steps[ts].e)}
  else applyZ(defZ(),false)}).observe(cv);
applyZ(defZ(),false);
function fromHash(){
  const h=location.hash;let m=h.match(/^#trace-([a-z0-9]+)(?:-(\d+))?$/);
  if(m){for(let i=0;i<D.inds.length;i++){const list=D.inds[i].tours||D.ucs,k=list.findIndex(u=>u.id===m[1]);
      if(k>=0){if(i!==ind)setInd(i,true);startTour(k,m[2]?(+m[2]-1):-1,true);return true}}}
  m=h.match(/^#reading-([a-z]+)$/);
  if(m){const i=D.inds.findIndex(x=>x.id===m[1]);if(i>=0){setInd(i,true);return true}}
  return false;
}
addEventListener('hashchange',fromHash);
/* collapsible pickers, depth, starting view from the link, session setup */
const vs=$('vsum'),pick=$('pick');
function updSum(){const I=D.inds[ind];
  $('vsumt').textContent=`${I.name} reading · ${V.depth==='exec'?'Executive':'Architect'} depth${LN==='det'?' · Detailed lines':''}`;
  const f=$('filt');f.hidden=!filterOn;if(filterOn){const b=[];if(V.inds)b.push(`${V.inds.length} ${V.inds.length===1?'industry':'industries'}`);if(V.uc)b.push(`${V.uc.length} use cases`);$('filtt').textContent=`Starting view from your link: ${b.join(', ')}.`}
  document.querySelectorAll('.db').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.d===V.depth)));
  document.body.classList.toggle('exec',V.depth==='exec');
  document.querySelectorAll('a.wbl').forEach(a=>{const base=a.getAttribute('href').split('?')[0];a.setAttribute('href',base+(V.depth==='exec'?'?depth=exec':''))})}
vs.addEventListener('click',()=>{const o=pick.hidden;pick.hidden=!o;vs.setAttribute('aria-expanded',String(o))});
document.querySelectorAll('.db').forEach(b=>b.addEventListener('click',()=>{V.depth=b.dataset.d;updSum();if(tour>=0)renderTour(false)}));
$('showall').addEventListener('click',()=>{filterOn=false;setInd(ind,true);if(tour>=0)renderChips()});
const PRE=[{id:'exec',n:'Executive briefing',d:'Three cross-industry tours, without payload detail.',v:()=>({inds:null,uc:['audit','agents','customer360'],depth:'exec',run:'any'})},
  {id:'deep',n:'Architecture deep dive',d:'Every industry and tour, in full detail.',v:()=>({inds:null,uc:null,depth:'arch',run:'any'})},
  {id:'ind',n:'Industry workshop',d:'The current industry reading and its tours.',v:()=>({inds:[D.inds[ind].id],uc:null,depth:'arch',run:'any'})},
  {id:'sov',n:'Sovereign and regulated',d:'Government, healthcare and banking tours about control and location.',v:()=>({inds:['cross','government','health','banking'],uc:['models','pipeline','govcase','govshare','hlassist','hlresearch','bankcredit','bankkyc'],depth:'arch',run:'country'})}];
const sd=$('sdlg'),base=()=>location.href.split(/[?#]/)[0];
const allUc=()=>{const r=[];D.inds.forEach(I=>(I.tours||D.ucs).forEach(u=>{if(!r.includes(u.id))r.push(u.id)}));return r};
function linkFor(v){const p=new URLSearchParams();if(v.inds&&v.inds.length<D.inds.length)p.set('ind',v.inds.join(','));if(v.uc&&v.uc.length<allUc().length)p.set('uc',v.uc.join(','));if(v.depth==='exec')p.set('depth','exec');if(v.run&&v.run!=='any')p.set('run',v.run);if(LN==='det')p.set('lines','detailed');
  const q=p.toString().replace(/%2C/g,',');return base()+(q?'?'+q:'')}
function openSetup(){const cur=Object.assign({},filterOn?V:{inds:null,uc:null,depth:V.depth},{run:window.RUN?RUN.mode:'any'});
  const chk=(n,val,on,lab)=>`<label class="chk"><input type="checkbox" name="${n}" value="${esc(val)}" ${on?'checked':''}><span>${esc(lab)}</span></label>`;
  const groups=D.inds.map(I=>`<p class="subh">${esc(I.name)}</p><div class="setgrid">${(I.tours||D.ucs).map(u=>chk('uc',u.id,!cur.uc||cur.uc.includes(u.id),u.name)).join('')}</div>`).join('');
  const box=$('sdlgin');
  box.innerHTML=`<button class="x" type="button" aria-label="Close">&times;</button><p class="kick">Tailor the page to this audience</p><h3 id="sdlgt" tabindex="-1">Set up this session</h3>
  <p class="why">Choose what this audience sees first. The link only sets the starting view: anyone can still open everything else.</p>
  <h4>Start from a preset</h4><div class="presets">${PRE.map(p=>`<button type="button" class="preset" data-p="${p.id}" aria-pressed="false"><b>${esc(p.n)}</b><span>${esc(p.d)}</span></button>`).join('')}</div>
  <h4>Industry readings</h4><div class="setgrid">${D.inds.map(I=>chk('ind',I.id,!cur.inds||cur.inds.includes(I.id),I.name)).join('')}</div>
  <h4>Use case tours</h4>${groups}
  <h4>Depth</h4><div class="setgrid"><label class="chk"><input type="radio" name="depth" value="exec" ${cur.depth==='exec'?'checked':''}><span>Executive<small>Tours and screens, without payload samples</small></span></label><label class="chk"><input type="radio" name="depth" value="arch" ${cur.depth!=='exec'?'checked':''}><span>Architect<small>Everything, with sample payloads</small></span></label></div>
  <h4>Where it runs</h4><div class="setgrid">${(window.RUN?RUN.modes:[['any','Any']]).map(m=>`<label class="chk"><input type="radio" name="run" value="${m[0]}" ${(cur.run||'any')===m[0]?'checked':''}><span>${esc(m[1])}</span></label>`).join('')}</div>
  <h4>Link for this audience</h4><div class="linkrow"><input type="text" id="slink" readonly aria-label="Link for this audience"><button class="btn" type="button" id="scopy">Copy link</button></div><p class="copied" id="scmsg" aria-live="polite"></p>
  <div class="row"><button class="btn" type="button" id="scancel">Cancel</button><button class="btn pri" type="button" id="sapply">Apply to this page</button></div>`;
  const read=()=>{const g=n=>[...box.querySelectorAll(`input[name=${n}]:checked`)].map(x=>x.value);const inds=g('ind'),uc=g('uc');
    return{inds:inds.length===D.inds.length?null:inds,uc:uc.length===allUc().length?null:uc,depth:(box.querySelector('input[name=depth]:checked')||{}).value||'arch',run:(box.querySelector('input[name=run]:checked')||{}).value||'any'}};
  const upd=()=>{$('slink').value=linkFor(read());$('scmsg').textContent=''};
  box.addEventListener('change',()=>{box.querySelectorAll('.preset').forEach(p=>p.setAttribute('aria-pressed','false'));upd()});
  box.querySelectorAll('.preset').forEach(b=>b.addEventListener('click',()=>{const v=PRE.find(p=>p.id===b.dataset.p).v();
    box.querySelectorAll('input[name=ind]').forEach(x=>x.checked=!v.inds||v.inds.includes(x.value));box.querySelectorAll('input[name=uc]').forEach(x=>x.checked=!v.uc||v.uc.includes(x.value));
    box.querySelectorAll('input[name=depth]').forEach(x=>x.checked=x.value===v.depth);box.querySelectorAll('input[name=run]').forEach(x=>x.checked=x.value===(v.run||'any'));box.querySelectorAll('.preset').forEach(p=>p.setAttribute('aria-pressed',String(p===b)));upd()}));
  box.querySelector('.x').onclick=()=>sd.close();$('scancel').onclick=()=>sd.close();
  $('scopy').onclick=()=>{const t=$('slink'),ok=()=>{$('scmsg').textContent='Link copied.'};
    if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t.value).then(ok,()=>{t.select();try{document.execCommand('copy');ok()}catch(e){$('scmsg').textContent='Select the link and copy it.'}});else{t.select();try{document.execCommand('copy');ok()}catch(e){}}};
  $('sapply').onclick=()=>{const v=read();V=v;filterOn=!!(v.inds||v.uc);if(window.RUN)RUN.set(v.run,false);try{history.replaceState(null,'',linkFor(v)+location.hash)}catch(e){}
    sd.close();let i=ind;if(!okInd(i)){i=D.inds.findIndex((x,k)=>okInd(k));if(i<0)i=0}setInd(i,true);updSum()};
  upd();try{sd.showModal()}catch(e){sd.setAttribute('open','')}$('sdlgt').focus({preventScroll:true})}
$('setup').addEventListener('click',openSetup);
{const pb=$('poster');if(pb)pb.addEventListener('click',()=>{let p=$('posterprint');if(!p){p=document.createElement('div');p.id='posterprint';document.body.appendChild(p)}
  const c=svg.cloneNode(true);c.removeAttribute('id');c.removeAttribute('width');c.removeAttribute('height');c.removeAttribute('style');c.setAttribute('viewBox',`0 0 ${W} ${H}`);c.classList.remove('tour');
  c.querySelectorAll('.dim,.lit,.on,.sel,.pin').forEach(x=>x.classList.remove('dim','lit','on','sel','pin'));
  const lg=document.querySelector('.legend'),run=window.RUN&&RUN.mode!=='any'?' · '+RUN.modes.find(m=>m[0]===RUN.mode)[1]:'';
  p.innerHTML=`<div class="phead"><h1><b>IBM</b> Data and AI Platform Architecture</h1><p>${esc(D.inds[ind].name)} reading${run} · Not an official IBM publication · Interactive version: sametkilictas.github.io/ibm-data-ai-architecture</p></div>`;
  p.appendChild(c);if(lg)p.appendChild(lg.cloneNode(true));
  const theme=document.documentElement.dataset.theme;delete document.documentElement.dataset.theme;document.body.classList.add('printposter');
  const off=()=>{document.body.classList.remove('printposter');if(theme)document.documentElement.dataset.theme=theme;removeEventListener('afterprint',off)};addEventListener('afterprint',off);window.print();setTimeout(off,1500)})}
addEventListener('countrychange',()=>{if(regSel){regSel=null;if(tour<0)restore()}renderRegs();redrawCard()});
addEventListener('runchange',()=>{if(tour>=0){buildMarks();buildDots();renderTour(false)}else restore()});
const sec=$('architecture'),fb=$('zfull');
function refit(){if(tour>=0){layoutMode();const u=ucs()[tour],n=u.steps.length,all=ucAll(tour);if(ts<0||ts>=n)frame(litN(all),all.e);else frame(litN(u.steps[ts]),u.steps[ts].e);placeCard()}else{applyZ(defZ(),false);cv.scrollTop=0;cv.scrollLeft=0}}
function setFull(on){full=on;sec.classList.toggle('full',on);document.body.classList.toggle('archfull',on);document.body.style.overflow=on?'hidden':'';
  fb.setAttribute('aria-pressed',String(on));fb.textContent=on?'Exit full screen':'Full screen';fb.setAttribute('aria-label',on?'Exit full screen':'Show the diagram full screen');
  setTimeout(refit,60);setTimeout(refit,350);if(!on)sec.scrollIntoView({block:'start'})}
fb.addEventListener('click',()=>{if(!full){setFull(true);const de=document.documentElement;if(de.requestFullscreen)de.requestFullscreen().catch(()=>{})}
  else{if(document.fullscreenElement)document.exitFullscreen().catch(()=>{});setFull(false)}});
document.addEventListener('fullscreenchange',()=>{if(!document.fullscreenElement&&full)setFull(false)});

/* ---------- detailed lines: every part-to-part connection, routed when the page was built ---------- */
let LN=new URLSearchParams(location.search).get('lines')==='detailed'?'det':'sum',dlG=null;
const dlEl=[],GEO0={},cur={};
for(const id in nodeEl){const r=nodeEl[id].querySelector('rect');GEO0[id]=['x','y','width','height'].map(a=>+r.getAttribute(a));cur[id]=GEO0[id].slice()}
const srcH0=(()=>{const t=$('srch');return t?[+t.getAttribute('x'),+t.getAttribute('y')]:null})();
function lineDetail(i){const l=D.detail.lines[i],A=NN(l.a),B=NN(l.b);
  return `<p class="k">Connection · ${esc(D.detail.kinds[l.k]||'')}</p><h4>${esc(A)} to ${esc(B)}</h4><p class="c">${esc(l.l)}</p><p>${esc(l.w)}</p>`+
    (window.RUN&&(RUN.alt(l.a)||RUN.alt(l.b))?'<p class="runb">This line describes the cloud service. The self-managed route stands in its place in this view.</p>':'')}
function buildDL(){const X=D.detail;dlG=document.createElementNS(NS,'g');dlG.id='dl';
  let h='<defs>'+Object.keys(X.kinds).map(k=>`<marker id="dh-${k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="dmh k-${k}" d="M0 0L10 5L0 10z"/></marker>`).join('')+'</defs>';
  X.lines.forEach((l,i)=>{h+=`<g class="dle k-${l.k}" data-dl="${i}" tabindex="0" role="button" aria-label="${esc(NN(l.a)+' to '+NN(l.b)+', '+l.l)}"><path class="hit" d="${l.d}"/><path class="ln" d="${l.d}" marker-end="url(#dh-${l.k})"/>`;
    if(l.lab){const [x,y,w,hh,ls]=l.lab;h+=`<g class="dlab"><rect x="${(x-w/2).toFixed(1)}" y="${(y-hh/2).toFixed(1)}" width="${w}" height="${hh}" rx="4"/><text text-anchor="middle">${ls.map((t,k)=>`<tspan x="${x}" y="${(y-(ls.length-1)*6.5+4+k*13).toFixed(1)}">${esc(t)}</tspan>`).join('')}</text></g>`}
    h+='</g>'});
  dlG.innerHTML=h;svg.insertBefore(dlG,svg.querySelector('g.n:not(.ctn)'));dlG.querySelectorAll('[data-dl]').forEach(el=>dlEl[+el.dataset.dl]=el)}
/* move a part or layer to new geometry: its frame, its text and any tag on it follow */
function place(id,T){const g=nodeEl[id],C=cur[id],dx=T[0]-C[0],dy=T[1]-C[1],dw=T[2]-C[2],dh=T[3]-C[3];if(!dx&&!dy&&!dw&&!dh)return;const main=g.querySelector('rect');
  g.querySelectorAll('rect,text').forEach(el=>{const ax=el===main?0:el.closest('.dtagp')?1:el.tagName==='text'?({end:1,middle:.5}[el.getAttribute('text-anchor')]||0):0,X=el.getAttribute('x'),Y=el.getAttribute('y');
    const f=v=>String(Math.round(v*10)/10);if(X!==null)el.setAttribute('x',f(+X+dx+ax*dw));if(Y!==null)el.setAttribute('y',f(+Y+dy));
    if(el===main){el.setAttribute('width',f(+el.getAttribute('width')+dw));el.setAttribute('height',f(+el.getAttribute('height')+dh))}});
  cur[id]=T.slice()}
function setLines(m,quiet){LN=m==='det'?'det':'sum';const det=LN==='det';if(det&&!dlG)buildDL();
  const G=det?D.detail.nodes:GEO0;for(const id in nodeEl)if(G[id])place(id,G[id]);
  const sh=$('srch');if(sh&&srcH0){const a=G.src_db,b=GEO0.src_db;sh.setAttribute('x',srcH0[0]+a[0]-b[0]);sh.setAttribute('y',srcH0[1]+a[1]-b[1])}
  W=det?D.detail.W:D.W;H=det?D.detail.H:D.H;svg.setAttribute('viewBox',`0 0 ${W} ${H}`);
  svg.classList.toggle('det',det);document.body.classList.toggle('lndet',det);if(dlG)dlG.style.display=det?'':'none';
  document.querySelectorAll('.lnb').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.l===LN)));$('tdet').setAttribute('aria-pressed',String(det));
  $('lnote').textContent=det?`Every connection between two parts, ${D.detail.lines.length} in all, coloured by how fresh the data is. The diagram opens up to give each line room.`:'One line per flow between layers.';
  if(pinned&&pinned.startsWith(det?'e:':'l:'))unpin();
  if(tour>=0){buildMarks();card.innerHTML=cardHTML();refit()}else{setZ(z);applyZ(defZ(),false)}
  restore();updSum();
  if(!quiet)try{const u=new URL(location.href);if(det)u.searchParams.set('lines','detailed');else u.searchParams.delete('lines');history.replaceState(null,'',u.pathname+u.search+u.hash)}catch(e){}}
document.querySelectorAll('.lnb').forEach(b=>b.addEventListener('click',()=>{if(b.dataset.l!==LN)setLines(b.dataset.l)}));
$('tdet').addEventListener('click',()=>setLines(LN==='det'?'sum':'det'));
let i0=0;if(filterOn&&V.inds){const i=D.inds.findIndex((x,k)=>okInd(k));if(i>=0)i0=i}
setInd(i0,true);if(LN==='det')setLines('det',true);fromHash();updSum();

}
