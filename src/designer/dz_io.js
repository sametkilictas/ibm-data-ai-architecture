/* ---------- file names and saving ---------- */
const slug=()=>(doc.title||'data-ai-architecture').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'').slice(0,60)||'design';
const today=()=>new Date().toISOString().slice(0,10);
function download(name,data,mime){
  if(typeof window.__viewerSave==='function'){return Promise.resolve(window.__viewerSave(name,data)).then(()=>msg('Saved '+name+'.')).catch(err=>{const c=err&&err.code;
    msg(c==='declined'?'Save cancelled.':c==='rate_limited'?'A save is already waiting for your answer.':c==='rejected_extension'?'This viewer cannot save that file type. Try the .drawio.svg file.':'Saving is not available here.')})}
  const blob=data instanceof Blob?data:new Blob([data],{type:mime||'application/octet-stream'}),u=URL.createObjectURL(blob),a=document.createElement('a');
  a.href=u;a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),4000);msg('Saved '+name+'.');return Promise.resolve()}
const xesc=s=>String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/\n/g,'&#10;');

/* ---------- picture ---------- */
function legendUsed(){return Object.keys(EK).filter(k=>doc.edges.some(e=>e.k===k))}
function pictureSVG(withFile){const P=pal(false),b=bbox(doc.nodes)||{x:0,y:0,w:400,h:200},pad=30,top=64,used=legendUsed();
  const legH=used.length?34:0,W=Math.max(b.w+pad*2,620),H=b.h+pad*2+top+legH+22,ox=pad-b.x+(W-b.w-pad*2)/2,oy=top+pad-b.y;
  const o=ordered(),R=routes(doc.nodes,doc.edges);
  let body=o.gs.map(n=>nodeSVG(n,P,false)).join('')+doc.edges.map(e=>edgeSVG(e,R[e.id],P,false,'pm-')).join('')+o.ns.map(n=>nodeSVG(n,P,false)).join('')+doc.edges.map(e=>overSVG(e,R[e.id],P,'pm-')).join('');
  let leg='',lx=pad;used.forEach(k=>{const w=EK[k][0].length*6.4+44;leg+=`<line x1="${lx}" y1="${H-legH-10}" x2="${lx+26}" y2="${H-legH-10}" stroke="${EK[k][1]}" stroke-width="3"${EK[k][3]?` stroke-dasharray="${EK[k][3]}"`:''}/><text x="${lx+32}" y="${H-legH-6}" font-size="12" fill="#525252">${esc(EK[k][0])}</text>`;lx+=w});
  const run=doc.run&&doc.run!=='any'?' · Where it runs: '+RUNTXT[doc.run]:'';
  const content=withFile?` content="${xesc(drawioXML())}"`:'';
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${Math.round(W)}" height="${Math.round(H)}" viewBox="0 0 ${Math.round(W)} ${Math.round(H)}" font-family="IBM Plex Sans, Helvetica Neue, Arial, sans-serif"${content}>`
    +`<defs>${markers(P,'pm-')}</defs><rect width="100%" height="100%" fill="#ffffff"/>`
    +`<text x="${pad}" y="34" font-size="22" font-weight="300" fill="#161616">${esc(doc.title||'Data and AI architecture')}</text><text x="${pad}" y="54" font-size="12" fill="#525252">${esc(today()+run+' · Not an official IBM publication')}</text>`
    +`<g transform="translate(${ox.toFixed(1)} ${oy.toFixed(1)})">${body}</g>${leg}</svg>`}
function png(){return new Promise((res,rej)=>{const s=pictureSVG(false),m=s.match(/width="(\d+)" height="(\d+)"/),w=+m[1],h=+m[2],k=Math.min(2,8000/Math.max(w,h)),img=new Image();
  img.onload=()=>{const c=document.createElement('canvas');c.width=Math.round(w*k);c.height=Math.round(h*k);const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,c.width,c.height);x.drawImage(img,0,0,c.width,c.height);c.toBlob(b=>b?res(b):rej(new Error('png')),'image/png')};
  img.onerror=rej;img.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(s)})}

/* ---------- draw.io ---------- */
function styleOf(n){const c=COLS[n.col]||COLS.gray,base=`whiteSpace=wrap;html=1;fontFamily=IBM Plex Sans;strokeColor=${c[0]};fillColor=${c[1]};fontColor=#161616;`+(n.st==='later'?'dashed=1;dashPattern=6 4;':'');
  switch(n.shape){case 'group':return base+'rounded=0;container=1;collapsible=0;recursiveResize=0;verticalAlign=top;align=left;spacingLeft=10;spacingTop=2;fontSize=14;strokeWidth=2;';
    case 'cyl':return base+'shape=cylinder3;boundedLbl=1;backgroundOutline=1;size=8;fontSize=13;strokeWidth=1.5;';
    case 'ellipse':return base+'ellipse;fontSize=13;strokeWidth=1.5;';case 'diamond':return base+'rhombus;fontSize=13;strokeWidth=1.5;';
    case 'note':return base+'shape=note;size=14;align=left;verticalAlign=top;spacing=8;fontSize=13;';
    case 'text':return 'text;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;fontSize=15;fontFamily=IBM Plex Sans;fontColor=#161616;strokeColor=none;fillColor=none;';
    default:return base+'rounded=1;arcSize=8;fontSize=13;strokeWidth=1.5;'}}
