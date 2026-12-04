'use strict';
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>Array.from(r.querySelectorAll(s));
const D=JSON.parse($('#dzdata').textContent);
const CAT={};D.cat.forEach(c=>{CAT[c.id]=c});
const STEP={};D.steps.forEach((s,i)=>{s.i=i+1;STEP[s.id]=s});
const esc=x=>String(x==null?'':x).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const KEY='designDoc',svg=$('#dzsvg'),cam=$('#dcam'),gL=$('#gL'),eL=$('#eL'),nL=$('#nL'),oL=$('#oL'),cv=$('#dzcv');

/* colours: light stroke, light fill, dark stroke, dark fill */
const COLS={blue:['#0f62fe','#edf5ff','#78a9ff','#0d2347'],purple:['#8a3ffc','#f6f2ff','#be95ff','#2b1650'],teal:['#007d79','#d9fbfb','#08bdba','#06302f'],
  red:['#da1e28','#fff1f1','#ff8389','#3d0b0f'],green:['#198038','#defbe6','#42be65','#0a2e14'],magenta:['#d02670','#fff0f7','#ff7eb6','#3a0c22'],
  yellow:['#b28600','#fcf4d6','#f1c21b','#3a2e00'],gray:['#6f6f6f','#f4f4f4','#a8a8a8','#262626']};
const COLN={blue:'Blue',purple:'Purple',teal:'Teal',red:'Red',green:'Green',magenta:'Magenta',yellow:'Yellow',gray:'Gray'};
/* connection kinds: label, light colour, dark colour, dash */
const EK={s:['Seconds','#d02670','#ff7eb6',''],m:['Minutes','#198038','#42be65',''],h:['Hours','#0f62fe','#78a9ff',''],v:['Serving','#6f6f6f','#a8a8a8',''],
  meta:['Metadata and context','#8a3ffc','#be95ff','6 4'],pol:['Policy','#007d79','#08bdba',''],f:['Query in place','#6f6f6f','#a8a8a8','6 4'],z:['Same copy, no move','#393939','#c6c6c6','2 4'],plain:['Plain','#525252','#c6c6c6','']};
const EKD={s:'Events and changes arrive within seconds.',m:'Micro-batches or schedules every few minutes.',h:'Batch loads every hour or less often.',v:'Answers queries or requests; data is not copied.',
  meta:'Definitions, lineage and context, not the data itself.',pol:'Rules and policies applied at this hop.',f:'The engine reads the data where it lives.',z:'Both sides read the same stored copy.',plain:'No freshness class yet.'};
const SHAPES=[['box','Box','a system, service or step'],['cyl','Data store','database, topic, table, bucket'],['ellipse','Actor','a person, team or outside party'],
  ['diamond','Decision','a choice or a rule'],['group','Layer or group','holds other parts'],['note','Note','a sticky note'],['text','Text','a free label']];
const SDEF={box:{w:170,h:56,col:'blue',t:'New part'},cyl:{w:150,h:72,col:'blue',t:'Data store'},ellipse:{w:150,h:60,col:'gray',t:'Actor'},diamond:{w:160,h:96,col:'yellow',t:'Decision'},
  group:{w:440,h:250,col:'blue',t:'Layer'},note:{w:210,h:110,col:'yellow',t:'Note'},text:{w:220,h:34,col:'gray',t:'Text'}};
const RUNTXT={any:'Any',cloud:'Managed cloud',self:'Self-managed',country:'In-country'};
const MODEN={back:'Work back from the use',trust:'Make it trusted'};

let lastR={},doc=blank(),sel=new Set(),selE=null,view={x:40,y:30,k:.8},tab='guide',connectMode=false,connFrom=null,lastKind='plain',drag=null;
let UNDO=[],REDO=[],last=JSON.stringify(doc),saveT=0;
function blank(){return{v:1,title:'',run:'any',note:'',nodes:[],edges:[],dec:{},sn:{},seq:1,auto:true,spacing:'standard'}}
const nid=()=>'n'+(doc.seq++),eid=()=>'e'+(doc.seq++);
const byId=id=>doc.nodes.find(n=>n.id===id);
const isGroup=n=>n&&n.shape==='group';
const plainShape=n=>n.shape==='note'||n.shape==='text';
const isDark=()=>document.documentElement.dataset.theme==='dark';
let msgAt=0;function msg(t){const m=$('#dzsave');if(m)m.textContent=t;msgAt=t?Date.now():0}

/* ---------- history and saving ---------- */
function commit(o){o=o||{};if(pendingArrange){pendingArrange=false;if(doc.auto){const keep=doc.nodes.find(n=>!sel.has(n.id)&&!isGroup(n))||doc.nodes[0],kx=keep?keep.x:0,ky=keep?keep.y:0;arrangeDoc();
    if(keep){view.x-=(keep.x-kx)*view.k;view.y-=(keep.y-ky)*view.k}const nw=[...sel].map(byId).filter(Boolean);if(nw.length)reveal(nw[0])}}
  const s=JSON.stringify(doc);if(s!==last){UNDO.push(last);if(UNDO.length>150)UNDO.shift();REDO=[];last=s;save()}render();if(o.panel!==false)panel();palette()}
function restore(s){doc=JSON.parse(s);last=s;sel=new Set([...sel].filter(byId));if(selE&&!doc.edges.some(e=>e.id===selE))selE=null;$('#dztitle').value=doc.title||'';
  $('#dzrun').value=doc.run||'any';if(window.RUN&&RUN.mode!==(doc.run||'any'))RUN.set(doc.run||'any',false);save();render();panel();palette()}
function undo(){if(!UNDO.length)return;REDO.push(last);restore(UNDO.pop())}
function redo(){if(!REDO.length)return;UNDO.push(last);restore(REDO.pop())}
function replaceDoc(d,note){hideCoach();const em=$('#dzempty');if(em){em.dataset.k='';delete em.dataset.unsure}UNDO.push(last);REDO=[];doc=d;if(doc._arr)arrangeDoc();delete doc._arr;last=JSON.stringify(doc);sel.clear();selE=null;$('#dztitle').value=doc.title||'';$('#dzrun').value=doc.run||'any';
  if(window.RUN)RUN.set(doc.run||'any',false);save();render();panel();palette();fit();if(note)msg(note)}
