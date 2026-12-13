(()=>{
const D=JSON.parse(document.getElementById('wbdata').textContent);
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
const NS='http://www.w3.org/2000/svg';
const MODES=[{name:'Work back',part:'Part 1'},{name:'Add trust',part:'Part 2'},{name:'Walk forward',part:'Part 3'},{name:'Choose a path',part:'Part 4'}];
const NB=D.steps.filter(s=>s.mode==='back').length;
let mode=0,idx=0,ind=0,uc=0;
const PARTS=['back','trust','forward','path'];
function readView(){const Q=new URLSearchParams(location.search),L=k=>{const v=Q.get(k);return v?v.split(',').map(x=>x.trim()).filter(Boolean):null};
  const st=L('steps');return{inds:L('ind'),uc:L('uc'),parts:L('parts'),steps:st?st.map(Number).filter(n=>n>=1&&n<=D.steps.length):null,depth:Q.get('depth')==='exec'?'exec':'arch'}}
let V=readView(),filterOn=!!(V.inds||V.uc||V.parts||V.steps);
const okInd=i=>!filterOn||!V.inds||V.inds.includes(D.inds[i].id);
const okPart=m=>!filterOn||!V.parts||V.parts.includes(PARTS[m]);
const okStep=(m,i)=>m>1||!filterOn||!V.steps||V.steps.includes((m===0?i:D.steps.filter(s=>s.mode==='back').length+i)+1);
/* Part 3 walks a use case: the same ones as the full architecture, per industry reading. A self-managed view walks its own route */
const vstep=s=>(window.RUN&&RUN.swap&&(s.sx||s.sp))?Object.assign({},s,{t:s.st||s.t,x:s.sx||s.x,p:s.sp||s.p,f:null}):s;
const ucList=()=>D.inds[ind].ucs;
const UC=()=>ucList()[uc]||ucList()[0];
function okUc(k){if(!filterOn||!V.uc)return true;const l=ucList();if(!l.some(u=>V.uc.includes(u.id)))return true;return V.uc.includes(l[k].id)}
function defUc(){const l=ucList();let k=l.findIndex(u=>u.id===D.inds[ind].arch);if(k<0||!okUc(k)){const j=l.findIndex((u,i)=>okUc(i));k=j<0?Math.max(0,k):j}return k}
function setUcId(id){const k=id?ucList().findIndex(u=>u.id===id):-1;uc=k>=0&&okUc(k)?k:defUc()}
const stepsOf=m=>m===0?D.steps.filter(s=>s.mode==='back'):m===1?D.steps.filter(s=>s.mode==='trust'):m===2?UC().steps.map(vstep):D.journeys;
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
function walkLit(st){const s=new Set(st.p);st.p.forEach(k=>(kidsOf[k]||[]).forEach(c=>s.add(c)));return s}
function walkEdges(st){const lit=walkLit(st),s=new Set(),at=k=>lit.has(k)||(kidsOf[k]||[]).some(c=>lit.has(c));(st.e||[]).forEach(e=>{if((D.ends[e]||[]).some(at))s.add(e)});return s}
function focusList(){const st=stepsOf(mode)[idx];if(mode<2)return st.hl;if(mode===2)return [...walkLit(st)];return st.lit||Object.keys(D.box)}
const curDraw=()=>mode<2?new Set(stepsOf(mode)[idx].draw):mode===2?walkEdges(stepsOf(2)[idx]):new Set();

/* camera */
let Z={s:1,x:0,y:0};
function bboxOf(ids){let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;ids.forEach(i=>{const b=D.box[i];if(!b)return;x0=Math.min(x0,b[0]);y0=Math.min(y0,b[1]);x1=Math.max(x1,b[0]+b[2]);y1=Math.max(y1,b[1]+b[3])});
  return x0>x1?[0,0,D.W,D.H]:[x0,y0,x1-x0,y1-y0]}
const fitAll=()=>Math.min((cv.clientWidth-24)/D.W,(cv.clientHeight-24)/D.H);
const minS=()=>cv.clientWidth<700?Math.max(fitAll(),0.78):fitAll();
function clampXY(s,x,y){const W=cv.clientWidth,H=cv.clientHeight,bw=D.W*s,bh=D.H*s;
  x=bw<=W?(W-bw)/2:Math.min(24,Math.max(W-bw-24,x));y=bh<=H?(H-bh)/2:Math.min(24,Math.max(H-bh-24,y));return[x,y]}
function setCam(s,x,y,anim){[x,y]=clampXY(s,x,y);Z={s,x,y};cam.style.transition=anim&&!RM?'transform .7s cubic-bezier(.3,.7,.2,1)':'none';cam.style.transform=`translate(${x}px,${y}px) scale(${s})`}
function camTo(bb,anim,pad,anchor,lo){const W=cv.clientWidth,H=cv.clientHeight,p=pad||60,m=Math.max(minS(),lo||0);let s=Math.min((W-2*p)/bb[2],(H-2*p)/bb[3]);
  const tooBig=s<m;s=Math.max(Math.min(s,mode===2?1.05:1.25),m);let cx=bb[0]+bb[2]/2,cy=bb[1]+bb[3]/2;
  if(tooBig&&anchor){const a=D.box[anchor];if(a){if(bb[2]*s>W-2*p)cx=a[0]+a[2]/2;if(bb[3]*s>H-2*p)cy=a[1]+a[3]/2}}setCam(s,W/2-s*cx,H/2-s*cy,anim)}
/* a decision step never zooms out so far that the labels stop being readable; the Whole board button still shows everything */
function focusCam(anim){const ids=[...focusList()],hl=bboxOf(ids);if(mode<2)stepsOf(mode)[idx].co.forEach(c=>ids.push(c[0]));const bb=bboxOf(ids),lo=mode<2&&cv.clientWidth>=700?0.66:0;
  const anchor=mode<2&&stepsOf(mode)[idx].co.length?stepsOf(mode)[idx].co[0][0]:ids[0];
  let full=bb,pad=60;const ex=coBounds();if(ex){const x0=Math.min(bb[0],ex[0]),y0=Math.min(bb[1],ex[1]),x1=Math.max(bb[0]+bb[2],ex[0]+ex[2]),y1=Math.max(bb[1]+bb[3],ex[1]+ex[3]);full=[x0,y0,x1-x0,y1-y0];pad=30}
  /* when the step with its pointers is too big to read, frame the parts it decides and let the pointers run off the edge. A step whose parts span the board still shows all of them */
  const W=cv.clientWidth,H=cv.clientHeight,fits=(b,q)=>Math.min((W-2*q)/b[2],(H-2*q)/b[3]);
  if(lo&&fits(full,pad)<lo&&fits(hl,24)>=0.58){const z=Math.min(fits(hl,24),lo);setCam(z,W/2-z*(hl[0]+hl[2]/2),H/2-z*(hl[1]+hl[3]/2),anim);return}
  camTo(full,anim,pad,anchor)}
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

/* forward walk: the blue dot runs along the connections the step names, one after the other */
let raf=0;
function runDot(){cancelAnimationFrame(raf);const dot=$('#dot');
  if(mode!==2){dot.style.display='none';return}
  const st=stepsOf(2)[idx],lit=walkEdges(st),P=(st.e||[]).filter(e=>lit.has(e)).map(e=>document.querySelector('#e-'+e+' .ln')).filter(Boolean).map(el=>({el,L:el.getTotalLength()})).filter(x=>x.L>0);
  if(!P.length){dot.style.display='none';return}
  dot.style.display='block';const at=(x,u)=>{const q=x.el.getPointAtLength(x.L*u);dot.setAttribute('cx',q.x);dot.setAttribute('cy',q.y)};
  if(RM){at(P[P.length-1],1);return}
  const D1=P.map(x=>Math.max(900,x.L*3.2)),total=D1.reduce((a,c)=>a+c,0)+900,t0=performance.now();
  const f=now=>{let t=Math.max(0,now-t0)%total,i=0;while(i<P.length-1&&t>D1[i]){t-=D1[i];i++}
    let u=Math.min(1,t/D1[i]);u=u<.5?2*u*u:1-Math.pow(-2*u+2,2)/2;at(P[i],u);raf=requestAnimationFrame(f)};raf=requestAnimationFrame(f)}

/* industry */
function applyInd(){const I=D.inds[ind];if(window.CTRY)CTRY.setInd(I.id);
  Object.keys(D.box).forEach(k=>{if(!/^(pe_|or_agents|src_|p_cc$)/.test(k))return;const g=document.getElementById('b-'+k);if(!g)return;const t=g.querySelector('.t2');
    if(t)t.textContent=(I.c[k]||I.s[k]||D.box[k][5].split('\n')[0])});
  $$('.ib').forEach((b,i)=>b.setAttribute('aria-pressed',i===ind));renderChips()}
/* use cases: the same list, in the same place, as the full architecture */
const chipRow=$('#chips');
function renderChips(){if(!chipRow)return;const l=ucList();
  if(chipRow.dataset.i!==String(ind)){chipRow.dataset.i=ind;chipRow.innerHTML=l.map((u,k)=>`<button type="button" class="chip" data-u="${k}">${esc(u.name)}${u.acts?'<small>end to end</small>':''}</button>`).join('')}
  chipRow.querySelectorAll('.chip').forEach(c=>{const k=+c.dataset.u;c.setAttribute('aria-pressed',String(k===uc));c.hidden=!okUc(k)&&k!==uc});
  const ac=chipRow.querySelector(`.chip[data-u="${uc}"]`);if(ac&&chipRow.scrollWidth>chipRow.clientWidth)chipRow.scrollTo({left:ac.offsetLeft-chipRow.clientWidth/2+ac.offsetWidth/2});
  const b=$('#ucbar'),u=UC(),h=`<span class="uq">${esc(u.q)}</span>`+(mode===2?'':` <button type="button" class="linkbtn inl" data-walk>Walk it on the board</button>`);if(b&&b._h!==h){b._h=h;b.innerHTML=h}}
if(chipRow)chipRow.addEventListener('click',ev=>{const c=ev.target.closest('.chip');if(!c)return;const k=+c.dataset.u;if(k===uc)return;uc=k;if(mode===2)idx=0;if(recAny())recSave(true);render(true,mode===2)});
document.addEventListener('click',ev=>{if(!ev.target.closest('[data-walk]'))return;if(dlg.open)dlg.close();mode=2;idx=0;render(true,true)});

/* decision guide and how-to dialogs */
function showDlg(html){$('#dlgin').innerHTML=`<button class="x" type="button" aria-label="Close">&times;</button>`+html;$('#dlgin .x').onclick=()=>dlg.close();
  if(!dlg.open){try{dlg.showModal()}catch(e){dlg.setAttribute('open','')}}$('#dlgin').scrollTop=0;const h=$('#dlgt');if(h)h.focus({preventScroll:true})}
function openGuide(gi,toRules){const s=D.steps[gi];if(!s)return;const C=window.CTRY,rs=rulesFor(stepParts(s)),flag=RSTEPS.includes(s.id);
  const t=s.cmp;const tbl=`<div class="tw"><table><thead><tr>${t[0].map(c=>`<th scope="col">${esc(c)}</th>`).join('')}</tr></thead><tbody>${t[1].map(r=>`<tr><th scope="row">${esc(r[0])}</th>${r.slice(1).map((c,i)=>`<td data-l="${esc(t[0][i+1])}">${esc(c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
  const rules=C&&C.match?(C.code==='global'?(flag?`<h4 id="grules">Rules by location</h4><p>${PICK} to see which bear on this decision.</p>`:''):rs.length?`<h4 id="grules">Rules in ${esc(C.name)} that name these parts</h4>${rulesHTML(rs)}`:flag?`<h4 id="grules">Rules by location</h4><p>No rule listed here for ${esc(C.name)} names the parts in this step.</p>`:''):'';
  showDlg(`<p class="kick">Decision point ${gi+1} of ${D.steps.length}</p><h3 id="dlgt" tabindex="-1">${esc(s.t)}</h3><p class="why">${esc(s.why)}</p>`+
    `<h4>Compare the options</h4>${tbl}<h4>What follows from the choice</h4><ul>${s.then.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>`+
    `<h4>Decide</h4><p>${esc(s.r)}</p>`+rules+(window.RUN?RUN.step(s.id):'')+
    `<div class="row">${gi!==gIdx()?`<button class="btn" type="button" id="dgo">Go to this step</button>`:''}<button class="btn pri" type="button" id="dok">Back to the board</button></div>`);
  if(toRules){const g=$('#grules');if(g)setTimeout(()=>g.scrollIntoView({block:'start'}),60)}
  const go=$('#dgo');if(go)go.onclick=()=>{dlg.close();if(gi<NB){mode=0;idx=gi}else{mode=1;idx=gi-NB}render(true,true)};$('#dok').onclick=()=>dlg.close()}
const LEG=[...document.querySelectorAll('.legend li')].map(li=>li.outerHTML).join('');
function openHow(){showDlg(`<p class="kick">Before you start</p><h3 id="dlgt" tabindex="-1">How to read the board</h3>
  <p class="why">The board uses the same containers as the full architecture. Part 1 starts with the people and apps at the bottom right and works back to the sources on the left. Each step draws only the part it decides.</p>
  <h4>What you see</h4><ul><li><b>Numbered pins</b> mark decision points. Open one to compare the options and see what each choice leads to.</li>
  <li><b>Blue callouts</b> point at the parts that matter in the current step.</li><li><b>Cards</b> are services, <b>cylinders</b> hold data, and the <b>slab</b> at the bottom is the Red Hat OpenShift platform everything runs on.</li>
  <li><b>Coloured stripes</b> on the consumers show how fresh their data must be.</li><li>Click any box for what it does and its source.</li><li>The row above the board picks the <b>use case</b> that Part 3 walks. They are the same use cases as on the full architecture.</li></ul>
  <h4>Lines</h4><ul class="legend2">${LEG}</ul>
  <h4>Moving around</h4><ul><li>Right and left arrow keys step through. Drag to move; use + and − to zoom.</li><li>Present full screen hides everything but the board and the notes. Escape leaves it.</li></ul>
  <div class="row"><button class="btn" type="button" id="dok">Close</button><button class="btn pri" type="button" id="dstart">Start at step 1</button></div>`);
  $('#dok').onclick=()=>dlg.close();$('#dstart').onclick=()=>{dlg.close();mode=0;idx=0;render(true,true)}}
$('#howto').onclick=openHow;

/* card */
const srcs=l=>l.length?`<p class="srcs">Sources: ${l.map(s=>`<a href="${esc(s[1])}">${esc(s[0])}</a>`).join('')}</p>`:'';
const archQ=()=>V.depth==='exec'?'?depth=exec':'';
const archLink=(h,txt)=>`<a class="arch" href="${esc(D.arch)}${archQ()}#trace-${esc(h)}">${esc(txt)}</a>`;
/* the session: what the room decided at each decision point. It lives in this browser; a file or a link carries it elsewhere */
const REC_KEY='wbRecord';
const newRec=()=>({id:Math.random().toString(36).slice(2,10),t:'',date:'',d:{},f:[]});
function normRec(r){if(!r||typeof r!=='object'||!r.d||typeof r.d!=='object'||Array.isArray(r.d))return null;if(!Array.isArray(r.f))r.f=[];if(!r.id)r.id=Math.random().toString(36).slice(2,10);
  Object.keys(r.d).forEach(k=>{const x=r.d[k];if(!x||typeof x!=='object'){delete r.d[k];return}if(!x.sel||typeof x.sel!=='object'){x.sel={};if(x.o&&x.o!=='Something else')x.sel[x.o]='now'}delete x.o;
    Object.keys(x.sel).forEach(o=>{if(x.sel[o]!=='now'&&x.sel[o]!=='later')delete x.sel[o]});if(x.n!==undefined)x.n=String(x.n).slice(0,4000)});
  r.f=r.f.filter(f=>f&&typeof f==='object').slice(0,200);r.t=String(r.t||'').slice(0,200);r.date=String(r.date||'').slice(0,10);if(r.uc!==undefined)r.uc=String(r.uc).slice(0,40);return r}
let REC=(()=>{try{const r=normRec(JSON.parse(localStorage.getItem(REC_KEY)));if(r)return r}catch(e){}return newRec()})();
const FRESH=['Seconds','Minutes','Hours','Days'];
const decided=s=>{const r=REC.d[s.id];return !!(r&&r.sel&&Object.keys(r.sel).length)};
const recCount=()=>D.steps.filter(decided).length;
const recAny=()=>recCount()>0||Object.values(REC.d).some(r=>r.n)||REC.f.length>0;
let savedT=0;
function sessUI(flash){const n=recCount(),t=`${n} of ${D.steps.length} decided`,b=$('#record');if(b)b.textContent=n?`Your session · ${n} of ${D.steps.length}`:'Your session';
  $$('.sess').forEach(e=>{e.textContent=flash?'Saved · '+t:t});clearTimeout(savedT);if(flash)savedT=setTimeout(()=>sessUI(false),1600);progress()}
function recSave(quiet){REC.ind=D.inds[ind].id;REC.uc=UC().id;if(window.RUN)REC.run=RUN.mode;try{localStorage.setItem(REC_KEY,JSON.stringify(REC))}catch(e){}sessUI(!quiet)}
function recSum(r){const now=[],later=[];Object.entries((r&&r.sel)||{}).forEach(([k,v])=>{(v==='now'?now:later).push(k)});return{now,later}}
const ST_NEXT={'':'now',now:'later',later:''},ST_TXT={'':'',now:'Now',later:'Later'};
const selOf=st=>((REC.d[st.id]||{}).sel)||{};
function optBtn(st,o){const v=selOf(st)[o]||'';return `<button type="button" class="ropt${v?' '+v:''}" data-step="${esc(st.id)}" data-opt="${esc(o)}" aria-label="${esc(o)}: ${v?ST_TXT[v]:'not chosen'}">${esc(o)}<span class="rst">${ST_TXT[v]}</span></button>`}
const RHELP='<p class="rhelp">Tap an option to record it: once for now, twice for later, again to clear. The board redraws to match.</p>';
function notesHTML(st){const r=REC.d[st.id]||{};return `<label class="rl">Notes for this decision<textarea id="recn" data-step="${esc(st.id)}" rows="2" placeholder="Why the room chose it, open questions, owners">${esc(r.n||'')}</textarea></label>`+
  (FLOWTIP[st.id]?`<p class="rl">${FLOWTIP[st.id]}</p><button class="linkbtn" type="button" data-recopen="flows">Open the flow sheet (<span class="flown">${flowLbl()}</span>)</button>`:'')}
/* the flow sheet: one row per source and consumer. It starts from the consumers of decision 1, speaks the words of the decisions, and says which consumer still has no flow */
const FLOWTIP={'back-1':'Each consumer chosen here gets a row in the flow sheet: its source, pattern, freshness and owner.','back-7':'This decision is made per flow. List each source, consumer and pattern in the flow sheet.','back-8':'Each source feeds one or more flows. Name it and its owner in the flow sheet.'};
const stepById=id=>D.steps.find(s=>s.id===id);
const optsOf=id=>{const st=stepById(id);return st?st.o.map(o=>o[0]):[]};
const chosenOf=id=>{const sel=((REC.d[id]||{}).sel)||{};return optsOf(id).filter(o=>sel[o])};
const flowsFilled=()=>REC.f.filter(r=>r.s||r.c||r.p);
const flowK=()=>{const n=flowsFilled().length;return `${n} flow${n===1?'':'s'}`};
const flowLbl=()=>flowsFilled().length?flowK():'empty';
const lc=t=>String(t||'').trim().toLowerCase();
/* a row can name a consumer in the words of decision 1 or by the name of its box on the board */
function conNames(o){const st=stepById('back-1'),ids=(st&&st.dm&&st.dm[o])||[];return [o,...ids.map(k=>D.box[k]&&D.box[k][4]).filter(Boolean)].map(lc)}
const conNoFlow=()=>chosenOf('back-1').filter(o=>{const n=conNames(o);return !REC.f.some(r=>n.includes(lc(r.c)))});
function flowChk(){const ch=chosenOf('back-1'),no=conNoFlow();
  if(!ch.length)return 'Decision 1 has no consumers yet. Once it has, the sheet can start with a row for each.';
  return no.length?`No flow yet for: ${no.join('; ')}.`:'Every consumer chosen in decision 1 has a flow.'}
function flowUI(){$$('.flown').forEach(e=>{e.textContent=flowLbl()});$$('.flowk').forEach(e=>{e.textContent=flowK()});const c=$('#flowchk');if(c){const no=conNoFlow();c.textContent=flowChk();c.classList.toggle('ok',chosenOf('back-1').length>0&&!no.length);c.classList.toggle('none',!chosenOf('back-1').length)}
  const b=$('#flowcon');if(b){const k=conNoFlow().length;b.hidden=!k;b.textContent=`Add a row per consumer (${k})`}}
/* what is decided so far, one line each, on every card */
function sofarHTML(){const rows=D.steps.map((s,i)=>{const r=REC.d[s.id]||{},{now,later}=recSum(r);if(!now.length&&!later.length&&!r.n)return '';
    return `<li><button class="linkbtn" type="button" data-recgo="${i}">${i+1}. ${esc(s.t)}</button>${now.length||later.length?`<span class="rd">${now.length?'Now: '+esc(now.join(', ')):''}${now.length&&later.length?' · ':''}${later.length?'Later: '+esc(later.join(', ')):''}</span>`:''}${r.n?`<span class="rn">${esc(r.n)}</span>`:''}</li>`}).filter(Boolean);
  return rows.length?`<details class="rec sofar"><summary>Decided so far<span class="rsum">: <b>${recCount()} of ${D.steps.length}</b></span></summary><ol class="reclist">${rows.join('')}</ol></details>`:''}
function sofar(){const d=$('#card details.sofar'),t=document.createElement('div');t.innerHTML=sofarHTML();const n=t.firstElementChild;
  if(d){if(n){n.open=d.open;d.replaceWith(n)}else d.remove()}else if(n){const nav=$('#card .cnav');if(nav)nav.before(n)}}
document.addEventListener('click',ev=>{const b=ev.target.closest('.ropt');if(!b)return;const id=b.dataset.step,o=b.dataset.opt,r=REC.d[id]||(REC.d[id]={});r.sel=r.sel||{};
  const v=ST_NEXT[r.sel[o]||''];if(v)r.sel[o]=v;else delete r.sel[o];
  b.className='ropt'+(v?' '+v:'');b.querySelector('.rst').textContent=ST_TXT[v];b.setAttribute('aria-label',`${o}: ${v?ST_TXT[v]:'not chosen'}`);
  const w=b.closest('.opt');if(w)w.className='opt'+(v?' '+v:'');decOn=true;dropUndo();recSave();applyDecisions();sofar()});
document.addEventListener('input',ev=>{const t=ev.target;if(t.id==='recn'){const r=REC.d[t.dataset.step]||(REC.d[t.dataset.step]={});r.n=t.value;dropUndo();recSave(true)}
  if(t.id==='rect'){REC.t=t.value;recSave(true)}if(t.id==='recd'){REC.date=t.value;recSave(true)}});
document.addEventListener('change',ev=>{if(ev.target.id==='recn'){sessUI(true);sofar()}});
document.addEventListener('click',ev=>{const o=ev.target.closest('[data-recopen]');if(o)openRecord(o.dataset.recopen==='flows')});
document.addEventListener('click',ev=>{const g=ev.target.closest('[data-recgo]');if(!g)return;const i=+g.dataset.recgo;if(dlg.open)dlg.close();if(i<NB){mode=0;idx=i}else{mode=1;idx=i-NB}render(true,true)});
document.addEventListener('input',ev=>{const t=ev.target;if(t.dataset&&t.dataset.fi!==undefined){const r=REC.f[+t.dataset.fi];if(r){r[t.dataset.ff]=t.value;dropUndo();recSave();flowUI()}}});
document.addEventListener('change',ev=>{const t=ev.target;if(t.dataset&&t.dataset.fi!==undefined&&t.tagName==='SELECT'){const r=REC.f[+t.dataset.fi];if(r){r[t.dataset.ff]=t.value;recSave()}}});
function flowRows(){return REC.f.map((r,i)=>`<tr><td data-l="Source"><input list="dl-src" data-fi="${i}" data-ff="s" value="${esc(r.s||'')}" aria-label="Source, flow ${i+1}"></td><td data-l="Consumer"><input list="dl-con" data-fi="${i}" data-ff="c" value="${esc(r.c||'')}" aria-label="Consumer, flow ${i+1}"></td>`+
  `<td data-l="Pattern"><input list="dl-pat" data-fi="${i}" data-ff="p" value="${esc(r.p||'')}" aria-label="Pattern, flow ${i+1}"></td><td data-l="Freshness"><select data-fi="${i}" data-ff="fr" aria-label="Freshness, flow ${i+1}"><option value=""></option>${FRESH.map(f=>`<option${r.fr===f?' selected':''}>${f}</option>`).join('')}</select></td>`+
  `<td data-l="Owner"><input data-fi="${i}" data-ff="o" value="${esc(r.o||'')}" aria-label="Owner, flow ${i+1}"></td><td><button class="fx" type="button" data-fdel="${i}" aria-label="Remove flow ${i+1}">&times;</button></td></tr>`).join('')}
function flowLists(){const dl=(id,a)=>`<datalist id="${id}">${a.map(x=>`<option value="${esc(x)}">`).join('')}</datalist>`,words=(id,rest)=>{const ch=chosenOf(id);return [...new Set([...ch,...optsOf(id).filter(o=>!ch.includes(o)),...rest])]};
  return dl('dl-src',words('back-8',D.flowsrc||[]))+dl('dl-con',words('back-1',D.flowcon||[]))+dl('dl-pat',words('back-7',D.flowpat||[]))}
const today=()=>{const d=new Date();return d.toISOString().slice(0,10)};
function viewURL(hash){const p=new URLSearchParams();p.set('ind',D.inds[ind].id);p.set('uc',UC().id);if(V.depth==='exec')p.set('depth','exec');if(window.RUN&&RUN.mode!=='any')p.set('run',RUN.mode);
  return (D.site||'')+'whiteboarding.html?'+p.toString().replace(/%2C/g,',')+(hash?'#'+hash:'')}
function recMD(){const I=D.inds[ind],run=window.RUN?RUN.modes.find(m=>m[0]===RUN.mode)[1]:'Any',C=window.CTRY,loc=C&&C.code!=='global',sg=suggest();
  let md=`# Architecture decisions${REC.t?': '+REC.t:''}\n\nDate: ${REC.date||today()}  \nSite version: ${SITEV}  \nIndustry reading: ${I.name}  \nUse case: ${UC().name} (${UC().q})  \nWhere it runs: ${run}  \nLocation for rules: ${loc?C.label:'None picked'}  \n${sg?`Suggested path: ${sg.name}  \n`:''}Open this view: ${viewURL(D.steps[0].id)}\n\nRecorded with the IBM Data and AI Platform Architecture whiteboard. Not an official IBM publication.${loc?' Rule summaries guide architecture decisions and are not legal advice.':''}\n`;
  D.steps.forEach((s,i)=>{const r=REC.d[s.id]||{};const {now,later}=recSum(r),rs=rulesFor(stepParts(s));md+=`\n## ${i+1}. ${s.t}\n\n- Now: ${now.length?now.join(', '):'Not decided yet'}\n`+(later.length?`- Later: ${later.join(', ')}\n`:'')+``+(r.n?`- Notes: ${r.n.replace(/\n+/g,' ')}\n`:'')+(rs.length?`- Rules in ${C.name} that name these parts: ${rs.map(x=>`${x.t} (${x.u})`).join('; ')}\n`:'')+`- Open this step: ${viewURL(s.id)}\n- What follows:\n${s.then.map(x=>'  - '+x).join('\n')}\n`});
  const fl=REC.f.filter(r=>r.s||r.c||r.p);if(fl.length){md+=`\n## Flow sheet\n\n| Source | Consumer | Pattern | Freshness | Owner |\n| --- | --- | --- | --- | --- |\n`+fl.map(r=>`| ${[r.s,r.c,r.p,r.fr,r.o].map(x=>(x||'').replace(/\|/g,'/')).join(' | ')} |`).join('\n')+'\n'}
  return md}
function saveText(name,text,mime){if(window.__viewerSave){window.__viewerSave(name,text).catch(()=>{});return}
  try{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([text],{type:mime}));a.download=name;document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},500)}catch(e){}}
const b64e=t=>{let b='';new TextEncoder().encode(t).forEach(x=>{b+=String.fromCharCode(x)});return btoa(b).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'')};
const b64d=s=>new TextDecoder().decode(Uint8Array.from(atob(s.replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0)));
async function deflate(txt){const s=new Blob([new TextEncoder().encode(txt)]).stream().pipeThrough(new CompressionStream('deflate-raw'));const u=new Uint8Array(await new Response(s).arrayBuffer());let b='';u.forEach(x=>{b+=String.fromCharCode(x)});return btoa(b).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'')}
async function inflate(b64){const bin=Uint8Array.from(atob(b64.replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0));const s=new Blob([bin]).stream().pipeThrough(new DecompressionStream('deflate-raw'));return new TextDecoder().decode(await new Response(s).arrayBuffer())}
/* the version of the site that wrote a file, a link or an export, so an old one can be told from a new one */
const SITEV=(document.querySelector('meta[name="version"]')||{}).content||'';
const sessPack=()=>({app:'ibm-data-ai-architecture',kind:'whiteboard-session',v:1,site:SITEV,saved:today(),country:window.CTRY?CTRY.code:'global',session:REC});
async function sessLink(){const t=JSON.stringify(sessPack());let c;try{c='z'+await deflate(t)}catch(e){c='r'+b64e(t)}return (D.site||baseUrl().replace(/[^/]*$/,''))+'whiteboarding.html?s='+c}
/* take over a session from a file or a link: its reading, where it runs and its location come with it */
function adopt(r,country){UNDO=null;REC=r;if(r.ind){const i=D.inds.findIndex(x=>x.id===r.ind);if(i>=0&&okInd(i))ind=i}setUcId(r.ind===D.inds[ind].id?r.uc:null);
  try{localStorage.setItem(REC_KEY,JSON.stringify(REC))}catch(e){}
  if(r.run&&window.RUN&&RUN.mode!==r.run)RUN.set(r.run);
  const s=$('#ctry');if(country&&s&&s.value!==country&&[...s.options].some(o=>o.value===country)){s.value=country;s.dispatchEvent(new Event('change'))}
  decOn=true;applyInd();render(false)}