function labelOf(n){if(plainShape(n))return esc(n.t).replace(/\n/g,'<br>');const s=n.s?`<br><span style="font-size:11px;color:#525252;font-weight:normal">${esc(n.s)}</span>`:'';return `<b>${esc(n.t)}</b>${s}`}
function drawioXML(){const R=routes(doc.nodes,doc.edges),M={};doc.nodes.forEach(n=>M[n.id]=n);const o=ordered(),cells=[];
  const meta={v:1,site:SITEV,title:doc.title,run:doc.run,dec:doc.dec,sn:doc.sn,note:doc.note,spacing:doc.spacing||'standard'};
  cells.push(`<UserObject label="" id="0" dzdesign="${xesc(JSON.stringify(meta))}"><mxCell/></UserObject>`,'<mxCell id="1" parent="0"/>');
  const rel=n=>{const p=n.p&&M[n.p];return p?[n.x-p.x,n.y-p.y,'n_'+p.id]:[n.x,n.y,'1']};
  [...o.gs,...o.ns].forEach(n=>{const [x,y,par]=rel(n),c=n.cid&&CAT[n.cid],m=n.meta||{};
    const attrs=[['label',labelOf(n)],['id','n_'+n.id],['dz_cid',n.cid||''],['dz_note',n.note||''],['dz_status',n.st||'now'],['dz_alt',n.alt?'1':''],['dz_owner',m.owner||''],['dz_runs',m.runs||''],['dz_fresh',m.fresh||''],
      ['tooltip',n.note||(c?c.d:'')],['link',c&&c.u&&/^https:/.test(c.u)?c.u:'']].filter(a=>a[1]!==''||a[0]==='label');
    cells.push(`<UserObject ${attrs.map(a=>`${a[0]}="${xesc(a[1])}"`).join(' ')}><mxCell style="${xesc(styleOf(n))}" vertex="1" parent="${par}"><mxGeometry x="${Math.round(x)}" y="${Math.round(y)}" width="${Math.round(n.w)}" height="${Math.round(n.h)}" as="geometry"/></mxCell></UserObject>`)});
  doc.edges.forEach(e=>{const r=R[e.id],A=M[e.a],B=M[e.b];if(!A||!B)return;const k=EK[e.k]||EK.plain,dir=e.dir||'one';
    let st=`edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;fontFamily=IBM Plex Sans;fontSize=11;fontColor=#525252;labelBackgroundColor=#ffffff;strokeColor=${k[1]};strokeWidth=2;endArrow=${dir==='none'?'none':'block'};endFill=1;startArrow=${dir==='both'?'block':'none'};startFill=1;`;
    if(k[3])st+=`dashed=1;dashPattern=${k[3]};`;
    if(r){st+=`exitX=${((r.a[0]-A.x)/A.w).toFixed(3)};exitY=${((r.a[1]-A.y)/A.h).toFixed(3)};exitDx=0;exitDy=0;exitPerimeter=0;entryX=${((r.b[0]-B.x)/B.w).toFixed(3)};entryY=${((r.b[1]-B.y)/B.h).toFixed(3)};entryDx=0;entryDy=0;entryPerimeter=0;`}
    const attrs=[['label',esc(doc.nolabels?'':e.l||'')],['id','e_'+e.id],['dz_kind',e.k],['dz_label',e.l||''],['dz_what',e.w||''],['dz_warn',e.warn||''],['dz_line',e.wp?'hand':''],['dz_note',e.note||''],['tooltip',[k[0]+(e.l?', '+e.l:''),whatOf(e),e.note].filter(Boolean).join('. ')]].filter(a=>a[1]!==''||a[0]==='label');
    cells.push(`<UserObject ${attrs.map(a=>`${a[0]}="${xesc(a[1])}"`).join(' ')}><mxCell style="${xesc(st)}" edge="1" parent="1" source="n_${A.id}" target="n_${B.id}"><mxGeometry relative="1" as="geometry">${r&&r.pts.length>2?'<Array as="points">'+r.pts.slice(1,-1).map(p=>`<mxPoint x="${Math.round(p[0])}" y="${Math.round(p[1])}"/>`).join('')+'</Array>':''}</mxGeometry></mxCell></UserObject>`)});
  return `<mxfile host="Data and AI architecture designer" type="device"><diagram id="dz-${today()}" name="${xesc(doc.title||'Architecture')}"><mxGraphModel dx="1400" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="0" pageScale="1" math="0" shadow="0"><root>${cells.join('')}</root></mxGraphModel></diagram></mxfile>`}

