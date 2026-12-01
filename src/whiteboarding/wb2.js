(()=>{
const D=JSON.parse(document.getElementById('wbdata').textContent);
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
const NS='http://www.w3.org/2000/svg';
const MODES=[{name:'Work back',part:'Part 1'},{name:'Add trust',part:'Part 2'},{name:'Walk forward',part:'Part 3'},{name:'Choose a path',part:'Part 4'}];
const NB=D.steps.filter(s=>s.mode==='back').length;
let mode=0,idx=0,ind=0;
const stepsOf=m=>m===0?D.steps.filter(s=>s.mode==='back'):m===1?D.steps.filter(s=>s.mode==='trust'):m===2?D.inds[ind].walk:D.journeys;
const gIdx=()=>mode===0?idx:mode===1?NB+idx:-1;
const cv=$('#cv'),cam=$('#cam'),svg=$('#svg'),card=$('#card'),pop=$('#pop'),dlg=$('#dlg'),wb=$('#wb');

/* what is drawn */
function withParents(s){[...s].forEach(k=>{let p=D.box[k]&&D.box[k][7];while(p){s.add(p);p=D.box[p][7]}});return s}
function drawnSet(){
  if(mode>=2)return new Set(D.all);
  const s=new Set(),back=stepsOf(0),lim=mode===0?idx:back.length-1;
  for(let i=0;i<=lim;i++)back[i].draw.forEach(x=>s.add(x));
  if(mode===1){const tr=stepsOf(1);for(let i=0;i<=idx;i++)tr[i].draw.forEach(x=>s.add(x))}
  return withParents(s);
}
function focusList(){const st=stepsOf(mode)[idx];if(mode<2)return st.hl;if(mode===2)return st.p;return st.lit||Object.keys(D.box)}
const curDraw=()=>mode<2?new Set(stepsOf(mode)[idx].draw):new Set();

/* camera */
let Z={s:1,x:0,y:0};
function bboxOf(ids){let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;ids.forEach(i=>{const b=D.box[i];if(!b)return;x0=Math.min(x0,b[0]);y0=Math.min(y0,b[1]);x1=Math.max(x1,b[0]+b[2]);y1=Math.max(y1,b[1]+b[3])});
  return x0>x1?[0,0,D.W,D.H]:[x0,y0,x1-x0,y1-y0]}
const fitAll=()=>Math.min((cv.clientWidth-24)/D.W,(cv.clientHeight-24)/D.H);
const minS=()=>cv.clientWidth<700?Math.max(fitAll(),0.78):fitAll();
function clampXY(s,x,y){const W=cv.clientWidth,H=cv.clientHeight,bw=D.W*s,bh=D.H*s;
  x=bw<=W?(W-bw)/2:Math.min(24,Math.max(W-bw-24,x));y=bh<=H?(H-bh)/2:Math.min(24,Math.max(H-bh-24,y));return[x,y]}
function setCam(s,x,y,anim){[x,y]=clampXY(s,x,y);Z={s,x,y};cam.style.transition=anim&&!RM?'transform .7s cubic-bezier(.3,.7,.2,1)':'none';cam.style.transform=`translate(${x}px,${y}px) scale(${s})`}
function camTo(bb,anim,pad,anchor){const W=cv.clientWidth,H=cv.clientHeight,p=pad||60;let s=Math.min((W-2*p)/bb[2],(H-2*p)/bb[3]);
  const tooBig=s<minS();s=Math.max(Math.min(s,mode===2?1.05:1.25),minS());let cx=bb[0]+bb[2]/2,cy=bb[1]+bb[3]/2;
  if(tooBig&&anchor){const a=D.box[anchor];if(a){cx=a[0]+a[2]/2;cy=a[1]+a[3]/2}}setCam(s,W/2-s*cx,H/2-s*cy,anim)}
function focusCam(anim){const ids=[...focusList()];if(mode<2)stepsOf(mode)[idx].co.forEach(c=>ids.push(c[0]));const bb=bboxOf(ids);
  const anchor=mode<2&&stepsOf(mode)[idx].co.length?stepsOf(mode)[idx].co[0][0]:ids[0];
  const ex=coBounds();if(ex){const x0=Math.min(bb[0],ex[0]),y0=Math.min(bb[1],ex[1]),x1=Math.max(bb[0]+bb[2],ex[0]+ex[2]),y1=Math.max(bb[1]+bb[3],ex[1]+ex[3]);camTo([x0,y0,x1-x0,y1-y0],anim,30,anchor)}else camTo(bb,anim,60,anchor)}
function zoomBy(f){const W=cv.clientWidth,H=cv.clientHeight,s2=Math.max(fitAll(),Math.min(2.4,Z.s*f));setCam(s2,W/2-(W/2-Z.x)*(s2/Z.s),H/2-(H/2-Z.y)*(s2/Z.s),true)}
$('#zin').onclick=()=>zoomBy(1.25);$('#zout').onclick=()=>zoomBy(0.8);$('#zfit').onclick=()=>camTo([0,0,D.W,D.H],true,12);$('#zfoc').onclick=()=>focusCam(true);

/* drag to pan; click a box or pin */
let drag=null;
cv.addEventListener('pointerdown',ev=>{if(ev.button!==0)return;drag={x:ev.clientX,y:ev.clientY,zx:Z.x,zy:Z.y,moved:false,t:ev.target}});
addEventListener('pointermove',ev=>{if(!drag)return;const dx=ev.clientX-drag.x,dy=ev.clientY-drag.y;
  if(!drag.moved&&Math.hypot(dx,dy)>5){drag.moved=true;cv.classList.add('drag')}
  if(drag.moved)setCam(Z.s,drag.zx+dx,drag.zy+dy,false)});
addEventListener('pointerup',()=>{if(!drag)return;const d=drag;drag=null;cv.classList.remove('drag');if(d.moved)return;
  const pin=d.t.closest&&d.t.closest('.pin.on');if(pin){openGuide(+pin.dataset.i);return}
  const g=d.t.closest&&d.t.closest('.b.on');if(g)openPop(g.dataset.k,g);else hidePop()});
cv.addEventListener('wheel',ev=>{if(!(ev.ctrlKey||ev.metaKey))return;ev.preventDefault();zoomBy(ev.deltaY<0?1.1:0.9)},{passive:false});

function openPop(k,g){const I=D.info[k],b=D.box[k];if(!I)return;
  const sub=b[5].replace(/\n/g,' ');
  pop.innerHTML=`<button class="x" type="button" aria-label="Close">&times;</button><p class="k">${esc(I[0])}</p><h4>${esc(b[4])}</h4>`+(sub?`<p class="k">${esc(sub)}</p>`:'')+`<p>${esc(I[1])}</p>`+(I[2]?`<p class="r">${esc(I[2])}</p>`:'')+(I[3]?`<a href="${esc(I[3])}">Source</a>`:'');
  pop.hidden=false;const wr=$('.cwrap').getBoundingClientRect(),r=g.getBoundingClientRect();
  let left=r.right-wr.left+8,top=r.top-wr.top;if(left+310>wr.width)left=Math.max(8,r.left-wr.left-318);if(left<8)left=8;
  top=Math.max(8,Math.min(top,cv.clientHeight-pop.offsetHeight-8));pop.style.left=left+'px';pop.style.top=top+'px';
  pop.querySelector('.x').onclick=hidePop;pop.querySelector('.x').focus({preventScroll:true})}
function hidePop(){pop.hidden=true}
$$('#cam .b').forEach(g=>g.addEventListener('keydown',ev=>{if((ev.key==='Enter'||ev.key===' ')&&g.classList.contains('on')){ev.preventDefault();openPop(g.dataset.k,g)}}));
$$('#cam .pin').forEach(g=>g.addEventListener('keydown',ev=>{if(ev.key==='Enter'||ev.key===' '){ev.preventDefault();openGuide(+g.dataset.i)}}));

/* pointers */
let coB=null;
function coBounds(){return coB}
function renderCallouts(){const g=$('#co');g.innerHTML='';coB=null;if(mode>1)return;
  const st=stepsOf(mode)[idx];let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;
  st.co.forEach((c,i)=>{const b=D.box[c[0]];if(!b)return;const w=236,gap=46;
    const fo=document.createElementNS(NS,'foreignObject');fo.setAttribute('width',w);fo.setAttribute('height',10);
    fo.innerHTML=`<div xmlns="http://www.w3.org/1999/xhtml" class="cob"><b>${i+1}</b>${esc(c[1])}</div>`;g.appendChild(fo);
    const h=Math.max(30,fo.firstChild.offsetHeight||48);fo.setAttribute('height',h+4);
    let x,y,s=c[2];
    if(s==='r'){x=b[0]+b[2]+gap;y=b[1]+b[3]/2-h/2}else if(s==='l'){x=b[0]-gap-w;y=b[1]+b[3]/2-h/2}
    else if(s==='t'){x=b[0]+b[2]/2-w/2;y=b[1]-gap-h}else{x=b[0]+b[2]/2-w/2;y=b[1]+b[3]+gap}
    x=Math.max(6,Math.min(D.W-w-6,x));y=Math.max(6,Math.min(D.H-h-6,y));fo.setAttribute('x',x);fo.setAttribute('y',y);
    let sx,sy,ex,ey,nx,ny;
    if(s==='r'){sx=x;sy=y+h/2;ex=b[0]+b[2];ey=b[1]+b[3]/2;nx=-1;ny=0}else if(s==='l'){sx=x+w;sy=y+h/2;ex=b[0];ey=b[1]+b[3]/2;nx=1;ny=0}
    else if(s==='t'){sx=x+w/2;sy=y+h;ex=b[0]+b[2]/2;ey=b[1];nx=0;ny=1}else{sx=x+w/2;sy=y;ex=b[0]+b[2]/2;ey=b[1]+b[3];nx=0;ny=-1}
    const k=Math.max(18,Math.hypot(ex-sx,ey-sy)*.45);
    const p=document.createElementNS(NS,'path');p.setAttribute('class','co-l');p.setAttribute('d',`M${sx},${sy} C${sx+nx*k},${sy+ny*k} ${ex-nx*k},${ey-ny*k} ${ex},${ey}`);
    const dt=document.createElementNS(NS,'circle');dt.setAttribute('class','co-d');dt.setAttribute('cx',ex);dt.setAttribute('cy',ey);dt.setAttribute('r',4.5);
    g.insertBefore(p,fo);g.appendChild(dt);
    x0=Math.min(x0,x);y0=Math.min(y0,y);x1=Math.max(x1,x+w);y1=Math.max(y1,y+h)});
  if(x1>x0){const bb=bboxOf(focusList());coB=[Math.min(x0,bb[0]),Math.min(y0,bb[1]),Math.max(x1,bb[0]+bb[2])-Math.min(x0,bb[0]),Math.max(y1,bb[1]+bb[3])-Math.min(y0,bb[1])]}}

/* forward walk: a smooth curve through the parts */
let raf=0;
function center(k){const b=D.box[k];return[b[0]+b[2]/2,b[1]+b[3]/2]}
function smooth(P){if(P.length<2)return'';let d=`M${P[0][0]},${P[0][1]}`;for(let i=0;i<P.length-1;i++){const p0=P[i-1]||P[i],p1=P[i],p2=P[i+1],p3=P[i+2]||p2;
  d+=` C${p1[0]+(p2[0]-p0[0])/6},${p1[1]+(p2[1]-p0[1])/6} ${p2[0]-(p3[0]-p1[0])/6},${p2[1]-(p3[1]-p1[1])/6} ${p2[0]},${p2[1]}`}return d}
function runDot(){cancelAnimationFrame(raf);const dot=$('#dot'),trail=$('#trail');
  if(mode!==2){dot.style.display='none';trail.setAttribute('d','');return}
  trail.setAttribute('d',smooth(stepsOf(2)[idx].p.map(center)));dot.style.display='block';
  const L=trail.getTotalLength();if(RM||!L){const p=trail.getPointAtLength(L);dot.setAttribute('cx',p.x);dot.setAttribute('cy',p.y);return}
  const dur=Math.max(1400,L*3.2),total=dur+900,t0=performance.now();
  const f=now=>{const t=Math.max(0,now-t0)%total;let u=Math.min(1,t/dur);u=u<.5?2*u*u:1-Math.pow(-2*u+2,2)/2;
    const p=trail.getPointAtLength(L*u);dot.setAttribute('cx',p.x);dot.setAttribute('cy',p.y);raf=requestAnimationFrame(f)};raf=requestAnimationFrame(f)}

/* industry */
function applyInd(){const I=D.inds[ind];
  Object.keys(D.box).forEach(k=>{if(!/^(pe_|or_agents|src_|p_cc$)/.test(k))return;const g=document.getElementById('b-'+k);if(!g)return;const t=g.querySelector('.t2');
    if(t)t.textContent=(I.c[k]||I.s[k]||D.box[k][5].split('\n')[0])});
  $$('.ib').forEach((b,i)=>b.setAttribute('aria-pressed',i===ind))}

/* decision guide and how-to dialogs */
function showDlg(html){$('#dlgin').innerHTML=`<button class="x" type="button" aria-label="Close">&times;</button>`+html;$('#dlgin .x').onclick=()=>dlg.close();
  if(!dlg.open){try{dlg.showModal()}catch(e){dlg.setAttribute('open','')}}$('#dlgin').scrollTop=0;const h=$('#dlgt');if(h)h.focus({preventScroll:true})}
function openGuide(gi){const s=D.steps[gi];if(!s)return;
  const t=s.cmp;const tbl=`<div class="tw"><table><thead><tr>${t[0].map(c=>`<th scope="col">${esc(c)}</th>`).join('')}</tr></thead><tbody>${t[1].map(r=>`<tr><th scope="row">${esc(r[0])}</th>${r.slice(1).map((c,i)=>`<td data-l="${esc(t[0][i+1])}">${esc(c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
  showDlg(`<p class="kick">Decision point ${gi+1} of ${D.steps.length}</p><h3 id="dlgt" tabindex="-1">${esc(s.t)}</h3><p class="why">${esc(s.why)}</p>`+
    `<h4>Compare the options</h4>${tbl}<h4>What follows from the choice</h4><ul>${s.then.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>`+
    `<h4>Decide</h4><p>${esc(s.r)}</p>`+
    `<div class="row">${gi!==gIdx()?`<button class="btn" type="button" id="dgo">Go to this step</button>`:''}<button class="btn pri" type="button" id="dok">Back to the board</button></div>`);
  const go=$('#dgo');if(go)go.onclick=()=>{dlg.close();if(gi<NB){mode=0;idx=gi}else{mode=1;idx=gi-NB}render(true,true)};$('#dok').onclick=()=>dlg.close()}
const LEG=[...document.querySelectorAll('.legend li')].map(li=>li.outerHTML).join('');
function openHow(){showDlg(`<p class="kick">Before you start</p><h3 id="dlgt" tabindex="-1">How to read the board</h3>
  <p class="why">The board uses the same containers as the full architecture. Part 1 starts with the people and apps at the bottom right and works back to the sources on the left. Each step draws only the part it decides.</p>
  <h4>What you see</h4><ul><li><b>Numbered pins</b> mark decision points. Open one to compare the options and see what each choice leads to.</li>
  <li><b>Blue callouts</b> point at the parts that matter in the current step.</li><li><b>Cards</b> are services, <b>cylinders</b> hold data, and the <b>slab</b> at the bottom is the Red Hat OpenShift platform everything runs on.</li>
  <li><b>Coloured stripes</b> on the consumers show how fresh their data must be.</li><li>Click any box for what it does and its source.</li></ul>
  <h4>Lines</h4><ul class="legend2">${LEG}</ul>
  <h4>Moving around</h4><ul><li>Right and left arrow keys step through. Drag to move; use + and − to zoom.</li><li>Present full screen hides everything but the board and the notes. Escape leaves it.</li></ul>
  <div class="row"><button class="btn" type="button" id="dok">Close</button><button class="btn pri" type="button" id="dstart">Start at step 1</button></div>`);
  $('#dok').onclick=()=>dlg.close();$('#dstart').onclick=()=>{dlg.close();mode=0;idx=0;render(true,true)}}
$('#howto').onclick=openHow;

/* card */
const srcs=l=>l.length?`<p class="srcs">Sources: ${l.map(s=>`<a href="${esc(s[1])}">${esc(s[0])}</a>`).join('')}</p>`:'';
const archLink=(h,txt)=>`<a class="arch" href="${esc(D.arch)}#trace-${esc(h)}">${esc(txt)}</a>`;
function cardHTML(){const list=stepsOf(mode),st=list[idx],M=MODES[mode],I=D.inds[ind];
  const kick=`${M.part}: ${M.name}${mode===2?' in '+esc(I.name.toLowerCase()):''} · ${mode===3?'Path':'Step'} ${idx+1} of ${list.length}`;
  let h=`<p class="kick">${kick}</p>`;
  if(mode<2){const ex=I.ex[st.id],gi=gIdx();
    h+=`<h3 id="ctitle" tabindex="-1">${esc(st.t)}</h3><button class="guide" type="button" id="openguide"><span class="pn">${gi+1}</span>Open the decision guide: compare the options and what each one leads to</button>`+
      `<p class="plain">${esc(st.p)}</p><div class="opts">`+
      st.o.map(o=>`<div class="opt"><b>${esc(o[0])}</b><span>${esc(o[1])}</span>${o[2].length?`<span class="pcs">${o[2].map(c=>`<a class="pc" href="${esc(c[1])}">${esc(c[0])}</a>`).join('')}</span>`:''}</div>`).join('')+'</div>'+
      `<p class="rule"><b>Decide.</b> ${esc(st.r)}</p><p class="avoid"><b>Avoid.</b> ${esc(st.a)}</p>`+
      (ex?`<p class="ex"><b>In ${esc(I.name.toLowerCase())}.</b> ${esc(ex)}</p>`:'')+`<p class="ask"><b>Ask the room.</b> ${esc(st.q)}</p>`+
      `<details><summary>Architect detail</summary><ul>${st.d.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>${srcs(st.src)}</details>`+archLink(st.arch,'See this step in the full architecture');
  }else if(mode===2){
    h+=`<h3 id="ctitle" tabindex="-1">${esc(st.t)}</h3><p class="plain">${esc(st.x)}</p><p class="hint">The blue dot carries one record across the board. Switch the industry above to follow another.</p>`+
      (idx===list.length-1?`<p class="rule"><b>Check the loop.</b> The record started at a source and reached a consumer through the parts chosen in Parts 1 and 2. If a step needed something missing from the board, add it now.</p>`:'')+
      archLink(I.arch+'-1',`Follow the ${I.id==='cross'?'customer 360':I.name.toLowerCase()} tour in the full architecture`);
  }else{
    h+=`<div class="pbtns" role="group" aria-label="Paths">${list.map((j,i)=>`<button type="button" class="pbtn" data-j="${i}" aria-pressed="${i===idx}">${esc(j.name)}</button>`).join('')}</div>`+
      `<h3 id="ctitle" tabindex="-1">${esc(st.name)}</h3><p class="plain"><b>Fits when.</b> ${esc(st.fits)}</p>`+
      `<ol class="phases">${st.ph.map(p=>`<li><b>${esc(p[0])}</b><ul>${p[1].map(x=>`<li>${esc(x)}</li>`).join('')}</ul></li>`).join('')}</ol>`+
      `<p class="rule"><b>Defer.</b> ${esc(st.defer)}</p><p class="rule"><b>Move on when.</b> ${esc(st.sig)}</p><p class="avoid"><b>Watch for.</b> ${esc(st.watch)}</p>`+
      `<details><summary>Sources</summary>${srcs(st.src)}</details>`+(st.id==='sovereign'?`<a class="arch" href="${esc(D.arch)}#reading-government">See the UAE and GCC regulation cards</a>`:'');
  }
  const last=mode===3&&idx===list.length-1,first=mode===0&&idx===0,nxt=idx<list.length-1?'Next':mode<3?`Next: ${MODES[mode+1].name}`:'Next';
  return h+`<div class="cnav"><button class="btn" type="button" id="cprev" ${first?'disabled':''}>Back</button><button class="btn pri" type="button" id="cnext" ${last?'disabled':''}>${nxt}</button></div>`}

function render(anim=true,focusCard=false){
  const list=stepsOf(mode);idx=Math.max(0,Math.min(idx,list.length-1));
  const drawn=drawnSet(),foc=new Set(focusList()),cd=curDraw();
  svg.classList.toggle('strong',mode>=2);
  $$('#cam [data-k]').forEach(el=>{const k=el.dataset.k,on=drawn.has(k),isE=el.classList.contains('e'),isC=el.classList.contains('ctn');
    el.classList.toggle('on',on);const hl=on&&!isE&&foc.has(k);el.classList.toggle('hl',hl);el.classList.toggle('cur',on&&isE&&cd.has(k));
    let dim=on&&!hl;if(isE)dim=on&&!cd.has(k);if(k==='fresh')dim=false;if(isC&&mode<2)dim=on&&![...foc].some(f=>{let p=D.box[f]&&D.box[f][7];while(p){if(p===k)return true;p=D.box[p][7]}return false});
    el.classList.toggle('dim',dim)});
  const gi=gIdx();$$('.pin').forEach(p=>{const i=+p.dataset.i;p.classList.toggle('on',mode>=2||i<=gi);p.classList.toggle('cur',i===gi)});
  $$('.tab').forEach((t,i)=>t.setAttribute('aria-pressed',i===mode));
  $('#dots').innerHTML=list.map((s,i)=>`<button class="dot ${i<idx?'done':''} ${i===idx?'cur':''}" type="button" data-i="${i}" aria-label="${mode===3?'Path':'Step'} ${i+1}: ${esc(s.t||s.name)}" ${i===idx?'aria-current="step"':''}></button>`).join('');
  card.innerHTML=cardHTML();$('#cprev').onclick=prev;$('#cnext').onclick=next;
  const og=$('#openguide');if(og)og.onclick=()=>openGuide(gIdx());
  $$('.pbtn').forEach(b=>b.onclick=()=>{idx=+b.dataset.j;render(true,true)});
  hidePop();renderCallouts();runDot();requestAnimationFrame(()=>focusCam(anim));
  const h=mode===0?`#back-${idx+1}`:mode===1?`#trust-${idx+1}`:mode===2?`#forward-${D.inds[ind].id}-${idx+1}`:`#path-${list[idx].id}`;
  if(location.hash!==h)history.replaceState(null,'',h);
  if(focusCard){card.scrollTop=0;const t=$('#ctitle');if(t&&!wb.classList.contains('present'))t.focus({preventScroll:true})}}
function next(){const list=stepsOf(mode);if(idx<list.length-1)idx++;else if(mode<3){mode++;idx=0}else return;render(true,true)}
function prev(){if(idx>0)idx--;else if(mode>0){mode--;idx=stepsOf(mode).length-1}else return;render(true,true)}
$$('.tab').forEach((t,i)=>t.onclick=()=>{mode=i;idx=0;render(true,true)});
$('#dots').addEventListener('click',ev=>{const b=ev.target.closest('.dot');if(b){idx=+b.dataset.i;render(true,true)}});
$$('.ib').forEach((b,i)=>b.onclick=()=>{ind=i;applyInd();render(true)});

/* present mode */
const pb=$('#present'),nb=$('#notes');
function setPresent(on){wb.classList.toggle('present',on);pb.setAttribute('aria-pressed',on);pb.textContent=on?'Exit full screen':'Present full screen';nb.hidden=!on;
  document.body.style.overflow=on?'hidden':'';setTimeout(()=>focusCam(false),90)}
pb.onclick=()=>{const on=!wb.classList.contains('present');
  if(on){setPresent(true);if(wb.requestFullscreen)wb.requestFullscreen().catch(()=>{})}
  else{if(document.fullscreenElement)document.exitFullscreen().catch(()=>{});setPresent(false)}};
document.addEventListener('fullscreenchange',()=>{if(!document.fullscreenElement&&wb.classList.contains('present'))setPresent(false);else setTimeout(()=>focusCam(false),90)});
nb.onclick=()=>{const off=!wb.classList.contains('nonotes');wb.classList.toggle('nonotes',off);nb.setAttribute('aria-pressed',!off);setTimeout(()=>focusCam(true),60)};

addEventListener('keydown',ev=>{if(dlg.open)return;if(ev.target.closest('input,textarea,select,summary,a'))return;
  const inWb=ev.target.closest('#wb')||wb.classList.contains('present')||ev.target===document.body;
  if(!inWb)return;
  if(ev.key==='ArrowRight'||ev.key==='PageDown'||(ev.key===' '&&wb.classList.contains('present'))){next();ev.preventDefault()}
  else if(ev.key==='ArrowLeft'||ev.key==='PageUp'){prev();ev.preventDefault()}
  else if(ev.key==='Escape'){if(!pop.hidden)hidePop();else if(wb.classList.contains('present')&&!document.fullscreenElement)setPresent(false)}});
let rt=0;addEventListener('resize',()=>{clearTimeout(rt);rt=setTimeout(()=>focusCam(false),120)});

function fromHash(){const h=location.hash;let m;
  if((m=h.match(/^#(back|trust)-(\d+)$/))){mode=m[1]==='back'?0:1;idx=+m[2]-1;return true}
  if((m=h.match(/^#forward-([a-z]+)-(\d+)$/))){const i=D.inds.findIndex(x=>x.id===m[1]);if(i>=0)ind=i;mode=2;idx=+m[2]-1;return true}
  if((m=h.match(/^#path-([a-z-]+)$/))){const i=D.journeys.findIndex(j=>j.id===m[1]);if(i>=0){mode=3;idx=i;return true}}
  if((m=h.match(/^#reading-([a-z]+)$/))){const i=D.inds.findIndex(x=>x.id===m[1]);if(i>=0)ind=i;return true}
  return false}
fromHash();applyInd();render(false);
addEventListener('hashchange',()=>{if(fromHash()){applyInd();render(true)}});
if(document.fonts&&document.fonts.ready)document.fonts.ready.then(()=>{renderCallouts();focusCam(false)});
})();