async function fromLink(){const q=new URLSearchParams(location.search),s=q.get('s');if(!s)return;
  q.delete('s');const rest=q.toString().replace(/%2C/g,',');try{history.replaceState(null,'',location.pathname+(rest?'?'+rest:'')+location.hash)}catch(e){}
  let o=null;try{o=JSON.parse(s[0]==='z'?await inflate(s.slice(1)):b64d(s.slice(1)))}catch(e){}
  const r=o&&normRec(o.session||o);
  if(!r){showDlg(`<p class="kick">Session link</p><h3 id="dlgt" tabindex="-1">That link could not be read</h3><p class="why">It may have been cut short by a chat or mail app. Ask for the session file instead.</p><div class="row"><button class="btn pri" type="button" id="dok">Close</button></div>`);$('#dok').onclick=()=>dlg.close();return}
  if(!recAny()||REC.id===r.id){adopt(r,o.country);return}
  const k=D.steps.filter(x=>r.d[x.id]&&r.d[x.id].sel&&Object.keys(r.d[x.id].sel).length).length;
  showDlg(`<p class="kick">A link with a session</p><h3 id="dlgt" tabindex="-1">Open the linked session?</h3><p class="why">The link carries ${r.t?'“'+esc(r.t)+'”':'a session'} with ${k} of ${D.steps.length} decisions. This browser already holds a session with ${recCount()}. Opening the link replaces it here.</p>
  <div class="row"><button class="btn" type="button" id="lkkeep">Keep mine</button><button class="btn" type="button" id="lksave">Save mine as a file first</button><button class="btn pri" type="button" id="lkopen">Open the linked session</button></div><p class="copied" id="recmsg" aria-live="polite"></p>`);
  $('#lkkeep').onclick=()=>dlg.close();$('#lksave').onclick=()=>{saveSession();$('#recmsg').textContent='Download started.'};$('#lkopen').onclick=()=>{dlg.close();adopt(r,o.country)}}