/* ---------- decision record ---------- */
function where(n){if(!n.cid||!D.dep[n.cid])return '';if(D.dep[n.cid]==='cloud')return n.alt?'self-managed route in place of a cloud-only service':'cloud only';if(D.dep[n.cid]==='self')return 'self-managed software';return 'SaaS or self-managed'}
function record(){const L=[],parts=doc.nodes.filter(n=>!plainShape(n)),F=review(),link=lastShare;
  L.push('# '+(doc.title||'Data and AI architecture design'),'',`Decision record, ${today()}.`+(doc.run&&doc.run!=='any'?` Where it runs: ${RUNTXT[doc.run]}.`:''),'',
    `Made with the data and AI architecture designer${SITEV?', version '+SITEV:''}. Not an official IBM publication. Deployment facts checked ${D.checked||''}.`.replace(' checked .','.'),'');
  {const C=window.CTRY,loc=C&&C.match&&C.code!=='global';if(doc.sess)L.push(`From the whiteboard session${doc.sess.date?' of '+doc.sess.date:''}${D.indn[doc.sess.ind]?', '+D.indn[doc.sess.ind].toLowerCase()+' reading':''}${D.ucn[doc.sess.uc]?', use case: '+D.ucn[doc.sess.uc]:''}.`,'');
    if(loc)L.push(`Location for rules: ${C.label}. Rule summaries guide architecture decisions and are not legal advice.`,'')}
  if(doc.note)L.push('## Scope and notes','',doc.note,'');
  L.push('## Decisions','');let any=false;
  D.steps.forEach(s=>{const d=doc.dec[s.id]||{},now=Object.keys(d).filter(o=>d[o]==='now'),lat=Object.keys(d).filter(o=>d[o]==='later'),rel=doc.nodes.some(n=>n.cid&&(D.dec[n.cid]||[]).some(x=>x.st===s.id));
    if(!now.length&&!lat.length&&!rel&&!doc.sn[s.id])return;any=true;L.push(`### ${s.t}`,'');const when=o=>{const x=s.opts.find(p=>p[0]===o);return x?`: ${x[1]}`:''};
    now.forEach(o=>L.push(`- **Now:** ${o}${when(o)}`));lat.forEach(o=>L.push(`- **Later:** ${o}${when(o)}`));if(!now.length&&!lat.length)L.push('- Open: not decided yet.');
    if(doc.sn[s.id])L.push(`- Notes: ${doc.sn[s.id]}`);if(s.avoid)L.push(`- Avoid: ${s.avoid}`);L.push('')});
  if(!any)L.push('No decision points recorded yet.','');
  L.push('## Parts','');const M={};doc.nodes.forEach(n=>M[n.id]=n);const under=n=>{const p=n.p&&M[n.p];return p?p.t:'On the page'};const groups={};
  parts.filter(n=>!isGroup(n)).forEach(n=>{(groups[under(n)]=groups[under(n)]||[]).push(n)});
  Object.keys(groups).forEach(g=>{L.push(`### ${g}`,'');groups[g].forEach(n=>{const m=n.meta||{},bits=[n.st==='later'?'planned for later':'in this design',where(n),n.cid?'':'your own part'].filter(Boolean);
    L.push(`- **${n.t}**${n.s?` (${n.s})`:''}: ${bits.join(', ')}.`);if(m.owner||m.runs||m.fresh)L.push(`  - ${[m.owner&&'Owner: '+m.owner,m.runs&&'Runs: '+m.runs,m.fresh&&'Freshness: '+m.fresh].filter(Boolean).join('. ')}.`);if(n.note)L.push(`  - Notes: ${n.note.replace(/\n+/g,' ')}`)});L.push('')});
  if(doc.edges.length){L.push('## Connections','','| From | To | Freshness | Label | What happens | Notes |','|---|---|---|---|---|---|');
    doc.edges.forEach(e=>{const A=M[e.a],B=M[e.b];if(!A||!B)return;const c=s=>String(s||'').replace(/\|/g,'/').replace(/\n+/g,' ');L.push(`| ${c(A.t)} | ${c(B.t)} | ${EK[e.k][0]} | ${c(e.l)} | ${c(whatOf(e))} | ${c([e.warn?'Against guidance: '+e.warn:'',e.note].filter(Boolean).join('. '))} |`)});L.push('')}
  if(doc.flows&&doc.flows.length){const c=x=>String(x||'').replace(/\|/g,'/');L.push('## Flow sheet','','| Source | Consumer | Pattern | Freshness | Owner |','|---|---|---|---|---|');doc.flows.forEach(f=>L.push(`| ${c(f.s)} | ${c(f.c)} | ${c(f.p)} | ${c(f.fr)} | ${c(f.o)} |`));L.push('')}
  {const C=window.CTRY,rs=rulesOf([...new Set(doc.nodes.filter(n=>n.cid).map(n=>n.cid))]);if(rs.length){L.push(`## Rules in ${C.name} that name parts of this design`,'');rs.forEach(x=>L.push(`- **${x.t}.** ${x.x} [Source](${x.u})`));L.push('')}}
  const notes=doc.nodes.filter(n=>plainShape(n)&&n.t);if(notes.length){L.push('## Notes on the diagram','');notes.forEach(n=>L.push('- '+n.t.replace(/\n+/g,' ')));L.push('')}
  L.push('## Design review','');if(F.length)F.forEach(f=>L.push(`- **${f.l==='warn'?'Fix':'Check'}: ${f.t}.** ${f.d}`));else L.push('- No gaps found by the checks.');L.push('');
  const src=[];doc.nodes.forEach(n=>{const c=n.cid&&CAT[n.cid];if(c&&c.u&&/^https:/.test(c.u)&&!src.some(s=>s[1]===c.u))src.push([c.n,c.u])});
  if(src.length){L.push('## Sources','');src.forEach(s=>L.push(`- [${s[0]}](${s[1]})`));L.push('')}
  if(link)L.push('## Reopen this design','',link,'');
  return L.join('\n')}
