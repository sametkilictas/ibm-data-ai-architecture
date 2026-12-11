(()=>{
const D=JSON.parse(document.getElementById('wbdata').textContent);
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
const NS='http://www.w3.org/2000/svg';
const MODES=[{name:'Work back',part:'Part 1'},{name:'Add trust',part:'Part 2'},{name:'Walk forward',part:'Part 3'},{name:'Choose a path',part:'Part 4'}];
const NB=D.steps.filter(s=>s.mode==='back').length;
let mode=0,idx=0,ind=0;
const PARTS=['back','trust','forward','path'];
function readView(){const Q=new URLSearchParams(location.search),L=k=>{const v=Q.get(k);return v?v.split(',').map(x=>x.trim()).filter(Boolean):null};
  const st=L('steps');return{inds:L('ind'),parts:L('parts'),steps:st?st.map(Number).filter(n=>n>=1&&n<=D.steps.length):null,depth:Q.get('depth')==='exec'?'exec':'arch'}}
let V=readView(),filterOn=!!(V.inds||V.parts||V.steps);
const okInd=i=>!filterOn||!V.inds||V.inds.includes(D.inds[i].id);
const okPart=m=>!filterOn||!V.parts||V.parts.includes(PARTS[m]);
const okStep=(m,i)=>m>1||!filterOn||!V.steps||V.steps.includes((m===0?i:D.steps.filter(s=>s.mode==='back').length+i)+1);
const stepsOf=m=>m===0?D.steps.filter(s=>s.mode==='back'):m===1?D.steps.filter(s=>s.mode==='trust'):m===2?D.inds[ind].walk:D.journeys;
const gIdx=()=>mode===0?idx:mode===1?NB+idx:-1;
const visIdx=m=>{const l=stepsOf(m),r=[];for(let i=0;i<l.length;i++)if(okStep(m,i))r.push(i);return r};
const partOk=m=>okPart(m)&&visIdx(m).length>0;
function nextPos(){const v=visIdx(mode),after=v.filter(i=>i>idx);if(after.length)return[mode,after[0]];for(let m=mode+1;m<4;m++)if(partOk(m))return[m,visIdx(m)[0]];return null}
function prevPos(){const v=visIdx(mode),before=v.filter(i=>i<idx);if(before.length)return[mode,before[before.length-1]];for(let m=mode-1;m>=0;m--)if(partOk(m)){const w=visIdx(m);return[m,w[w.length-1]]}return null}
function firstAllowed(){for(let m=0;m<4;m++)if(partOk(m))return[m,visIdx(m)[0]];return[0,0]}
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

function openPop(k,g){const A=window.RUN&&RUN.alt(k),I0=D.info[k],b=D.box[k];if(!I0)return;const I=A?[A.t,A.d,'',A.u]:I0;
  const sub=(A?A.s:b[5]).replace(/\n/g,' ');
  pop.innerHTML=`<button class="x" type="button" aria-label="Close">&times;</button><p class="k">${esc(I[0])}</p><h4>${esc(A?A.n:b[4])}</h4>`+(sub?`<p class="k">${esc(sub)}</p>`:'')+`<p>${esc(I[1])}</p>`+(I[2]?`<p class="r">${esc(I[2])}</p>`:'')+(I[3]?`<a href="${esc(I[3])}">Source</a>`:'')+(window.RUN?RUN.info(k):'');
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
function applyInd(){const I=D.inds[ind];if(window.CTRY)CTRY.setInd(I.id);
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
    `<h4>Decide</h4><p>${esc(s.r)}</p>`+(window.RUN?RUN.step(s.id):'')+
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
const archQ=()=>V.depth==='exec'?'?depth=exec':'';
const archLink=(h,txt)=>`<a class="arch" href="${esc(D.arch)}${archQ()}#trace-${esc(h)}">${esc(txt)}</a>`;
/* session record: what the room decided at each decision point */
const REC_KEY='wbRecord';let REC=(()=>{try{const r=JSON.parse(localStorage.getItem(REC_KEY));if(r&&r.d){if(!Array.isArray(r.f))r.f=[];Object.values(r.d).forEach(x=>{if(!x.sel){x.sel={};if(x.o&&x.o!=='Something else')x.sel[x.o]='now'}delete x.o});return r}}catch(e){}return{t:'',date:'',d:{},f:[]}})();
const FRESH=['Seconds','Minutes','Hours','Days'];
function recSave(){try{localStorage.setItem(REC_KEY,JSON.stringify(REC))}catch(e){}}
function recSum(r){const now=[],later=[];Object.entries((r&&r.sel)||{}).forEach(([k,v])=>{(v==='now'?now:later).push(k)});return{now,later}}
function recLabel(r){const {now,later}=recSum(r);return now.length||later.length?`: <b>${now.length} now${later.length?`, ${later.length} later`:''}</b>`:''}
const ST_NEXT={'':'now',now:'later',later:''},ST_TXT={'':'',now:'Now',later:'Later'};
function recHTML(st){const r=REC.d[st.id]||{},sel=r.sel||{};const any=Object.keys(sel).length||r.n;
  return `<details class="rec"${any?' open':''}><summary>Record the room's decision<span class="rsum">${recLabel(r)}</span></summary>`+
  `<p class="rhelp">Several can apply. Tap once for now, twice for later, again to clear. The board redraws to match.</p>`+
  `<div class="ropts" role="group" aria-label="Options for: ${esc(st.t)}">${st.o.map(o=>{const v=sel[o[0]]||'';return `<button type="button" class="ropt${v?' '+v:''}" data-step="${esc(st.id)}" data-opt="${esc(o[0])}" aria-label="${esc(o[0])}: ${v?ST_TXT[v]:'not chosen'}">${esc(o[0])}<span class="rst">${ST_TXT[v]}</span></button>`}).join('')}</div>`+
  `<label class="rl">Notes<textarea id="recn" data-step="${esc(st.id)}" rows="2" placeholder="Why the room chose it, open questions, owners">${esc(r.n||'')}</textarea></label>`+
  (st.id==='back-7'?`<p class="rl">This decision is made per flow. List each source, consumer and pattern in the flow sheet.</p><button class="linkbtn" type="button" data-recopen="flows">Open the flow sheet</button> `:'')+
  `<button class="linkbtn" type="button" data-recopen>See the whole session record</button></details>`}
document.addEventListener('click',ev=>{const b=ev.target.closest('.ropt');if(!b)return;const id=b.dataset.step,o=b.dataset.opt,r=REC.d[id]||(REC.d[id]={});r.sel=r.sel||{};
  const v=ST_NEXT[r.sel[o]||''];if(v)r.sel[o]=v;else delete r.sel[o];recSave();
  b.className='ropt'+(v?' '+v:'');b.querySelector('.rst').textContent=ST_TXT[v];b.setAttribute('aria-label',`${o}: ${v?ST_TXT[v]:'not chosen'}`);
  const sm=b.closest('details').querySelector('.rsum');if(sm)sm.innerHTML=recLabel(r);decOn=true;applyDecisions()});
document.addEventListener('input',ev=>{const t=ev.target;if(t.id==='recn'){const r=REC.d[t.dataset.step]||(REC.d[t.dataset.step]={});r.n=t.value;recSave()}
  if(t.id==='rect'){REC.t=t.value;recSave()}if(t.id==='recd'){REC.date=t.value;recSave()}});
document.addEventListener('click',ev=>{const o=ev.target.closest('[data-recopen]');if(o)openRecord(o.dataset.recopen==='flows')});
document.addEventListener('input',ev=>{const t=ev.target;if(t.dataset&&t.dataset.fi!==undefined){const r=REC.f[+t.dataset.fi];if(r){r[t.dataset.ff]=t.value;recSave()}}});
document.addEventListener('change',ev=>{const t=ev.target;if(t.dataset&&t.dataset.fi!==undefined&&t.tagName==='SELECT'){const r=REC.f[+t.dataset.fi];if(r){r[t.dataset.ff]=t.value;recSave()}}});
function flowRows(){return REC.f.map((r,i)=>`<tr><td><input list="dl-src" data-fi="${i}" data-ff="s" value="${esc(r.s||'')}" aria-label="Source, flow ${i+1}"></td><td><input list="dl-con" data-fi="${i}" data-ff="c" value="${esc(r.c||'')}" aria-label="Consumer, flow ${i+1}"></td>`+
  `<td><input list="dl-pat" data-fi="${i}" data-ff="p" value="${esc(r.p||'')}" aria-label="Pattern, flow ${i+1}"></td><td><select data-fi="${i}" data-ff="fr" aria-label="Freshness, flow ${i+1}"><option value=""></option>${FRESH.map(f=>`<option${r.fr===f?' selected':''}>${f}</option>`).join('')}</select></td>`+
  `<td><input data-fi="${i}" data-ff="o" value="${esc(r.o||'')}" aria-label="Owner, flow ${i+1}"></td><td><button class="fx" type="button" data-fdel="${i}" aria-label="Remove flow ${i+1}">&times;</button></td></tr>`).join('')}
function flowLists(){const dl=(id,a)=>`<datalist id="${id}">${a.map(x=>`<option value="${esc(x)}">`).join('')}</datalist>`;return dl('dl-src',D.flowsrc||[])+dl('dl-con',D.flowcon||[])+dl('dl-pat',D.flowpat||[])}
const today=()=>{const d=new Date();return d.toISOString().slice(0,10)};
function viewURL(hash){const p=new URLSearchParams();p.set('ind',D.inds[ind].id);if(V.depth==='exec')p.set('depth','exec');if(window.RUN&&RUN.mode!=='any')p.set('run',RUN.mode);
  return (D.site||'')+'whiteboarding.html?'+p.toString().replace(/%2C/g,',')+(hash?'#'+hash:'')}
function recMD(){const I=D.inds[ind],run=window.RUN?RUN.modes.find(m=>m[0]===RUN.mode)[1]:'Any';
  let md=`# Architecture decisions${REC.t?': '+REC.t:''}\n\nDate: ${REC.date||today()}  \nIndustry reading: ${I.name}  \nWhere it runs: ${run}  \nOpen this view: ${viewURL(D.steps[0].id)}\n\nRecorded with the IBM Data and AI Platform Architecture whiteboard. Not an official IBM publication.\n`;
  D.steps.forEach((s,i)=>{const r=REC.d[s.id]||{};const {now,later}=recSum(r);md+=`\n## ${i+1}. ${s.t}\n\n- Now: ${now.length?now.join(', '):'Not decided yet'}\n`+(later.length?`- Later: ${later.join(', ')}\n`:'')+``+(r.n?`- Notes: ${r.n.replace(/\n+/g,' ')}\n`:'')+`- Open this step: ${viewURL(s.id)}\n- What follows:\n${s.then.map(x=>'  - '+x).join('\n')}\n`});
  const fl=REC.f.filter(r=>r.s||r.c||r.p);if(fl.length){md+=`\n## Flow sheet\n\n| Source | Consumer | Pattern | Freshness | Owner |\n| --- | --- | --- | --- | --- |\n`+fl.map(r=>`| ${[r.s,r.c,r.p,r.fr,r.o].map(x=>(x||'').replace(/\|/g,'/')).join(' | ')} |`).join('\n')+'\n'}
  return md}
function saveText(name,text,mime){if(window.__viewerSave){window.__viewerSave(name,text).catch(()=>{});return}
  try{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([text],{type:mime}));a.download=name;document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},500)}catch(e){}}
function openRecord(toFlows){const n=Object.values(REC.d).filter(r=>r.sel&&Object.keys(r.sel).length).length;
  showDlg(`<p class="kick">${n} of ${D.steps.length} decisions recorded · ${REC.f.length} flow${REC.f.length===1?'':'s'}</p><h3 id="dlgt" tabindex="-1">Session record</h3>
  <p class="why">What the room decided at each decision point. It stays in this browser only; download it to keep or share it.</p>
  <p class="reclink">Link to this view: <a href="${esc(viewURL(D.steps[0].id))}" target="_blank" rel="noopener">${esc(viewURL(D.steps[0].id))}</a></p>
  <div class="recmeta"><label class="rl">Session name<input type="text" id="rect" value="${esc(REC.t||'')}" placeholder="For example: Data platform workshop"></label><label class="rl">Date<input type="date" id="recd" value="${esc(REC.date||today())}"></label></div>
  <ol class="reclist">${D.steps.map((s,i)=>{const r=REC.d[s.id]||{};return `<li><button class="linkbtn" type="button" data-recgo="${i}">${esc(s.t)}</button>${(()=>{const {now,later}=recSum(r);return now.length||later.length?`<span class="rd">${now.length?'Now: '+esc(now.join(', ')):''}${now.length&&later.length?'<br>':''}${later.length?'Later: '+esc(later.join(', ')):''}</span>`:'<span class="rnd">Not decided yet</span>'})()}${r.n?`<span class="rn">${esc(r.n)}</span>`:''}</li>`}).join('')}</ol>
  <h4 id="flowsh">Flow sheet</h4><p class="rl">One row per flow: a source, a consumer and how fresh that consumer needs the data. One source can have several rows, one per consumer.</p>${flowLists()}
  <div class="flows"><table><thead><tr><th>Source</th><th>Consumer</th><th>Pattern</th><th>Freshness</th><th>Owner</th><th></th></tr></thead><tbody id="flowbody">${flowRows()}</tbody></table></div><button class="btn" type="button" id="flowadd">Add a flow</button>
  <div class="row"><a class="btn" href="designer.html#wb" id="recdz" title="Turn these decisions into an editable diagram">Open in the designer</a><button class="btn" type="button" id="recclr">Clear the record</button><button class="btn" type="button" id="reccp">Copy as text</button><button class="btn" type="button" id="recpr">Print</button><button class="btn pri" type="button" id="recdl">Download (Markdown)</button></div><p class="copied" id="recmsg" aria-live="polite"></p>`);
  const msg=t=>{$('#recmsg').textContent=t};
  const fb=$('#flowbody'),bindDel=()=>$$('[data-fdel]').forEach(b=>b.onclick=()=>{REC.f.splice(+b.dataset.fdel,1);recSave();fb.innerHTML=flowRows();bindDel()});bindDel();
  $('#flowadd').onclick=()=>{REC.f.push({});recSave();fb.innerHTML=flowRows();bindDel();const ins=fb.querySelectorAll('tr:last-child input');if(ins[0])ins[0].focus()};
  if(toFlows)setTimeout(()=>{$('#flowsh').scrollIntoView({block:'start'});if(!REC.f.length)$('#flowadd').focus()},60);
  $$('[data-recgo]').forEach(b=>b.onclick=()=>{const i=+b.dataset.recgo;dlg.close();if(i<NB){mode=0;idx=i}else{mode=1;idx=i-NB}render(true,true)});
  $('#recdl').onclick=()=>{saveText(`architecture-decisions-${(REC.date||today())}.md`,recMD(),'text/markdown');msg('Download started.')};
  $('#reccp').onclick=()=>{const t=recMD();(navigator.clipboard&&navigator.clipboard.writeText?navigator.clipboard.writeText(t):Promise.reject()).then(()=>msg('Copied.'),()=>msg('Copy is blocked here. Use Download instead.'))};
  $('#recpr').onclick=()=>{let p=$('#recprint');if(!p){p=document.createElement('div');p.id='recprint';document.body.appendChild(p)}
    p.innerHTML=`<h1>Architecture decisions${REC.t?': '+esc(REC.t):''}</h1><p>${esc(REC.date||today())} · ${esc(D.inds[ind].name)} reading</p><p>Open this view: ${esc(viewURL(D.steps[0].id))}</p>`+D.steps.map((s,i)=>{const r=REC.d[s.id]||{};return `<h2>${i+1}. ${esc(s.t)}</h2><p><b>Now:</b> ${esc(recSum(r).now.join(', ')||'Not decided yet')}</p>${recSum(r).later.length?`<p><b>Later:</b> ${esc(recSum(r).later.join(', '))}</p>`:''}${r.n?`<p><b>Notes:</b> ${esc(r.n)}</p>`:''}<p class="pnote">${esc(viewURL(s.id))}</p><ul>${s.then.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>`}).join('')+(REC.f.some(r=>r.s||r.c||r.p)?`<h2>Flow sheet</h2><table><thead><tr><th>Source</th><th>Consumer</th><th>Pattern</th><th>Freshness</th><th>Owner</th></tr></thead><tbody>${REC.f.filter(r=>r.s||r.c||r.p).map(r=>`<tr>${[r.s,r.c,r.p,r.fr,r.o].map(x=>`<td>${esc(x||'')}</td>`).join('')}</tr>`).join('')}</tbody></table>`:'')+`<p class="pnote">IBM Data and AI Platform Architecture whiteboard. Not an official IBM publication.</p>`;
    dlg.close();document.body.classList.add('printrec');const off=()=>{document.body.classList.remove('printrec');removeEventListener('afterprint',off)};addEventListener('afterprint',off);window.print();setTimeout(off,1500)};
  let armed=false;$('#recclr').onclick=()=>{if(!armed){armed=true;$('#recclr').textContent='Click again to clear';return}REC={t:'',date:'',d:{},f:[]};recSave();dlg.close();render(false)}}
/* where are you now: a short check that opens the matching path */
const CHK=[['q1','What is in place today?',[['small','Little shared data platform yet'],['modernize','A warehouse, data lake or integration estate to modernize'],['big','Several platforms, and a mandate to build one foundation']]],
  ['q2','Where must data, models and agents run?',[['cloud','Public cloud is fine'],['self','Our own data centres or cloud accounts'],['country','In-country, under our own operational control']]],
  ['q3','How many teams start in the first six months?',[['small','One team, one use case'],['big','Several business units at once']]],
  ['q4','How is the first phase funded?',[['small','A project that must show value within a quarter'],['big','A multi-year programme']]],
  ['q5','Are regulators or auditors part of the first release?',[['yes','Yes'],['no','No']]]];
function openCheck(){showDlg(`<p class="kick">About one minute</p><h3 id="dlgt" tabindex="-1">Where to start?</h3><p class="why">Five questions. The answer opens the path that fits, with the deployment view to match. You can still explore everything.</p>`+
  CHK.map(([id,q,opts])=>`<fieldset class="chkq"><legend>${esc(q)}</legend>${opts.map(([v,l])=>`<label class="chk"><input type="radio" name="${id}" value="${v}"><span>${esc(l)}</span></label>`).join('')}</fieldset>`).join('')+
  `<div id="chkres" aria-live="polite"></div><div class="row"><button class="btn" type="button" id="dok">Cancel</button><button class="btn pri" type="button" id="chkgo">See where to start</button></div>`);
  $('#dok').onclick=()=>dlg.close();
  $('#chkgo').onclick=()=>{const a={};CHK.forEach(([id])=>{const x=$('#dlgin').querySelector(`input[name=${id}]:checked`);a[id]=x?x.value:''});
    if(Object.values(a).some(v=>!v)){$('#chkres').innerHTML='<p class="copied">Answer all five questions first.</p>';return}
    const run=a.q2;let jid;
    if(run==='country'||(a.q5==='yes'&&run==='self'))jid='sovereign';else if(a.q1==='modernize')jid='modernize';
    else{const big=[a.q1,a.q3,a.q4].filter(v=>v==='big').length;jid=big>=2?'start-big':'start-small'}
    const k=D.journeys.findIndex(x=>x.id===jid),J=D.journeys[k],runName=window.RUN?RUN.modes.find(m=>m[0]===run)[1]:run;
    $('#chkres').innerHTML=`<div class="chkout"><p class="kick">Start here</p><h4>${esc(J.name)}</h4><p>${esc(J.fits)}</p><p><b>Deployment view:</b> ${esc(runName)}.</p></div>`;
    const go=$('#chkgo');go.textContent='Open this path';go.onclick=()=>{dlg.close();if(window.RUN)RUN.set(run);mode=3;idx=k;render(true,true)}}}
/* decided view: what the room chose redraws the board */
let decOn=true;
function decStates(){const st={},touched={};D.steps.forEach(s=>{const sel=(REC.d[s.id]||{}).sel||{};const has=Object.keys(sel).length>0;
    Object.entries(s.dm||{}).forEach(([o,ids])=>ids.forEach(k=>{const v=sel[o];if(has)touched[k]=1;if(v==='now')st[k]='now';else if(v==='later'&&st[k]!=='now')st[k]='later'}))});
  Object.keys(touched).forEach(k=>{if(!st[k])st[k]='out'});return st}
function applyDecisions(){const st=decStates(),any=Object.keys(st).length>0,btn=$('#decview');if(btn){btn.hidden=!any;btn.setAttribute('aria-pressed',String(decOn))}
  $$('#cam .b').forEach(g=>{const v=decOn?st[g.dataset.k]:null;g.classList.toggle('dnow',v==='now');g.classList.toggle('dlater',v==='later');g.classList.toggle('dout',v==='out')});
  let k=$('#deckey');const lg=document.querySelector('ul.legend')||document.querySelector('ul.legend2');if(decOn&&any&&lg){if(!k){k=document.createElement('div');k.id='deckey';lg.parentNode.insertBefore(k,lg.nextSibling)}
    k.innerHTML='<span class="rk"><i class="dk-now"></i>Chosen now</span><span class="rk"><i class="dk-later"></i>Later</span><span class="rk"><i class="dk-out"></i>Not chosen</span><span class="rk dk-note">From the session record</span>'}else if(k)k.remove()}
function cardHTML(){const list=stepsOf(mode),st=list[idx],M=MODES[mode],I=D.inds[ind];
  const [pk,pn]=posOf();const kick=`${M.part}: ${M.name}${mode===2?' in '+esc(I.name.toLowerCase()):''} · ${mode===3?'Path':'Step'} ${pk} of ${pn}`;
  let h=`<p class="kick">${kick}</p>`;
  if(mode<2&&V.depth==='exec'){const ex=I.ex[st.id],gi=gIdx();
    h+=`<h3 id="ctitle" tabindex="-1">${esc(st.t)}</h3><p class="plain">${esc(st.why)}</p>`+
      `<p class="optnames"><b>Options:</b> ${st.o.map(o=>esc(o[0])).join(', ')}</p>`+
      `<p class="rule"><b>Decide.</b> ${esc(st.r)}</p><h4 class="subh">What follows</h4><ul class="follows">${st.then.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>`+
      (ex?`<p class="ex"><b>In ${esc(I.name.toLowerCase())}.</b> ${esc(ex)}</p>`:'')+`<p class="ask"><b>Ask the room.</b> ${esc(st.q)}</p>`+
      `<button class="guide" type="button" id="openguide"><span class="pn">${gi+1}</span>Compare the options side by side</button>`;
  }else if(mode<2){const ex=I.ex[st.id],gi=gIdx();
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
      `<details><summary>Sources</summary>${srcs(st.src)}</details>`+(st.id==='sovereign'?`<a class="arch" href="${esc(D.arch)}${archQ()}#reading-government">See the UAE and Saudi Arabia regulation cards</a>`:'');
  }
  const np=nextPos(),last=!np,first=!prevPos(),nxt=!np?'Next':np[0]===mode?'Next':`Next: ${MODES[np[0]].name}`;
  if(mode<2)h+=recHTML(st);
  if(window.RUN&&mode<2)h+=RUN.note(st.hl||[]);
  return h+`<div class="cnav"><button class="btn" type="button" id="cprev" ${first?'disabled':''}>Back</button><button class="btn pri" type="button" id="cnext" ${last?'disabled':''}>${nxt}</button></div>`}

function posOf(){const v=visIdx(mode);let k=v.indexOf(idx);if(k<0){const w=[...v,idx].sort((a,b)=>a-b);return[w.indexOf(idx)+1,w.length]}return[k+1,v.length]}
function updateBars(){const st=stepsOf(mode)[idx],I=D.inds[ind],M=MODES[mode],[k,n]=posOf();
  $('#vsumt').textContent=`${I.name} reading · ${V.depth==='exec'?'Executive':'Architect'} depth`;
  $('#plab').innerHTML=`<b>${esc(M.name)}</b> · ${k} of ${n} · ${esc(st.t||st.name)}`;
  const pp=prevPos(),np=nextPos();$('#pprev').disabled=!pp;$('#pnext').disabled=!np;$('#pnext').textContent=!np||np[0]===mode?'Next':`Next: ${MODES[np[0]].name}`;
  const f=$('#filt');f.hidden=!filterOn;if(filterOn){const bits=[];if(V.inds)bits.push(`${V.inds.length} ${V.inds.length===1?'industry':'industries'}`);if(V.parts)bits.push(`${V.parts.length} of 4 parts`);if(V.steps)bits.push(`${V.steps.length} of ${D.steps.length} decision points`);
    $('#filtt').textContent=`Starting view from your link: ${bits.join(', ')}.`}
  $$('.db').forEach(b=>b.setAttribute('aria-pressed',b.dataset.d===V.depth));document.body.classList.toggle('exec',V.depth==='exec');
  $$('a.archl').forEach(x=>x.setAttribute('href',D.arch+archQ()))}
function render(anim=true,focusCard=false){
  const list=stepsOf(mode);idx=Math.max(0,Math.min(idx,list.length-1));
  const drawn=drawnSet(),foc=new Set(focusList()),cd=curDraw();
  svg.classList.toggle('strong',mode>=2);
  $$('#cam [data-k]').forEach(el=>{const k=el.dataset.k,on=drawn.has(k),isE=el.classList.contains('e'),isC=el.classList.contains('ctn');
    el.classList.toggle('on',on);const hl=on&&!isE&&foc.has(k);el.classList.toggle('hl',hl);el.classList.toggle('cur',on&&isE&&cd.has(k));
    let dim=on&&!hl;if(isE)dim=on&&!cd.has(k);if(k==='fresh')dim=false;if(isC&&mode<2)dim=on&&![...foc].some(f=>{let p=D.box[f]&&D.box[f][7];while(p){if(p===k)return true;p=D.box[p][7]}return false});
    el.classList.toggle('dim',dim)});
  const gi=gIdx();$$('.pin').forEach(p=>{const i=+p.dataset.i,m=i<NB?0:1,ii=i<NB?i:i-NB;p.classList.toggle('on',(mode>=2||i<=gi)&&okStep(m,ii));p.classList.toggle('cur',i===gi)});
  $$('.tab:not(.db)').forEach((t,i)=>{t.setAttribute('aria-pressed',i===mode);t.hidden=!partOk(i)&&i!==mode});
  $$('.ib').forEach((b,i)=>{b.hidden=!okInd(i)&&i!==ind});
  const vis=visIdx(mode),vn=vis.includes(idx)?vis:[...vis,idx].sort((a,b)=>a-b);
  $('#dots').innerHTML=vn.map((i,k)=>{const s=list[i];return`<button class="dot ${i<idx?'done':''} ${i===idx?'cur':''}" type="button" data-i="${i}" aria-label="${mode===3?'Path':'Step'} ${k+1}: ${esc(s.t||s.name)}" ${i===idx?'aria-current="step"':''}></button>`}).join('');
  updateBars();
  card.innerHTML=cardHTML();$('#cprev').onclick=prev;$('#cnext').onclick=next;
  const og=$('#openguide');if(og)og.onclick=()=>openGuide(gIdx());
  $$('.pbtn').forEach(b=>b.onclick=()=>{idx=+b.dataset.j;render(true,true)});
  hidePop();renderCallouts();runDot();applyDecisions();requestAnimationFrame(()=>focusCam(anim));
  const h=mode===0?`#back-${idx+1}`:mode===1?`#trust-${idx+1}`:mode===2?`#forward-${D.inds[ind].id}-${idx+1}`:`#path-${list[idx].id}`;
  if(location.hash!==h)history.replaceState(null,'',h);
  if(focusCard){card.scrollTop=0;const t=$('#ctitle');if(t&&!wb.classList.contains('present'))t.focus({preventScroll:true})}}
function next(){const p=nextPos();if(!p)return;[mode,idx]=p;render(true,true)}
function prev(){const p=prevPos();if(!p)return;[mode,idx]=p;render(true,true)}
$$('.tab').forEach((t,i)=>t.onclick=()=>{mode=i;const v=visIdx(i);idx=v.length?v[0]:0;render(true,true)});
$('#dots').addEventListener('click',ev=>{const b=ev.target.closest('.dot');if(b){idx=+b.dataset.i;render(true,true)}});
$$('.ib').forEach((b,i)=>b.onclick=()=>{ind=i;applyInd();render(true)});
$('#pprev').onclick=prev;$('#pnext').onclick=next;
$('#pzin').onclick=()=>zoomBy(1.25);$('#pzout').onclick=()=>zoomBy(0.8);$('#pzfit').onclick=()=>camTo([0,0,D.W,D.H],true,12);
$('#pkey').onclick=()=>{const kp=$('#keypop'),o=kp.hidden;kp.hidden=!o;$('#pkey').setAttribute('aria-expanded',o)};
const vs=$('#vsum'),pick=$('#pick');vs.onclick=()=>{const o=pick.hidden;pick.hidden=!o;vs.setAttribute('aria-expanded',o)};
(()=>{const row=document.createElement('div');row.className='ctl';row.innerHTML='<span class="il" id="depl">Depth</span><div class="tabs" role="group" aria-labelledby="depl"><button class="tab db" type="button" data-d="exec">Executive</button><button class="tab db" type="button" data-d="arch">Architect</button></div>';
  pick.insertBefore(row,$('#filt'));row.querySelectorAll('.db').forEach(b=>b.onclick=()=>{V.depth=b.dataset.d;render(false)})})();
$('#showall').onclick=()=>{filterOn=false;render(false)};

/* session setup */
const PRE=[{id:'exec',n:'Executive briefing',d:'About 15 minutes: the key decisions and where to start.',v:()=>({inds:null,parts:['back','forward','path'],steps:[1,2,3,5,7],depth:'exec',run:'any'})},
  {id:'deep',n:'Architecture deep dive',d:'Every part and decision, in full detail.',v:()=>({inds:null,parts:null,steps:null,depth:'arch',run:'any'})},
  {id:'ind',n:'Industry workshop',d:'The current industry only, every part.',v:()=>({inds:[D.inds[ind].id],parts:null,steps:null,depth:'arch',run:'any'})},
  {id:'sov',n:'Sovereign and regulated',d:'Location, security and model decisions for regulated sectors.',v:()=>({inds:['government','health','banking'],parts:['back','trust','path'],steps:[4,7,8,9,10,11,13],depth:'arch',run:'country'})}];
const baseUrl=()=>location.href.split(/[?#]/)[0];
function linkFor(v){const p=new URLSearchParams();if(v.inds&&v.inds.length<D.inds.length)p.set('ind',v.inds.join(','));if(v.parts&&v.parts.length<4)p.set('parts',v.parts.join(','));
  if(v.steps&&v.steps.length<D.steps.length)p.set('steps',v.steps.join(','));if(v.depth==='exec')p.set('depth','exec');if(v.run&&v.run!=='any')p.set('run',v.run);const q=p.toString().replace(/%2C/g,',');return baseUrl()+(q?'?'+q:'')}
function openSetup(){const cur=Object.assign({},filterOn?V:{inds:null,parts:null,steps:null,depth:V.depth},{run:window.RUN?RUN.mode:'any'});
  const chk=(name,val,on,label,sub)=>`<label class="chk"><input type="checkbox" name="${name}" value="${esc(val)}" ${on?'checked':''}><span>${esc(label)}${sub?`<small>${esc(sub)}</small>`:''}</span></label>`;
  const stepChk=(s,i)=>chk('steps',i+1,!cur.steps||cur.steps.includes(i+1),`${i+1}. ${s.t}`);
  showDlg(`<p class="kick">Tailor the page to this audience</p><h3 id="dlgt" tabindex="-1">Set up this session</h3>
  <p class="why">Choose what this audience sees first. The link only sets the starting view: anyone can still open everything else.</p>
  <h4>Start from a preset</h4><div class="presets">${PRE.map(p=>`<button type="button" class="preset" data-p="${p.id}" aria-pressed="false"><b>${esc(p.n)}</b><span>${esc(p.d)}</span></button>`).join('')}</div>
  <h4>Industries</h4><div class="setgrid">${D.inds.map(I=>chk('ind',I.id,!cur.inds||cur.inds.includes(I.id),I.name)).join('')}</div>
  <h4>Parts</h4><div class="setgrid">${MODES.map((M,m)=>chk('parts',PARTS[m],!cur.parts||cur.parts.includes(PARTS[m]),`${m+1}. ${M.name}`)).join('')}</div>
  <h4>Decision points</h4><p class="subh">Part 1: Work back</p><div class="setgrid">${D.steps.slice(0,NB).map(stepChk).join('')}</div>
  <p class="subh">Part 2: Add trust</p><div class="setgrid">${D.steps.slice(NB).map((s,i)=>stepChk(s,i+NB)).join('')}</div>
  <h4>Depth</h4><div class="setgrid"><label class="chk"><input type="radio" name="depth" value="exec" ${cur.depth==='exec'?'checked':''}><span>Executive<small>Decisions, why they matter and what follows</small></span></label><label class="chk"><input type="radio" name="depth" value="arch" ${cur.depth!=='exec'?'checked':''}><span>Architect<small>Everything, with products and sources</small></span></label></div>
  <h4>Where it runs</h4><div class="setgrid">${(window.RUN?RUN.modes:[['any','Any']]).map(m=>`<label class="chk"><input type="radio" name="run" value="${m[0]}" ${(cur.run||'any')===m[0]?'checked':''}><span>${esc(m[1])}</span></label>`).join('')}</div>
  <h4>Link for this audience</h4><div class="linkrow"><input type="text" id="slink" readonly aria-label="Link for this audience"><button class="btn" type="button" id="scopy">Copy link</button></div><p class="copied" id="scmsg" aria-live="polite"></p>
  <div class="row"><button class="btn" type="button" id="dok">Cancel</button><button class="btn pri" type="button" id="sapply">Apply to this page</button></div>`);
  const box=$('#dlgin'),read=()=>{const g=n=>[...box.querySelectorAll(`input[name=${n}]:checked`)].map(x=>x.value);
    const inds=g('ind'),parts=g('parts'),steps=g('steps').map(Number);return{inds:inds.length===D.inds.length?null:inds,parts:parts.length===4?null:parts,steps:steps.length===D.steps.length?null:steps,depth:(box.querySelector('input[name=depth]:checked')||{}).value||'arch',run:(box.querySelector('input[name=run]:checked')||{}).value||'any'}};
  const upd=()=>{$('#slink').value=linkFor(read());$('#scmsg').textContent=''};
  box.addEventListener('change',()=>{box.querySelectorAll('.preset').forEach(p=>p.setAttribute('aria-pressed','false'));upd()});
  box.querySelectorAll('.preset').forEach(b=>b.onclick=()=>{const v=PRE.find(p=>p.id===b.dataset.p).v();
    box.querySelectorAll('input[name=ind]').forEach(x=>x.checked=!v.inds||v.inds.includes(x.value));box.querySelectorAll('input[name=parts]').forEach(x=>x.checked=!v.parts||v.parts.includes(x.value));
    box.querySelectorAll('input[name=steps]').forEach(x=>x.checked=!v.steps||v.steps.includes(+x.value));box.querySelectorAll('input[name=depth]').forEach(x=>x.checked=x.value===v.depth);box.querySelectorAll('input[name=run]').forEach(x=>x.checked=x.value===(v.run||'any'));
    box.querySelectorAll('.preset').forEach(p=>p.setAttribute('aria-pressed',String(p===b)));upd()});
  $('#scopy').onclick=()=>{const t=$('#slink');const ok=()=>{$('#scmsg').textContent='Link copied.'};
    if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t.value).then(ok,()=>{t.select();try{document.execCommand('copy');ok()}catch(e){$('#scmsg').textContent='Select the link and copy it.'}});else{t.select();try{document.execCommand('copy');ok()}catch(e){}}};
  $('#dok').onclick=()=>dlg.close();
  $('#sapply').onclick=()=>{const v=read();V=v;filterOn=!!(v.inds||v.parts||v.steps);if(window.RUN)RUN.set(v.run,false);
    try{history.replaceState(null,'',linkFor(v)+location.hash)}catch(e){}
    if(!okInd(ind)){const i=D.inds.findIndex((x,k)=>okInd(k));if(i>=0){ind=i;applyInd()}}
    if(!partOk(mode)||!okStep(mode,idx))[mode,idx]=firstAllowed();dlg.close();render(true,true)};
  upd()}
$('#setup').onclick=openSetup;
{const dv=$('#decview');if(dv)dv.onclick=()=>{decOn=!decOn;applyDecisions()}}
{const r=$('#record');if(r)r.onclick=openRecord;const c=$('#startchk');if(c)c.onclick=openCheck}
addEventListener('runchange',()=>render(false));
addEventListener('countrychange',()=>{if(window.CTRY)CTRY.setInd(D.inds[ind].id)});
{const pbtn=$('#printblank');if(pbtn)pbtn.onclick=()=>{document.body.classList.add('printblank');const off=()=>{document.body.classList.remove('printblank');removeEventListener('afterprint',off)};addEventListener('afterprint',off);window.print();setTimeout(off,1500)}}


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
  else if(ev.key==='Escape'){if(!$('#keypop').hidden){$('#keypop').hidden=true;$('#pkey').setAttribute('aria-expanded','false')}else if(!pop.hidden)hidePop();else if(wb.classList.contains('present')&&!document.fullscreenElement)setPresent(false)}});