function saveSession(){saveText(`whiteboard-session-${REC.date||today()}.json`,JSON.stringify(sessPack(),null,1),'application/json')}
function openRecord(toFlows){const n=recCount(),I=D.inds[ind],run=window.RUN?RUN.modes.find(m=>m[0]===RUN.mode)[1]:'Any',C=window.CTRY,sg=suggest();
  showDlg(`<p class="kick">${n} of ${D.steps.length} decisions recorded · <span class="flowk">${flowK()}</span></p><h3 id="dlgt" tabindex="-1">Your session</h3>
  <p class="why">What the room decided, saved in this browser as you go. Continue in the designer, or keep it as a file or a link.</p>
  <p class="facts"><span><b>Reading</b>${esc(I.name)}</span><span><b>Use case</b>${esc(UC().name)}</span><span><b>Where it runs</b>${esc(run)}</span><span><b>Location</b>${C&&C.code!=='global'?esc(C.label):'None picked'}</span>${sg?`<span><b>Suggested path</b>${esc(sg.name)}</span>`:''}</p>
  <div class="row lead"><a class="btn pri${n?'':' off'}" href="designer.html${C&&C.code!=='global'?'?country='+C.code+(C.res?'&res=1':''):''}#wb" id="recdz"${n?'':' aria-disabled="true" tabindex="-1"'}>Continue in the designer</a><button class="btn" type="button" id="reclk">Copy session link</button><button class="btn" type="button" id="recsv">Save session file</button></div>
  <p class="rl">${n?'The designer opens with the parts you chose, your decisions and notes, the flow sheet, this reading and where it runs. Decisions you change there come back here.':'Record at least one decision to continue in the designer.'}</p><p class="copied" id="recmsg" aria-live="polite"></p>
  <div class="recmeta"><label class="rl">Session name<input type="text" id="rect" value="${esc(REC.t||'')}" placeholder="For example: Data platform workshop"></label><label class="rl">Date<input type="date" id="recd" value="${esc(REC.date||today())}"></label></div>
  <ol class="reclist">${D.steps.map((s,i)=>{const r=REC.d[s.id]||{};return `<li><button class="linkbtn" type="button" data-recgo="${i}">${esc(s.t)}</button>${(()=>{const {now,later}=recSum(r);return now.length||later.length?`<span class="rd">${now.length?'Now: '+esc(now.join(', ')):''}${now.length&&later.length?'<br>':''}${later.length?'Later: '+esc(later.join(', ')):''}</span>`:'<span class="rnd">Not decided yet</span>'})()}${r.n?`<span class="rn">${esc(r.n)}</span>`:''}</li>`}).join('')}</ol>
  <h4 id="flowsh">Flow sheet</h4><p class="rl">One row per flow: a source, a consumer and how fresh that consumer needs the data. One source can have several rows, one per consumer.</p>${flowLists()}
  <div class="flows"><table><thead><tr><th>Source</th><th>Consumer</th><th>Pattern</th><th>Freshness</th><th>Owner</th><th></th></tr></thead><tbody id="flowbody">${flowRows()}</tbody></table></div><p class="rl fchk" id="flowchk"></p><div class="fbtns"><button class="btn" type="button" id="flowadd">Add a flow</button><button class="btn" type="button" id="flowcon" hidden></button></div>
  <div class="row"><button class="btn" type="button" id="recnew">Reset</button><button class="btn" type="button" id="recop">Open a session file</button><button class="btn" type="button" id="reccp">Copy as text</button><button class="btn" type="button" id="recpr">Print</button><button class="btn" type="button" id="recdl">Download (Markdown)</button></div><input type="file" id="recfile" accept=".json,application/json" hidden>`);
  const msg=t=>{$('#recmsg').textContent=t};
  const fb=$('#flowbody'),bindDel=()=>$$('[data-fdel]').forEach(b=>b.onclick=()=>{REC.f.splice(+b.dataset.fdel,1);dropUndo();recSave(true);fb.innerHTML=flowRows();bindDel();flowUI()});bindDel();flowUI();
  $('#flowadd').onclick=()=>{REC.f.push({});dropUndo();recSave(true);fb.innerHTML=flowRows();bindDel();flowUI();const ins=fb.querySelectorAll('tr:last-child input');if(ins[0])ins[0].focus()};
  $('#flowcon').onclick=()=>{const add=conNoFlow();if(!add.length)return;const at=REC.f.length;add.forEach(o=>REC.f.push({c:o}));dropUndo();recSave(true);fb.innerHTML=flowRows();bindDel();flowUI();const first=fb.querySelectorAll('tr')[at];if(first){const i=first.querySelector('input');if(i)i.focus()}};
  if(toFlows===true)setTimeout(()=>{$('#flowsh').scrollIntoView({block:'start'});if(!REC.f.length)$('#flowadd').focus()},60);
  $('#recdz').onclick=ev=>{if(!recCount()){ev.preventDefault();return}recSave(true)};
  const copy=(t,ok)=>(navigator.clipboard&&navigator.clipboard.writeText?navigator.clipboard.writeText(t):Promise.reject()).then(()=>msg(ok),()=>msg('Copy is blocked here. Use the file or the download instead.'));
  $('#reclk').onclick=async()=>{const u=await sessLink();copy(u,u.length>7000?'Link copied. It is long, and some apps cut long links: send the session file if it does not open.':'Link copied. Whoever opens it gets a copy of this session.')};
  $('#recsv').onclick=()=>{saveSession();msg('Download started.')};
  $('#recop').onclick=()=>$('#recfile').click();
  $('#recfile').onchange=async ev=>{const f=ev.target.files&&ev.target.files[0];ev.target.value='';if(!f)return;let o=null;try{o=JSON.parse(await f.text())}catch(e){}
    const r=o&&normRec(o.session||o);if(!r||o.design||Array.isArray(o.nodes)){msg('That file is not a session saved from this page.');return}dlg.close();adopt(r,o.country)};
  $('#recdl').onclick=()=>{saveText(`architecture-decisions-${(REC.date||today())}.md`,recMD(),'text/markdown');msg('Download started.')};
  $('#reccp').onclick=()=>copy(recMD(),'Copied.');
  $('#recpr').onclick=()=>{let p=$('#recprint');if(!p){p=document.createElement('div');p.id='recprint';document.body.appendChild(p)}
    p.innerHTML=`<h1>Architecture decisions${REC.t?': '+esc(REC.t):''}</h1><p>${esc(REC.date||today())} · ${esc(D.inds[ind].name)} reading · ${esc(UC().name)}${C&&C.code!=='global'?' · Rules for '+esc(C.label):''} · Site version ${esc(SITEV)}</p><p>Open this view: ${esc(viewURL(D.steps[0].id))}</p>`+D.steps.map((s,i)=>{const r=REC.d[s.id]||{},rs=rulesFor(stepParts(s));return `<h2>${i+1}. ${esc(s.t)}</h2><p><b>Now:</b> ${esc(recSum(r).now.join(', ')||'Not decided yet')}</p>${recSum(r).later.length?`<p><b>Later:</b> ${esc(recSum(r).later.join(', '))}</p>`:''}${r.n?`<p><b>Notes:</b> ${esc(r.n)}</p>`:''}${rs.length?`<p><b>Rules in ${esc(C.name)} that name these parts:</b> ${esc(rs.map(x=>x.t).join('; '))}</p>`:''}<p class="pnote">${esc(viewURL(s.id))}</p><ul>${s.then.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>`}).join('')+(REC.f.some(r=>r.s||r.c||r.p)?`<h2>Flow sheet</h2><table><thead><tr><th>Source</th><th>Consumer</th><th>Pattern</th><th>Freshness</th><th>Owner</th></tr></thead><tbody>${REC.f.filter(r=>r.s||r.c||r.p).map(r=>`<tr>${[r.s,r.c,r.p,r.fr,r.o].map(x=>`<td>${esc(x||'')}</td>`).join('')}</tr>`).join('')}</tbody></table>`:'')+`<p class="pnote">IBM Data and AI Platform Architecture whiteboard. Not an official IBM publication.</p>`;
    dlg.close();document.body.classList.add('printrec');const off=()=>{document.body.classList.remove('printrec');removeEventListener('afterprint',off)};addEventListener('afterprint',off);window.print();setTimeout(off,1500)};
  $('#recnew').onclick=openReset}