function mdHTML(md){const inl=s=>esc(s).replace(/\*\*(.+?)\*\*/g,'<b>$1</b>').replace(/\[([^\]]+)\]\((https:[^)]+)\)/g,'<a href="$2">$1</a>');let h='',ul=false,tb=false;
  md.split('\n').forEach(l=>{if(!l.startsWith('- ')&&!l.startsWith('  - ')&&ul){h+='</ul>';ul=false}if(!l.startsWith('|')&&tb){h+='</table>';tb=false}
    if(l.startsWith('### '))h+='<h3>'+inl(l.slice(4))+'</h3>';else if(l.startsWith('## '))h+='<h2>'+inl(l.slice(3))+'</h2>';else if(l.startsWith('# '))h+='';
    else if(l.startsWith('- ')||l.startsWith('  - ')){if(!ul){h+='<ul>';ul=true}h+='<li>'+inl(l.replace(/^\s*- /,''))+'</li>'}
    else if(l.startsWith('|')){if(/^\|---/.test(l))return;const c=l.split('|').slice(1,-1).map(x=>x.trim());if(!tb){h+='<table><tr>'+c.map(x=>'<th>'+inl(x)+'</th>').join('')+'</tr>';tb=true}else h+='<tr>'+c.map(x=>'<td>'+inl(x)+'</td>').join('')+'</tr>'}
    else if(l.trim())h+='<p>'+inl(l)+'</p>'});if(ul)h+='</ul>';if(tb)h+='</table>';return h}