function save(){clearTimeout(saveT);saveT=setTimeout(()=>{try{localStorage.setItem(KEY,last);const d=new Date();if(Date.now()-msgAt>4000)msg('Saved in this browser at '+String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0')+'.')}catch(e){msg('This browser did not let the page save. Export a design file to keep your work.')}},350)}
function ubtn(){$('#dzundo').disabled=!UNDO.length;$('#dzredo').disabled=!REDO.length;const any=sel.size||selE;$('#dzdel').disabled=!any;$('#dzdup').disabled=!sel.size}

/* ---------- text layout ---------- */
const CW={11:5.9,12:6.4,13:6.9,14:7.4,15:7.9};
function lines(txt,maxW,size,bold,max){const cw=(CW[size]||size*.53)*(bold?1.07:1),mc=Math.max(3,Math.floor(maxW/cw)),out=[];
  String(txt||'').split('\n').forEach(par=>{let ln='';par.split(/\s+/).filter(Boolean).forEach(w=>{while(w.length>mc){if(ln){out.push(ln);ln=''}out.push(w.slice(0,mc-1)+'-');w=w.slice(mc-1)}
    if(!ln)ln=w;else if((ln+' '+w).length<=mc)ln+=' '+w;else{out.push(ln);ln=w}});out.push(ln)});
  while(out.length>1&&!out[out.length-1])out.pop();
  if(max&&out.length>max){const k=out.slice(0,max);let l=k[max-1];if(l.length>mc-1)l=l.slice(0,mc-1);k[max-1]=l.replace(/[\s,.;:]+$/,'')+'…';return k}return out}
function tspans(ls,x,y,lh){return ls.map((l,i)=>`<tspan x="${x}" y="${(y+i*lh).toFixed(1)}">${esc(l)}</tspan>`).join('')}

/* ---------- drawing ---------- */
function pal(dark){return dark?{ink:'#f4f4f4',ink2:'#c6c6c6',bg:'#161616',st:c=>(COLS[c]||COLS.gray)[2],fi:c=>(COLS[c]||COLS.gray)[3],ek:k=>(EK[k]||EK.plain)[2],go:.55}
  :{ink:'#161616',ink2:'#525252',bg:'#ffffff',st:c=>(COLS[c]||COLS.gray)[0],fi:c=>(COLS[c]||COLS.gray)[1],ek:k=>(EK[k]||EK.plain)[1],go:.45}}
function pills(n){const a=[];if(n.st==='later')a.push(['later','gray']);if(n.cid&&D.dep[n.cid]==='cloud'){if(n.alt)a.push(['self-managed route','green']);else if(doc.run!=='any')a.push(['cloud only','yellow'])}return a}
function pillSVG(n,P){let x1=n.x+n.w-(isGroup(n)?12:8),out='';pills(n).forEach(p=>{const w=p[0].length*5.6+12,x0=x1-w;
  out+=`<g class="dz-tag"><rect x="${x0}" y="${n.y-8}" width="${w}" height="15" rx="7.5" fill="${P.fi(p[1])}" stroke="${P.st(p[1])}"/><text x="${x0+6}" y="${n.y+3}" font-size="8.5" font-weight="600" fill="${P.st(p[1])}" letter-spacing=".02em">${esc(p[0].toUpperCase())}</text></g>`;x1=x0-4});return out}
function nodeSVG(n,P,live){const st=P.st(n.col),fi=P.fi(n.col),x=n.x,y=n.y,w=n.w,h=n.h,cx=x+w/2,dash=n.st==='later'?' stroke-dasharray="6 4"':'';
  let sh='',tx='',cy=y+h/2,aw=w-18;
  if(n.shape==='group'){
    sh=`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${fi}" fill-opacity="${P.go}" stroke="${st}" stroke-width="2"${dash}${live?' pointer-events="none"':''}/>`;
    if(live)sh+=`<rect class="hit" x="${x}" y="${y}" width="${w}" height="${Math.min(44,h)}" fill="transparent"/><rect class="hit" x="${x}" y="${y}" width="${w}" height="${h}" fill="none" stroke="transparent" stroke-width="12" pointer-events="stroke"/>`;
    const t=lines(n.t,w-24,14,true,1),s=n.s?lines(n.s,w-24,11,false,1):[];
    tx=`<text x="${x+12}" y="${y+22}" font-size="14" font-weight="600" fill="${P.ink}">${esc(t[0]||'')}</text>`+(s.length?`<text x="${x+12}" y="${y+38}" font-size="11" fill="${P.ink2}">${esc(s[0])}</text>`:'');
  }else if(n.shape==='note'){const f=Math.min(16,w/6,h/4);
    sh=`<path d="M${x} ${y}H${x+w-f}L${x+w} ${y+f}V${y+h}H${x}Z" fill="${fi}" stroke="${st}" stroke-width="1.2"${dash}/><path d="M${x+w-f} ${y}V${y+f}H${x+w}" fill="none" stroke="${st}" stroke-width="1.2"/>`;
    const ls=lines(n.t,w-22,13,false,Math.max(1,Math.floor((h-12)/17)));tx=`<text font-size="13" fill="${P.ink}">${tspans(ls,x+10,y+21,17)}</text>`;
  }else if(n.shape==='text'){
    if(live)sh=`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="transparent"/>`;
    const ls=lines(n.t,w-4,15,false,Math.max(1,Math.floor(h/20)));tx=`<text font-size="15" fill="${P.ink}">${tspans(ls,x+2,cy-(ls.length-1)*10+5,20)}</text>`;
  }else{
    if(n.shape==='cyl'){const ry=Math.min(10,h/6);cy+=ry/2;aw=w-16;
      sh=`<path d="M${x} ${y+ry}V${y+h-ry}A${w/2} ${ry} 0 0 0 ${x+w} ${y+h-ry}V${y+ry}A${w/2} ${ry} 0 0 0 ${x} ${y+ry}Z" fill="${fi}" stroke="${st}" stroke-width="1.5"${dash}/><path d="M${x} ${y+ry}A${w/2} ${ry} 0 0 0 ${x+w} ${y+ry}" fill="none" stroke="${st}" stroke-width="1.5"/>`}
    else if(n.shape==='ellipse'){aw=w*.74;sh=`<ellipse cx="${cx}" cy="${y+h/2}" rx="${w/2}" ry="${h/2}" fill="${fi}" stroke="${st}" stroke-width="1.5"${dash}/>`}
    else if(n.shape==='diamond'){aw=w*.56;sh=`<path d="M${cx} ${y}L${x+w} ${y+h/2}L${cx} ${y+h}L${x} ${y+h/2}Z" fill="${fi}" stroke="${st}" stroke-width="1.5"${dash}/>`}
    else sh=`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="4" fill="${fi}" stroke="${st}" stroke-width="1.5"${dash}/>`;
    const room=Math.max(1,Math.floor((h-8)/15)),sub=n.s&&room>1;
    const tl=lines(n.t,aw,13,true,sub?Math.min(2,room-1):Math.min(3,room)),sl=sub?lines(n.s,aw,11,false,Math.min(2,room-tl.length)):[];
    const T=tl.length*16+(sl.length?sl.length*14+2:0),y0=cy-T/2+12;
    tx=`<text text-anchor="middle" font-size="13" font-weight="600" fill="#161616">${tspans(tl,cx,y0,16)}</text>`+(sl.length?`<text text-anchor="middle" font-size="11" fill="#525252">${tspans(sl,cx,y0+tl.length*16+2,14)}</text>`:'');
    if(P.ink!=='#161616')tx=tx.replace('fill="#161616"',`fill="${P.ink}"`).replace('fill="#525252"',`fill="${P.ink2}"`);
  }
  const lab=esc((n.t||'')+(n.s?', '+n.s:'')+(n.cid?'':' (your own '+(SHAPES.find(s=>s[0]===n.shape)||['','part'])[1].toLowerCase()+')'));
  return `<g class="dz-n${live&&sel.has(n.id)?' on':''}" data-nid="${n.id}"${n.cid?` data-cid="${n.cid}"`:''}${live?` tabindex="0" role="button" aria-label="${lab}"`:''}>${sh}${tx}${pillSVG(n,P)}</g>`}

/* ---------- connection routing ---------- */
function side(A,B){const gx=Math.max(B.x-(A.x+A.w),A.x-(B.x+B.w)),gy=Math.max(B.y-(A.y+A.h),A.y-(B.y+B.h));
  const dx=(B.x+B.w/2)-(A.x+A.w/2),dy=(B.y+B.h/2)-(A.y+A.h/2);
  if(gx<=0&&gy<=0)return Math.abs(dx)/(A.w+B.w)>Math.abs(dy)/(A.h+B.h)?(dx>0?'r':'l'):(dy>0?'b':'t');
  return gx>gy?(dx>0?'r':'l'):(dy>0?'b':'t')}
const OPP={r:'l',l:'r',t:'b',b:'t'};
const DIR={l:[-1,0],r:[1,0],t:[0,-1],b:[0,1]};
/* two spacings for Arrange: standard keeps the design compact, spacious gives parts, layers and lines more room */
const SPACE={standard:{lane:18,inf:12,stub:[18,22],inLayer:[58,50,84,70],top:[92,80,132,112],pad:[30,44,60,72],flow:[58,50],spot:[70,60],near:90},
  spacious:{lane:26,inf:16,stub:[22,26],inLayer:[92,80,130,110],top:[146,126,204,176],pad:[42,52,84,92],flow:[92,78],spot:[106,92],near:136}};
const SPC=()=>SPACE[doc.spacing==='spacious'?'spacious':'standard'];
let OVCAP=9000,STUB=18,STUB2=22,INF=12,LANE=18,TOL=13,LANES=[8,26,44];
function setSpacing(){const c=SPC();LANE=c.lane;INF=c.inf;STUB=c.stub[0];STUB2=c.stub[1];TOL=LANE-5;LANES=[8,8+LANE,8+2*LANE]}
function simplify(p){const o=[];p.forEach(q=>{q=[Math.round(q[0]*10)/10,Math.round(q[1]*10)/10];const l=o[o.length-1];if(l&&Math.abs(l[0]-q[0])<.5&&Math.abs(l[1]-q[1])<.5)return;o.push(q)});
  for(let i=o.length-2;i>0;i--){const a=o[i-1],b=o[i],c=o[i+1];if((Math.abs(a[0]-b[0])<.5&&Math.abs(b[0]-c[0])<.5)||(Math.abs(a[1]-b[1])<.5&&Math.abs(b[1]-c[1])<.5))o.splice(i,1)}return o}
function orth(p,firstH){const o=[p[0]];for(let i=1;i<p.length;i++){const a=o[o.length-1],b=p[i];if(Math.abs(a[0]-b[0])>.5&&Math.abs(a[1]-b[1])>.5){
    const prevH=o.length>1?Math.abs(o[o.length-2][1]-a[1])<.5:firstH;o.push(prevH?[a[0],b[1]]:[b[0],a[1]])}o.push(b)}return o}
function segHits(x1,y1,x2,y2,r){if(Math.abs(x1-x2)<.5){const lo=Math.min(y1,y2),hi=Math.max(y1,y2);return x1>r.x&&x1<r.x+r.w&&hi>r.y&&lo<r.y+r.h}
  const lo=Math.min(x1,x2),hi=Math.max(x1,x2);return y1>r.y&&y1<r.y+r.h&&hi>r.x&&lo<r.x+r.w}
/* cost of a path: length, bends, parts crossed, layer titles crossed, running too close beside other lines, crossing other lines */
/* spatial index: a list that can also answer "what is near this box", in 120 px cells */
function cells(rect){const a=[],G=new Map(),C=120;let st=0;
  a.add=(...us)=>{us.forEach(u=>{a.push(u);u.s=0;const b=rect(u);for(let i=Math.floor(b[0]/C);i<=Math.floor(b[2]/C);i++)for(let j=Math.floor(b[1]/C);j<=Math.floor(b[3]/C);j++){const k=i*65536+j;let q=G.get(k);if(!q)G.set(k,q=[]);q.push(u)}})};
  a.near=(x0,y0,x1,y1)=>{st++;const out=[];for(let i=Math.floor(x0/C);i<=Math.floor(x1/C);i++)for(let j=Math.floor(y0/C);j<=Math.floor(y1/C);j++){const q=G.get(i*65536+j);if(q)for(const u of q)if(u.s!==st){u.s=st;out.push(u)}}return out};
  a.reset=()=>{a.length=0;G.clear()};return a}
const segCells=()=>cells(u=>[u[0]-TOL,u[1]-TOL,u[2]+TOL,u[3]+TOL]),boxCells=()=>cells(r=>[r.x,r.y,r.x+r.w,r.y+r.h]);
function lineCost(p,obs,soft,used,A,B,bound){let c=(p.length-2)*34,ovt=0;
  for(let i=0;i<p.length-1;i++){const x1=p[i][0],y1=p[i][1],x2=p[i+1][0],y2=p[i+1][1];c+=Math.abs(x2-x1)+Math.abs(y2-y1);
    const bx0=Math.min(x1,x2),by0=Math.min(y1,y2),bx1=Math.max(x1,x2),by1=Math.max(y1,y2);
    for(const r of (obs.near?obs.near(bx0,by0,bx1,by1):obs)){if((i===0&&r.id===A)||(i===p.length-2&&r.id===B))continue;if(segHits(x1,y1,x2,y2,r))c+=40000}
    if(c>bound)return c;for(const r of soft)if(segHits(x1,y1,x2,y2,r))c+=2500;
    const v=Math.abs(x1-x2)<.5,lo=v?Math.min(y1,y2):Math.min(x1,x2),hi=v?Math.max(y1,y2):Math.max(x1,x2);
    for(const u of (used.near?used.near(bx0-TOL,by0-TOL,bx1+TOL,by1+TOL):used)){if(v===u[4]){const d=v?Math.abs(u[0]-x1):Math.abs(u[1]-y1);if(d<TOL){const ov=Math.min(hi,v?u[3]:u[2])-Math.max(lo,v?u[1]:u[0]);if(ov>0)ovt+=ov*(d<4?4:2)}}
      else if(v){if(u[1]>lo+1&&u[1]<hi-1&&x1>u[0]+1&&x1<u[2]-1)c+=45}else if(u[0]>lo+1&&u[0]<hi-1&&y1>u[1]+1&&y1<u[3]-1)c+=45}
    if(c+Math.min(ovt,OVCAP)>bound)return c+Math.min(ovt,OVCAP)}
  return c+Math.min(ovt,OVCAP)}
function stubs(a,b){return[[a[0]+DIR[a[2]][0]*STUB,a[1]+DIR[a[2]][1]*STUB],[b[0]+DIR[b[2]][0]*STUB2,b[1]+DIR[b[2]][1]*STUB2]]}
function autoRoute(a,b,A,B,obs,soft,used,deep,wide){const [a1,b1]=stubs(a,b),pad=wide?520:130,x0=Math.min(a1[0],b1[0])-pad,x1=Math.max(a1[0],b1[0])+pad,y0=Math.min(a1[1],b1[1])-pad,y1=Math.max(a1[1],b1[1])+pad;
  const near=obs.filter(r=>r.x<x1&&r.x+r.w>x0&&r.y<y1&&r.y+r.h>y0);
  const mx=Math.round((a1[0]+b1[0])/2),my=Math.round((a1[1]+b1[1])/2),xs=new Set([a1[0],b1[0]]),ys=new Set([a1[1],b1[1]]);[0,-1,1,-2,2,-3,3].forEach(k=>{xs.add(mx+k*LANE);ys.add(my+k*LANE)});
  near.forEach(r=>{LANES.slice(0,2).forEach(g=>{xs.add(r.x-g);xs.add(r.x+r.w+g);ys.add(r.y-g);ys.add(r.y+r.h+g)})});
  let best=null,bc=1e18;const tryP=c=>{const p=simplify([[a[0],a[1]],...c,[b[0],b[1]]]),k=lineCost(p,obs,soft,used,A,B,bc);if(k<bc){bc=k;best=p}};
  if(Math.abs(a1[0]-b1[0])<.5||Math.abs(a1[1]-b1[1])<.5)tryP([a1,b1]);
  const XS=[...xs].sort((p,q)=>Math.abs(p-mx)-Math.abs(q-mx)),YS=[...ys].sort((p,q)=>Math.abs(p-my)-Math.abs(q-my));
  for(let i=0;i<Math.max(XS.length,YS.length);i++){if(i<XS.length){const x=XS[i];tryP([a1,[x,a1[1]],[x,b1[1]],b1])}if(i<YS.length){const y=YS[i];tryP([a1,[a1[0],y],[b1[0],y],b1])}}
  if(bc>=40000&&deep){const X=XS.slice(0,25),Y=YS.slice(0,25);X.forEach(x=>Y.forEach(y=>{tryP([a1,[a1[0],y],[x,y],[x,b1[1]],b1]);tryP([a1,[x,a1[1]],[x,y],[b1[0],y],b1])}))}
  return{p:best,c:bc}}
/* last resort for a line that still crosses parts: shortest path with few bends on a grid of free channels */
function gridRoute(a,b,obs,soft){const [a1,b1]=stubs(a,b),pad=420,X0=Math.min(a1[0],b1[0])-pad,X1=Math.max(a1[0],b1[0])+pad,Y0=Math.min(a1[1],b1[1])-pad,Y1=Math.max(a1[1],b1[1])+pad;
  const near=obs.filter(r=>r.x<X1&&r.x+r.w>X0&&r.y<Y1&&r.y+r.h>Y0),sn=soft.filter(r=>r.x<X1&&r.x+r.w>X0&&r.y<Y1&&r.y+r.h>Y0),xs=new Set([a1[0],b1[0]]),ys=new Set([a1[1],b1[1]]);
  near.forEach(r=>{LANES.forEach(g=>{xs.add(r.x-g);xs.add(r.x+r.w+g);ys.add(r.y-g);ys.add(r.y+r.h+g)})});
  const X=[...xs].filter(x=>x>=X0&&x<=X1).sort((p,q)=>p-q),Y=[...ys].filter(y=>y>=Y0&&y<=Y1).sort((p,q)=>p-q),nY=Y.length;
  const si=X.indexOf(a1[0]),sj=Y.indexOf(a1[1]),ti=X.indexOf(b1[0]),tj=Y.indexOf(b1[1]);if(si<0||sj<0||ti<0||tj<0)return null;
  const H=[],push=(f,s)=>{H.push([f,s]);let i=H.length-1;while(i>0){const p=(i-1)>>1;if(H[p][0]<=H[i][0])break;[H[p],H[i]]=[H[i],H[p]];i=p}},
    pop=()=>{const t=H[0],l=H.pop();if(H.length){H[0]=l;let i=0;for(;;){const a=2*i+1,c=a+1;let m=i;if(a<H.length&&H[a][0]<H[m][0])m=a;if(c<H.length&&H[c][0]<H[m][0])m=c;if(m===i)break;[H[m],H[i]]=[H[i],H[m]];i=m}}return t};
  const hz=(i,j)=>Math.abs(X[i]-X[ti])+Math.abs(Y[j]-Y[tj]),G=new Map(),PR=new Map(),d0=a[2]==='l'||a[2]==='r'?1:2,s0=(si*nY+sj)*3+d0;G.set(s0,0);push(hz(si,sj),s0);let end=-1,n=0;
  while(H.length&&n++<60000){const [,s]=pop(),d=s%3,c=(s-d)/3,i=Math.floor(c/nY),j=c%nY,gs=G.get(s);if(i===ti&&j===tj){end=s;break}
    for(const [di,dj,nd] of [[1,0,1],[-1,0,1],[0,1,2],[0,-1,2]]){const i2=i+di,j2=j+dj;if(i2<0||j2<0||i2>=X.length||j2>=nY)continue;const x1=X[i],y1=Y[j],x2=X[i2],y2=Y[j2];
      if(near.some(r=>segHits(x1,y1,x2,y2,r)))continue;let k=gs+Math.abs(x2-x1)+Math.abs(y2-y1)+(d&&d!==nd?40:0);if(sn.some(r=>segHits(x1,y1,x2,y2,r)))k+=400;
      const s2=(i2*nY+j2)*3+nd;if(!G.has(s2)||k<G.get(s2)){G.set(s2,k);PR.set(s2,s);push(k+hz(i2,j2),s2)}}}
  if(end<0)return null;const pts=[];let s=end;while(s!==undefined){const c=(s-s%3)/3;pts.unshift([X[Math.floor(c/nY)],Y[c%nY]]);s=PR.get(s)}
  return simplify([[a[0],a[1]],...pts,[b[0],b[1]]])}

/* nudging: after routing, lines that share a stretch are ordered so they do not cross, then spread at even lanes inside the free channel between parts */
let lastPress=[];
function nudge(R,nodes,edges){const press=[];const NM={},EM={};nodes.forEach(n=>NM[n.id]=n);edges.forEach(e=>EM[e.id]=e);const walls=nodes.filter(n=>!isGroup(n)).map(n=>({x:n.x-INF+3,y:n.y-INF+3,w:n.w+2*INF-6,h:n.h+2*INF-6})),hand=new Set(edges.filter(e=>e.wp&&e.wp.length).map(e=>e.id)),ids=Object.keys(R);
  const ROUNDS=4;for(let round=0;round<ROUNDS;round++)for(const ax of ['x','y']){const k=ax==='x'?0:1,o=1-k,S=[];
    ids.forEach(id=>{const p=R[id].pts,n=p.length;for(let i=0;i<n-1;i++){const a=p[i],b=p[i+1];if(Math.abs(a[k]-b[k])>.5||Math.abs(a[o]-b[o])<1)continue;
      S.push({id,i,p,pos:a[k],lo:Math.min(a[o],b[o]),hi:Math.max(a[o],b[o]),fixed:hand.has(id),end0:i===0,end1:i===n-2})}});
    /* the channel each segment may slide in: up to the nearest part on either side, without flipping the segments it joins */
    S.forEach(s=>{if(s.fixed){s.L=s.R=s.pos;return}let L=-1e9,Rr=1e9;
      walls.forEach(r=>{const rlo=k?r.x:r.y,rhi=k?r.x+r.w:r.y+r.h,p0=k?r.y:r.x,p1=k?r.y+r.h:r.x+r.w;if(rhi<=s.lo||rlo>=s.hi)return;if(p1<=s.pos+.5)L=Math.max(L,p1);else if(p0>=s.pos-.5)Rr=Math.min(Rr,p0)});
      const p=s.p,n=p.length,i=s.i;[[i-1,i-1===0],[i+2,i+2===n-1]].forEach(([j,isEnd])=>{if(j<0||j>=n)return;const f=p[j][k],m=isEnd?10:6;if(f<s.pos)L=Math.max(L,f+m);else if(f>s.pos)Rr=Math.min(Rr,f-m)});
      /* an end piece may slide along the side of its part, carrying the connection point with it */
      const e=EM[s.id],side=(nid,pt)=>{const q=NM[nid];if(!q)return null;const along=k?[q.y+8,q.y+q.h-8]:[q.x+8,q.x+q.w-8];return along};
      if(s.end0){const r=side(e&&e.a);if(!r){s.L=s.R=s.pos;return}L=Math.max(L,r[0]);Rr=Math.min(Rr,r[1])}
      if(s.end1){const r=side(e&&e.b);if(!r){s.L=s.R=s.pos;return}L=Math.max(L,r[0]);Rr=Math.min(Rr,r[1])}
      if(L>Rr){s.L=s.R=s.pos;return}
      s.L=Math.min(L,s.pos);s.R=Math.max(Rr,s.pos)});
    /* groups: segments that overlap along their length and sit closer than a lane */
    S.sort((a,b)=>a.pos-b.pos);const par=S.map((_,i)=>i),f=i=>par[i]===i?i:(par[i]=f(par[i]));
    for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length&&S[j].pos-S[i].pos<LANE-.5;j++){const a=S[i],b=S[j];if(a.id===b.id)continue;if(Math.min(a.hi,b.hi)-Math.max(a.lo,b.lo)>-4)par[f(j)]=f(i)}
    const G={};S.forEach((s,i)=>{(G[f(i)]=G[f(i)]||[]).push(s)});
    const turn=(s,end)=>{const p=s.p,i=s.i,a=p[i],b=p[i+1],atA=(end==='lo')===(a[o]<=b[o]),idx=atA?i:i+1,adj=atA?i-1:i+2;if(adj<0||adj>=p.length)return 0;return Math.sign(p[adj][k]-p[idx][k])};
    /* order: a line that leaves the shared stretch towards one side sits on that side */
    const cmp=(s,t)=>{let v=0;
      if(s.lo>t.lo+2)v+=turn(s,'lo');else if(t.lo>s.lo+2)v-=turn(t,'lo');else{const a=turn(s,'lo'),b=turn(t,'lo');if(a!==b)v+=a-b}
      if(s.hi<t.hi-2)v+=turn(s,'hi');else if(t.hi<s.hi-2)v-=turn(t,'hi');else{const a=turn(s,'hi'),b=turn(t,'hi');if(a!==b)v+=a-b}
      return v>0?1:v<0?-1:(s.pos-t.pos)||(s.id<t.id?-1:s.id>t.id?1:0)};
    Object.values(G).forEach(C=>{if(C.length<2||C.every(s=>s.fixed))return;
      for(let i=1;i<C.length;i++){const x=C[i];let j=i-1;while(j>=0&&cmp(C[j],x)>0){C[j+1]=C[j];j--}C[j+1]=x}
      const n=C.length,mean=C.reduce((a,s)=>a+s.pos,0)/n;let sep=LANE,x;
      for(let tries=0;tries<6;tries++){x=C.map((s,i)=>s.fixed?s.pos:mean+(i-(n-1)/2)*sep);
        for(let it=0;it<40;it++){let moved=false;C.forEach((s,i)=>{if(!s.fixed){const c=Math.min(s.R,Math.max(s.L,x[i]));if(c!==x[i]){x[i]=c;moved=true}}});
          for(let i=1;i<n;i++)if(x[i]<x[i-1]+sep-.01){if(!C[i].fixed&&x[i-1]+sep<=C[i].R+.01)x[i]=x[i-1]+sep;else if(!C[i-1].fixed)x[i-1]=x[i]-sep;moved=true}
          for(let i=n-2;i>=0;i--)if(x[i]>x[i+1]-sep+.01){if(!C[i].fixed&&x[i+1]-sep>=C[i].L-.01)x[i]=x[i+1]-sep;else if(!C[i+1].fixed)x[i+1]=x[i]+sep;moved=true}
          if(!moved)break}
        const ok=C.every((s,i)=>s.fixed||(x[i]>=s.L-.5&&x[i]<=s.R+.5))&&x.every((v,i)=>i===0||v>=x[i-1]+sep-.5);if(ok)break;sep=Math.max(6,sep*.72)}
      C.forEach((s,i)=>{if(s.fixed)return;const v=Math.round(Math.min(s.R,Math.max(s.L,x[i]))*2)/2;s.p[s.i][k]=v;s.p[s.i+1][k]=v;s.pos=v});
      if(round===ROUNDS-1&&sep<LANE-.5){const mv=C.filter(s=>!s.fixed);if(mv.length)press.push({ax,pos:mean,need:(LANE-sep)*(n-1)+6})}})}
  lastPress=press;
  ids.forEach(id=>{const r=R[id];r.pts=simplify(r.pts);r.d=rounded(r.pts)})}

let routeKey='',routeCache=null;
function routes(nodes,edges,fast){const M={};nodes.forEach(n=>M[n.id]=n);
  const key=fast?'':JSON.stringify([nodes.map(n=>[n.id,n.x,n.y,n.w,n.h,n.shape,n.p]),edges.map(e=>[e.id,e.a,e.b,e.wp||0,e.l||'']),!!doc.nolabels,doc.spacing||'']);setSpacing();if(!fast&&key===routeKey&&routeCache)return routeCache;
  const ends={},R={};
  edges.forEach(e=>{const A=M[e.a],B=M[e.b];if(!A||!B||A===B)return;const s=side(A,B);[[e.a,s,B],[e.b,OPP[s],A]].forEach((x,i)=>{const k=x[0]+':'+x[1];(ends[k]=ends[k]||[]).push({e:e.id,i,o:x[2]})});R[e.id]={s}});
  /* a crowded side hands its worst-placed lines to the neighbouring sides, so lines meet a part at least a lane apart */
  if(!fast)Object.keys(ends).forEach(k=>{const [id,sd]=k.split(':'),n=M[id];if(!n||isGroup(n))return;const L=ends[k],cap=Math.max(1,Math.floor(((sd==='t'||sd==='b')?n.w:n.h)/LANE)-1);if(L.length<=cap)return;
    const cx=n.x+n.w/2,cy=n.y+n.h/2,h=sd==='l'||sd==='r',fit=p=>{const dx=p.o.x+p.o.w/2-cx,dy=p.o.y+p.o.h/2-cy;return h?Math.abs(dx)/(Math.abs(dy)+1):Math.abs(dy)/(Math.abs(dx)+1)};
    L.sort((p,q)=>fit(q)-fit(p));L.splice(cap).forEach(p=>{const dx=p.o.x+p.o.w/2-cx,dy=p.o.y+p.o.h/2-cy,ns=h?(dy<0?'t':'b'):(dx<0?'l':'r'),k2=id+':'+ns;(ends[k2]=ends[k2]||[]).push(p)})});
  const P={};Object.keys(ends).forEach(k=>{const [id,sd]=k.split(':'),n=M[id],L=ends[k],h=sd==='t'||sd==='b';
    L.sort((p,q)=>h?(p.o.x+p.o.w/2)-(q.o.x+q.o.w/2):(p.o.y+p.o.h/2)-(q.o.y+q.o.h/2));
    L.forEach((p,j)=>{const f=(j+1)/(L.length+1);P[p.e+':'+p.i]=h?[n.x+n.w*f,sd==='t'?n.y:n.y+n.h,sd]:[sd==='l'?n.x:n.x+n.w,n.y+n.h*f,sd]})});
  const obs=boxCells();obs.add(...nodes.filter(n=>!isGroup(n)).map(n=>({id:n.id,x:n.x-INF,y:n.y-INF,w:n.w+2*INF,h:n.h+2*INF})));const used=segCells();const
    soft=nodes.filter(isGroup).map(g=>({x:g.x,y:g.y,w:Math.min(g.w,Math.max(String(g.t||'').length*8.2,String(g.s||'').length*6.1)+24),h:Math.min(44,g.h)}));
  nodes.filter(isGroup).forEach(g=>{used.add([g.x,g.y,g.x+g.w,g.y,false],[g.x,g.y+g.h,g.x+g.w,g.y+g.h,false],[g.x,g.y,g.x,g.y+g.h,true],[g.x+g.w,g.y,g.x+g.w,g.y+g.h,true])});
  const order=edges.filter(e=>R[e.id]).sort((p,q)=>{const d=e=>{const a=P[e.id+':0'],b=P[e.id+':1'];return a&&b?Math.abs(a[0]-b[0])+Math.abs(a[1]-b[1]):0};return d(p)-d(q)});
  order.forEach(e=>{const id=e.id,a=P[id+':0'],b=P[id+':1'];if(!a||!b){delete R[id];return}let pts;
    if(e.wp&&e.wp.length){pts=simplify(orth([[a[0],a[1]],...e.wp,[b[0],b[1]]],a[2]==='l'||a[2]==='r'))}
    else if(fast){const [a1,b1]=stubs(a,b);pts=simplify(a[2]==='l'||a[2]==='r'?[[a[0],a[1]],a1,[(a1[0]+b1[0])/2,a1[1]],[(a1[0]+b1[0])/2,b1[1]],b1,[b[0],b[1]]]:[[a[0],a[1]],a1,[a1[0],(a1[1]+b1[1])/2],[b1[0],(a1[1]+b1[1])/2],b1,[b[0],b[1]]])}
    else{let r=autoRoute(a,b,e.a,e.b,obs,soft,used,true);if(r.c>=40000){const w=autoRoute(a,b,e.a,e.b,obs,soft,used,true,true);if(w.c<r.c)r=w}
      const softHit=q=>q&&q.some((pt,i)=>i<q.length-1&&soft.some(z=>segHits(pt[0],pt[1],q[i+1][0],q[i+1][1],z)));
      if(r.c>=40000||softHit(r.p)){const A=M[e.a],B=M[e.b],sc=(n,s)=>s==='l'?[n.x,n.y+n.h/2,s]:s==='r'?[n.x+n.w,n.y+n.h/2,s]:s==='t'?[n.x+n.w/2,n.y,s]:[n.x+n.w/2,n.y+n.h,s];
        ['l','r','t','b'].forEach(s1=>['l','r','t','b'].forEach(s2=>{const q=autoRoute(sc(A,s1),sc(B,s2),e.a,e.b,obs,soft,used,false);if(q.c<r.c){r=q;P[id+':0']=sc(A,s1);P[id+':1']=sc(B,s2)}}))}
      if(r.c>=40000){const g=gridRoute(P[id+':0'],P[id+':1'],obs,soft);if(g)r={p:g,c:0}}
      pts=r.p}
    for(let i=0;i<pts.length-1;i++){const p=pts[i],q=pts[i+1];used.add([Math.min(p[0],q[0]),Math.min(p[1],q[1]),Math.max(p[0],q[0]),Math.max(p[1],q[1]),Math.abs(p[0]-q[0])<.5,id])}
    let li=0,ll=-1;for(let i=0;i<pts.length-1;i++){const l=Math.abs(pts[i+1][0]-pts[i][0])+Math.abs(pts[i+1][1]-pts[i][1])-((i===0||i===pts.length-2)?STUB:0);if(l>ll){ll=l;li=i}}
    const mid=[(pts[li][0]+pts[li+1][0])/2,(pts[li][1]+pts[li+1][1])/2];
    const over=[];if(!fast)nodes.forEach(n=>{if(isGroup(n)||n.id===e.a||n.id===e.b)return;const q={x:n.x+1,y:n.y+1,w:n.w-2,h:n.h-2};for(let i=0;i<pts.length-1;i++)if(segHits(pts[i][0],pts[i][1],pts[i+1][0],pts[i+1][1],q)){over.push(n.id);break}});
    R[id]={pts,mid,a:P[id+':0'],b:P[id+':1'],d:rounded(pts),over}});
  if(!fast){nudge(R,nodes,edges);
    /* rip up and reroute: a line still running on top of another is routed again with overlaps fully penalised, then everything is nudged again */
    const EM={};edges.forEach(e=>EM[e.id]=e);
    for(let pass=0;pass<2;pass++){const segs=[];Object.keys(R).forEach(id=>{const p=R[id].pts;for(let i=0;i<p.length-1;i++){const a=p[i],b=p[i+1],v=Math.abs(a[0]-b[0])<.5;if(!v&&Math.abs(a[1]-b[1])>.5)continue;segs.push({id,v,pos:v?a[0]:a[1],lo:v?Math.min(a[1],b[1]):Math.min(a[0],b[0]),hi:v?Math.max(a[1],b[1]):Math.max(a[0],b[0])})}});
      const bad=new Set();for(let i=0;i<segs.length;i++)for(let j=i+1;j<segs.length;j++){const a=segs[i],b=segs[j];if(a.id===b.id||a.v!==b.v||Math.abs(a.pos-b.pos)>=6)continue;if(Math.min(a.hi,b.hi)-Math.max(a.lo,b.lo)>=30&&!bad.has(a.id))bad.add(b.id)}
      if(!bad.size)break;
      bad.forEach(id=>{const e=EM[id];if(!e||(e.wp&&e.wp.length))return;const others=segCells();nodes.filter(isGroup).forEach(g=>{others.add([g.x,g.y,g.x+g.w,g.y,false],[g.x,g.y+g.h,g.x+g.w,g.y+g.h,false],[g.x,g.y,g.x,g.y+g.h,true],[g.x+g.w,g.y,g.x+g.w,g.y+g.h,true])});
        Object.keys(R).forEach(o=>{if(o===id)return;const p=R[o].pts;for(let i=0;i<p.length-1;i++){const a=p[i],b=p[i+1];others.add([Math.min(a[0],b[0]),Math.min(a[1],b[1]),Math.max(a[0],b[0]),Math.max(a[1],b[1]),Math.abs(a[0]-b[0])<.5,o])}});
        OVCAP=1e9;const r=autoRoute(R[id].a,R[id].b,e.a,e.b,obs,soft,others,true);OVCAP=9000;if(r.p&&r.c<40000)R[id].pts=r.p});
      nudge(R,nodes,edges)}
    used.reset();nodes.filter(isGroup).forEach(g=>{used.add([g.x,g.y,g.x+g.w,g.y,false],[g.x,g.y+g.h,g.x+g.w,g.y+g.h,false],[g.x,g.y,g.x,g.y+g.h,true],[g.x+g.w,g.y,g.x+g.w,g.y+g.h,true])});
    order.forEach(e=>{const r=R[e.id];if(!r)return;const pts=r.pts;for(let i=0;i<pts.length-1;i++){const p=pts[i],q=pts[i+1];used.add([Math.min(p[0],q[0]),Math.min(p[1],q[1]),Math.max(p[0],q[0]),Math.max(p[1],q[1]),Math.abs(p[0]-q[0])<.5,e.id])}
      r.over=[];nodes.forEach(n=>{if(isGroup(n)||n.id===e.a||n.id===e.b)return;const q={x:n.x+1,y:n.y+1,w:n.w-2,h:n.h-2};for(let i=0;i<pts.length-1;i++)if(segHits(pts[i][0],pts[i][1],pts[i+1][0],pts[i+1][1],q)){r.over.push(n.id);break}})})}
  /* labels: each on a clear stretch of its own line, away from parts, other labels and other lines */
  if(!fast&&!doc.nolabels){const parts=nodes.filter(n=>!isGroup(n)).map(n=>({x:n.x-4,y:n.y-4,w:n.w+8,h:n.h+8})),placed=[],ov=(a,b)=>Math.max(0,Math.min(a.x+a.w,b.x+b.w)-Math.max(a.x,b.x))*Math.max(0,Math.min(a.y+a.h,b.y+b.h)-Math.max(a.y,b.y));
    order.forEach(e=>{const r=R[e.id];if(!r||!e.l)return;const ls=lines(e.l,140,11,false,2),w=Math.max(...ls.map(l=>l.length))*6.1+12,h=ls.length*13+5,p=r.pts;
      let tot=0;const segL=[];for(let i=0;i<p.length-1;i++){const l=Math.abs(p[i+1][0]-p[i][0])+Math.abs(p[i+1][1]-p[i][1]);segL.push(l);tot+=l}
      let best=null,bs=1e18,acc=0;for(let i=0;i<p.length-1;i++){const l=segL[i],hz=Math.abs(p[i][1]-p[i+1][1])<.5;
        if(l>=24)for(const t of [.5,.35,.65,.2,.8]){const cx=p[i][0]+(p[i+1][0]-p[i][0])*t,cy=p[i][1]+(p[i+1][1]-p[i][1])*t,bx={x:cx-w/2,y:cy-h/2,w,h};
          let sc=Math.abs(acc+l*t-tot/2)*.25+(hz?0:25);parts.forEach(q=>{const o=ov(bx,q);if(o)sc+=3000+o});soft.forEach(q=>{const o=ov(bx,q);if(o)sc+=900+o});placed.forEach(q=>{const o=ov(bx,q);if(o)sc+=2500+o*2});
          for(const u of used.near(bx.x-1,bx.y-1,bx.x+w+1,bx.y+h+1)){if(u[5]===e.id)continue;if(u[4]?(u[0]>bx.x&&u[0]<bx.x+w&&u[3]>bx.y&&u[1]<bx.y+h):(u[1]>bx.y&&u[1]<bx.y+h&&u[2]>bx.x&&u[0]<bx.x+w))sc+=60}
          if(sc<bs){bs=sc;best=[cx,cy,bx]}}acc+=l}
      if(best){placed.push({x:best[2].x-3,y:best[2].y-2,w:w+6,h:h+4});r.lab=[best[0],best[1]];r.lw=w;r.lh=h;r.ls=ls}})}
  if(!fast){routeKey=key;routeCache=R}return R}
/* the segments of a line that can be dragged: everything except the short pieces at each end */
function editPts(r){const p=r.pts,n=p.length,a=r.a,b=r.b;const [a1,b1]=stubs(a,b);const o=[p[0],a1,...p.slice(1,n-1),b1,p[n-1]];
  const q=[o[0]];for(let i=1;i<o.length;i++){const l=q[q.length-1];if(Math.abs(l[0]-o[i][0])>.5||Math.abs(l[1]-o[i][1])>.5)q.push(o[i])}return orth(q,a[2]==='l'||a[2]==='r')}

function rounded(p){let d=`M${p[0][0].toFixed(1)} ${p[0][1].toFixed(1)}`;for(let i=1;i<p.length;i++){const c=p[i];if(i<p.length-1){const pr=p[i-1],nx=p[i+1];
    const r=Math.min(8,Math.hypot(c[0]-pr[0],c[1]-pr[1])/2,Math.hypot(nx[0]-c[0],nx[1]-c[1])/2),ux=Math.sign(c[0]-pr[0]),uy=Math.sign(c[1]-pr[1]),vx=Math.sign(nx[0]-c[0]),vy=Math.sign(nx[1]-c[1]);
    d+=`L${(c[0]-ux*r).toFixed(1)} ${(c[1]-uy*r).toFixed(1)}Q${c[0].toFixed(1)} ${c[1].toFixed(1)} ${(c[0]+vx*r).toFixed(1)} ${(c[1]+vy*r).toFixed(1)}`}else d+=`L${c[0].toFixed(1)} ${c[1].toFixed(1)}`}return d}
function markers(P,pre){return Object.keys(EK).map(k=>`<marker id="${pre}${k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="${P.ek(k)}"/></marker>`).join('')}
function edgeSVG(e,r,P,live,pre){if(!r)return '';const c=P.ek(e.k),da=EK[e.k]&&EK[e.k][3]?` stroke-dasharray="${EK[e.k][3]}"`:'',dir=e.dir||'one';
  const me=dir!=='none'?` marker-end="url(#${pre}${e.k})"`:'',ms=dir==='both'?` marker-start="url(#${pre}${e.k})"`:'';
  let s=`<g class="dz-e${live&&selE===e.id?' sel':''}" data-eid="${e.id}">`;
  if(live){const A=byId(e.a),B=byId(e.b);s+=`<title>${esc((A?A.t:'')+' to '+(B?B.t:'')+' ('+EK[e.k][0]+(e.l?', '+e.l:'')+'). '+whatOf(e))}</title><path class="hit" d="${r.d}"/>`}
  s+=`<path class="ln" d="${r.d}" fill="none" stroke="${c}" stroke-width="${live&&selE===e.id?3.6:2}"${da}${me}${ms}/>`;
  if(e.l&&!doc.nolabels){if(r.lab){const x=r.lab[0],y=r.lab[1];s+=`<g class="dz-lab"><rect x="${(x-r.lw/2).toFixed(1)}" y="${(y-r.lh/2).toFixed(1)}" width="${r.lw.toFixed(1)}" height="${r.lh}" rx="4" fill="${P.bg}" stroke="${c}" stroke-opacity=".45"/><text class="dz-el" text-anchor="middle" font-size="11" fill="${P.ink2}">${tspans(r.ls,x,y-(r.ls.length-1)*6.5+4,13)}</text></g>`}
    else{const ls=lines(e.l,150,11,false,2);s+=`<text class="dz-el" text-anchor="middle" font-size="11" fill="${P.ink2}" stroke="${P.bg}" stroke-width="4" paint-order="stroke" stroke-linejoin="round">${tspans(ls,r.mid[0],r.mid[1]-4-(ls.length-1)*6,13)}</text>`}}
  return s+'</g>'}
function overSVG(e,r,P,pre){if(!r||!r.over||!r.over.length)return '';const c=P.ek(e.k),da=EK[e.k]&&EK[e.k][3]?` stroke-dasharray="${EK[e.k][3]}"`:'',dir=e.dir||'one',me=dir!=='none'?` marker-end="url(#${pre}${e.k})"`:'',ms=dir==='both'?` marker-start="url(#${pre}${e.k})"`:'';
  return `<g class="dz-x" data-eid="${e.id}"><path d="${r.d}" fill="none" stroke="${P.bg}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/><path class="ln" d="${r.d}" fill="none" stroke="${c}" stroke-width="2"${da}${me}${ms}/></g>`}
function depth(n){let d=0,p=n.p,g=0;while(p&&g++<20){const q=byId(p);if(!q)break;d++;p=q.p}return d}
function ordered(){const gs=doc.nodes.filter(isGroup).sort((a,b)=>depth(a)-depth(b));return{gs,ns:doc.nodes.filter(n=>!isGroup(n))}}
function render(){const P=pal(isDark()),o=ordered();$('#dzdefs').innerHTML=markers(P,'mk-');
  gL.innerHTML=o.gs.map(n=>nodeSVG(n,P,true)).join('');nL.innerHTML=o.ns.map(n=>nodeSVG(n,P,true)).join('');
  const R=routes(doc.nodes,doc.edges,!!(drag&&(drag.type==='move'||drag.type==='resize')&&drag.moved!==false));lastR=R;eL.innerHTML=doc.edges.map(e=>edgeSVG(e,R[e.id],P,true,'mk-')).join('');$('#xL').innerHTML=doc.edges.map(e=>overSVG(e,R[e.id],P,'mk-')).join('');overlay();cam.setAttribute('transform',`translate(${view.x} ${view.y}) scale(${view.k})`);
  $('#dzempty').hidden=doc.nodes.length>0;{const g=$('#dzarrg');if(g)g.hidden=!doc.nodes.length;const c=$('#dzauto');if(c)c.checked=!!doc.auto;$$('#dzarrg [data-sp]').forEach(b=>b.setAttribute('aria-pressed',String((doc.spacing||'standard')===b.dataset.sp)))}if(!doc.nodes.length)emptyCard();$('#dzhint').hidden=!doc.nodes.length||doc.nodes.length>8;ubtn();badge();$('#dzconn').setAttribute('aria-pressed',String(connectMode));svg.classList.toggle('connecting',connectMode)}
function overlay(){let s='';const k=view.k;sel.forEach(id=>{const n=byId(id);if(n)s+=`<rect class="dz-sel" x="${n.x-4}" y="${n.y-4}" width="${n.w+8}" height="${n.h+8}" stroke-width="${2/k}"/>`});
  if(connFrom){const n=byId(connFrom);if(n)s+=`<rect class="dz-sel" x="${n.x-6}" y="${n.y-6}" width="${n.w+12}" height="${n.h+12}" stroke-width="${3/k}"/>`}
  if(sel.size===1&&!connectMode&&!(drag&&drag.type==='move'&&drag.moved)){const n=byId([...sel][0]);if(n){const r=Math.max(5,6/k);
    [['t',n.x+n.w/2,n.y],['r',n.x+n.w,n.y+n.h/2],['b',n.x+n.w/2,n.y+n.h],['l',n.x,n.y+n.h/2]].forEach(h=>{s+=`<circle class="dz-h" data-h="${h[0]}" cx="${h[1]}" cy="${h[2]}" r="${r}"><title>Drag to connect</title></circle>`});
    const q=Math.max(8,10/k);s+=`<rect class="dz-rs" data-rs="1" x="${n.x+n.w-q/2+4}" y="${n.y+n.h-q/2+4}" width="${q}" height="${q}"><title>Drag to resize</title></rect>`}}
  if(selE&&lastR[selE]&&!(drag&&drag.type==='seg')){const q=Math.max(9,11/view.k),ep=editPts(lastR[selE]);for(let i=1;i<ep.length-2;i++){const p0=ep[i],p1=ep[i+1],v=Math.abs(p0[0]-p1[0])<.5,len=Math.abs(p0[0]-p1[0])+Math.abs(p0[1]-p1[1]);if(len<10)continue;
      s+=`<rect class="dz-seg ${v?'v':'h'}" data-seg="${i}" x="${(p0[0]+p1[0])/2-q/2}" y="${(p0[1]+p1[1])/2-q/2}" width="${q}" height="${q}" rx="2" stroke-width="${2/view.k}"><title>Drag to move this part of the line</title></rect>`}}
  if(drag&&drag.type==='seg'){const q=Math.max(9,11/view.k),p0=drag.pts[drag.i],p1=drag.pts[drag.i+1];s+=`<rect class="dz-seg on" x="${(p0[0]+p1[0])/2-q/2}" y="${(p0[1]+p1[1])/2-q/2}" width="${q}" height="${q}" rx="2"/>`}
  if(drag&&drag.type==='link'&&drag.cur){s+=`<line class="dz-ghost" x1="${drag.p0[0]}" y1="${drag.p0[1]}" x2="${drag.cur[0]}" y2="${drag.cur[1]}" stroke-width="${2/k}"/>`}
  if(drag&&drag.type==='marq'&&drag.cur){const x=Math.min(drag.p0[0],drag.cur[0]),y=Math.min(drag.p0[1],drag.cur[1]);s+=`<rect class="dz-marq" x="${x}" y="${y}" width="${Math.abs(drag.cur[0]-drag.p0[0])}" height="${Math.abs(drag.cur[1]-drag.p0[1])}" stroke-width="${1/k}"/>`}
  oL.innerHTML=s}

/* ---------- view ---------- */
function setView(v){view=v;cam.setAttribute('transform',`translate(${view.x} ${view.y}) scale(${view.k})`);overlay()}
function zoomAt(f,cx,cy){const k=Math.min(3,Math.max(.15,view.k*f));const r=svg.getBoundingClientRect();if(cx==null){cx=r.width/2;cy=r.height/2}
  setView({k,x:cx-(cx-view.x)*k/view.k,y:cy-(cy-view.y)*k/view.k})}
function bbox(ns){if(!ns.length)return null;let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;ns.forEach(n=>{x0=Math.min(x0,n.x);y0=Math.min(y0,n.y-10);x1=Math.max(x1,n.x+n.w);y1=Math.max(y1,n.y+n.h)});return{x:x0,y:y0,w:x1-x0,h:y1-y0}}
function fit(){const b=bbox(doc.nodes),r=svg.getBoundingClientRect();if(!b||!r.width){setView({x:40,y:30,k:.8});return}
  const k=Math.min(1.25,Math.max(.15,Math.min((r.width-60)/b.w,(r.height-100)/b.h)));setView({k,x:(r.width-b.w*k)/2-b.x*k,y:(r.height-40-b.h*k)/2-b.y*k+6})}
function reveal(n){const r=svg.getBoundingClientRect(),sx=(n.x+n.w/2)*view.k+view.x,sy=(n.y+n.h/2)*view.k+view.y;
  if(sx<40||sy<40||sx>r.width-40||sy>r.height-40)setView({k:view.k,x:r.width/2-(n.x+n.w/2)*view.k,y:r.height/2-(n.y+n.h/2)*view.k})}
function world(e){const r=svg.getBoundingClientRect();return[(e.clientX-r.left-view.x)/view.k,(e.clientY-r.top-view.y)/view.k]}
function centre(){const r=svg.getBoundingClientRect();return[(r.width/2-view.x)/view.k,(r.height/2-view.y)/view.k]}

/* ---------- membership ---------- */
function desc(id){const out=[],st=[id];while(st.length){const p=st.pop();doc.nodes.forEach(n=>{if(n.p===p&&!out.includes(n.id)){out.push(n.id);st.push(n.id)}})}return out}
function container(n,skip){const cx=n.x+n.w/2,cy=n.y+n.h/2;let best=null;
  doc.nodes.forEach(g=>{if(!isGroup(g)||g.id===n.id||skip.has(g.id)||!okIn(n,g))return;if(cx>g.x&&cx<g.x+g.w&&cy>g.y&&cy<g.y+g.h&&(g.w*g.h>n.w*n.h)&&(!best||g.w*g.h<best.w*best.h))best=g});return best}
function assign(ids){ids.forEach(id=>{const n=byId(id);if(!n)return;const skip=new Set([id,...(isGroup(n)?desc(id):[])]);const g=container(n,skip);n.p=g?g.id:null})}
function grow(g){if(!g)return;const k=doc.nodes.filter(n=>n.p===g.id);if(!k.length)return;const b=bbox(k);
  const x0=Math.min(g.x,b.x-14),y0=Math.min(g.y,b.y-36),x1=Math.max(g.x+g.w,b.x+b.w+14),y1=Math.max(g.y+g.h,b.y+b.h+14);
  g.x=x0;g.y=y0;g.w=x1-x0;g.h=y1-y0;if(g.p)grow(byId(g.p))}
function okIn(item,g){if(!item||!item.cid||!g.cid)return true;let p=CAT[item.cid]&&CAT[item.cid].p,i=0;while(p&&i++<9){if(p===g.cid)return true;p=CAT[p]&&CAT[p].p}return false}
function hits(x,y,w,h,m,item){return doc.nodes.some(n=>n!==item&&!(isGroup(n)&&okIn(item,n))&&x<n.x+n.w+m&&x+w+m>n.x&&y<n.y+n.h+m&&y+h+m>n.y)}
function fitG(g,b){const tw=Math.min(380,Math.max(String(g.t||'').length*8.2,String(g.s||'').length*6.1)+30);const P=SPC().pad;g.x=b.x-P[0];g.y=b.y-P[1];g.w=Math.max(b.w+P[2],tw);g.h=b.h+P[3]}
function free(x,y,w,h,item){w=w||160;h=h||56;if(!hits(x,y,w,h,16,item))return[x,y];const sx=Math.max(w,120)+30,sy=Math.max(h,50)+30;
  for(let r=1;r<9;r++)for(let i=-r;i<=r;i++)for(const [a,b] of [[i,-r],[r,i],[-i,r],[-r,-i]]){const nx=Math.round((x+a*sx)/10)*10,ny=Math.round((y+b*sy)/10)*10;if(!hits(nx,ny,w,h,16,item))return[nx,ny]}return[x+24,y+24]}

/* ---------- adding parts ---------- */
const onCanvas=cid=>doc.nodes.find(n=>n.cid===cid);
const fitW=(t,s,w)=>Math.max(w,Math.min(280,Math.ceil((Math.max(String(t||'').length*7.4,String(s||'').length*5.9)+30)/10)*10));
function mkCat(c){return{id:nid(),cid:c.id,shape:c.shape,x:c.x,y:c.y,w:c.shape==='group'?c.w:fitW(c.n,c.s,c.w),h:c.h,t:c.n,s:c.s,col:c.col,st:'now',note:'',p:null}}
function addCat(cid,at,o){o=o||{};const c=CAT[cid];if(!c)return null;const n=mkCat(c);pendingArrange=true;
  const par=c.p&&onCanvas(c.p);
  if(at){n.x=Math.round((at[0]-n.w/2)/10)*10;n.y=Math.round((at[1]-n.h/2)/10)*10}
  else if(par){const pc=CAT[c.p];n.x=par.x+(c.x-pc.x);n.y=par.y+(c.y-pc.y);if(n.x+n.w>par.x+par.w+200||n.y+n.h>par.y+par.h+200){n.x=par.x+20;n.y=par.y+50}[n.x,n.y]=free(n.x,n.y,n.w,n.h,n)}
  else if(refSpot(c)){const r=refSpot(c);[n.x,n.y]=free(Math.round(r[0]/10)*10,Math.round(r[1]/10)*10,n.w,n.h,n)}
  else if(o.near){[n.x,n.y]=free(Math.round((o.near[0]-n.w/2)/10)*10,Math.round((o.near[1]-n.h/2)/10)*10,n.w,n.h,n)}
  else{const m=centre();[n.x,n.y]=free(Math.round((m[0]-n.w/2)/10)*10,Math.round((m[1]-n.h/2)/10)*10,n.w,n.h,n)}
  if(c.shape==='group'){const kids=doc.nodes.filter(k=>k.cid&&CAT[k.cid]&&CAT[k.cid].p===cid);
    if(kids.length&&!at)fitG(n,bbox(kids))
    doc.nodes.unshift(n);kids.forEach(k=>{k.p=n.id});assign([n.id])}
  else{doc.nodes.push(n);if(par&&!at)n.p=par.id;else assign([n.id]);if(n.p&&!at)grow(byId(n.p))}
  if(o.select!==false){sel=new Set([n.id]);selE=null;tab='guide'}
  return n}
function addShape(shape,at){pendingArrange=true;const d=SDEF[shape],n={id:nid(),shape,w:d.w,h:d.h,t:d.t,s:'',col:d.col,st:'now',note:'',p:null};
  const m=at||centre();[n.x,n.y]=at?[Math.round((m[0]-n.w/2)/10)*10,Math.round((m[1]-n.h/2)/10)*10]:free(Math.round((m[0]-n.w/2)/10)*10,Math.round((m[1]-n.h/2)/10)*10,shape==='group'?20:n.w,shape==='group'?20:n.h);
  if(shape==='group')doc.nodes.unshift(n);else doc.nodes.push(n);assign([n.id]);sel=new Set([n.id]);selE=null;tab=plainShape(n)?'style':'guide';return n}
function curated(ca,cb){const f=D.conn.find(p=>p[0]===ca&&p[1]===cb);if(f)return{k:f[2],l:f[3],t:f[4],rev:false};const r=D.conn.find(p=>p[0]===cb&&p[1]===ca);return r?{k:r[2],l:r[3],t:r[4],rev:true}:null}
function refPair(a,b){const A=byId(a),B=byId(b);if(!A||!B||!A.cid||!B.cid)return null;return curated(A.cid,B.cid)}
const METAP=['di_cat','di_lin','di_dq','gv_inv','gv_eval','gv_risk','cf_sr','wx_meta'],POLP=['di_dpr','gv_guard','or_guard','b_vault','or_cp'];
function guessKind(A,B){const c=[A&&A.cid,B&&B.cid];if(c.some(x=>METAP.includes(x)))return 'meta';if(c.some(x=>POLP.includes(x)))return 'pol';return lastKind}
const KT={s:'{A} sends events or changes to {B} within seconds.',m:'{A} delivers data to {B} every few minutes.',h:'{A} loads data into {B} in batches, hourly or less often.',v:'{A} serves {B} on request. The data is not copied.',
  meta:'{A} shares definitions, lineage or context with {B}, not the data itself.',pol:'{A} applies its rules at {B}.',f:'{B} queries the data in {A} where it lives, without copying it.',z:'{A} and {B} use the same stored copy. Nothing is moved.',plain:''};
function whatOf(e,suggested){if(e.w&&!suggested)return e.w;if(e.ref)return e.ref;const A=byId(e.a),B=byId(e.b);return (KT[e.k]||'').replace('{A}',A?A.t:'').replace('{B}',B?B.t:'')}
function connected(a,b){return doc.edges.find(e=>(e.a===a&&e.b===b)||(e.a===b&&e.b===a))}
function addEdge(a,b,k,o){o=o||{};if(a===b)return null;const ex=connected(a,b);if(ex){selE=ex.id;sel.clear();return ex}const r=refPair(a,b);
  const e={id:eid(),a:r&&r.rev?b:a,b:r&&r.rev?a:b,k:k||(r?r.k:guessKind(byId(a),byId(b))),l:o.l!=null?o.l:(r?r.l:''),ref:r?r.t:'',dir:'one',note:o.note||''};if(o.warn)e.warn=o.warn;doc.edges.push(e);return e}
function dropEdge(id){doc.edges=doc.edges.filter(e=>e.id!==id);if(selE===id)selE=null}
function delSel(){if(selE){doc.edges=doc.edges.filter(e=>e.id!==selE);selE=null;commit();return}if(!sel.size)return;
  const gone=new Set(sel);doc.nodes.forEach(n=>{if(gone.has(n.p)){let p=n.p;while(p&&gone.has(p)){const q=byId(p);p=q?q.p:null}n.p=p}});
  doc.nodes=doc.nodes.filter(n=>!gone.has(n.id));doc.edges=doc.edges.filter(e=>!gone.has(e.a)&&!gone.has(e.b));sel.clear();commit()}
function dupSel(){if(!sel.size)return;const ids=new Set([...sel].flatMap(id=>[id,...(isGroup(byId(id))?desc(id):[])])),map={};
  doc.nodes.filter(n=>ids.has(n.id)).forEach(n=>{map[n.id]=nid()});
  const add=doc.nodes.filter(n=>ids.has(n.id)).map(n=>Object.assign(JSON.parse(JSON.stringify(n)),{id:map[n.id],x:n.x+30,y:n.y+30,p:map[n.p]||n.p}));
  add.filter(isGroup).forEach(n=>doc.nodes.unshift(n));add.filter(n=>!isGroup(n)).forEach(n=>doc.nodes.push(n));
  doc.edges.filter(e=>ids.has(e.a)&&ids.has(e.b)).forEach(e=>doc.edges.push(Object.assign({},e,{id:eid(),a:map[e.a],b:map[e.b]})));
  sel=new Set([...sel].map(id=>map[id]));selE=null;commit()}

/* ---------- pointer handling ---------- */
const ptrs=new Map();let pinch=null;
svg.addEventListener('pointerdown',e=>{if(e.button>0)return;ptrs.set(e.pointerId,[e.clientX,e.clientY]);
  if(ptrs.size===2){const p=[...ptrs.values()];pinch={d:Math.hypot(p[0][0]-p[1][0],p[0][1]-p[1][1]),k:view.k,vx:view.x,vy:view.y,m:[(p[0][0]+p[1][0])/2,(p[0][1]+p[1][1])/2]};drag=null;return}
  const t=e.target,p=world(e),sg=t.closest('[data-seg]'),h=t.closest('[data-h]'),rs=t.closest('[data-rs]'),ng=t.closest('[data-nid]'),eg=t.closest('[data-eid]');
  try{svg.setPointerCapture(e.pointerId)}catch(_){}
  if(sg&&selE&&lastR[selE]){const i=+sg.dataset.seg,ep=editPts(lastR[selE]);drag={type:'seg',eid:selE,i,p0:p,pts:ep,orig:ep.map(x=>x.slice()),v:Math.abs(ep[i][0]-ep[i+1][0])<.5,moved:false};e.preventDefault();return}
  if(h){const n=byId([...sel][0]);const s=h.dataset.h;drag={type:'link',from:n.id,p0:[s==='l'?n.x:s==='r'?n.x+n.w:n.x+n.w/2,s==='t'?n.y:s==='b'?n.y+n.h:n.y+n.h/2],cur:p};e.preventDefault();return}
  if(rs){const n=byId([...sel][0]);drag={type:'resize',id:n.id,p0:p,w:n.w,h:n.h};e.preventDefault();return}
  if(ng){const id=ng.dataset.nid;
    if(connectMode){if(!connFrom){connFrom=id;render();msg('Now click the part to connect to.')}else if(connFrom!==id){const f=connFrom;connFrom=null;tryConnect(f,id)}drag=null;return}
    if(e.shiftKey||e.metaKey||e.ctrlKey){if(sel.has(id))sel.delete(id);else sel.add(id);selE=null;render();panel();drag=null;return}
    if(!sel.has(id)){sel=new Set([id]);selE=null;render();panel()}
    const ids=new Set([...sel].flatMap(i=>[i,...(isGroup(byId(i))?desc(i):[])]));drag={type:'move',hit:id,p0:p,ids,orig:[...ids].map(i=>{const n=byId(i);return[i,n.x,n.y]}),wps:doc.edges.filter(x=>x.wp&&ids.has(x.a)&&ids.has(x.b)).map(x=>[x,x.wp.map(q=>q.slice())]),moved:false};e.preventDefault();return}
  if(eg){selE=eg.dataset.eid;sel.clear();render();panel();drag=null;return}
  if(e.shiftKey){drag={type:'marq',p0:p,cur:p};return}
  drag={type:'pan',sx:e.clientX,sy:e.clientY,vx:view.x,vy:view.y,moved:false};svg.classList.add('panning')});
svg.addEventListener('pointermove',e=>{if(ptrs.has(e.pointerId))ptrs.set(e.pointerId,[e.clientX,e.clientY]);
  if(pinch&&ptrs.size===2){const p=[...ptrs.values()],d=Math.hypot(p[0][0]-p[1][0],p[0][1]-p[1][1]),r=svg.getBoundingClientRect(),k=Math.min(3,Math.max(.15,pinch.k*d/pinch.d));
    const mx=pinch.m[0]-r.left,my=pinch.m[1]-r.top;setView({k,x:mx-(mx-pinch.vx)*k/pinch.k,y:my-(my-pinch.vy)*k/pinch.k});return}
  if(!drag)return;const p=world(e);
  if(drag.type==='pan'){const dx=e.clientX-drag.sx,dy=e.clientY-drag.sy;if(Math.abs(dx)+Math.abs(dy)>3)drag.moved=true;setView({k:view.k,x:drag.vx+dx,y:drag.vy+dy});return}
  if(drag.type==='move'){let dx=p[0]-drag.p0[0],dy=p[1]-drag.p0[1];if(!drag.moved&&Math.abs(dx)+Math.abs(dy)<3/view.k)return;drag.moved=true;
    if(!e.altKey){const f=drag.orig[0];dx=Math.round((f[1]+dx)/10)*10-f[1];dy=Math.round((f[2]+dy)/10)*10-f[2]}
    drag.orig.forEach(o=>{const n=byId(o[0]);n.x=o[1]+dx;n.y=o[2]+dy});drag.wps.forEach(w=>{w[0].wp=w[1].map(q=>[q[0]+dx,q[1]+dy])});render();return}
  if(drag.type==='resize'){const n=byId(drag.id);let w=drag.w+p[0]-drag.p0[0],h=drag.h+p[1]-drag.p0[1];if(!e.altKey){w=Math.round(w/10)*10;h=Math.round(h/10)*10}n.w=Math.max(40,w);n.h=Math.max(26,h);render();return}
  if(drag.type==='seg'){let d=drag.v?p[0]-drag.p0[0]:p[1]-drag.p0[1];if(!drag.moved&&Math.abs(d)<3/view.k)return;drag.moved=true;if(!e.altKey)d=Math.round(d/10)*10;
    const k=drag.v?0:1;drag.pts=drag.orig.map(x=>x.slice());drag.pts[drag.i][k]+=d;drag.pts[drag.i+1][k]+=d;const ed=doc.edges.find(x=>x.id===drag.eid);if(ed){ed.wp=drag.pts.slice(1,-1);
      const r=lastR[ed.id],pts=simplify(orth([[r.a[0],r.a[1]],...ed.wp,[r.b[0],r.b[1]]],r.a[2]==='l'||r.a[2]==='r')),g=eL.querySelector(`[data-eid="${ed.id}"]`);if(g)g.querySelectorAll('path').forEach(x=>x.setAttribute('d',rounded(pts)))}overlay();return}
  if(drag.type==='link'||drag.type==='marq'){drag.cur=p;overlay()}});
function endPtr(e){ptrs.delete(e.pointerId);if(pinch){if(ptrs.size<2)pinch=null;drag=null;return}if(!drag)return;const d=drag;drag=null;svg.classList.remove('panning');
  if(d.type==='pan'){if(!d.moved&&(sel.size||selE)){sel.clear();selE=null;connFrom=null;render();panel()}return}
  if(d.type==='move'){if(d.moved){assign([...sel]);const off=manualMove();commit({panel:false});if(!misplaced([...sel])&&off)coach('<b>Keep arranged is off,</b> because you moved a part by hand. Your layout stays as you made it, and new parts land next to related parts. <b>Arrange</b> tidies everything by the full architecture again.',[['Arrange now',arrangeNow,1],['Keep my layout',hideCoach]])}else{if(sel.size>1&&d.hit&&sel.has(d.hit)){sel=new Set([d.hit]);panel()}render()}return}
  if(d.type==='resize'){manualMove();commit({panel:false});return}
  if(d.type==='seg'){if(d.moved){const off=manualMove();commit();if(off)coach('<b>Keep arranged is off,</b> because you moved a line by hand. Your lines stay where you put them. <b>Arrange</b> redraws every line around the parts.',[['Arrange now',arrangeNow,1],['Keep my lines',hideCoach]]);else msg('Line moved. Draw it again automatically from the Guide.')}else render();return}
  if(d.type==='link'){const el=document.elementFromPoint(e.clientX,e.clientY),g=el&&el.closest&&el.closest('#nL [data-nid],#gL [data-nid]');
    if(g&&g.dataset.nid!==d.from)tryConnect(d.from,g.dataset.nid);else render();return}
  if(d.type==='marq'&&d.cur){const x0=Math.min(d.p0[0],d.cur[0]),y0=Math.min(d.p0[1],d.cur[1]),x1=Math.max(d.p0[0],d.cur[0]),y1=Math.max(d.p0[1],d.cur[1]);
    doc.nodes.forEach(n=>{if(n.x>=x0&&n.y>=y0&&n.x+n.w<=x1&&n.y+n.h<=y1)sel.add(n.id)});selE=null;render();panel()}}
svg.addEventListener('pointerup',endPtr);svg.addEventListener('pointercancel',endPtr);
svg.addEventListener('wheel',e=>{e.preventDefault();const r=svg.getBoundingClientRect();
  if(e.ctrlKey||e.metaKey)zoomAt(Math.exp(-e.deltaY*(e.deltaMode?.05:.0018)),e.clientX-r.left,e.clientY-r.top);
  else setView({k:view.k,x:view.x-e.deltaX,y:view.y-e.deltaY})},{passive:false});
svg.addEventListener('dblclick',e=>{const g=e.target.closest('[data-nid]');if(!g)return;sel=new Set([g.dataset.nid]);selE=null;showTab('style');setTimeout(()=>{const f=$('#pan-style [data-f=t]');if(f){f.focus();f.select&&f.select()}},30)});
svg.addEventListener('keydown',e=>{const g=e.target.closest&&e.target.closest('[data-nid]');if(g&&(e.key==='Enter'||e.key===' ')){e.preventDefault();sel=new Set([g.dataset.nid]);selE=null;render();panel();const n=byId(g.dataset.nid);if(n)reveal(n)}});
document.addEventListener('keydown',e=>{const t=e.target,typing=t&&(t.tagName==='INPUT'||t.tagName==='TEXTAREA'||t.tagName==='SELECT'||t.isContentEditable);if(typing||$('#dzdlg').open)return;
  const mod=e.ctrlKey||e.metaKey,k=e.key.toLowerCase();
  if(mod&&k==='z'&&!e.shiftKey){e.preventDefault();undo();return}if(mod&&(k==='y'||(k==='z'&&e.shiftKey))){e.preventDefault();redo();return}
  if(mod&&k==='d'){e.preventDefault();dupSel();return}if(mod&&k==='a'&&document.activeElement&&(document.activeElement===svg||svg.contains(document.activeElement)||document.activeElement===document.body)){e.preventDefault();sel=new Set(doc.nodes.map(n=>n.id));render();panel();return}
  if(e.key==='Delete'||e.key==='Backspace'){if(sel.size||selE){e.preventDefault();delSel()}return}
  if(e.key==='Escape'){if(connectMode||connFrom){connectMode=false;connFrom=null;render();msg('');return}if(sel.size||selE){sel.clear();selE=null;render();panel()}return}
  const ar={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[e.key];
  if(ar&&sel.size){e.preventDefault();const s=e.shiftKey?10:1,ids=new Set([...sel].flatMap(i=>[i,...(isGroup(byId(i))?desc(i):[])]));ids.forEach(i=>{const n=byId(i);n.x+=ar[0]*s;n.y+=ar[1]*s});manualMove();commit({panel:false})}});

/* ---------- palette ---------- */
const closed=new Set();
function palette(){const q=($('#dzq').value||'').trim().toLowerCase(),on=new Set(doc.nodes.map(n=>n.cid).filter(Boolean));let h='';
  const sec=(name,items)=>{if(!items.length)return;const c=!q&&closed.has(name);h+=`<div class="dzsec"><h3><button type="button" class="dzsh" data-sec="${esc(name)}" aria-expanded="${!c}">${esc(name)}<span aria-hidden="true">${c?'+':'−'}</span></button></h3>${c?'':items.join('')}</div>`};
  sec('Shapes',SHAPES.filter(s=>!q||(s[1]+' '+s[2]).toLowerCase().includes(q)).map(s=>`<button class="dzitem" type="button" data-shape="${s[0]}"><i class="ic-${s[0]}" style="border-color:${COLS[SDEF[s[0]].col][0]}"></i><span>${s[1]}<small>${s[2]}</small></span></button>`));
  const groups=[];D.cat.forEach(c=>{if(!groups.includes(c.g))groups.push(c.g)});
  groups.forEach(g=>sec(g,D.cat.filter(c=>c.g===g&&(!q||(c.n+' '+c.s+' '+c.t+' '+c.g).toLowerCase().includes(q))).map(c=>`<button class="dzitem${on.has(c.id)?' in':''}" type="button" data-cid="${c.id}" title="${esc(c.d||c.s)}"><i class="ic-${c.shape}" style="border-color:${COLS[c.col][0]}"></i><span>${esc(c.n)}<small>${esc(c.s)}</small></span></button>`)));
  if(!h)h='<p class="dznone">No parts match. Add a box and name it yourself.</p>';$('#dzlist').innerHTML=h}
$('#dzq').addEventListener('input',palette);
let pdrag=null;
$('#dzlist').addEventListener('pointerdown',e=>{const b=e.target.closest('.dzitem');if(!b||e.pointerType==='touch'||e.button>0)return;pdrag={b,x:e.clientX,y:e.clientY,on:false}});
addEventListener('pointermove',e=>{if(!pdrag)return;if(!pdrag.on&&Math.hypot(e.clientX-pdrag.x,e.clientY-pdrag.y)>6){pdrag.on=true;const g=document.createElement('div');g.className='dzdrag';g.textContent=pdrag.b.querySelector('span').firstChild.textContent;document.body.appendChild(g);pdrag.g=g}
  if(pdrag.on){pdrag.g.style.left=(e.clientX+12)+'px';pdrag.g.style.top=(e.clientY+8)+'px';const r=cv.getBoundingClientRect();cv.classList.toggle('drop',e.clientX>r.left&&e.clientX<r.right&&e.clientY>r.top&&e.clientY<r.bottom)}});
addEventListener('pointerup',e=>{if(!pdrag)return;const d=pdrag;pdrag=null;if(!d.on)return;d.g.remove();cv.classList.remove('drop');d.b.dataset.dragged='1';setTimeout(()=>{delete d.b.dataset.dragged},50);
  const r=cv.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)return;const p=world(e);
  if(d.b.dataset.shape){addShape(d.b.dataset.shape,p);commit();showTab(tab);hideCoach()}else{const n=addCat(d.b.dataset.cid,p);commit();showTab('guide');afterAdd(n);misplaced(n?[n.id]:[])}});
$('#dzlist').addEventListener('click',e=>{const s=e.target.closest('.dzsh');if(s){const n=s.dataset.sec;closed.has(n)?closed.delete(n):closed.add(n);palette();return}
  const b=e.target.closest('.dzitem');if(!b||b.dataset.dragged)return;
  if(b.dataset.shape){addShape(b.dataset.shape);commit();showTab(tab);hideCoach();return}
  const ex=onCanvas(b.dataset.cid);if(ex&&!e.shiftKey){sel=new Set([ex.id]);selE=null;reveal(ex);render();showTab('guide');msg(ex.t+' is already on the canvas. Shift-click to add another, or use Duplicate.');return}
  const n=addCat(b.dataset.cid);commit();if(n)reveal(n);showTab('guide');afterAdd(n)});

/* ---------- side panel ---------- */
function showTab(t){tab=t;['guide','style','review'].forEach(x=>{$('#tab-'+x).setAttribute('aria-selected',String(x===t));$('#pan-'+x).hidden=x!==t});panel()}
$$('.dztab').forEach(b=>b.addEventListener('click',()=>showTab(b.id.slice(4))));
function panel(){ubtn();if(tab==='guide')$('#pan-guide').innerHTML=guide();else if(tab==='style')$('#pan-style').innerHTML=style();else $('#pan-review').innerHTML=reviewHTML()}
const lk=k=>`<i style="border-top-color:${EK[k][1]};border-top-style:${EK[k][3]?(EK[k][3]==='2 4'?'dotted':'dashed'):'solid'}"></i>`;
function decState(st,o){return(doc.dec[st]||{})[o]||''}
function stBtns(st,o){const v=decState(st,o);return `<div class="dzst" role="group" aria-label="${esc(o)}"><button type="button" class="now" data-act="dec" data-st="${st}" data-opt="${esc(o)}" data-v="now" aria-pressed="${v==='now'}">Now</button><button type="button" class="later" data-act="dec" data-st="${st}" data-opt="${esc(o)}" data-v="later" aria-pressed="${v==='later'}">Later</button></div>`}
function brings(st,o,cid){const ids=((D.dmap[st]||{})[o]||[]).filter(x=>CAT[x]&&x!==cid&&!onCanvas(x)&&!CAT[x].shape.startsWith('g'));if(!ids.length)return '';
  return `<p class="dzbr">Also brings in: ${ids.slice(0,6).map(x=>`<button type="button" class="lnk" data-act="add" data-cid="${x}">${esc(CAT[x].n)}</button>`).join(', ')}</p>`}
function stepBox(st,opts,cid){const s=STEP[st];if(!s)return '';const n=D.steps.filter(x=>x.mode===s.mode).length,pos=D.steps.filter(x=>x.mode===s.mode).indexOf(s)+1;
  const others=s.opts.map(o=>o[0]).filter(o=>!opts.includes(o));
  return `<div class="dzdec"><p class="dt">${esc(MODEN[s.mode]||s.mode)}, step ${pos} of ${n}</p><p class="dq">${esc(s.t)}</p>${s.ask?`<p class="dw">${esc(s.ask)}</p>`:''}`
    +s.opts.filter(o=>opts.includes(o[0])).map(o=>`<div class="dzopt"><p><b>${esc(o[0])}.</b> ${esc(o[1])}</p>${stBtns(st,o[0])}${brings(st,o[0],cid)}</div>`).join('')
    +(others.length?`<p class="dzoth">Other options in this step: ${others.map(o=>`${esc(o)}${decState(st,o)?' ('+decState(st,o)+')':''}`).join(', ')}.</p>`:'')
    +(s.avoid?`<p class="da"><b>Avoid:</b> ${esc(s.avoid)}</p>`:'')+(doc.sn[st]?`<p class="dzsn"><b>Session note:</b> ${esc(doc.sn[st])}</p>`:'')+'</div>'}
function neiList(n){const L=(D.nei[n.cid]||[]).filter((x,i,a)=>a.findIndex(y=>y.to===x.to)===i);if(!L.length)return '<p>The reference architecture has no direct connections for this part.</p>';
  let toDo=0;const h=L.map(x=>{const c=CAT[x.to];if(!c)return '';const ex=onCanvas(x.to),cn=ex&&connected(n.id,ex.id);if(ex&&!cn)toDo++;
    const act=cn?'<span class="dzok">Connected</span>':ex?`<button type="button" class="btn sm" data-act="conn" data-to="${ex.id}" data-k="${x.k}">Connect</button>`:`<button type="button" class="btn sm" data-act="addc" data-cid="${x.to}" data-k="${x.k}">Add and connect</button>`;
    return `<li>${lk(x.k)}<span>${x.dir==='out'?'To':'From'} <b>${esc(c.n)}</b><small><b>${esc(x.l)}</b> · ${esc(EK[x.k][0])}. ${esc(x.t)}</small></span>${act}</li>`}).join('');
  return (toDo>1?`<p><button type="button" class="btn sm" data-act="connall">Connect all ${toDo} on the canvas</button></p>`:'')+`<ul class="dznei">${h}</ul>`}
function statusRow(n){return `<div class="dzst" role="group" aria-label="When"><button type="button" class="now" data-act="stat" data-v="now" aria-pressed="${n.st!=='later'}">In this design</button><button type="button" class="later" data-act="stat" data-v="later" aria-pressed="${n.st==='later'}">Planned for later</button></div>`}
function catSelect(cur){let h='<option value="">Not linked</option>';const groups=[];D.cat.forEach(c=>{if(!groups.includes(c.g))groups.push(c.g)});
  groups.forEach(g=>{h+=`<optgroup label="${esc(g)}">`+D.cat.filter(c=>c.g===g).map(c=>`<option value="${c.id}"${c.id===cur?' selected':''}>${esc(c.n)}</option>`).join('')+'</optgroup>'});return h}
function guide(){
  if(selE){const e=doc.edges.find(x=>x.id===selE);if(!e)return '';const A=byId(e.a),B=byId(e.b);if(!A||!B)return '';const ps=!e.ref&&A.cid&&B.cid?paths(A.cid,B.cid):[],sug=whatOf(e,true);
    return `<p class="k">Connection</p><h3>${esc(A.t)} <span aria-hidden="true">&rarr;</span><span class="sr"> to </span> ${esc(B.t)}</h3>`
      +(e.warn?`<p class="dzwarn"><b>Connected against guidance:</b> ${esc(e.warn)}.${e.note?' Reason: '+esc(e.note):' No reason recorded yet; add one below.'}</p>`:'')
      +(e.ref?'<p class="dzsm">A connection from the reference architecture.</p>':`<p class="dzsm">Not in the reference architecture.${ps.length?' There, the data goes '+routeText(A,B,ps[0])+'.':''}</p>${ps.length?'<p><button type="button" class="btn sm" data-act="route">Use that route instead</button></p>':''}`)
      +`<h4>What happens from ${esc(A.t)} to ${esc(B.t)}</h4><label class="dzf"><span class="sr">What happens</span><textarea data-f="w" rows="4" placeholder="What flows, in what form, who triggers it">${esc(e.w||sug)}</textarea></label>${e.w&&sug&&e.w!==sug?'<p class="dzsm"><button type="button" class="lnk" data-act="resetw">Use the suggested text</button></p>':''}
      <label class="dzf">Label on the arrow<input data-f="l" value="${esc(e.l)}" placeholder="a few words, e.g. CDC, SQL, embeddings"></label>
      <h4>How fresh is the data on this hop?</h4><label class="dzf"><span class="sr">Freshness</span><select data-f="k">${Object.keys(EK).map(k=>`<option value="${k}"${k===e.k?' selected':''}>${EK[k][0]}</option>`).join('')}</select></label><p class="dzkd">${lk(e.k)}${esc(EKD[e.k])}</p>
      <label class="dzf">Arrows<select data-f="dir"><option value="one"${e.dir!=='both'&&e.dir!=='none'?' selected':''}>One way</option><option value="both"${e.dir==='both'?' selected':''}>Both ways</option><option value="none"${e.dir==='none'?' selected':''}>None</option></select></label>
      <label class="dzf">${e.warn?'Why it is needed':'Notes'}<textarea data-f="note" placeholder="Owner, volume, security, anything decided">${esc(e.note||'')}</textarea></label>
      <h4>Line</h4><p class="dzsm">${e.wp?'You placed this line by hand.':'Drawn around the parts automatically.'} Drag the small squares on the selected line to move a part of it.</p>${e.wp?'<p><button type="button" class="btn sm" data-act="autoline">Draw it automatically again</button></p>':''}
      <p><button type="button" class="btn sm" data-act="rev">Reverse direction</button> <button type="button" class="btn sm" data-act="del">Delete connection</button></p>`}
  if(sel.size>1)return `<p class="k">${sel.size} parts selected</p><h3>Work on several parts</h3><p>Move them together, set when they arrive, or tidy them up in the Style tab.</p>${statusRow({st:[...sel].every(i=>(byId(i)||{}).st==='later')?'later':'now'})}<p><button type="button" class="btn sm" data-act="del">Delete ${sel.size} parts</button></p>`;
  if(sel.size===1){const n=byId([...sel][0]);if(!n)return '';
    if(plainShape(n))return `<p class="k">${n.shape==='note'?'Note':'Text'}</p><label class="dzf">Text<textarea data-f="t" rows="5">${esc(n.t)}</textarea></label><p>Notes and labels appear in the picture and the draw.io file. They are not part of the review.</p>`;
    const c=n.cid&&CAT[n.cid];
    if(!c){const m=n.meta||{};return `<p class="k">Your own ${esc((SHAPES.find(s=>s[0]===n.shape)||['','part'])[1].toLowerCase())}</p><h3>${esc(n.t)}</h3>
      <label class="dzf">Name<input data-f="t" value="${esc(n.t)}"></label><label class="dzf">What it does<input data-f="s" value="${esc(n.s)}" placeholder="one line"></label>
      <h4>Decision points for this part</h4><div class="dzf2"><label class="dzf">Owner<input data-f="owner" value="${esc(m.owner||'')}" placeholder="team or person"></label>
      <label class="dzf">Where it runs<select data-f="runs">${['','SaaS','Self-managed','In-country','On premises','Hybrid'].map(v=>`<option${(m.runs||'')===v?' selected':''} value="${v}">${v||'Not decided'}</option>`).join('')}</select></label></div>
      <label class="dzf">How fresh its data must be<select data-f="fresh">${['','Seconds','Minutes','Hours','Daily','On request'].map(v=>`<option${(m.fresh||'')===v?' selected':''} value="${v}">${v||'Not decided'}</option>`).join('')}</select></label>
      <label class="dzf">Why it is here<textarea data-f="note" placeholder="The decision, the options you ruled out, open questions">${esc(n.note||'')}</textarea></label>
      <h4>When</h4>${statusRow(n)}
      <h4>Is this an IBM part?</h4><label class="dzf">Link it to the catalogue for its guidance<select data-f="cid">${catSelect('')}</select></label>`}
    const lay=c.p&&CAT[c.p],layOn=lay&&onCanvas(c.p),A=D.alt[n.cid];
    let h=`<p class="k">${esc(c.t||c.g)}</p><h3>${esc(n.alt&&A?A.name:c.n)}</h3>${n.alt&&A?`<p class="dzrt">Self-managed route in place of ${esc(A.of)}.</p>`:''}<p>${esc(c.d)}</p>${c.r?`<p><b>Why it matters.</b> ${esc(c.r)}</p>`:''}${c.u&&/^https:/.test(c.u)?`<p><a href="${esc(c.u)}" target="_blank" rel="noopener">Official page</a></p>`:''}`;
    if(lay&&!layOn)h+=`<p class="dzlay">Part of <b>${esc(lay.n)}</b>. <button type="button" class="btn sm" data-act="add" data-cid="${c.p}">Add this layer around it</button></p>`;
    h+=depsHTML(n);if(infraHint(n))h+='<p class="dzlay">Self-managed parts run on Red Hat OpenShift, with IBM Software Hub to install and upgrade them. <button type="button" class="btn sm" data-act="platform">Add the platform layer</button></p>';
    if(c.shape==='group'){const kids=D.cat.filter(k=>k.p===c.id),miss=kids.filter(k=>!onCanvas(k.id));
      h+=`<h4>Parts of this layer</h4><ul class="dzkids">${kids.map(k=>`<li><span>${esc(k.n)}<small>${esc(k.s)}</small></span>${onCanvas(k.id)?'<span class="dzok">On canvas</span>':`<button type="button" class="btn sm" data-act="add" data-cid="${k.id}" data-keep="1">Add</button>`}</li>`).join('')}</ul>${miss.length>1?`<p><button type="button" class="btn sm" data-act="addall" data-cid="${c.id}">Add all ${miss.length}</button></p>`:''}`}
    if(window.RUN&&D.dep[n.cid]){h+='<h4>Where it runs</h4>'+RUN.info(n.cid,!!n.alt);if(A)h+=`<p><button type="button" class="btn sm" data-act="swap">${n.alt?'Use '+esc(A.of)+' again':'Use the self-managed route: '+esc(A.name)}</button></p>`}
    const dl=D.dec[n.cid]||[];h+='<h4>Decision points</h4>'+(dl.length?'<p class="dzsm">Set what you chose for this design. Decisions apply to the whole design and go into the decision record.</p>'+dl.map(x=>stepBox(x.st,x.o,n.cid)).join(''):'<p>No whiteboard step names this part. Record your reasoning below.</p>');
    h+=`<h4>When</h4>${statusRow(n)}<label class="dzf">Your notes<textarea data-f="note" placeholder="Why it is here, sizing, owners, open questions">${esc(n.note||'')}</textarea></label>`;
    if(c.shape!=='group'||(D.nei[n.cid]||[]).length)h+='<h4>Usually connects to</h4>'+neiList(n);
    return h}
  const parts=doc.nodes.filter(n=>!plainShape(n)),touched=D.steps.filter(s=>doc.dec[s.id]&&Object.keys(doc.dec[s.id]).length||doc.nodes.some(n=>n.cid&&(D.dec[n.cid]||[]).some(x=>x.st===s.id)));
  let h=`<p class="k">Design overview</p><h3>${esc(doc.title||'Untitled design')}</h3><p>${parts.length} part${parts.length===1?'':'s'}, ${doc.edges.length} connection${doc.edges.length===1?'':'s'}. Select a part for its guidance and decision points.</p>`;
  if(!doc.nodes.length)h+='<h4>Ways to start</h4><ul class="dzhow"><li>Pick <b>Start from</b> for one of the four paths, the full reference, or your whiteboard session.</li><li>Click a part on the left. It lands on the canvas and this panel shows what to decide.</li><li>Use the shapes for anything outside the catalogue.</li></ul>';
  if(touched.length){h+='<h4>Decisions by step</h4>'+touched.map(s=>{const d=doc.dec[s.id]||{},now=Object.keys(d).filter(o=>d[o]==='now'),lat=Object.keys(d).filter(o=>d[o]==='later');
    return `<div class="dzdec"><p class="dt">${esc(MODEN[s.mode])}, step ${D.steps.filter(x=>x.mode===s.mode).indexOf(s)+1}</p><p class="dq">${esc(s.t)}</p><p class="dw">${now.length?'<b>Now:</b> '+now.map(esc).join(', ')+'. ':''}${lat.length?'<b>Later:</b> '+lat.map(esc).join(', ')+'.':''}${!now.length&&!lat.length?'<span class="dzopen">Open</span>':''}</p>${doc.sn[s.id]?`<p class="dzsn"><b>Session note:</b> ${esc(doc.sn[s.id])}</p>`:''}<button type="button" class="lnk" data-act="showstep" data-st="${s.id}">Show its parts</button></div>`}).join('')}
  h+=`<h4>Design notes</h4><label class="dzf"><span class="sr">Design notes</span><textarea data-f="dnote" placeholder="Scope, constraints, who was in the room">${esc(doc.note||'')}</textarea></label>`;return h}
function style(){
  if(selE){const e=doc.edges.find(x=>x.id===selE);return e?`<p class="k">Connection</p><h3>Line style</h3><label class="dzf">Freshness and colour<select data-f="k">${Object.keys(EK).map(k=>`<option value="${k}"${k===e.k?' selected':''}>${EK[k][0]}</option>`).join('')}</select></label><label class="dzf">Label<input data-f="l" value="${esc(e.l)}"></label>`:''}
  if(!sel.size)return '<p class="k">Style</p><h3>Nothing selected</h3><p>Select a part to change its name, shape, colour and size. Shift-click or Shift-drag on the background to select several.</p><h4>Keys</h4><ul class="dzhow"><li>Arrows move, Shift moves further</li><li>Ctrl+D duplicates, Delete removes</li><li>Ctrl+Z undoes, Ctrl+Y redoes</li><li>Esc clears the selection</li><li><b>Arrange</b> on the canvas places every part by the full architecture; <b>Keep arranged</b> does it for each new part</li><li>Ctrl and the wheel, or a pinch, zoom</li></ul>';
  const ns=[...sel].map(byId).filter(Boolean),n=ns[0],one=ns.length===1;
  const sw=`<div class="dzsw" role="group" aria-label="Colour">${Object.keys(COLS).map(c=>`<button type="button" data-act="col" data-v="${c}" aria-pressed="${ns.every(x=>x.col===c)}" aria-label="${COLN[c]}" title="${COLN[c]}" style="background:${COLS[c][1]};border-color:${COLS[c][0]}"></button>`).join('')}</div>`;
  if(!one)return `<p class="k">${ns.length} parts</p><h3>Style several parts</h3><h4>Colour</h4>${sw}<h4>Align</h4><p class="dzrow">${[['left','Left'],['cx','Centres'],['right','Right'],['top','Tops'],['cy','Middles'],['bottom','Bottoms']].map(a=>`<button type="button" class="btn sm" data-act="align" data-v="${a[0]}">${a[1]}</button>`).join('')}</p><h4>Spread out</h4><p class="dzrow"><button type="button" class="btn sm" data-act="dist" data-v="x">Evenly across</button><button type="button" class="btn sm" data-act="dist" data-v="y">Evenly down</button><button type="button" class="btn sm" data-act="same">Same size as the first</button></p>`;
  const groups=doc.nodes.filter(g=>isGroup(g)&&g.id!==n.id&&!desc(n.id).includes(g.id));
  return `<p class="k">${n.cid?'Catalogue part':'Your own part'}</p><h3>${esc(n.t)}</h3><label class="dzf">${plainShape(n)?'Text':'Name'}${plainShape(n)?`<textarea data-f="t" rows="4">${esc(n.t)}</textarea>`:`<input data-f="t" value="${esc(n.t)}">`}</label>${plainShape(n)?'':`<label class="dzf">Second line<input data-f="s" value="${esc(n.s)}"></label>`}
    <label class="dzf">Shape<select data-f="shape">${SHAPES.map(s=>`<option value="${s[0]}"${s[0]===n.shape?' selected':''}>${s[1]}</option>`).join('')}</select></label><h4>Colour</h4>${sw}
    <div class="dzf2"><label class="dzf">Width<input type="number" min="40" step="10" data-f="w" value="${Math.round(n.w)}"></label><label class="dzf">Height<input type="number" min="26" step="10" data-f="h" value="${Math.round(n.h)}"></label></div>
    <label class="dzf">Inside<select data-f="p"><option value="">Nothing, on the page</option>${groups.map(g=>`<option value="${g.id}"${g.id===n.p?' selected':''}>${esc(g.t)}</option>`).join('')}</select></label>
    <p class="dzrow"><button type="button" class="btn sm" data-act="front">Bring to front</button><button type="button" class="btn sm" data-act="back">Send to back</button>${isGroup(n)?'<button type="button" class="btn sm" data-act="fitg">Fit to its parts</button>':''}</p>`}

/* ---------- panel actions ---------- */
const side_=$('.dzside');
side_.addEventListener('click',e=>{const b=e.target.closest('[data-act]');if(!b)return;const a=b.dataset.act,n=sel.size===1?byId([...sel][0]):null;
  if(a==='dec'){const st=b.dataset.st,o=b.dataset.opt,v=b.dataset.v;doc.dec[st]=doc.dec[st]||{};if(doc.dec[st][o]===v)delete doc.dec[st][o];else doc.dec[st][o]=v;if(!Object.keys(doc.dec[st]).length)delete doc.dec[st];commit();return}
  if(a==='stat'){[...sel].forEach(i=>{const x=byId(i);if(x)x.st=b.dataset.v});commit();return}
  if(a==='add'){const keep=b.dataset.keep&&n;const m=addCat(b.dataset.cid,null,{select:!keep});commit();if(m&&!keep){reveal(m);afterAdd(m)}return}
  if(a==='addall'){D.cat.filter(k=>k.p===b.dataset.cid&&!onCanvas(k.id)).forEach(k=>addCat(k.id,null,{select:false}));commit();return}
  if(a==='addc'&&n){const m=addCat(b.dataset.cid,null,{select:false});if(m){const r=refPair(n.id,m.id);const e=addEdge(n.id,m.id,r?r.k:b.dataset.k);}commit();return}
  if(a==='conn'&&n){addEdge(n.id,b.dataset.to,b.dataset.k);sel=new Set([n.id]);selE=null;commit();return}
  if(a==='connall'&&n){(D.nei[n.cid]||[]).forEach(x=>{const ex=onCanvas(x.to);if(ex&&!connected(n.id,ex.id))addEdge(n.id,ex.id,x.k)});sel=new Set([n.id]);selE=null;commit();return}
  if(a==='swap'&&n){swap(n);commit();return}
  if(a==='dep'&&n){addDep(n,b.dataset.cid);commit();return}
  if(a==='depall'&&n){depList(n.cid).filter(d=>d.lvl==='need'&&!d.on).forEach(d=>addDep(n,d.alts[0]));commit();return}
  if(a==='platform'){addPlatform();return}
  if(a==='autoline'){const ed=doc.edges.find(x=>x.id===selE);if(ed){delete ed.wp;commit()}return}
  if(a==='resetw'){const ed=doc.edges.find(x=>x.id===selE);if(ed){delete ed.w;commit()}return}
  if(a==='route'){const ed=doc.edges.find(x=>x.id===selE);if(ed){const A=byId(ed.a),B=byId(ed.b),ps=paths(A.cid,B.cid);if(ps.length){dropEdge(ed.id);useRoute(A,B,ps[0])}}return}
  if(a==='del'){delSel();return}
  if(a==='rev'){const ed=doc.edges.find(x=>x.id===selE);if(ed){[ed.a,ed.b]=[ed.b,ed.a];if(ed.wp)ed.wp.reverse();commit()}return}
  if(a==='col'){[...sel].forEach(i=>{const x=byId(i);if(x)x.col=b.dataset.v});commit();return}
  if(a==='front'&&n){doc.nodes=doc.nodes.filter(x=>x!==n);if(isGroup(n)){const i=doc.nodes.findIndex(x=>!isGroup(x));doc.nodes.splice(i<0?doc.nodes.length:i,0,n)}else doc.nodes.push(n);commit();return}
  if(a==='back'&&n){doc.nodes=doc.nodes.filter(x=>x!==n);doc.nodes.unshift(n);commit();return}
  if(a==='fitg'&&n){const k=doc.nodes.filter(x=>x.p===n.id);if(k.length){fitG(n,bbox(k));commit()}return}
  if(a==='arrange'){arrangeNow();return}
  if(a==='align'||a==='dist'||a==='same')manualMove();
  if(a==='align'){const ns=[...sel].map(byId).filter(Boolean),v=b.dataset.v,x0=Math.min(...ns.map(q=>q.x)),x1=Math.max(...ns.map(q=>q.x+q.w)),y0=Math.min(...ns.map(q=>q.y)),y1=Math.max(...ns.map(q=>q.y+q.h)),f=ns[0];
    ns.forEach(q=>{const ox=q.x,oy=q.y;if(v==='left')q.x=x0;if(v==='right')q.x=x1-q.w;if(v==='cx')q.x=f.x+f.w/2-q.w/2;if(v==='top')q.y=y0;if(v==='bottom')q.y=y1-q.h;if(v==='cy')q.y=f.y+f.h/2-q.h/2;
      if(isGroup(q))desc(q.id).forEach(d=>{const z=byId(d);z.x+=q.x-ox;z.y+=q.y-oy})});commit();return}
  if(a==='dist'){const ns=[...sel].map(byId).filter(Boolean),ax=b.dataset.v==='x';if(ns.length<3)return;ns.sort((p,q)=>ax?p.x-q.x:p.y-q.y);
    const tot=ns.reduce((s,q)=>s+(ax?q.w:q.h),0),span=ax?ns[ns.length-1].x+ns[ns.length-1].w-ns[0].x:ns[ns.length-1].y+ns[ns.length-1].h-ns[0].y,gap=(span-tot)/(ns.length-1);let c=ax?ns[0].x:ns[0].y;
    ns.forEach(q=>{if(ax){q.x=Math.round(c);c+=q.w+gap}else{q.y=Math.round(c);c+=q.h+gap}});commit();return}
  if(a==='same'){const ns=[...sel].map(byId).filter(Boolean);ns.forEach(q=>{q.w=ns[0].w;q.h=ns[0].h});commit();return}
  if(a==='showstep'){const st=b.dataset.st,ids=new Set(Object.values(D.dmap[st]||{}).flat());sel=new Set(doc.nodes.filter(x=>ids.has(x.cid)).map(x=>x.id));selE=null;render();if(sel.size){const bb=bbox([...sel].map(byId));reveal({x:bb.x,y:bb.y,w:bb.w,h:bb.h})}else msg('None of the parts for this step are on the canvas yet.');return}
  if(a==='fix'){const ids=(b.dataset.cids||'').split(',').filter(Boolean),fo=b.dataset.for&&byId(b.dataset.for);let m=null;ids.forEach(c=>{if(!onCanvas(c))m=(fo?addDep(fo,c):addCat(c,null,{select:false}))||m});if(m){sel=new Set([m.id]);selE=null}commit();if(m)reveal(m);return}
  if(a==='show'){sel=new Set((b.dataset.ids||'').split(',').filter(byId));selE=null;render();if(sel.size){const bb=bbox([...sel].map(byId));reveal({x:bb.x,y:bb.y,w:bb.w,h:bb.h})}return}
  if(a==='swapid'){const x=byId(b.dataset.id);if(x){swap(x);commit()}return}});
function swap(n){const A=D.alt[n.cid];if(!A)return;if(n.alt){n.t=n.alt.t;n.s=n.alt.s;n.alt=null}else{n.alt={t:n.t,s:n.s};n.t=A.t;n.s=A.s}}
function field(e,final){const f=e.target.dataset.f;if(!f)return;let v=e.target.value;
  if(f==='dnote'){doc.note=v;if(final)commit({panel:false});return}
  if(selE){const ed=doc.edges.find(x=>x.id===selE);if(!ed)return;if(f==='w'){if(v.trim()&&v!==whatOf(ed,true))ed.w=v;else delete ed.w;if(final)commit({panel:false});return}ed[f]=v;if(f==='k')lastKind=v;render();if(final)commit({panel:f==='k'});return}
  const ns=[...sel].map(byId).filter(Boolean);if(!ns.length)return;const n=ns[0];
  if(f==='owner'||f==='runs'||f==='fresh'){n.meta=n.meta||{};n.meta[f]=v;if(final)commit({panel:false});return}
  if(f==='cid'){if(!v||!CAT[v])return;const c=CAT[v];n.cid=v;if(!n.t||Object.values(SDEF).some(d=>d.t===n.t))n.t=c.n;if(!n.s)n.s=c.s;commit();return}
  if(f==='w'||f==='h'){v=Math.max(f==='w'?40:26,+v||0);manualMove()}
  if(f==='p'){n.p=v||null;commit();return}
  if(f==='shape'){n.shape=v;const i=doc.nodes.indexOf(n);doc.nodes.splice(i,1);if(v==='group')doc.nodes.unshift(n);else doc.nodes.push(n);commit();return}
  n[f]=v;render();if(final)commit({panel:false});else if(f==='t'){const h=$('.dzpanel:not([hidden]) h3');if(h)h.textContent=v}}
side_.addEventListener('input',e=>{if(e.target.tagName!=='SELECT')field(e,false)});
side_.addEventListener('change',e=>field(e,true));

/* ---------- design review ---------- */
const SRCS=['src_db','src_evt','src_z','src_crm','src_legacy','src_partner','p_cc'],USERS=['pe_bi','pe_ds','pe_biz','pe_share','pe_act','or_agents','pe_int'],
  MOVERS=['in_rep','in_batch','in_stream','in_udi','cf_conn','cf_flink','cf_tf','wx_spark','cf_dg'],CREDS=['in_rep','in_batch','in_stream','in_udi','in_remote','cf_conn','or_mcp','di_mcp','or_agents'],
  STORES=['wx_ice','wx_zones','wx_gold','wx_milvus','wx_obj','mdm_ent','wx_db2','wx_os'];
function review(){const ids=new Set(doc.nodes.filter(n=>n.cid).map(n=>n.cid)),has=(...a)=>a.some(x=>ids.has(x)),nodesOf=(...a)=>doc.nodes.filter(n=>a.includes(n.cid)).map(n=>n.id),F=[];
  const W=(l,t,d,fix,ids)=>F.push({l,t,d,fix:fix||[],ids:ids||[]});
  const seenNeed=new Set();doc.nodes.filter(n=>n.cid&&!isGroup(n)).forEach(n=>{if(seenNeed.has(n.cid))return;seenNeed.add(n.cid);const miss=depList(n.cid).filter(d=>d.lvl==='need'&&!d.on);
    if(miss.length){W('warn',n.t+' is missing what it needs',miss.map(d=>d.alts.map(c=>CAT[c].n).join(' or ')+': '+d.why.replace(/ Source: \S+/,'')).join(' '),miss.map(d=>d.alts[0]),[n.id]);F[F.length-1].for=n.id}});
  if(has('ai_serve','ai_reg','p_osai','or_agents')&&!has('gv_inv'))W('warn','Models without an AI inventory','Register each model and where it is used before agents or apps rely on it, then evaluate and monitor it.',['gv_inv','gv_eval'],nodesOf('ai_serve','ai_reg','m_3p','or_agents'));
  if(has(...SRCS)&&has(...USERS)&&!has('di_dpr'))W('warn','Data reaches people without protection rules','Mask and restrict sensitive fields where data is queried, so every engine, tool and agent applies the same rules.',['di_dpr'],nodesOf(...USERS));
  if(doc.run==='self'||doc.run==='country')doc.nodes.filter(n=>n.cid&&D.dep[n.cid]==='cloud'&&!n.alt).forEach(n=>{const A=D.alt[n.cid];
    F.push({l:'warn',t:n.t+' runs only in Confluent Cloud',d:A?`This design is ${RUNTXT[doc.run].toLowerCase()}. Use the self-managed route, ${A.name}, or record why a managed service is acceptable.`:'Record why a managed service is acceptable.',fix:[],ids:[n.id],swap:A?n.id:''})});
  doc.nodes.filter(n=>(n.shape==='cyl'||STORES.includes(n.cid))&&n.cid!=='cf_kafka').forEach(s=>{const w=new Set(doc.edges.filter(e=>e.b===s.id&&['s','m','h','plain'].includes(e.k)).map(e=>e.a));
    if(w.size>1)W('info','Two or more writers into '+s.t,'Agree which writer owns each table, or give each its own zone, so loads do not overwrite each other.',[],[s.id,...w])});
  if(has(...MOVERS)&&!has('di_lin'))W('info','No lineage','Data moves between systems. Add the lineage graph so people can trace where a number came from.',['di_lin'],nodesOf(...MOVERS));
  if(has(...CREDS)&&!has('b_vault'))W('info','No secrets manager','Pipelines, connectors and tools hold credentials. Keep them in HashiCorp Vault, short-lived where possible.',['b_vault'],nodesOf(...CREDS));
  if((doc.run==='self'||doc.run==='country')&&doc.nodes.filter(n=>n.cid).length>=5&&!has('p_infra','inf_ocp'))W('info','Where does it run?','Self-managed parts need a platform. Add Red Hat OpenShift and IBM Software Hub, or note where each part runs.',['inf_ocp','inf_hub']);
  const against=doc.edges.filter(e=>e.warn&&byId(e.a)&&byId(e.b));if(against.length)W('info',against.length===1?'One connection goes against guidance':against.length+' connections go against guidance',against.map(e=>byId(e.a).t+' to '+byId(e.b).t+': '+e.warn+(e.note?'. Reason: '+e.note:'. No reason recorded.')).join(' '),[],[...new Set(against.flatMap(e=>[e.a,e.b]))]);
  const wrong=doc.nodes.filter(n=>n.cid&&!isGroup(n)&&doc.nodes.some(g=>isGroup(g)&&g.cid&&!okIn(n,g)&&n.x+n.w/2>g.x&&n.x+n.w/2<g.x+g.w&&n.y+n.h/2>g.y&&n.y+n.h/2<g.y+g.h));
  if(wrong.length){W('info',wrong.length===1?wrong[0].t+' sits in a layer it does not belong to':wrong.length+' parts sit in layers they do not belong to','Each IBM part belongs to one product layer. Arrange moves it into its own layer, so the picture does not suggest the wrong product.',[],wrong.map(n=>n.id));F[F.length-1].arrange=1}
  const outside=doc.nodes.filter(n=>n.cid&&CAT[n.cid]&&CAT[n.cid].p&&!wrong.includes(n)&&(()=>{const own=doc.nodes.find(x=>isGroup(x)&&x.cid===CAT[n.cid].p);return own&&n.p!==own.id&&!ancestor(n,own)})());
  if(outside.length){W('info',outside.length===1?outside[0].t+' is outside its own layer':outside.length+' parts are outside their own layers','Their layer is on the canvas, but they are not inside it, so they do not move with it. Arrange puts them back.',[],outside.map(n=>n.id));F[F.length-1].arrange=1}
  const crossing=doc.edges.filter(e=>lastR[e.id]&&lastR[e.id].over&&lastR[e.id].over.length&&byId(e.a)&&byId(e.b));
  if(crossing.length){W('info',crossing.length===1?'A line passes over a part':crossing.length+' lines pass over parts',crossing.slice(0,4).map(e=>byId(e.a).t+' to '+byId(e.b).t+' passes over '+lastR[e.id].over.map(i=>(byId(i)||{}).t).join(' and ')).join('. ')+'. Each is drawn on top, so it does not look connected there. Drag the line, or Arrange, to give it a clear path.',[],[...new Set(crossing.flatMap(e=>[e.a,e.b,...lastR[e.id].over]))]);F[F.length-1].arrange=1}
  const lone=doc.nodes.filter(n=>!isGroup(n)&&!plainShape(n)&&!doc.edges.some(e=>e.a===n.id||e.b===n.id));
  if(lone.length&&doc.nodes.length>1)W('info',lone.length===1?lone[0].t+' is not connected':lone.length+' parts are not connected','Connect them, or add a note on why they stand alone.',[],lone.map(n=>n.id));
  const open=doc.nodes.filter(n=>n.cid&&(D.dec[n.cid]||[]).length&&!(D.dec[n.cid]||[]).some(x=>doc.dec[x.st]&&Object.keys(doc.dec[x.st]).length));
  if(open.length)W('info',open.length+' part'+(open.length===1?' has':'s have')+' open decision points','Select a part and use its Guide tab to record what you chose, now or later.',[],open.map(n=>n.id));
  const und=doc.nodes.filter(n=>!n.cid&&!plainShape(n)&&!isGroup(n)&&!(n.meta&&(n.meta.owner||n.meta.runs||n.meta.fresh))&&!n.note);
  if(und.length)W('info',und.length+' of your own part'+(und.length===1?' has':'s have')+' no decisions','Give each an owner, where it runs and how fresh its data must be, or link it to a catalogue part.',[],und.map(n=>n.id));
  return F}
function badge(){const F=review(),w=F.filter(f=>f.l==='warn').length,b=$('#dzbadge');b.textContent=w?String(w):F.length?String(F.length):'';b.classList.toggle('info',!w);
  b.setAttribute('aria-label',w?w+' to fix':F.length?F.length+' to check':'');if(tab==='review'&&!(document.activeElement||document.body).closest('#pan-review'))$('#pan-review').innerHTML=reviewHTML()}
function reviewHTML(){const F=review();if(!doc.nodes.length)return '<p class="k">Design review</p><h3>Nothing to review yet</h3><p>Add parts and the review checks them as you go.</p>';
  return `<p class="k">Design review</p><h3>${F.filter(f=>f.l==='warn').length} to fix, ${F.filter(f=>f.l==='info').length} to check</h3><p class="dzsm">Checks for common gaps. Each one goes into the decision record, so the room can accept it with a reason.</p>`
    +(F.length?`<ul class="dzfind">${F.map(f=>`<li class="${f.l}"><b>${esc(f.t)}</b>${esc(f.d)}<div class="row">${f.fix.filter(c=>!onCanvas(c)&&CAT[c]).map(c=>`<button type="button" class="btn sm" data-act="fix" data-cids="${c}"${f.for?` data-for="${f.for}"`:''}>Add ${esc(CAT[c].n)}</button>`).join('')}${f.swap?`<button type="button" class="btn sm" data-act="swapid" data-id="${f.swap}">Use the self-managed route</button>`:''}${f.arrange?'<button type="button" class="btn sm" data-act="arrange">Arrange the design</button>':''}${f.ids.length?`<button type="button" class="btn sm" data-act="show" data-ids="${f.ids.join(',')}">Show</button>`:''}</div></li>`).join('')}</ul>`:'<ul class="dzfind"><li class="ok"><b>No gaps found</b>The checks found nothing to fix. Review the decision points with the room before you export.</li></ul>')}

/* ---------- connection rules and routes ---------- */
const SRCS_=['src_db','src_evt','src_z','src_crm','src_legacy','src_partner','p_cc'],CONS_=['pe_bi','pe_ds','pe_biz','pe_share','pe_act','or_agents'],
  STORE_=['wx_ice','wx_zones','wx_gold','wx_obj','wx_db2','wx_os','wx_milvus','cf_kafka','wx_meta','mdm_ent','src_db','src_evt','src_z','src_crm','src_legacy','src_partner'],
  FILES_=['wx_ice','wx_zones','wx_gold','wx_obj'],INFRA_=['p_infra','inf_hub','inf_ocp','inf_cpu','inf_gpu','inf_sto','inf_net'];
function ancestor(g,n){let p=n.p,i=0;while(p&&i++<20){if(p===g.id)return true;const q=byId(p);p=q?q.p:null}return false}
function paths(ca,cb){if(!ca||!cb||ca===cb)return[];const all=D.conn.filter(c=>c[2]!=='plain'),out=[];
  /* follow the direction data flows; serving links work both ways, request and answer */
  for(const E of [all.filter(c=>c[2]!=='meta'&&c[2]!=='pol'),all]){const adj={};E.forEach(c=>{(adj[c[0]]=adj[c[0]]||[]).push(c[1]);if(c[2]==='v'||c[2]==='meta')(adj[c[1]]=adj[c[1]]||[]).push(c[0])});
    const find=ban=>{const prev={[ca]:null},q=[ca];while(q.length){const x=q.shift();if(x===cb)break;(adj[x]||[]).forEach(y=>{if(!(y in prev)&&!ban.has(y)&&!INFRA_.includes(y)){prev[y]=x;q.push(y)}})}
      if(!(cb in prev))return null;const p=[];let x=prev[cb];while(x&&x!==ca){p.unshift(x);x=prev[x]}return p};
    const p1=find(new Set());if(p1&&p1.length&&p1.length<=4){out.push(p1);const p2=find(new Set([p1[0]]));if(p2&&p2.length&&p2.length<=4&&p2.join()!==p1.join())out.push(p2)}
    if(out.length)break}return out}
function connRule(A,B){
  if(plainShape(A)||plainShape(B))return{lvl:'no',t:'Notes and text cannot be connected',d:'Connections join parts. If this note stands for a part, change its shape to a box in the Style tab, then connect it.'};
  if(ancestor(A,B)||ancestor(B,A)){const o=ancestor(A,B)?A:B,i=o===A?B:A;return{lvl:'no',t:i.t+' is already inside '+o.t,d:'Sitting inside a layer already shows that the part belongs to it. Connect it to parts in other layers instead.'}}
  const a=A.cid,b=B.cid;if(!a||!b)return null;
  if(doc.run==='self'||doc.run==='country'){const x=[A,B].find(n=>D.dep[n.cid]==='cloud'&&!n.alt);if(x){const al=D.alt[x.cid];return{lvl:'check',t:x.t+' runs only in Confluent Cloud',d:'This design is '+RUNTXT[doc.run].toLowerCase()+'. '+(al?'Use the self-managed route, '+al.name+', or record why a managed service is acceptable here.':'Record why a managed service is acceptable here.'),swap:al?x.id:''}}}
  if(curated(a,b))return null;
  const r=(lvl,t,d,f,g)=>({lvl,t,d,routes:paths(f||a,g||b)});
  if(b==='cf_tf')return r('no','Tableflow only reads Kafka topics','Tableflow turns Kafka topics into tables and has no other inputs, so '+A.t+' has to reach a topic first.');
  if(b==='cf_rtce')return r('no','The Real-Time Context Engine serves data from Kafka topics','It has no other inputs, so '+A.t+' has to reach a topic first, usually through Flink.');
  if(b==='cf_flink')return r('no','Flink reads Kafka topics','Flink processes streams from Kafka topics. Send '+A.t+'’s data to a topic first.');
  const one=(x,y,L1,L2)=>(L1.includes(x)&&L2.includes(y))||(L1.includes(y)&&L2.includes(x)),pick=L=>L.includes(a)?a:b,other=L=>L.includes(a)?b:a;
  if(one(a,b,SRCS_,CONS_))return r('avoid','Consumers should not read source systems directly','Dashboards, apps and agents that query production systems add load to them and skip the rules the platform applies. Land the data once, then serve it from the lakehouse or through governed tools.',pick(SRCS_),other(SRCS_));
  if((a==='or_agents'&&STORE_.includes(b))||(b==='or_agents'&&STORE_.includes(a)))return r('avoid','Agents call tools, not databases','Agents should never hold database credentials. They call MCP tools, or query through watsonx.data, so the same access rules apply as for a person in that role.',a==='or_agents'?b:a,'or_agents');
  if((a==='pe_share'||b==='pe_share'))return r('avoid','Partners and regulators get data products','Give outside parties a data product with an owner, a contract and access terms, never direct access to tables, engines or topics.',a==='pe_share'?b:a,'pe_share');
  if(one(a,b,['cf_kafka'],['pe_bi','pe_ds']))return r('avoid','BI tools do not read event logs','Land the topics as tables, with Tableflow or the Iceberg sink, then query them with SQL.','cf_kafka',other(['cf_kafka']));
  if(one(a,b,FILES_,['pe_bi','pe_ds','pe_biz']))return r('avoid','People reach tables through an engine','Dashboards and apps query Presto or Spark, which apply the protection rules. Reading table files directly skips them.',pick(FILES_),other(FILES_));
  if(one(a,b,['wx_presto','wx_spark','wx_db2'],['pe_biz']))return{lvl:'check',t:'Apps should not use the analytical engine for single records',d:'Analytical engines answer large queries well and single-record lookups badly. For lookups, use master entity APIs, OpenSearch, or live state from Kafka.',routes:[]};
  if(a==='di_dpr'||b==='di_dpr')return{lvl:'check',t:'Protection rules are enforced where data is queried',d:'watsonx.data intelligence defines the rules and watsonx.data enforces them when a query runs. Connect the rules to the query engine, usually Presto.',routes:[]};
  if(INFRA_.includes(a)!==INFRA_.includes(b))return{lvl:'check',t:'Infrastructure is where parts run, not a step in the flow',d:'Show it by placing the part above the platform layer, or connect it as "runs on" so it does not read as a data flow.',fix:{k:'plain',l:'runs on',from:INFRA_.includes(a)?B.id:A.id,to:INFRA_.includes(a)?A.id:B.id},routes:[]};
  return null}
function routeText(A,B,p){return [A.t,...p.map(c=>CAT[c].n),B.t].map(esc).join(' <span aria-hidden="true">&rarr;</span><span class="sr"> to </span> ')}
function useRoute(A,B,p){const chain=[A];p.forEach((c,i)=>{let n=onCanvas(c);if(!n){const t=(i+1)/(p.length+1),x=A.x+A.w/2+(B.x+B.w/2-A.x-A.w/2)*t,y=A.y+A.h/2+(B.y+B.h/2-A.y-A.h/2)*t;n=addCat(c,null,{select:false,near:[x,y]})}chain.push(n)});chain.push(B);
  for(let i=0;i<chain.length-1;i++)addEdge(chain[i].id,chain[i+1].id);sel=new Set(p.map(c=>onCanvas(c).id));selE=null;commit();hideCoach();msg('Connected through '+p.map(c=>CAT[c].n).join(', ')+'.')}
function tryConnect(a,b){const A=byId(a),B=byId(b);if(!A||!B||a===b){render();return}const ex=connected(a,b);if(ex){selE=ex.id;sel.clear();render();panel();msg('These two are already connected.');return}
  const R=connRule(A,B);if(R){render();connDialog(A,B,R);return}
  const r=refPair(a,b),e=addEdge(a,b);sel.clear();selE=e.id;commit();showTab('guide');
  if(r&&r.rev)coach(`<b>Drawn from ${esc(B.t)} to ${esc(A.t)}</b>, the direction the data flows. ${esc(r.t)}`);
  else if(r)coach(`<b>${esc(A.t)} to ${esc(B.t)}:</b> ${esc(r.t)} Change the label or the text in the Guide.`);
  else if(A.cid&&B.cid){const ps=paths(A.cid,B.cid);coach(`<b>Not a connection in the reference.</b> ${ps.length?'There, the data goes '+routeText(A,B,ps[0])+'. ':''}Say what flows in the Guide, so the arrow explains itself.`,ps.length?[['Use that route instead',()=>{dropEdge(e.id);useRoute(A,B,ps[0])},1],['Keep my connection',hideCoach]]:[])}
  else coach(`<b>Say what flows</b> from ${esc(A.t)} to ${esc(B.t)} in the Guide, and how fresh it must be, so the arrow explains itself.`)}
function connDialog(A,B,R){const rts=R.routes||[];
  let h=`<p class="dzlvl ${R.lvl}">${R.lvl==='no'?'This connection is not possible':R.lvl==='avoid'?'Not recommended':'Worth a second look'}</p><p>${esc(R.d)}</p>`;
  if(rts.length)h+='<h4>'+(rts.length>1?'Routes that work':'A route that works')+'</h4>'+rts.map((p,i)=>`<div class="dzroute"><p>${routeText(A,B,p)}</p><button class="btn sm pri" type="button" data-route="${i}">Use this route</button></div>`).join('');
  else if(R.lvl==='no')h+='<p class="dzsm">Remove one of the two parts, or connect them through parts the catalogue suggests in the Guide.</p>';
  if(R.lvl==='avoid')h+=`<details class="dzany"><summary>Connect anyway</summary><label class="dzf">Why this design needs it. The reason goes into the decision record.<textarea id="dzwhy" rows="3"></textarea></label><button class="btn sm" type="button" id="dzanyok">Connect with this reason</button></details>`;
  let extra='';if(R.fix)extra+='<button class="btn pri" type="button" id="dzfixc">Connect as "runs on"</button>';if(R.swap)extra+='<button class="btn pri" type="button" id="dzswapc">Use the self-managed route</button>';if(R.lvl==='check')extra+='<button class="btn" type="button" id="dzanyok">Connect anyway</button>';
  dialog(R.t,h,extra);const d=$('#dzdlg'),done=()=>{d.close()};
  $$('[data-route]',d).forEach(b=>b.onclick=()=>{done();useRoute(A,B,rts[+b.dataset.route])});
  const ok=$('#dzanyok');if(ok)ok.onclick=()=>{const w=$('#dzwhy'),why=w?w.value.trim():'';const e=addEdge(A.id,B.id,null,{warn:R.t,note:why});done();sel.clear();selE=e.id;commit();showTab('guide')};
  const fx=$('#dzfixc');if(fx)fx.onclick=()=>{const e=addEdge(R.fix.from,R.fix.to,R.fix.k,{l:R.fix.l});done();sel.clear();selE=e.id;commit();showTab('guide')};
  const sw=$('#dzswapc');if(sw)sw.onclick=()=>{const x=byId(R.swap);swap(x);done();commit();tryConnect(A.id,B.id)}}

/* ---------- dependencies, coach and the platform ---------- */
function depList(cid){return(D.deps[cid]||[]).map(d=>{const alts=d[0].split('|');return{alts,lvl:d[1],why:d[2],on:alts.map(onCanvas).find(Boolean)}})}
function addDep(n,cid){let m=onCanvas(cid);if(!m)m=addCat(cid,null,{select:false,near:[n.x+n.w+110,n.y+n.h/2]});if(m&&n.cid&&curated(n.cid,cid)&&!connected(n.id,m.id))addEdge(n.id,m.id);return m}
const linkSrc=t=>t.replace(/Source: (https:\/\/\S+)/,'<a href="$1" target="_blank" rel="noopener">Source</a>');
function depsHTML(n){const L=depList(n.cid);if(!L.length)return '';const miss=L.filter(d=>d.lvl==='need'&&!d.on);
  return '<h4>What it depends on</h4><ul class="dzdeps">'+L.map(d=>`<li class="${d.lvl}${d.on?' ok':''}"><span><b>${esc(d.alts.map(c=>CAT[c].n).join(' or '))}</b> <em>${d.lvl==='need'?'Needed':'Worth adding'}</em><small>${linkSrc(esc(d.why))}</small></span>${d.on?'<span class="dzok">On canvas</span>':'<span class="dzdb">'+d.alts.map(c=>`<button type="button" class="btn sm" data-act="dep" data-cid="${c}">Add${d.alts.length>1?' '+esc(CAT[c].n):''}</button>`).join('')+'</span>'}</li>`).join('')+'</ul>'
    +(miss.length>1?`<p><button type="button" class="btn sm" data-act="depall">Add the ${miss.length} needed parts</button></p>`:'')}
let coachAct=[];
function coach(html,acts){const c=$('#dzcoach');coachAct=acts||[];c.innerHTML=`<div class="dzc-b">${html}</div><div class="dzc-r">${coachAct.map((a,i)=>`<button type="button" class="btn sm${a[2]?' pri':''}" data-ci="${i}">${esc(a[0])}</button>`).join('')}</div><button type="button" class="dzc-x" aria-label="Close tip">&times;</button>`;c.hidden=false}
function hideCoach(){const c=$('#dzcoach');if(c){c.hidden=true;c.innerHTML=''}coachAct=[]}
$('#dzcoach').addEventListener('click',e=>{const x=e.target.closest('.dzc-x');if(x){hideCoach();return}const ci=e.target.closest('[data-ci]');if(ci){const f=coachAct[+ci.dataset.ci];if(f)f[1]();return}
  const ad=e.target.closest('[data-cadd]');if(ad){const n=byId(ad.dataset.for);if(n){addDep(n,ad.dataset.cadd);commit();afterAdd(n,true)}}});
const hasPlatform=()=>doc.nodes.some(x=>x.cid==='p_infra'||x.cid==='inf_ocp');
function infraHint(n){return(doc.run==='self'||doc.run==='country')&&n.cid&&D.dep[n.cid]&&!INFRA_.includes(n.cid)&&!hasPlatform()}
function afterAdd(n,again){if(!n||!byId(n.id)||!n.cid){hideCoach();return}const L=depList(n.cid).filter(d=>!d.on),inf=infraHint(n);
  if(!L.length&&!inf){if(again)coach(`<b>${esc(n.t)}</b> has what it needs. Connect it, then record its decisions in the Guide.`);else hideCoach();return}
  const chip=d=>`<button type="button" class="dzchip ${d.lvl}" data-cadd="${d.alts[0]}" data-for="${n.id}" title="${esc(d.why.replace(/ Source: \S+/,''))}">+ ${esc(d.alts.map(c=>CAT[c].n).join(' or '))}</button>`;
  const need=L.filter(d=>d.lvl==='need'),want=L.filter(d=>d.lvl==='want');
  let h=`<b>${esc(n.t)}</b>${again?'':' added.'} `+(need.length?`<span class="dzc-l">Needed with it</span> ${need.map(chip).join(' ')} `:'')+(want.length?`<span class="dzc-l">Worth adding</span> ${want.map(chip).join(' ')}`:'');
  if(inf)h+=`<p>Self-managed parts run on Red Hat OpenShift, with IBM Software Hub to install and upgrade them. Add the platform layer underneath?</p>`;
  const acts=[];if(need.length>1)acts.push(['Add all needed',()=>{need.forEach(d=>addDep(n,d.alts[0]));commit();afterAdd(n,true)},1]);if(inf)acts.push(['Add the platform layer',addPlatform,!acts.length]);
  acts.push(['Why? Open the Guide',()=>{sel=new Set([n.id]);selE=null;showTab('guide');render()}]);coach(h,acts)}
function addPlatform(){if(onCanvas('p_infra')){hideCoach();return}const P=CAT.p_infra,b=bbox(doc.nodes.filter(n=>!plainShape(n))),ox=b?b.x-P.x:0,oy=b?(b.y+b.h+80)-P.y:0;
  const g=mkCat(P);g.x+=ox;g.y+=oy;doc.nodes.unshift(g);D.cat.filter(c=>c.p==='p_infra').forEach(c=>{if(onCanvas(c.id))return;const k=mkCat(c);k.x+=ox;k.y+=oy;k.p=g.id;doc.nodes.push(k)});
  sel=new Set([g.id]);selE=null;hideCoach();pendingArrange=true;commit();if(!b)atBottom(g);else reveal(g);msg('Added the platform layer. Build the services above it.')}
function atBottom(g){const r=svg.getBoundingClientRect();if(!r.width)return;const k=Math.min(1,Math.max(.3,(r.width-60)/g.w));setView({k,x:(r.width-g.w*k)/2-g.x*k,y:r.height-70-(g.y+g.h)*k})}
function misplaced(ids){const bad=[];ids.forEach(id=>{const n=byId(id);if(!n||!n.cid||!CAT[n.cid])return;const cx=n.x+n.w/2,cy=n.y+n.h/2;
    const g=doc.nodes.filter(x=>isGroup(x)&&x.cid&&x.id!==n.id&&!ancestor(n,x)&&!okIn(n,x)&&cx>x.x&&cx<x.x+x.w&&cy>x.y&&cy<x.y+x.h).sort((p,q)=>p.w*p.h-q.w*q.h)[0];
    if(g){bad.push(['in',n,g]);return}const own=CAT[n.cid].p&&doc.nodes.find(x=>isGroup(x)&&x.cid===CAT[n.cid].p);if(own&&n.p!==own.id&&!ancestor(n,own))bad.push(['out',n,own])});
  if(!bad.length)return false;const [k,n,g]=bad[0],ln=CAT[n.cid].p?CAT[CAT[n.cid].p].n:'',own=CAT[n.cid].p&&onCanvas(CAT[n.cid].p),acts=[];
  if(own)acts.push(['Move it into '+own.t,()=>{const p=free(own.x+20,own.y+50,n.w,n.h,n);shiftTree(n,p[0]-n.x,p[1]-n.y);n.p=own.id;grow(own);commit();hideCoach()},1]);
  acts.push(['Arrange the design',arrangeNow,!own]);acts.push(['Leave it',hideCoach]);
  coach((k==='in'?`<b>${esc(n.t)} does not belong in ${esc(g.t)}.</b> ${ln?'It is part of '+esc(ln)+'. ':''}There, the picture suggests the wrong product, and it does not move with that layer.`
    :`<b>${esc(n.t)} is outside ${esc(g.t)}, its own layer.</b> It no longer moves with that layer, and the picture no longer shows it as part of that product.`)+' <b>Arrange</b> puts every part in its own layer and tidies the layout by the full architecture.',acts);return true}

function emptyCard(){const e=$('#dzempty'),r=doc.run||'any',key=r+(e.dataset.unsure||'');if(e.dataset.k===key)return;e.dataset.k=key;
  const alt='<p class="dzalt">Or click a part on the left, or use <b>Start from</b> for a path, the full reference or your whiteboard session.</p>';
  if(r==='any'&&!e.dataset.unsure){e.innerHTML=`<div class="dzstart"><p class="dzq">Where will this run?</p><p>The answer decides whether to start with the platform underneath.</p><div class="dzstartb">
    <button type="button" data-start="cloud">Managed cloud<small>IBM runs the platform</small></button><button type="button" data-start="self">Self-managed<small>your data centre or cloud account</small></button>
    <button type="button" data-start="country">In-country<small>data and operations stay in the country</small></button><button type="button" data-start="unsure">Not sure yet<small>decide later</small></button></div>${alt}</div>`;return}
  if(r==='self'||r==='country'){e.innerHTML=`<div class="dzstart"><p class="dzq">${r==='self'?'Self-managed':'In-country'}: start with the platform</p><p>Self-managed parts run on Red Hat OpenShift, with IBM Software Hub to install and upgrade the IBM services. Lay down the platform first, then build the services on top.${r==='country'?' Keep data, keys and operations in the country.':''}</p><div class="dzstartb one"><button type="button" class="pri" data-start="platform">Add the platform layer<small>OpenShift, Software Hub, compute, GPU, storage, network</small></button><button type="button" data-start="people">Work back from the users<small>add People and apps first</small></button></div>${alt}</div>`;return}
  e.innerHTML=`<div class="dzstart"><p class="dzq">${r==='cloud'?'Managed cloud: IBM runs the platform':'Start with the people who use the data'}</p><p>${r==='cloud'?'Decide the region for each service and how data reaches it from your sources. ':''}Work back from the people and systems that use the data, as on the whiteboard: who decides what, and how fresh the data must be.</p><div class="dzstartb one"><button type="button" class="pri" data-start="people">Add People and apps<small>then pick who uses the data</small></button></div>${alt}</div>`}
$('#dzempty').addEventListener('click',e=>{const b=e.target.closest('[data-start]');if(!b)return;const v=b.dataset.start,box=$('#dzempty');
  if(v==='platform'){addPlatform();return}if(v==='people'){const n=addCat('p_people');commit();showTab('guide');if(n){fit()}return}
  if(v==='unsure'){box.dataset.unsure='1';box.dataset.k='';render();return}doc.run=v;$('#dzrun').value=v;if(window.RUN)RUN.set(v);box.dataset.k='';commit()});
/* ---------- arrange: reference placement from the full architecture ---------- */
let pendingArrange=false;
function shiftTree(n,dx,dy){if(!dx&&!dy)return;n.x+=dx;n.y+=dy;desc(n.id).forEach(i=>{const k=byId(i);if(k){k.x+=dx;k.y+=dy}})}
const kidsOf=id=>doc.nodes.filter(n=>n.p===id);
function compact(items,ax,G){if(items.length<2)return;const s=ax==='x'?'w':'h',iv=items.map(n=>[n[ax],n[ax]+n[s]]).sort((p,q)=>p[0]-q[0]),gaps=[];let end=iv[0][1];
  for(let i=1;i<iv.length;i++){if(iv[i][0]>end+G)gaps.push([end,iv[i][0]]);end=Math.max(end,iv[i][1])}if(!gaps.length)return;
  items.forEach(n=>{let d=0;gaps.forEach(g=>{if(n[ax]>=g[1])d+=g[1]-g[0]-G});if(d)shiftTree(n,ax==='x'?-d:0,ax==='y'?-d:0)})}
function unclash(items,gap){for(let pass=0;pass<6;pass++){let moved=false;items.sort((p,q)=>p.x-q.x||p.y-q.y);
  for(let i=0;i<items.length;i++)for(let j=i+1;j<items.length;j++){const A=items[i],B=items[j];if(A.x<B.x+B.w&&B.x<A.x+A.w&&A.y<B.y+B.h&&B.y<A.y+A.h){shiftTree(B,A.x+A.w+gap-B.x,0);moved=true}}if(!moved)break}}
function flow(items,x0,y0,maxW){let x=x0,y=y0,rh=0;items.forEach(n=>{if(x>x0&&x+n.w>x0+maxW){x=x0;y+=rh+SPC().flow[1];rh=0}shiftTree(n,x-n.x,y-n.y);x+=n.w+SPC().flow[0];rh=Math.max(rh,n.h)})}
const share=(A,B,ax)=>ax==='x'?(A.y<B.y+B.h&&B.y<A.y+A.h):(A.x<B.x+B.w&&B.x<A.x+A.w);
/* push apart: parts that share a row keep at least MIN between them; everything beyond moves with them, so rows and columns stay aligned */
function spread(items,ax,MIN){const s=ax==='x'?'w':'h';for(let pass=0;pass<80;pass++){let hit=null;const L=items.slice().sort((p,q)=>p[ax]-q[ax]);
  for(let i=0;i<L.length&&!hit;i++)for(let j=i+1;j<L.length;j++){const A=L[i],B=L[j];if(!share(A,B,ax))continue;const g=B[ax]-(A[ax]+A[s]);if(g<MIN-.5){hit=[A,B,MIN-g];break}}
  if(!hit)return;const [A,B,d]=hit;items.forEach(n=>{if(n!==A&&n[ax]>=B[ax]-.5)shiftTree(n,ax==='x'?d:0,ax==='y'?d:0)})}}
/* pull together: gaps wider than MAX close as far as the MIN gap to every other part allows */
function tighten(items,ax,MIN,MAX){const s=ax==='x'?'w':'h';for(let pass=0;pass<80;pass++){let done=false;const L=items.slice().sort((p,q)=>p[ax]-q[ax]);
  for(let i=0;i<L.length&&!done;i++)for(let j=i+1;j<L.length&&!done;j++){const A=L[i],B=L[j];if(!share(A,B,ax))continue;const g=B[ax]-(A[ax]+A[s]);if(g<=MAX+.5)continue;
    const S=items.filter(n=>n!==A&&n[ax]>=B[ax]-.5),R=items.filter(n=>!S.includes(n));let m=g-MAX;R.forEach(P=>S.forEach(Q=>{if(share(P,Q,ax))m=Math.min(m,Q[ax]-(P[ax]+P[s])-MIN)}));
    if(m>1){S.forEach(n=>shiftTree(n,ax==='x'?-m:0,ax==='y'?-m:0));done=true}}if(!done)return}}
function space(items,mx,my,Mx,My){if(items.length<2)return;unclash(items,mx);for(let k=0;k<2;k++){spread(items,'x',mx);spread(items,'y',my)}tighten(items,'x',mx,Mx);tighten(items,'y',my,My);compact(items,'x',Mx);compact(items,'y',My);spread(items,'x',mx);spread(items,'y',my)}
function spot(x,y,n,obs){const hit=(x,y)=>obs.some(o=>o!==n&&x<o.x+o.w+SPC().spot[0]&&x+n.w+SPC().spot[0]>o.x&&y<o.y+o.h+SPC().spot[1]&&y+n.h+SPC().spot[1]>o.y);x=Math.round(x/10)*10;y=Math.round(y/10)*10;if(!hit(x,y))return[x,y];
  const sx=Math.max(n.w,120)+30,sy=Math.max(n.h,50)+30;for(let r=1;r<14;r++)for(let i=-r;i<=r;i++)for(const [a,b] of [[r,i],[i,r],[-r,i],[i,-r]]){const nx=Math.round((x+a*sx)/10)*10,ny=Math.round((y+b*sy)/10)*10;if(!hit(nx,ny))return[nx,ny]}return[x,y]}
function topOf(n){let x=n,i=0;while(x&&x.p&&i++<20){const q=byId(x.p);if(!q)break;x=q}return x}
function layered(items){const ids=new Set(items.map(n=>n.id)),E=[];doc.edges.forEach(e=>{const a=topOf(byId(e.a)),b=topOf(byId(e.b));if(a&&b&&a!==b&&ids.has(a.id)&&ids.has(b.id))E.push([a.id,b.id])});
  const rank={};items.forEach(n=>rank[n.id]=0);for(let i=0;i<items.length;i++){let ch=false;E.forEach(([a,b])=>{if(rank[b]<rank[a]+1&&rank[a]+1<items.length){rank[b]=rank[a]+1;ch=true}});if(!ch)break}
  const linked=new Set(E.flat()),cols={};items.filter(n=>linked.has(n.id)).forEach(n=>(cols[rank[n.id]]=cols[rank[n.id]]||[]).push(n));
  const keys=Object.keys(cols).map(Number).sort((a,b)=>a-b),H={};let x=40,maxH=0;
  keys.forEach(k=>{const col=cols[k],bary=n=>{const ps=E.filter(e=>e[1]===n.id).map(e=>byId(e[0])).filter(p=>rank[p.id]<k);return ps.length?ps.reduce((s,p)=>s+p.y+p.h/2,0)/ps.length:n.y};
    col.sort((p,q)=>bary(p)-bary(q));let y=40;const w=Math.max(...col.map(n=>n.w));col.forEach(n=>{shiftTree(n,x+(w-n.w)/2-n.x,y-n.y);y+=n.h+56});H[k]=y-56;maxH=Math.max(maxH,H[k]);x+=w+110});
  keys.forEach(k=>cols[k].forEach(n=>shiftTree(n,0,(maxH-H[k])/2)));
  const rest=items.filter(n=>!linked.has(n.id));if(rest.length)flow(rest,40,maxH+80,Math.max(x-90,720))}
function arrangeDoc(){if(!doc.nodes.length)return 0;doc.edges.forEach(e=>{delete e.wp});const before=JSON.stringify(doc.nodes.map(n=>[n.x,n.y,n.w,n.h,n.p]));const catN=doc.nodes.filter(n=>n.cid&&CAT[n.cid]);
  /* each IBM part goes into its own layer when that layer is on the canvas, and never into another product's layer */
  catN.forEach(n=>{const lay=CAT[n.cid].p&&doc.nodes.find(g=>isGroup(g)&&g.cid===CAT[n.cid].p&&g.id!==n.id&&!ancestor(n,g));if(lay)n.p=lay.id;else if(n.p){const g=byId(n.p);if(!g||(g.cid&&!okIn(n,g)))n.p=null}});
  /* your own top-level parts follow what they connect to; notes keep their place next to the nearest part */
  const loose=doc.nodes.filter(n=>!n.p&&!n.cid),near=(n,L)=>L.slice().sort((p,q)=>Math.hypot(p.x+p.w/2-n.x-n.w/2,p.y+p.h/2-n.y-n.h/2)-Math.hypot(q.x+q.w/2-n.x-n.w/2,q.y+q.h/2-n.y-n.h/2))[0],anc={};
  const parts=catN.filter(c=>!isGroup(c));loose.forEach(n=>{const ids=new Set([n.id,...desc(n.id)]),nb=doc.edges.map(e=>ids.has(e.a)&&!ids.has(e.b)?e.b:ids.has(e.b)&&!ids.has(e.a)?e.a:null).filter(Boolean).map(byId).filter(x=>x&&x.cid);
    let a=nb[0]||(parts.length?near(n,parts):null),off=null;if(a&&plainShape(n)&&!nb.length)off=[n.x-a.x,n.y-a.y];anc[n.id]={a,off}});
  catN.forEach(n=>{const c=CAT[n.cid];n.x=c.x;n.y=c.y;n.w=isGroup(n)?c.w:fitW(n.t,n.s,c.w);n.h=c.h});
  doc.nodes.filter(isGroup).sort((a,b)=>depth(b)-depth(a)).forEach(g=>{const k=kidsOf(g.id);if(!k.length)return;
    if(g.cid){const cat=k.filter(n=>n.cid),own=k.filter(n=>!n.cid);space(cat,...SPC().inLayer);const b=cat.length?bbox(cat):{x:g.x+14,y:g.y+46,w:0,h:-24};flow(own,b.x,b.y+b.h+24,Math.max(b.w,420))}
    else{const L=k.slice().sort((p,q)=>p.cid&&q.cid?(CAT[p.cid].y-CAT[q.cid].y||CAT[p.cid].x-CAT[q.cid].x):(p.y-q.y||p.x-q.x));flow(L,g.x+14,g.y+46,Math.max(380,Math.min(760,Math.ceil(Math.sqrt(L.length))*200)))}
    fitG(g,bbox(k))});
  const topCat=doc.nodes.filter(n=>!n.p&&n.cid);
  if(topCat.length){space(topCat,...SPC().top);const placed=topCat.slice(),B=bbox(topCat);let cy=B.y;
    loose.forEach(n=>{const z=anc[n.id];let p;if(z&&z.a&&byId(z.a.id)){const a=z.a,t=topOf(a);p=z.off?[a.x+z.off[0],a.y+z.off[1]]:[t.x+t.w+SPC().near,a.y+a.h/2-n.h/2]}else{p=[B.x+B.w+100,cy];cy+=n.h+30}
      const q=spot(p[0],p[1],n,placed);shiftTree(n,q[0]-n.x,q[1]-n.y);placed.push(n)})}
  else layered(loose);
  const all=bbox(doc.nodes.filter(n=>!n.p));if(all){const dx=40-all.x,dy=50-all.y;doc.nodes.filter(n=>!n.p).forEach(n=>shiftTree(n,Math.round(dx),Math.round(dy)))}makeRoom();
  return before===JSON.stringify(doc.nodes.map(n=>[n.x,n.y,n.w,n.h,n.p]))?0:1}
function makeRoom(){for(let it=0;it<5;it++){routes(doc.nodes,doc.edges);const pr=lastPress.slice();if(!pr.length)break;
    ['x','y'].forEach(ax=>{const done=[];pr.filter(q=>q.ax===ax).sort((a,b)=>b.pos-a.pos).forEach(q=>{if(done.some(d=>Math.abs(d-q.pos)<16))return;done.push(q.pos);const need=Math.min(90,Math.max(12,Math.ceil(q.need/2)*2));
      doc.nodes.forEach(n=>{const a=ax==='x'?n.x:n.y,sz=ax==='x'?n.w:n.h;if(a>=q.pos){if(ax==='x')n.x+=need;else n.y+=need}else if(isGroup(n)&&a+sz>q.pos){if(ax==='x')n.w+=need;else n.h+=need}})})})}}
function refSpot(c){const on=doc.nodes.filter(n=>n.cid&&CAT[n.cid]&&n.cid!==c.id&&!isGroup(n));if(!on.length)return null;const d=n=>Math.hypot(CAT[n.cid].x-c.x,CAT[n.cid].y-c.y);
  const r=on.sort((p,q)=>d(p)-d(q))[0];return[r.x+(c.x-CAT[r.cid].x),r.y+(c.y-CAT[r.cid].y)]}
function arrangeNow(){if(!doc.nodes.length){msg('Nothing to arrange yet.');return}const ch=arrangeDoc();hideCoach();commit();fit();msg(ch?`Arranged by the full architecture with ${doc.spacing==='spacious'?'spacious':'standard'} spacing. Undo puts it back.`:'Already arranged.')}
function setAuto(v,why){doc.auto=!!v;const c=$('#dzauto');if(c)c.checked=doc.auto;if(v){arrangeNow()}else if(why)msg(why)}
function manualMove(){if(!doc.auto)return false;doc.auto=false;const c=$('#dzauto');if(c)c.checked=false;return true}

/* ---------- templates ---------- */
function needClosure(list){const set=new Set(list.filter(id=>CAT[id])),added=[];
  const size=c=>{const s=new Set([c]),q=[c];while(q.length){const x=q.pop();(D.deps[x]||[]).forEach(d=>{if(d[1]!=='need')return;const al=d[0].split('|');if(al.some(a=>s.has(a)||set.has(a)))return;s.add(al[0]);q.push(al[0])})}return s.size};
  let ch=true,g=0;while(ch&&g++<20){ch=false;[...set].forEach(id=>(D.deps[id]||[]).forEach(d=>{if(d[1]!=='need')return;const al=d[0].split('|');if(al.some(a=>set.has(a)))return;const best=al.slice().sort((a,b)=>size(a)-size(b))[0];set.add(best);added.push(best);ch=true}))}
  return{list:[...set],added}}
function fromCids(list,o){o=o||{};const d=blank(),keep=doc;doc=d;const set=new Set(list.filter(id=>CAT[id]));[...set].forEach(id=>{let p=CAT[id].p;while(p&&CAT[p]){set.add(p);p=CAT[p].p}});
  const map={};D.cat.filter(c=>set.has(c.id)).sort((a,b)=>(a.shape==='group'?0:1)-(b.shape==='group'?0:1)).forEach(c=>{const n=mkCat(c);map[c.id]=n;d.nodes.push(n)});
  Object.values(map).forEach(n=>{const p=CAT[n.cid].p;n.p=p&&map[p]?map[p].id:null});
  const full=id=>D.cat.filter(c=>c.p===id).every(c=>set.has(c.id));
  d.nodes.filter(isGroup).sort((a,b)=>depth(b)-depth(a)).forEach(g=>{const k=d.nodes.filter(n=>n.p===g.id);if(k.length&&!full(g.cid))fitG(g,bbox(k))});
  D.conn.forEach(p=>{if(map[p[0]]&&map[p[1]])d.edges.push({id:eid(),a:map[p[0]].id,b:map[p[1]].id,k:p[2],l:p[3],ref:p[4],dir:'one',note:''})});
  doc=keep;return{d,map}}
function tplMenu(){let wb=null;try{wb=JSON.parse(localStorage.getItem('wbRecord'))}catch(e){}const hasWb=wb&&wb.d&&Object.values(wb.d).some(r=>r.sel&&Object.keys(r.sel).length);
  return `<p class="mh">Start from</p><button type="button" data-tpl="blank">Blank page<small>Add parts and shapes one by one</small></button>`
    +`<button type="button" data-tpl="wb"${hasWb?'':' disabled aria-disabled="true"'}>Your whiteboard session<small>${hasWb?'Parts and decisions you recorded'+(wb.t?' for '+esc(wb.t):''):'Record decisions on the whiteboarding page first'}</small></button>`
    +`<p class="mh">The four paths</p>`+D.journeys.map(j=>`<button type="button" data-tpl="${j.id}">${esc(j.name)}<small>${esc(j.fits)}</small></button>`).join('')
    +`<p class="mh">Self-managed</p><button type="button" data-tpl="platform">The platform first<small>Red Hat OpenShift and IBM Software Hub, then build on top</small></button>`
    +`<p class="mh">Everything</p><button type="button" data-tpl="full">Full reference architecture<small>All ${D.cat.length} parts and their connections</small></button>`}
function fromWb(){let r=null;try{r=JSON.parse(localStorage.getItem('wbRecord'))}catch(e){}if(!r||!r.d)return null;const ids={},dec={},sn={};
  Object.keys(r.d).forEach(st=>{const x=r.d[st]||{},s=x.sel||{};if(x.n)sn[st]=x.n;Object.keys(s).forEach(o=>{dec[st]=dec[st]||{};dec[st][o]=s[o];((D.dmap[st]||{})[o]||[]).forEach(id=>{if(CAT[id]&&ids[id]!=='now')ids[id]=s[o]})})});
  const res=fromCids(Object.keys(ids));res.d.nodes.forEach(n=>{if(ids[n.cid]==='later')n.st='later'});
  /* a layer is "later" only when every part in it is */
  res.d.nodes.filter(isGroup).forEach(g=>{const k=res.d.nodes.filter(n=>n.p===g.id);g.st=k.length&&k.every(n=>n.st==='later')?'later':'now'});
  res.d.dec=dec;res.d.sn=sn;res.d.title=r.t||'From the whiteboard session';return res.d}
function applyTpl(t){let d,extra='';if(t==='blank')d=blank();else if(t==='full')d=fromCids(D.cat.map(c=>c.id)).d;else if(t==='wb')d=fromWb();else if(D.lit[t]){const c=needClosure(D.lit[t]);d=fromCids(c.list).d;if(c.added.length)extra=' Added what its parts need: '+c.added.map(x=>CAT[x].n).join(', ')+'.'}
  else if(t==='platform')d=fromCids(D.cat.filter(c=>c.p==='p_infra').map(c=>c.id)).d;
  if(!d)return;d.auto=true;d._arr=t!=='blank';d.spacing=doc.spacing;if(t!=='blank'&&t!=='wb'){const j=D.journeys.find(x=>x.id===t);d.title=j?j.name:t==='platform'?'Platform first':'Full reference architecture'}d.run=t==='platform'&&doc.run!=='country'?'self':doc.run;
  replaceDoc(d,(doc.nodes.length?'Started a new design. Undo brings back the previous one.':'')+extra)}