/* reset: clear the session, or put the whole whiteboard back to how it opens. One step of undo, kept until the next thing is recorded */
let UNDO=null;
function dropUndo(){if(!UNDO)return;UNDO=null;const u=$('#card .undo');if(u)u.remove()}
const viewDef=()=>ind===0&&uc===defUc()&&!filterOn&&V.depth!=='exec'&&(!window.RUN||RUN.mode==='any');
const canReset=()=>recAny()||!viewDef();
function doReset(all){UNDO={rec:JSON.parse(JSON.stringify(REC)),ind,uc,mode,idx,V:Object.assign({},V),filterOn,run:window.RUN?RUN.mode:'any',url:location.href,all};
  REC=newRec();mode=0;idx=0;decOn=true;
  if(all){filterOn=false;V={inds:null,uc:null,parts:null,steps:null,depth:'arch'};ind=0;uc=defUc();
    try{const u=new URL(location.href);['ind','uc','parts','steps','depth'].forEach(k=>u.searchParams.delete(k));history.replaceState(null,'',u.pathname+u.search.replace(/%2C/g,',')+u.hash)}catch(e){}
    if(window.RUN&&RUN.mode!=='any')RUN.set('any')}
  else if(!partOk(0)||!okStep(0,0))[mode,idx]=firstAllowed();
  applyInd();recSave(true);render(true,true)}