/* ---------- import ---------- */
async function inflate(b64){const bin=Uint8Array.from(atob(b64.replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0));const s=new Blob([bin]).stream().pipeThrough(new DecompressionStream('deflate-raw'));return new TextDecoder().decode(await new Response(s).arrayBuffer())}
async function deflate(txt){const s=new Blob([new TextEncoder().encode(txt)]).stream().pipeThrough(new CompressionStream('deflate-raw'));const u=new Uint8Array(await new Response(s).arrayBuffer());let b='';u.forEach(x=>{b+=String.fromCharCode(x)});return btoa(b).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'')}
function nearCol(hex){if(!/^#?[0-9a-f]{6}$/i.test(hex||''))return 'blue';hex=hex.replace('#','');const r=parseInt(hex.slice(0,2),16),g=parseInt(hex.slice(2,4),16),b=parseInt(hex.slice(4),16);let best='gray',bd=1e9;
  Object.keys(COLS).forEach(k=>[0,1].forEach(i=>{const h=COLS[k][i].slice(1),d=(parseInt(h.slice(0,2),16)-r)**2+(parseInt(h.slice(2,4),16)-g)**2+(parseInt(h.slice(4),16)-b)**2;if(i===0&&d<bd){bd=d;best=k}}));return best}
function nearKind(hex,dashed){if(!hex)return 'plain';const c=hex.toLowerCase();const k=Object.keys(EK).find(x=>EK[x][1].toLowerCase()===c&&(!!EK[x][3])===!!dashed);return k||Object.keys(EK).find(x=>EK[x][1].toLowerCase()===c)||'plain'}
function htmlText(s){const d=new DOMParser().parseFromString('<div>'+String(s||'').replace(/<br\s*\/?>/gi,'\n').replace(/<\/(div|p)>/gi,'\n')+'</div>','text/html');return(d.body.textContent||'').replace(/ /g,' ').replace(/\n{3,}/g,'\n\n').trim()}
async function parseDrawio(text){let xml=text.trim();
  if(/^<svg[\s>]|^<\?xml[^>]*>\s*<svg|^<!DOCTYPE svg/i.test(xml)){const s=new DOMParser().parseFromString(xml,'image/svg+xml').documentElement;xml=s.getAttribute('content')||'';if(!xml)throw new Error('This SVG has no draw.io drawing inside. Pick a .drawio.svg file.')}
  let x=new DOMParser().parseFromString(xml,'text/xml');if(x.querySelector('parsererror'))throw new Error('The file is not valid draw.io XML.');
  let model=x.querySelector('mxGraphModel');if(!model){const dg=x.querySelector('diagram');if(!dg)throw new Error('No diagram found in the file.');
    const raw=await inflate(dg.textContent.trim());x=new DOMParser().parseFromString(decodeURIComponent(raw),'text/xml');model=x.querySelector('mxGraphModel');if(!model)throw new Error('Could not read the compressed diagram.')}
  const d=blank(),abs={},cells=[];d.auto=false;
  Array.from(model.querySelector('root').children).forEach(el=>{const c=el.tagName==='mxCell'?el:el.querySelector('mxCell');if(!c)return;const id=el.getAttribute('id')||c.getAttribute('id');
    const attr=k=>el.getAttribute(k)||'';cells.push({el,c,id,attr,label:el.tagName==='mxCell'?(c.getAttribute('value')||''):attr('label')})});
  const meta=cells.find(c=>c.id==='0');if(meta&&meta.attr('dzdesign')){try{const m=JSON.parse(meta.attr('dzdesign'));d.title=m.title||'';d.run=m.run||'any';d.dec=m.dec||{};d.sn=m.sn||{};d.note=m.note||'';d.spacing=m.spacing==='spacious'?'spacious':'standard'}catch(e){}}
  const vx=cells.filter(c=>c.c.getAttribute('vertex')==='1'),map={};
  const geo=c=>{const g=c.c.querySelector('mxGeometry');return g?[+g.getAttribute('x')||0,+g.getAttribute('y')||0,+g.getAttribute('width')||120,+g.getAttribute('height')||60]:[0,0,120,60]};
  const pos=(c,depth)=>{if(abs[c.id])return abs[c.id];const g=geo(c),p=c.c.getAttribute('parent'),pc=vx.find(v=>v.id===p);let o=[0,0];if(pc&&depth<20){const q=pos(pc,depth+1);o=[q[0],q[1]]}return abs[c.id]=[g[0]+o[0],g[1]+o[1],g[2],g[3]]};
  vx.forEach(c=>{const st=c.c.getAttribute('style')||'',sm={};st.split(';').forEach(kv=>{const i=kv.indexOf('=');if(i<0){if(kv)sm[kv]=1}else sm[kv.slice(0,i)]=kv.slice(i+1)});
    const first=st.split(';')[0];let shape='box';
    if(sm.container==='1'||first==='swimlane'||first==='group'||sm.swimlane)shape='group';else if(first==='ellipse'||sm.ellipse||sm.shape==='ellipse')shape='ellipse';else if(first==='rhombus'||sm.rhombus||sm.shape==='rhombus')shape='diamond';
    else if(/cylinder|datastore/.test(sm.shape||''))shape='cyl';else if(sm.shape==='note'||sm.shape==='note2')shape='note';else if(first==='text'||sm.text)shape='text';
    const p=pos(c,0),txt=htmlText(c.label),cid=c.attr('dz_cid'),parts=txt.split('\n');
    const n={id:'n'+(d.seq++),shape,x:Math.round(p[0]),y:Math.round(p[1]),w:Math.round(p[2]),h:Math.round(p[3]),t:plainShape({shape})?txt:(parts[0]||''),s:plainShape({shape})?'':parts.slice(1).join(' ').trim(),
      col:shape==='text'?'gray':nearCol(sm.strokeColor&&sm.strokeColor!=='none'?sm.strokeColor:sm.fillColor),st:c.attr('dz_status')==='later'||sm.dashed==='1'&&!c.attr('dz_status')?'later':'now',note:c.attr('dz_note'),p:null};
    if(cid&&CAT[cid])n.cid=cid;if(c.attr('dz_alt')&&n.cid&&D.alt[n.cid]){const A=D.alt[n.cid];n.alt={t:CAT[n.cid].n,s:CAT[n.cid].s};if(!n.t)n.t=A.t}
    if(c.attr('dz_owner')||c.attr('dz_runs')||c.attr('dz_fresh'))n.meta={owner:c.attr('dz_owner'),runs:c.attr('dz_runs'),fresh:c.attr('dz_fresh')};
    map[c.id]=n;n._par=c.c.getAttribute('parent')});
  Object.values(map).forEach(n=>{n.p=map[n._par]&&isGroup(map[n._par])?map[n._par].id:null;delete n._par});
  d.nodes=Object.values(map).sort((a,b)=>(isGroup(a)?0:1)-(isGroup(b)?0:1));
  cells.filter(c=>c.c.getAttribute('edge')==='1').forEach(c=>{const a=map[c.c.getAttribute('source')],b=map[c.c.getAttribute('target')];if(!a||!b)return;const st=c.c.getAttribute('style')||'';
    const col=(st.match(/strokeColor=(#[0-9a-fA-F]{6})/)||[])[1],k=c.attr('dz_kind')&&EK[c.attr('dz_kind')]?c.attr('dz_kind'):nearKind(col,/dashed=1/.test(st));
    const dir=/startArrow=(block|classic|open)/.test(st)?'both':/endArrow=none/.test(st)?'none':'one';
    const ed={id:'e'+(d.seq++),a:a.id,b:b.id,k,l:c.attr('dz_label')||htmlText(c.label),ref:'',dir,note:c.attr('dz_note')};if(c.attr('dz_what'))ed.w=c.attr('dz_what');if(c.attr('dz_warn'))ed.warn=c.attr('dz_warn');
    const pts=Array.from(c.c.querySelectorAll('mxGeometry > Array[as="points"] > mxPoint')).map(q=>[+q.getAttribute('x')||0,+q.getAttribute('y')||0]);if(pts.length&&(c.attr('dz_line')==='hand'||!c.attr('dz_kind')))ed.wp=pts;d.edges.push(ed)});
  if(!d.title){const dg=x.querySelector('diagram');d.title=dg&&dg.getAttribute('name')&&dg.getAttribute('name')!=='Page-1'?dg.getAttribute('name'):''}
  return d}
function validDoc(o){if(!o||!Array.isArray(o.nodes)||!Array.isArray(o.edges))return null;const d=Object.assign(blank(),o);const ids=new Set();
  d.nodes=d.nodes.filter(n=>n&&typeof n.id==='string'&&!ids.has(n.id)&&ids.add(n.id)).map(n=>Object.assign({shape:'box',x:0,y:0,w:160,h:56,t:'',s:'',col:'blue',st:'now',note:'',p:null},n,{shape:SDEF[n.shape]?n.shape:'box',col:COLS[n.col]?n.col:'blue',cid:n.cid&&CAT[n.cid]?n.cid:undefined,x:+n.x||0,y:+n.y||0,w:Math.max(20,+n.w||160),h:Math.max(20,+n.h||56)}));
  d.nodes.forEach(n=>{if(n.p&&!ids.has(n.p))n.p=null});const NM={};d.nodes.forEach(n=>NM[n.id]=n);
  d.edges=d.edges.filter(e=>e&&ids.has(e.a)&&ids.has(e.b)).map(e=>{const x=Object.assign({k:'plain',l:'',ref:'',dir:'one',note:''},e,{k:EK[e.k]?e.k:'plain'}),A=NM[x.a],B=NM[x.b],c=A.cid&&B.cid?D.conn.find(p=>p[0]===A.cid&&p[1]===B.cid):null;x.ref=c?c[4]:'';return x});
  d.auto=o.auto===undefined?false:!!o.auto;d.spacing=o.spacing==='spacious'?'spacious':'standard';let mx=0;[...d.nodes,...d.edges].forEach(x=>{const m=/^[ne](\d+)$/.exec(x.id);if(m)mx=Math.max(mx,+m[1])});d.seq=Math.max(+d.seq||1,mx+1);if(!RUNTXT[d.run])d.run='any';return d}
$('#dzfile').addEventListener('change',async e=>{const f=e.target.files&&e.target.files[0];e.target.value='';if(!f)return;
  try{const t=await f.text();let d;if(/\.json$/i.test(f.name)||/^\s*\{/.test(t)){const o=JSON.parse(t);d=validDoc(o.design||o);if(!d)throw new Error('This JSON file is not a design from this page.')}else d=validDoc(await parseDrawio(t));
    if(!d.title)d.title=f.name.replace(/\.(drawio\.svg|drawio|json|xml|svg)$/i,'');replaceDoc(d,`Opened ${f.name}.`+(UNDO.length>1?' Undo brings back the previous design.':''))}
  catch(err){dialog('Could not open the file',`<p>${esc(err.message||'The file could not be read.')}</p><p>The designer opens its own design files (.json), draw.io files (.drawio, .xml) and draw.io pictures (.drawio.svg).</p>`)}});

/* ---------- share link ---------- */
let lastShare='';
async function shareLink(){const d=JSON.parse(JSON.stringify(doc));d.nodes.forEach(n=>{if(!n.note)delete n.note;if(!n.s)delete n.s;if(n.st==='now')delete n.st;if(!n.p)delete n.p});d.edges.forEach(e=>{if(!e.l)delete e.l;if(!e.note)delete e.note;if(e.dir==='one')delete e.dir;delete e.ref});
  if(!('CompressionStream' in window))return null;lastShare=D.site+'designer.html#d='+await deflate(JSON.stringify(d));return lastShare}
async function openShare(){const u=await shareLink();if(!u){dialog('Share link','<p>This browser cannot make a compressed link. Save the design file and send it instead.</p>');return}
  const long=u.length>7000;
  dialog('Share this design',`<p>Anyone with the link opens a copy of this design in their browser. Nothing is stored on a server; the design is inside the link.</p>${long?'<p class="dzwarn">This link is long. Some chat and mail apps cut long links. If it does not open, send the design file instead.</p>':''}<label class="dzf"><span class="sr">Link</span><textarea id="dzlink" readonly rows="4">${esc(u)}</textarea></label>`,
    `<button class="btn pri" type="button" id="dzcopy">Copy link</button>`);
  $('#dzcopy').onclick=()=>{const t=$('#dzlink');t.select();const ok=()=>{$('#dzcopy').textContent='Copied'};if(navigator.clipboard)navigator.clipboard.writeText(u).then(ok,()=>{try{document.execCommand('copy');ok()}catch(e){}});else{try{document.execCommand('copy');ok()}catch(e){}}}}
async function loadHash(){const h=location.hash;if(h.startsWith('#d=')){try{const o=JSON.parse(await inflate(h.slice(3)));const d=validDoc(o);if(d){d.nodes.forEach(n=>{if(!n.st)n.st='now'});
    const had=doc.nodes.length;replaceDoc(d,'Opened a shared design.'+(had?' Undo brings back the design you had before.':''))}}catch(e){msg('That share link could not be read. It may have been cut short.')}
    history.replaceState(null,'',location.pathname+location.search);return true}
  if(h==='#wb'){const d=fromWb();history.replaceState(null,'',location.pathname+location.search);if(d){d.run=d.run||doc.run;d.auto=true;d._arr=true;replaceDoc(d,'Started from your whiteboard session.'+(UNDO.length>1?' Undo brings back the previous design.':''));return true}}
  return false}
addEventListener('hashchange',loadHash);
addEventListener('countrychange',()=>{panel();badge()});

/* ---------- dialogs and menus ---------- */
function dialog(title,body,extra){const d=$('#dzdlg');$('#dzdlgin').innerHTML=`<h3 id="dzdlgt">${esc(title)}</h3>${body}<div class="row">${extra||''}<button class="btn" type="button" id="dzclose">Close</button></div>`;
  $('#dzclose').onclick=()=>d.close();if(d.showModal)d.showModal();else d.setAttribute('open','')}
function expMenu(){const viewer=typeof window.__viewerSave==='function';
  return `<p class="mh">Keep editing elsewhere</p>${viewer?'':'<button type="button" data-x="drawio">draw.io file (.drawio)<small>Open in diagrams.net, draw.io desktop, Confluence or VS Code</small></button>'}
    <button type="button" data-x="dsvg">draw.io picture (.drawio.svg)<small>A picture that draw.io also opens and edits</small></button><button type="button" data-x="json">Design file (.json)<small>Reopen here later with Open file</small></button>
    <p class="mh">Picture and record</p><button type="button" data-x="png">Picture (.png)<small>For slides and chat</small></button><button type="button" data-x="svg">Picture (.svg)<small>Sharp at any size</small></button>
    <button type="button" data-x="md">Decision record (.md)<small>Decisions, parts, connections and review</small></button><button type="button" data-x="print">Print or save as PDF<small>The picture and the decision record</small></button>`}
function menu(btn,box,html,onpick){const open=!box.hidden;closeMenus();if(open)return;box.innerHTML=html;box.hidden=false;btn.setAttribute('aria-expanded','true');
  const r=btn.getBoundingClientRect(),pr=box.parentNode.getBoundingClientRect();box.style.left=Math.max(0,Math.min(r.left-pr.left,pr.width-box.offsetWidth))+'px';
  box.onclick=e=>{const b=e.target.closest('button');if(!b||b.disabled)return;closeMenus();onpick(b)};const f=box.querySelector('button:not([disabled])');if(f)f.focus()}
function closeMenus(){$$('.dzmenu').forEach(m=>{m.hidden=true});$('#dztpl').setAttribute('aria-expanded','false');$('#dzexp').setAttribute('aria-expanded','false')}
document.addEventListener('pointerdown',e=>{if(!e.target.closest('.dzmenu,#dztpl,#dzexp'))closeMenus()});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&$$('.dzmenu').some(m=>!m.hidden)){closeMenus();e.stopPropagation()}},true);
$('#dztpl').onclick=()=>menu($('#dztpl'),$('#dztplmenu'),tplMenu(),b=>applyTpl(b.dataset.tpl));
$('#dzexp').onclick=()=>menu($('#dzexp'),$('#dzexpmenu'),expMenu(),b=>exportAs(b.dataset.x));
async function exportAs(x){if(!doc.nodes.length&&x!=='json'){msg('Add parts first.');return}const n=slug();
  try{if(x==='drawio')return download(n+'.drawio',drawioXML(),'application/xml');
    if(x==='dsvg')return download(n+'.drawio.svg',pictureSVG(true),'image/svg+xml');
    if(x==='svg')return download(n+'.svg',pictureSVG(false),'image/svg+xml');
    if(x==='json')return download(n+'.json',JSON.stringify({kind:'data-ai-architecture-design',site:SITEV,saved:new Date().toISOString(),design:doc},null,1),'application/json');
    if(x==='png')return download(n+'.png',await png(),'image/png');
    if(x==='md'){await shareLink().catch(()=>{});if(lastShare.length>7000)lastShare='';return download(n+'-decisions.md',record(),'text/markdown')}
    if(x==='print'){await shareLink().catch(()=>{});if(lastShare.length>7000)lastShare='';printIt()}}
  catch(e){msg('Could not make that file in this browser.')}}
function printIt(){const p=$('#dzprint');p.innerHTML=pictureSVG(false)+'<div class="pg">'+`<h1>${esc(doc.title||'Data and AI architecture design')}</h1>`+mdHTML(record())+'</div>';
  document.body.classList.add('dzprinting');const done=()=>{document.body.classList.remove('dzprinting');p.innerHTML='';removeEventListener('afterprint',done)};addEventListener('afterprint',done);setTimeout(()=>{window.print();setTimeout(done,1500)},60)}

/* ---------- toolbar ---------- */
$('#dznew').onclick=()=>applyTpl('blank');$('#dzopen').onclick=()=>$('#dzfile').click();$('#dzundo').onclick=undo;$('#dzredo').onclick=redo;$('#dzdup').onclick=dupSel;$('#dzdel').onclick=delSel;
$('#dzconn').onclick=()=>{connectMode=!connectMode;connFrom=null;render();msg(connectMode?'Connect: click the part the data comes from, then the part it goes to. Esc to stop.':'')};
$('#dzarr').onclick=arrangeNow;$$('#dzarrg [data-sp]').forEach(b=>b.onclick=()=>{const v=b.dataset.sp;doc.spacing=v==='spacious'?'spacious':'standard';if(doc.nodes.length)arrangeNow();else commit()});$('#dzauto').addEventListener('change',e=>{if(e.target.checked)setAuto(true);else{doc.auto=false;commit({panel:false});msg('Keep arranged is off. Your layout stays as you make it.')}});
$('#dzzin').onclick=()=>zoomAt(1.25);$('#dzzout').onclick=()=>zoomAt(.8);$('#dzfit').onclick=fit;$('#dzshare').onclick=openShare;
$('#dztitle').addEventListener('input',e=>{doc.title=e.target.value});$('#dztitle').addEventListener('change',()=>commit());
$('#dzrun').addEventListener('change',e=>{doc.run=e.target.value;if(window.RUN)RUN.set(doc.run);commit();if(doc.run!=='self'&&doc.run!=='country'){hideCoach();return}
  const co=doc.nodes.filter(n=>n.cid&&D.dep[n.cid]==='cloud'&&!n.alt),note=co.length?` ${co.map(n=>esc(n.t)).join(' and ')} ${co.length>1?'run':'runs'} only in Confluent Cloud; the Review tab offers the self-managed route.`:'';
  if(doc.nodes.some(n=>n.cid&&D.dep[n.cid])&&!hasPlatform())coach(`<b>${RUNTXT[doc.run]}: where does it run?</b> Self-managed parts run on Red Hat OpenShift, with IBM Software Hub to install and upgrade them. Add the platform layer under the design?${note}`,[['Add the platform layer',addPlatform,1],['Not now',hideCoach]]);
  else if(note)coach('<b>Check the cloud-only parts.</b>'+note)});
{const lb=$('#dzlabels');if(lb){lb.addEventListener('change',()=>{doc.nolabels=!lb.checked;commit({panel:false})})}}
function sizeWrap(){const w=$('.dzwrap');if(innerWidth<=900){w.style.removeProperty('--dzh');return}const top=w.getBoundingClientRect().top+scrollY;w.style.setProperty('--dzh',Math.max(540,innerHeight-top-14)+'px')}
sizeWrap();addEventListener('resize',sizeWrap);if(document.fonts&&document.fonts.ready)document.fonts.ready.then(sizeWrap);
new MutationObserver(()=>render()).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});

/* ---------- start ---------- */
(async()=>{try{const s=localStorage.getItem(KEY);if(s){const d=validDoc(JSON.parse(s));if(d){doc=d;last=JSON.stringify(doc)}}}catch(e){}
  let u=null;try{u=new URLSearchParams(location.search).get('run')}catch(e){}if(u&&RUNTXT[u])doc.run=u;
  $('#dztitle').value=doc.title||'';$('#dzrun').value=doc.run||'any';if(window.RUN&&RUN.mode!==doc.run)RUN.set(doc.run,false);{const lb=$('#dzlabels');if(lb)lb.checked=!doc.nolabels}
  render();palette();panel();requestAnimationFrame(()=>{if(doc.nodes.length)fit()});await loadHash()})();
