/* shared connection router: used by the designer and by the detailed lines on the full architecture page.
   RO holds the options a page sets: spacing (standard, spacious or tight) and nolabels. */
let RO={spacing:'standard',nolabels:false};
const isGroup=n=>n&&n.shape==='group';
/* ---------- text layout ---------- */
const CW={11:5.9,12:6.4,13:6.9,14:7.4,15:7.9};
function lines(txt,maxW,size,bold,max){const cw=(CW[size]||size*.53)*(bold?1.07:1),mc=Math.max(3,Math.floor(maxW/cw)),out=[];
  String(txt||'').split('\n').forEach(par=>{let ln='';par.split(/\s+/).filter(Boolean).forEach(w=>{while(w.length>mc){if(ln){out.push(ln);ln=''}out.push(w.slice(0,mc-1)+'-');w=w.slice(mc-1)}
    if(!ln)ln=w;else if((ln+' '+w).length<=mc)ln+=' '+w;else{out.push(ln);ln=w}});out.push(ln)});
  while(out.length>1&&!out[out.length-1])out.pop();
  if(max&&out.length>max){const k=out.slice(0,max);let l=k[max-1];if(l.length>mc-1)l=l.slice(0,mc-1);k[max-1]=l.replace(/[\s,.;:]+$/,'')+'…';return k}return out}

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
const SPC=()=>SPACE[RO.spacing]||SPACE.standard;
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
    if(c>bound)return c;for(const r of soft)if(segHits(x1,y1,x2,y2,r))c+=RO.title||2500;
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
  /* a line leaves its source outward and enters its target inward, never running through either part */
  const da=DIR[a[2]],db=DIR[b[2]],out=(p,q,d)=>Math.sign(q[0]-p[0])===d[0]&&Math.sign(q[1]-p[1])===d[1];
  let best=null,bc=1e18;const tryP=c=>{const p=simplify([[a[0],a[1]],...c,[b[0],b[1]]]),n=p.length;if(n<2||!out(p[0],p[1],da)||!out(p[n-1],p[n-2],db))return;const k=lineCost(p,obs,soft,used,A,B,bc);if(k<bc){bc=k;best=p}};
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
function nudge(R,nodes,edges){const press=[];const NM={},EM={};nodes.forEach(n=>NM[n.id]=n);edges.forEach(e=>EM[e.id]=e);const m=Math.round(LANE*.45),walls=nodes.filter(n=>!isGroup(n)).map(n=>({x:n.x-INF+3,y:n.y-INF+3,w:n.w+2*INF-6,h:n.h+2*INF-6})).concat(...nodes.filter(isGroup).map(g=>[{x:g.x,y:g.y-m,w:g.w,h:2*m},{x:g.x,y:g.y+g.h-m,w:g.w,h:2*m},{x:g.x-m,y:g.y,w:2*m,h:g.h},{x:g.x+g.w-m,y:g.y,w:2*m,h:g.h},{x:g.x,y:g.y,w:Math.min(g.w,Math.max(String(g.t||'').length*8.2,String(g.s||'').length*6.1)+24),h:Math.min((RO.titleH||44)+6,g.h)}])),hand=new Set(edges.filter(e=>e.wp&&e.wp.length).map(e=>e.id)),ids=Object.keys(R);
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
      const n=C.length,mean=C.reduce((a,s)=>a+s.pos,0)/n;let sep=LANE,x,ok=false;
      for(let tries=0;tries<6;tries++){x=C.map((s,i)=>s.fixed?s.pos:mean+(i-(n-1)/2)*sep);
        for(let it=0;it<40;it++){let moved=false;C.forEach((s,i)=>{if(!s.fixed){const c=Math.min(s.R,Math.max(s.L,x[i]));if(c!==x[i]){x[i]=c;moved=true}}});
          for(let i=1;i<n;i++)if(x[i]<x[i-1]+sep-.01){if(!C[i].fixed&&x[i-1]+sep<=C[i].R+.01)x[i]=x[i-1]+sep;else if(!C[i-1].fixed)x[i-1]=x[i]-sep;moved=true}
          for(let i=n-2;i>=0;i--)if(x[i]>x[i+1]-sep+.01){if(!C[i].fixed&&x[i+1]-sep>=C[i].L-.01)x[i]=x[i+1]-sep;else if(!C[i+1].fixed)x[i+1]=x[i]+sep;moved=true}
          if(!moved)break}
        ok=C.every((s,i)=>s.fixed||(x[i]>=s.L-.5&&x[i]<=s.R+.5))&&x.every((v,i)=>i===0||v>=x[i-1]+sep-.5);if(ok)break;sep=Math.max(6,sep*.72)}
      /* a stretch too narrow for every line: keep the routed positions when they were further apart than the squeezed ones */
      if(!ok){const gap=a=>{const b=a.slice().sort((p,q)=>p-q);let m=1e9;for(let i=1;i<b.length;i++)m=Math.min(m,b[i]-b[i-1]);return m},orig=C.map(s=>s.pos);if(gap(orig)>gap(x.map((v,i)=>Math.min(C[i].R,Math.max(C[i].L,v)))))x=orig}
      C.forEach((s,i)=>{if(s.fixed)return;const v=Math.round(Math.min(s.R,Math.max(s.L,x[i]))*2)/2;s.p[s.i][k]=v;s.p[s.i+1][k]=v;s.pos=v});
      if(round===ROUNDS-1&&sep<LANE-.5){const mv=C.filter(s=>!s.fixed);if(mv.length)press.push({ax,pos:mean,need:(LANE-sep)*(n-1)+6})}})}
  lastPress=press;
  ids.forEach(id=>{const r=R[id];r.pts=simplify(r.pts);r.d=rounded(r.pts)})}