function undoReset(){const u=UNDO;if(!u)return;UNDO=null;REC=u.rec;V=u.V;filterOn=u.filterOn;ind=u.ind;uc=u.uc;mode=u.mode;idx=u.idx;decOn=true;
  try{history.replaceState(null,'',u.url)}catch(e){}
  if(window.RUN&&RUN.mode!==u.run)RUN.set(u.run,false);
  applyInd();recSave(true);render(true,true)}
function openReset(){const n=recCount(),any=recAny(),nf=REC.f.filter(r=>r.s||r.c||r.p).length;
  showDlg(`<p class="kick">${any?`${n} of ${D.steps.length} decisions recorded · ${nf} flow${nf===1?'':'s'}`:'Nothing recorded yet'}</p><h3 id="dlgt" tabindex="-1">Reset</h3>
  <p class="why">Choose how far back to go. You can undo it until you record the next decision. The location in the top bar stays, because it applies to all three pages.</p>
  <div class="presets"><button type="button" class="preset" id="rstdec"${any?'':' disabled'}><b>Clear decisions</b><span>Removes the choices, notes and flow sheet, and goes back to the first step. The reading, the use case and where it runs stay.</span></button>
  <button type="button" class="preset" id="rstall"><b>Reset the whiteboard</b><span>Clears the decisions too, and puts back the ${esc(D.inds[0].name.toLowerCase())} reading and its use case, Any for where it runs, Architect depth, and every part and step a link had left out.</span></button></div>
  <p class="copied" id="recmsg" aria-live="polite"></p>
  <div class="row"><button class="btn" type="button" id="dok">Cancel</button>${any?'<button class="btn" type="button" id="rstsave">Save a session file first</button>':''}</div>`);
  $('#dok').onclick=()=>dlg.close();const sv=$('#rstsave');if(sv)sv.onclick=()=>{saveSession();$('#recmsg').textContent='Download started.'};
  $('#rstdec').onclick=()=>{dlg.close();doReset(false)};$('#rstall').onclick=()=>{dlg.close();doReset(true)}}
document.addEventListener('click',ev=>{if(ev.target.closest('[data-reset]'))openReset();else if(ev.target.closest('[data-undo]'))undoReset()});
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
    k.innerHTML='<span class="rk"><i class="dk-now"></i>Chosen now</span><span class="rk"><i class="dk-later"></i>Later</span><span class="rk"><i class="dk-out"></i>Not chosen</span><span class="rk dk-note">From your session</span>'}else if(k)k.remove()}
/* which path the session points to, and why */
function suggest(){if(!recCount())return null;const sel=id=>((REC.d[id]||{}).sel)||{},now=(id,o)=>sel(id)[o]==='now',C=window.CTRY,run=window.RUN?RUN.mode:'any';
  const inC=!!(C&&C.code!=='global'&&C.level&&C.level(D.inds[ind].id).store==='in');let id,why;
  if(run==='country'||inC||now('trust-5','Disconnected')){id='sovereign';why=inC?`a rule in ${C.name} keeps data ${C.keep}`:run==='country'?'the view is set to in-country':'the room chose a disconnected install'}
  else if(now('back-8','Existing platforms')||now('back-4','Query in place')){id='modernize';why='the room starts from platforms it already has'}
  else{const k=Object.values(sel('back-1')).filter(v=>v==='now').length;id=k>=3?'start-big':'start-small';why=k>=3?`${k} kinds of consumer start now`:'few consumers start now'}
  const i=D.journeys.findIndex(j=>j.id===id);return i<0?null:{i,id,why,name:D.journeys[i].name}}
/* rules of the picked location that name the parts a step decides */
const kidsOf={};Object.keys(D.box).forEach(k=>{const q=D.box[k][7];if(q)(kidsOf[q]=kidsOf[q]||[]).push(k)});
const stepParts=s=>[...new Set([...(s.hl||[]),...Object.values(s.dm||{}).flat()])].filter(k=>D.box[k]);
function rulesFor(ids){const C=window.CTRY;if(!C||!C.match||C.code==='global')return [];return C.match(ids,{par:k=>D.box[k]&&D.box[k][7],kids:k=>kidsOf[k]||[],ind:D.inds[ind].id})}
const RSTEPS=['back-5','trust-1','trust-2','trust-3','trust-5'];   /* where a location's rules most often settle the answer */
const PICK='Rules differ from place to place. <button type="button" class="linkbtn inl" data-pickc>Pick a location</button>';
function rulesLine(st){const C=window.CTRY;if(!C||!C.match)return '';const flag=RSTEPS.includes(st.id);
  if(C.code==='global')return flag?`<p class="rline">${PICK} to see which bear on this decision.</p>`:'';
  const n=rulesFor(stepParts(st)).length;if(!n)return flag?`<p class="rline">No rule listed here for ${esc(C.name)} names the parts in this step.</p>`:'';
  return `<p class="rline">In ${esc(C.name)}, ${n===1?'one rule names':n+' rules name'} the parts in this step. <button type="button" class="linkbtn inl" data-rules="${esc(st.id)}">See ${n===1?'it':'them'}</button></p>`}