let rt=0;addEventListener('resize',()=>{clearTimeout(rt);rt=setTimeout(()=>focusCam(false),120)});

function fromHash(){const h=location.hash;let m;
  if((m=h.match(/^#(back|trust)-(\d+)$/))){mode=m[1]==='back'?0:1;idx=+m[2]-1;return true}
  if((m=h.match(/^#forward-([a-z]+)-(\d+)$/))){const i=D.inds.findIndex(x=>x.id===m[1]);if(i>=0)ind=i;mode=2;idx=+m[2]-1;return true}
  if((m=h.match(/^#path-([a-z-]+)$/))){const i=D.journeys.findIndex(j=>j.id===m[1]);if(i>=0){mode=3;idx=i;return true}}
  if((m=h.match(/^#reading-([a-z]+)$/))){const i=D.inds.findIndex(x=>x.id===m[1]);if(i>=0)ind=i;return true}
  return false}
if(!fromHash()&&filterOn){const i=D.inds.findIndex((x,k)=>okInd(k));if(i>=0)ind=i;[mode,idx]=firstAllowed()}
applyInd();render(false);
addEventListener('hashchange',()=>{if(fromHash()){applyInd();render(true)}});
if(document.fonts&&document.fonts.ready)document.fonts.ready.then(()=>{renderCallouts();focusCam(false)});
})();