let routeKey='',routeCache=null;
function routes(nodes,edges,fast){const M={};nodes.forEach(n=>M[n.id]=n);
  const key=fast?'':JSON.stringify([nodes.map(n=>[n.id,n.x,n.y,n.w,n.h,n.shape,n.p]),edges.map(e=>[e.id,e.a,e.b,e.wp||0,e.l||'']),!!RO.nolabels,RO.spacing||'']);setSpacing();if(!fast&&key===routeKey&&routeCache)return routeCache;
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
    soft=nodes.filter(isGroup).map(g=>({x:g.x,y:g.y,w:Math.min(g.w,Math.max(String(g.t||'').length*8.2,String(g.s||'').length*6.1)+24),h:Math.min(RO.titleH||44,g.h)}));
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
      pts=r.p||(()=>{const a=P[id+':0'],b=P[id+':1'],[a1,b1]=stubs(a,b);return simplify(a[2]==='l'||a[2]==='r'?[[a[0],a[1]],a1,[(a1[0]+b1[0])/2,a1[1]],[(a1[0]+b1[0])/2,b1[1]],b1,[b[0],b[1]]]:[[a[0],a[1]],a1,[a1[0],(a1[1]+b1[1])/2],[b1[0],(a1[1]+b1[1])/2],b1,[b[0],b[1]]])})()}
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
  if(!fast&&!RO.nolabels){const parts=nodes.filter(n=>!isGroup(n)).map(n=>({x:n.x-4,y:n.y-4,w:n.w+8,h:n.h+8})),placed=[],ov=(a,b)=>Math.max(0,Math.min(a.x+a.w,b.x+b.w)-Math.max(a.x,b.x))*Math.max(0,Math.min(a.y+a.h,b.y+b.h)-Math.max(a.y,b.y));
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
/* open up: where lines are squeezed below a lane apart, insert room across the whole drawing and route again */
function openUp(nodes,edges,iters){for(let it=0;it<(iters||5);it++){routes(nodes,edges);const pr=lastPress.slice();if(!pr.length)break;
    ['x','y'].forEach(ax=>{const done=[];pr.filter(q=>q.ax===ax).sort((a,b)=>b.pos-a.pos).forEach(q=>{if(done.some(d=>Math.abs(d-q.pos)<16))return;done.push(q.pos);const need=Math.min(90,Math.max(12,Math.ceil(q.need/2)*2));
      nodes.forEach(n=>{const a=ax==='x'?n.x:n.y,sz=ax==='x'?n.w:n.h;if(a>=q.pos){if(ax==='x')n.x+=need;else n.y+=need}else if(isGroup(n)&&a+sz>q.pos){if(ax==='x')n.w+=need;else n.h+=need}})})})}}