function walkRulesLine(st){const C=window.CTRY;if(!C||!C.match)return '';
  if(C.code==='global')return st.r?`<p class="rline">${PICK} to see which bear on this step.</p>`:'';
  const n=rulesFor(st.p).length;if(!n)return st.r?`<p class="rline">No rule listed here for ${esc(C.name)} names the parts in this step.</p>`:'';
  return `<p class="rline">In ${esc(C.name)}, ${n===1?'one rule names':n+' rules name'} the parts in this step. <button type="button" class="linkbtn inl" data-rules="walk">See ${n===1?'it':'them'}</button></p>`}
function openWalkRules(){const C=window.CTRY,st=stepsOf(2)[idx];if(!C||C.code==='global'||!st)return;const rs=rulesFor(st.p);
  showDlg(`<p class="kick">Rules by location · ${esc(C.label)}</p><h3 id="dlgt" tabindex="-1">${rs.length===1?'One rule names':rs.length+' rules name'} the parts in this step</h3><p class="why">${esc(UC().name)}, step ${idx+1}: ${esc(st.t)}</p>${rulesHTML(rs)}<div class="row"><button class="btn pri" type="button" id="dok">Back to the board</button></div>`);$('#dok').onclick=()=>dlg.close()}
/* which parts of a decision the picked use case walks through */
const low1=w=>/^[A-Z]{2,}\b/.test(w)?w:w.charAt(0).toLowerCase()+w.slice(1);   /* "Fraud operations" reads on in a sentence; "CISO and AI platform owners" keeps its capitals */
const nmOf=k=>{const A=window.RUN&&RUN.alt(k);return A?A.n:D.box[k][4]};
/* part names can hold a comma ("Evaluate, monitor"): then the list is split with semicolons */
const sepOf=a=>a.some(x=>x.includes(','))?'; ':', ';
const listAnd=a=>a.length<2?a.join(''):a.slice(0,-1).join(sepOf(a))+(sepOf(a)==='; '?'; and ':' and ')+a[a.length-1];
function ucLine(st){const sp=new Set(stepParts(st)),hit=[];
  stepsOf(2).forEach(s=>s.p.forEach(k=>{if(hit.includes(k))return;const par=D.box[k]&&D.box[k][7];if(sp.has(k)||(par&&sp.has(par))||(kidsOf[k]||[]).some(c=>sp.has(c)))hit.push(k)}));
  if(!hit.length)return '';const show=hit.slice(0,5).map(nmOf),more=hit.length-show.length;
  return `<p class="ex ucx"><b>For ${esc(UC().name)}.</b> The walk in Part 3 uses ${esc(more>0?show.join(sepOf(show)):listAnd(show))}${more>0?`${sepOf(show)==='; '?';':''} and ${more} more`:''} from this step.</p>`}
function rulesHTML(rs){const C=window.CTRY;return `<ul class="rlist">${rs.map(x=>`<li><b>${esc(x.t)}</b>${C.chip(x)}<span>${esc(x.x)}</span><a href="${esc(x.u)}" target="_blank" rel="noopener">Source</a></li>`).join('')}</ul><p class="rnote">Summaries to guide architecture decisions, not legal advice. Checked ${esc(C.checked||'')}.</p>`}
function openRulesAll(){const C=window.CTRY;if(!C||C.code==='global')return;const rs=C.cards(D.inds[ind].id);
  showDlg(`<p class="kick">Rules by location · ${esc(C.label)}</p><h3 id="dlgt" tabindex="-1">${rs.length} ${rs.length===1?'rule':'rules'} for the ${esc(D.inds[ind].name.toLowerCase())} reading</h3>${rulesHTML(rs)}<div class="row"><button class="btn pri" type="button" id="dok">Back to the board</button></div>`);$('#dok').onclick=()=>dlg.close()}
function cardHTML(){const list=stepsOf(mode),st=list[idx],M=MODES[mode],I=D.inds[ind];
  const [pk,pn]=posOf(),U=UC(),act=mode===2&&U.acts?U.acts.filter(a=>a.at<=idx).pop():null;const kick=`${M.part}: ${M.name}${mode===2?' · '+esc(U.name):''} · ${act?esc(act.n)+' · ':''}${mode===3?'Path':'Step'} ${pk} of ${pn}${mode<2?` · Decision ${gIdx()+1} of ${D.steps.length}`:''}`;
  let h=`<p class="kick">${kick}</p>`+(UNDO?`<p class="hand undo">${UNDO.all?'The whiteboard is back to how it opens.':'Decisions cleared.'} <button type="button" class="linkbtn inl" data-undo>Undo</button></p>`:'');
  /* one line where a part hands over to the next */
  if(mode>0&&visIdx(mode)[0]===idx){const nb=D.steps.slice(0,NB).filter(decided).length,any=recCount()>0;
    h+=`<p class="hand">${mode===1?(any?`Part 1 is done: ${nb} of ${NB} decided. `:'')+'Part 2 adds trust to the parts drawn so far.':mode===2?(any?`Parts 1 and 2: ${recCount()} of ${D.steps.length} decided. `:'')+'Now a use case walks through the board to test it.':'Last part: choose how to start.'}</p>`}
  if(mode<2){const ex=I.ex[st.id],gi=gIdx(),exec=V.depth==='exec',sel=selOf(st);
    h+=`<h3 id="ctitle" tabindex="-1">${esc(st.t)}</h3>`+
      (exec?`<p class="plain">${esc(st.why)}</p><div class="ropts" role="group" aria-label="Options for: ${esc(st.t)}">${st.o.map(o=>optBtn(st,o[0])).join('')}</div>`
        :`<button class="guide" type="button" id="openguide"><span class="pn">${gi+1}</span>Open the decision guide: compare the options and what each one leads to</button><p class="plain">${esc(st.p)}</p><div class="opts" role="group" aria-label="Options for: ${esc(st.t)}">`+
          st.o.map(o=>`<div class="opt${sel[o[0]]?' '+sel[o[0]]:''}">${optBtn(st,o[0])}<span>${esc(o[1])}</span>${o[2].length?`<span class="pcs">${o[2].map(c=>`<a class="pc" href="${esc(c[1])}">${esc(c[0])}</a>`).join('')}</span>`:''}</div>`).join('')+'</div>')+
      RHELP+rulesLine(st)+
      `<p class="rule"><b>Decide.</b> ${esc(st.r)}</p>`+(exec?`<h4 class="subh">What follows</h4><ul class="follows">${st.then.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>`:`<p class="avoid"><b>Avoid.</b> ${esc(st.a)}</p>`)+
      (ex?`<p class="ex"><b>In ${esc(I.name.toLowerCase())}.</b> ${esc(ex)}</p>`:'')+ucLine(st)+`<p class="ask"><b>Ask the room.</b> ${esc(st.q)}</p>`+notesHTML(st)+
      (exec?`<button class="guide" type="button" id="openguide"><span class="pn">${gi+1}</span>Compare the options side by side</button>`
        :`<details><summary>Architect detail</summary><ul>${st.d.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>${srcs(st.src)}</details>`+archLink(st.arch,'See this step in the full architecture'));
  }else if(mode===2){const ds=decStates(),out=st.p.filter(k=>ds[k]==='out'),lat=st.p.filter(k=>ds[k]==='later'),lastS=idx===list.length-1;
    /* a step that states a dated fact links to it on the facts page, in a new tab so the walk keeps its place */
    const fsrc=st.f?` <a class="srcl" href="${esc(D.srcpage+(st.f.length>1?'#f='+st.f.join(','):'#fact-'+st.f[0]))}" target="_blank" rel="noopener">${st.f.length>1?'Sources':'Source'}</a>`:'';
    h+=(idx===0?`<p class="uq"><b>${esc(U.q)}</b> Asked by ${esc(low1(U.who))}.</p>`:'')+
      `<h3 id="ctitle" tabindex="-1">${esc(st.t)}</h3><p class="plain">${esc(st.x)}${fsrc}</p>`+
      (out.length||lat.length?`<p class="wchk"><b>Check against your session.</b> ${out.length?`Not chosen: ${esc(out.map(nmOf).join(sepOf(out.map(nmOf))))}. `:''}${lat.length?`Marked for later: ${esc(lat.map(nmOf).join(sepOf(lat.map(nmOf))))}. `:''}Change the decision, or route this step another way.</p>`
        :Object.keys(ds).length?`<p class="wchk ok">This step uses only parts the room chose or left open.</p>`:'')+
      walkRulesLine(st)+(window.RUN?RUN.note(st.p):'')+
      (idx===0?`<p class="hint">The blue dot follows the connections of each step. Pick another use case above the board to walk that one.</p>`:'')+
      (lastS?`<p class="rule"><b>The answer.</b> ${esc(U.a)}</p><p class="rule"><b>Check the loop.</b> The use case ran from its sources to the people who act on it, through the parts chosen in Parts 1 and 2. If a step needed a part the room left out, change that decision or add the part now.</p>`:'')+
      archLink(U.id+'-'+(idx+1),'See this step in the full architecture');
  }else{const sg=suggest(),C=window.CTRY;
    h+=`<div class="pbtns" role="group" aria-label="Paths">${list.map((j,i)=>`<button type="button" class="pbtn" data-j="${i}" aria-pressed="${i===idx}">${esc(j.name)}${sg&&sg.i===i?'<span class="sg">Suggested</span>':''}</button>`).join('')}</div>`+
      (sg?`<p class="hand">Your session points to <b>${esc(sg.name)}</b>, because ${esc(sg.why)}.</p>`:'')+
      `<h3 id="ctitle" tabindex="-1">${esc(st.name)}</h3><p class="plain"><b>Fits when.</b> ${esc(st.fits)}</p>`+
      `<ol class="phases">${st.ph.map(p=>`<li><b>${esc(p[0])}</b><ul>${p[1].map(x=>`<li>${esc(x)}</li>`).join('')}</ul></li>`).join('')}</ol>`+
      `<p class="rule"><b>Defer.</b> ${esc(st.defer)}</p><p class="rule"><b>Move on when.</b> ${esc(st.sig)}</p><p class="avoid"><b>Watch for.</b> ${esc(st.watch)}</p>`+
      `<details><summary>Sources</summary>${srcs(st.src)}</details>`+
      (st.id==='sovereign'&&C&&C.match?(C.code==='global'?`<p class="rline">${PICK} to see the rules for this reading.</p>`:`<p class="rline">${C.cards(I.id).length} rules are listed for ${esc(C.name)} in this reading. <button type="button" class="linkbtn inl" data-rules="all">See them</button></p>`):'');
  }
  const np=nextPos(),last=!np,first=!prevPos(),nxt=!np?'Finish: your session':np[0]===mode?'Next':`Next: ${MODES[np[0]].name}`;
  if(window.RUN&&mode<2)h+=RUN.note(st.hl||[]);
  return h+sofarHTML()+`<div class="cnav"><button class="btn" type="button" id="cprev" ${first?'disabled':''}>Back</button><button class="sess" type="button" data-recopen aria-live="polite"></button><button class="btn pri" type="button" id="cnext">${nxt}</button></div>`}

function posOf(){const v=visIdx(mode);let k=v.indexOf(idx);if(k<0){const w=[...v,idx].sort((a,b)=>a-b);return[w.indexOf(idx)+1,w.length]}return[k+1,v.length]}
function updateBars(){const st=stepsOf(mode)[idx],I=D.inds[ind],M=MODES[mode],[k,n]=posOf();
  $('#vsumt').textContent=`${I.name} reading · ${V.depth==='exec'?'Executive':'Architect'} depth`;
  $('#plab').innerHTML=`<b>${esc(M.name)}</b>${mode===2?' · '+esc(UC().name):''} · ${k} of ${n} · ${esc(st.t||st.name)}`;
  const pp=prevPos(),np=nextPos();$('#pprev').disabled=!pp;$('#pnext').disabled=false;$('#pnext').textContent=!np?'Finish':np[0]===mode?'Next':`Next: ${MODES[np[0]].name}`;
  const f=$('#filt');f.hidden=!filterOn;if(filterOn){const bits=[];if(V.inds)bits.push(`${V.inds.length} ${V.inds.length===1?'industry':'industries'}`);if(V.uc)bits.push(`${V.uc.length} ${V.uc.length===1?'use case':'use cases'}`);if(V.parts)bits.push(`${V.parts.length} of 4 parts`);if(V.steps)bits.push(`${V.steps.length} of ${D.steps.length} decision points`);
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
  renderChips();progress();
  updateBars();
  card.innerHTML=cardHTML();$('#cprev').onclick=prev;$('#cnext').onclick=next;sessUI(false);
  const og=$('#openguide');if(og)og.onclick=()=>openGuide(gIdx());
  $$('.pbtn').forEach(b=>b.onclick=()=>{idx=+b.dataset.j;render(true,true)});
  hidePop();renderCallouts();runDot();applyDecisions();requestAnimationFrame(()=>focusCam(anim));
  const h=mode===0?`#back-${idx+1}`:mode===1?`#trust-${idx+1}`:mode===2?`#forward-${UC().id}-${idx+1}`:`#path-${list[idx].id}`;
  if(location.hash!==h)history.replaceState(null,'',h);
  if(focusCard){card.scrollTop=0;
    /* on a narrow screen the card sits under the board: bring the board and the new title back into view */
    if(wb.classList.contains('present')){const w=$('.wb');if(w)w.scrollTop=0}
    else if(matchMedia('(max-width:1100px)').matches){const hd=document.querySelector('header'),off=hd&&getComputedStyle(hd).position==='sticky'?hd.offsetHeight:0,top=Math.max(0,$('.wb').getBoundingClientRect().top+scrollY-off-8);
      if(Math.abs(scrollY-top)>30)scrollTo({top,behavior:RM?'auto':'smooth'})}
    const t=$('#ctitle');if(t&&!wb.classList.contains('present'))t.focus({preventScroll:true})}}
/* every decision point on one line: decided, current, open. The walk and the paths keep their own short line */
function progress(){const list=stepsOf(mode),el=$('#dots');if(!el)return;const rst=canReset()?'<button type="button" class="linkbtn dreset" data-reset>Reset</button>':'';
  if(mode<2){const gi=gIdx();el.innerHTML=D.steps.map((s,i)=>{const m=i<NB?0:1,ii=i<NB?i:i-NB;if((!okPart(m)||!okStep(m,ii))&&i!==gi)return '';const dec=decided(s);
      return (i===NB?'<span class="dsep" aria-hidden="true"></span>':'')+`<button class="dot ${dec?'dec':''} ${i===gi?'cur':''}" type="button" data-g="${i}" title="${i+1}. ${esc(s.t)}${dec?' (decided)':''}" aria-label="Decision ${i+1} of ${D.steps.length}: ${esc(s.t)}${dec?', decided':', open'}" ${i===gi?'aria-current="step"':''}></button>`}).join('')+`<span class="dcount">${recCount()} of ${D.steps.length} decided</span>`+rst;return}
  const vis=visIdx(mode),vn=vis.includes(idx)?vis:[...vis,idx].sort((a,b)=>a-b);
  const acts=mode===2&&UC().acts||[];
  el.innerHTML=vn.map((i,k)=>{const s=list[i];return`<button class="dot ${i<idx?'done':''} ${i===idx?'cur':''}${i&&acts.some(a=>a.at===i)?' a1':''}" type="button" data-i="${i}" aria-label="${mode===3?'Path':'Step'} ${k+1}: ${esc(s.t||s.name)}" ${i===idx?'aria-current="step"':''}></button>`}).join('')+rst}
function next(){const p=nextPos();if(!p){openRecord();return}[mode,idx]=p;render(true,true)}
function prev(){const p=prevPos();if(!p)return;[mode,idx]=p;render(true,true)}
$$('.tab').forEach((t,i)=>t.onclick=()=>{mode=i;const v=visIdx(i);idx=v.length?v[0]:0;render(true,true)});
$('#dots').addEventListener('click',ev=>{const b=ev.target.closest('.dot');if(!b)return;if(b.dataset.g!==undefined){const g=+b.dataset.g;if(g<NB){mode=0;idx=g}else{mode=1;idx=g-NB}}else idx=+b.dataset.i;render(true,true)});
$$('.ib').forEach((b,i)=>b.onclick=()=>{if(i===ind)return;ind=i;uc=defUc();if(mode===2)idx=0;applyInd();if(recAny())recSave(true);render(true)});
$('#pprev').onclick=prev;$('#pnext').onclick=next;
$('#pzin').onclick=()=>zoomBy(1.25);$('#pzout').onclick=()=>zoomBy(0.8);$('#pzfit').onclick=()=>camTo([0,0,D.W,D.H],true,12);
$('#pkey').onclick=()=>{const kp=$('#keypop'),o=kp.hidden;kp.hidden=!o;$('#pkey').setAttribute('aria-expanded',o)};
const vs=$('#vsum'),pick=$('#pick');vs.onclick=()=>{const o=pick.hidden;pick.hidden=!o;vs.setAttribute('aria-expanded',o)};
(()=>{const row=document.createElement('div');row.className='ctl';row.innerHTML='<span class="il" id="depl">Depth</span><div class="tabs" role="group" aria-labelledby="depl"><button class="tab db" type="button" data-d="exec">Executive</button><button class="tab db" type="button" data-d="arch">Architect</button></div>';
  pick.insertBefore(row,$('#filt'));row.querySelectorAll('.db').forEach(b=>b.onclick=()=>{V.depth=b.dataset.d;render(false)})})();
$('#showall').onclick=()=>{filterOn=false;render(false)};

/* session setup */
const PRE=[{id:'exec',n:'Executive briefing',d:'About 15 minutes: the key decisions and where to start.',v:()=>({inds:null,uc:null,parts:['back','forward','path'],steps:[1,2,3,5,7],depth:'exec',run:'any'})},
  {id:'deep',n:'Architecture deep dive',d:'Every part and decision, in full detail.',v:()=>({inds:null,uc:null,parts:null,steps:null,depth:'arch',run:'any'})},
  {id:'ind',n:'Industry workshop',d:'The current industry only, every part.',v:()=>({inds:[D.inds[ind].id],uc:null,parts:null,steps:null,depth:'arch',run:'any'})},
  {id:'sov',n:'Sovereign and regulated',d:'Location, security and model decisions for regulated sectors.',v:()=>({inds:['government','health','banking'],uc:['govcase','govshare','hlassist','hlresearch','bankcredit','bankkyc'],parts:['back','trust','path'],steps:[4,7,8,9,10,11,13],depth:'arch',run:'country'})}];
const baseUrl=()=>location.href.split(/[?#]/)[0];
const allUc=()=>{const r=[];D.inds.forEach(I=>I.ucs.forEach(u=>{if(!r.includes(u.id))r.push(u.id)}));return r};
function linkFor(v){const p=new URLSearchParams();if(v.inds&&v.inds.length<D.inds.length)p.set('ind',v.inds.join(','));if(v.uc&&v.uc.length<allUc().length)p.set('uc',v.uc.join(','));if(v.parts&&v.parts.length<4)p.set('parts',v.parts.join(','));
  if(v.steps&&v.steps.length<D.steps.length)p.set('steps',v.steps.join(','));if(v.depth==='exec')p.set('depth','exec');if(v.run&&v.run!=='any')p.set('run',v.run);const q=p.toString().replace(/%2C/g,',');return baseUrl()+(q?'?'+q:'')}
function openSetup(){const cur=Object.assign({},filterOn?V:{inds:null,uc:null,parts:null,steps:null,depth:V.depth},{run:window.RUN?RUN.mode:'any'});
  const chk=(name,val,on,label,sub)=>`<label class="chk"><input type="checkbox" name="${name}" value="${esc(val)}" ${on?'checked':''}><span>${esc(label)}${sub?`<small>${esc(sub)}</small>`:''}</span></label>`;
  const stepChk=(s,i)=>chk('steps',i+1,!cur.steps||cur.steps.includes(i+1),`${i+1}. ${s.t}`);
  showDlg(`<p class="kick">Tailor the page to this audience</p><h3 id="dlgt" tabindex="-1">Set up this session</h3>
  <p class="why">Choose what this audience sees first. The link only sets the starting view: anyone can still open everything else.</p>
  <h4>Start from a preset</h4><div class="presets">${PRE.map(p=>`<button type="button" class="preset" data-p="${p.id}" aria-pressed="false"><b>${esc(p.n)}</b><span>${esc(p.d)}</span></button>`).join('')}</div>
  <h4>Industries</h4><div class="setgrid">${D.inds.map(I=>chk('ind',I.id,!cur.inds||cur.inds.includes(I.id),I.name)).join('')}</div>
  <h4>Use cases</h4>${D.inds.map(I=>`<p class="subh">${esc(I.name)}</p><div class="setgrid">${I.ucs.map(u=>chk('uc',u.id,!cur.uc||cur.uc.includes(u.id),u.name)).join('')}</div>`).join('')}
  <h4>Parts</h4><div class="setgrid">${MODES.map((M,m)=>chk('parts',PARTS[m],!cur.parts||cur.parts.includes(PARTS[m]),`${m+1}. ${M.name}`)).join('')}</div>
  <h4>Decision points</h4><p class="subh">Part 1: Work back</p><div class="setgrid">${D.steps.slice(0,NB).map(stepChk).join('')}</div>
  <p class="subh">Part 2: Add trust</p><div class="setgrid">${D.steps.slice(NB).map((s,i)=>stepChk(s,i+NB)).join('')}</div>
  <h4>Depth</h4><div class="setgrid"><label class="chk"><input type="radio" name="depth" value="exec" ${cur.depth==='exec'?'checked':''}><span>Executive<small>Decisions, why they matter and what follows</small></span></label><label class="chk"><input type="radio" name="depth" value="arch" ${cur.depth!=='exec'?'checked':''}><span>Architect<small>Everything, with products and sources</small></span></label></div>
  <h4>Where it runs</h4><div class="setgrid">${(window.RUN?RUN.modes:[['any','Any']]).map(m=>`<label class="chk"><input type="radio" name="run" value="${m[0]}" ${(cur.run||'any')===m[0]?'checked':''}><span>${esc(m[1])}</span></label>`).join('')}</div>
  <h4>Link for this audience</h4><div class="linkrow"><input type="text" id="slink" readonly aria-label="Link for this audience"><button class="btn" type="button" id="scopy">Copy link</button></div><p class="copied" id="scmsg" aria-live="polite"></p>
  <div class="row"><button class="btn" type="button" id="dok">Cancel</button><button class="btn pri" type="button" id="sapply">Apply to this page</button></div>`);
  const box=$('#dlgin'),read=()=>{const g=n=>[...box.querySelectorAll(`input[name=${n}]:checked`)].map(x=>x.value);
    const inds=g('ind'),ucs=g('uc'),parts=g('parts'),steps=g('steps').map(Number);return{inds:inds.length===D.inds.length?null:inds,uc:ucs.length===allUc().length?null:ucs,parts:parts.length===4?null:parts,steps:steps.length===D.steps.length?null:steps,depth:(box.querySelector('input[name=depth]:checked')||{}).value||'arch',run:(box.querySelector('input[name=run]:checked')||{}).value||'any'}};
  const upd=()=>{$('#slink').value=linkFor(read());$('#scmsg').textContent=''};
  box.addEventListener('change',()=>{box.querySelectorAll('.preset').forEach(p=>p.setAttribute('aria-pressed','false'));upd()});
  box.querySelectorAll('.preset').forEach(b=>b.onclick=()=>{const v=PRE.find(p=>p.id===b.dataset.p).v();
    box.querySelectorAll('input[name=ind]').forEach(x=>x.checked=!v.inds||v.inds.includes(x.value));box.querySelectorAll('input[name=uc]').forEach(x=>x.checked=!v.uc||v.uc.includes(x.value));box.querySelectorAll('input[name=parts]').forEach(x=>x.checked=!v.parts||v.parts.includes(x.value));
    box.querySelectorAll('input[name=steps]').forEach(x=>x.checked=!v.steps||v.steps.includes(+x.value));box.querySelectorAll('input[name=depth]').forEach(x=>x.checked=x.value===v.depth);box.querySelectorAll('input[name=run]').forEach(x=>x.checked=x.value===(v.run||'any'));
    box.querySelectorAll('.preset').forEach(p=>p.setAttribute('aria-pressed',String(p===b)));upd()});
  $('#scopy').onclick=()=>{const t=$('#slink');const ok=()=>{$('#scmsg').textContent='Link copied.'};
    if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t.value).then(ok,()=>{t.select();try{document.execCommand('copy');ok()}catch(e){$('#scmsg').textContent='Select the link and copy it.'}});else{t.select();try{document.execCommand('copy');ok()}catch(e){}}};
  $('#dok').onclick=()=>dlg.close();
  $('#sapply').onclick=()=>{const v=read();V=v;filterOn=!!(v.inds||v.uc||v.parts||v.steps);if(window.RUN)RUN.set(v.run,false);
    try{history.replaceState(null,'',linkFor(v)+location.hash)}catch(e){}
    if(!okInd(ind)){const i=D.inds.findIndex((x,k)=>okInd(k));if(i>=0){ind=i;uc=defUc();applyInd()}}
    if(!okUc(uc)){uc=defUc();if(mode===2)idx=0}
    if(!partOk(mode)||!okStep(mode,idx))[mode,idx]=firstAllowed();dlg.close();render(true,true)};
  upd()}
$('#setup').onclick=openSetup;
{const dv=$('#decview');if(dv)dv.onclick=()=>{decOn=!decOn;applyDecisions()}}
{const r=$('#record');if(r)r.onclick=()=>openRecord();const c=$('#startchk');if(c)c.onclick=openCheck}
addEventListener('runchange',()=>{if(recAny())recSave(true);render(false)});
/* the designer can change a decision of this session: pick the change up when it happens in another tab, or on the way back */
function reloadRec(){try{const r=normRec(JSON.parse(localStorage.getItem(REC_KEY)));if(r&&JSON.stringify(r)!==JSON.stringify(REC)){REC=r;render(false)}}catch(e){}}
addEventListener('storage',ev=>{if(ev.key===REC_KEY)reloadRec()});addEventListener('pageshow',ev=>{if(ev.persisted)reloadRec()});
addEventListener('countrychange',()=>{if(window.CTRY)CTRY.setInd(D.inds[ind].id);render(false)});
document.addEventListener('click',ev=>{const b=ev.target.closest('[data-pickc]');if(!b)return;if(dlg.open)dlg.close();if(wb.classList.contains('present'))pb.click();
  const s=$('#ctry');if(s){s.scrollIntoView({block:'center'});s.focus();if(s.showPicker){try{s.showPicker()}catch(e){}}}});
document.addEventListener('click',ev=>{const b=ev.target.closest('[data-rules]');if(!b)return;const v=b.dataset.rules;if(v==='all')openRulesAll();else if(v==='walk')openWalkRules();else openGuide(D.steps.findIndex(s=>s.id===v),true)});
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
  /* a walk link names its use case; an older link named the industry and opens that reading's first walk */
  if((m=h.match(/^#forward-([a-z0-9]+)-(\d+)$/))){let i=D.inds.findIndex(x=>x.id===m[1]);
    if(i>=0){ind=i;uc=defUc()}else{i=D.inds.findIndex(x=>x.ucs.some(u=>u.id===m[1]));if(i<0)return false;ind=i;uc=D.inds[i].ucs.findIndex(u=>u.id===m[1])}
    mode=2;idx=+m[2]-1;return true}
  if((m=h.match(/^#path-([a-z-]+)$/))){const i=D.journeys.findIndex(j=>j.id===m[1]);if(i>=0){mode=3;idx=i;return true}}
  if((m=h.match(/^#reading-([a-z]+)$/))){const i=D.inds.findIndex(x=>x.id===m[1]);if(i>=0&&i!==ind){ind=i;uc=defUc()}return true}
  return false}
if(!V.inds&&REC.ind){const i=D.inds.findIndex(x=>x.id===REC.ind);if(i>=0)ind=i}
uc=-1;
{const had=fromHash();if(filterOn&&!okInd(ind)){const i=D.inds.findIndex((x,k)=>okInd(k));if(i>=0){ind=i;uc=-1}}
  if(uc<0||!okUc(uc))setUcId(REC.ind===D.inds[ind].id?REC.uc:null);if(!had&&filterOn)[mode,idx]=firstAllowed()}
applyInd();render(false);fromLink();
addEventListener('hashchange',()=>{if(fromHash()){applyInd();render(true)}});
if(document.fonts&&document.fonts.ready)document.fonts.ready.then(()=>{renderCallouts();focusCam(false)});
})();
