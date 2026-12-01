import json, sys, pathlib, html
from wb_content import SRC, BOX, EDGES, INFO, STEPS, INDUSTRIES, JOURNEYS, PATTERNS, REPOS, FRESH, ROWS, LAKE_NOTE, LOG_LINES

ARCH = sys.argv[1] if len(sys.argv) > 1 else "index.html"
WB_URL = sys.argv[2] if len(sys.argv) > 2 else ""
OUT = pathlib.Path(sys.argv[3] if len(sys.argv) > 3 else pathlib.Path(__file__).with_name("whiteboarding.html"))
e = lambda s: html.escape(str(s), quote=True)

FCOL = {"s": "#8a3ffc", "m": "#007d79", "h": "#0f62fe"}
FNAME = {"s": "seconds", "m": "minutes", "h": "hours"}

# ---------- SVG board ----------
def box_svg(k):
    x, y, w, h, t, sub, kind, step = BOX[k]
    a = f'class="b k-{kind}" id="b-{k}" data-k="{k}" tabindex="0" role="button" aria-label="{e(t)}: {e(sub)}"'
    if kind == "band":
        cx, cy = x + w / 2, y + h / 2
        return (f'<g {a}><rect class="bx" x="{x}" y="{y}" width="{w}" height="{h}"/><rect class="mk" x="{x}" y="{y}" width="{w}" height="{h}" pathLength="1"/>'
                f'<text class="t1 bt" transform="translate({cx - 6},{cy}) rotate(-90)" text-anchor="middle">{e(t)}</text>'
                f'<text class="t2" transform="translate({cx + 13},{cy}) rotate(-90)" text-anchor="middle">{e(sub)}</text></g>')
    if kind == "foot":
        return (f'<g {a}><rect class="bx" x="{x}" y="{y}" width="{w}" height="{h}"/><rect class="mk" x="{x}" y="{y}" width="{w}" height="{h}" pathLength="1"/>'
                f'<text class="t1" x="{x + 14}" y="{y + 22}">{e(t)}</text><text class="t2" x="{x + 14}" y="{y + 40}">{e(sub)}</text></g>')
    if kind == "lake":
        return (f'<g {a}><rect class="bx" x="{x}" y="{y}" width="{w}" height="{h}"/><rect class="mk" x="{x}" y="{y}" width="{w}" height="{h}" pathLength="1"/>'
                f'<text class="t1 lt" x="{x + 16}" y="{y + 28}">{e(t)}</text><text class="t2" x="{x + 16}" y="{y + 47}">{e(sub)}</text></g>')
    out = (f'<g {a}><rect class="bx" x="{x}" y="{y}" width="{w}" height="{h}"/><rect class="mk" x="{x}" y="{y}" width="{w}" height="{h}" pathLength="1"/>'
           f'<text class="t1" x="{x + 10}" y="{y + 25}">{e(t)}</text><text class="t2" x="{x + 10}" y="{y + 43}">{e(sub)}</text>')
    if k == "r_log":
        out += "".join(f'<text class="t3" x="{x + 10}" y="{y + 82 + i * 24}">{e(s)}</text>' for i, s in enumerate(LOG_LINES))
    return out + "</g>"

def edge_svg(eid, pts, kind):
    d = "M" + " L".join(f"{px},{py}" for px, py in pts)
    pl = ' pathLength="1"' if kind not in ("f", "z") else ""
    mk = f' marker-end="url(#ar-{kind})"' if kind not in ("f",) else ""
    return f'<g class="e f-{kind}" id="e-{eid}" data-k="{eid}"><path class="ln" d="{d}"{pl}{mk}/></g>'

def board():
    defs = "".join(f'<marker id="ar-{k}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L8,4 L0,8 z" fill="{c}"/></marker>'
                   for k, c in {"s": FCOL["s"], "m": FCOL["m"], "h": FCOL["h"], "v": "#6f6f6f", "z": "#393939"}.items())
    rows = "".join(f'<text class="rowl" x="82" y="{y}">{e(t)}</text>' for t, y in ROWS)
    order = [k for k in BOX if BOX[k][6] in ("band", "foot")] + ["lake"] + [k for k in BOX if BOX[k][6] not in ("band", "foot", "lake")]
    boxes = "".join(box_svg(k) for k in order)
    edges = "".join(edge_svg(i, p, k) for i, p, k, s in EDGES)
    fresh = '<g class="fr" data-k="fresh">' + "".join(
        f'<rect x="{BOX[k][0]}" y="{BOX[k][1] + BOX[k][3]}" width="{BOX[k][2]}" height="14" fill="{FCOL[v]}"/>'
        f'<text class="ft" x="{BOX[k][0] + 8}" y="{BOX[k][1] + BOX[k][3] + 10.5}" fill="#fff">{FNAME[v]}</text>' for k, v in FRESH.items()) + "</g>"
    lx, ly, lw, lh = BOX["lake"][:4]
    note = f'<g class="note" data-k="lakenote"><text class="t2" x="{lx + 16}" y="{ly + lh - 16}">{e(LAKE_NOTE)}</text></g>'
    return (f'<svg id="svg" role="img" aria-labelledby="svgt"><title id="svgt">Whiteboard: consumers at the top, serving paths, stores and the lakehouse, integration styles and sources at the bottom, wrapped by data intelligence, security, AI governance, build and run.</title>'
            f'<defs>{defs}</defs><g id="cam"><rect class="paper" x="-400" y="-300" width="2000" height="1400"/>{boxes}{edges}{rows}{fresh}{note}'
            f'<polyline id="trail" points=""/><circle id="dot" r="8" cx="-50" cy="-50"/></g></svg>')

# ---------- data for the client ----------
def chips(lst):
    return [[lab, SRC[k][1]] for lab, k in lst]
steps = []
for s in STEPS:
    steps.append(dict(id=s["id"], mode=s["mode"], t=s["title"], p=s["plain"], o=[[n, w, chips(c)] for n, w, c in s["opts"]], r=s["rule"], a=s["avoid"],
                      q=s["ask"], d=s["detail"], draw=s["draw"], hl=s["hl"], arch=s["arch"], src=[[SRC[k][0], SRC[k][1]] for k in s["src"]]))
inds = [dict(id=I["id"], name=I["name"], c=I["c"], s=I["s"], ex=I["ex"], arch=I["arch"], walk=[dict(t=t, x=x, p=p) for t, x, p in I["walk"]]) for I in INDUSTRIES]
jour = [dict(id=j["id"], name=j["name"], fits=j["fits"], ph=j["phases"], lit=j["lit"], defer=j["defer"], sig=j["signal"], watch=j["watch"],
             src=[[SRC[k][0], SRC[k][1]] for k in j["src"]]) for j in JOURNEYS]
info = {k: [v[0], v[1], [[SRC[s][0], SRC[s][1]] for s in v[2]]] for k, v in INFO.items()}
allk = list(BOX) + [i for i, *_ in EDGES] + ["fresh", "lakenote"]
D = dict(box={k: list(v[:6]) for k, v in BOX.items()}, edges={i: s for i, p, k, s in EDGES}, info=info, steps=steps, inds=inds, journeys=jour, all=allk, arch=ARCH)
for s in STEPS:
    for k in s["draw"] + s["hl"]:
        assert k in allk, (s["id"], k)
for I in INDUSTRIES:
    for t, x, p in I["walk"]:
        for k in p: assert k in BOX, (I["id"], k)
    for k in list(I["c"]) + list(I["s"]): assert k in BOX, k
for j in JOURNEYS:
    for k in j["lit"]: assert k in BOX, (j["id"], k)

# ---------- reference tables ----------
def pchips(lst): return " ".join(f'<a class="pc" href="{e(SRC[k][1])}">{e(lab)}</a>' for lab, k in lst)
pat_rows = "".join(f'<tr><th scope="row">{e(n)}</th><td data-l="What it does">{e(w)}</td><td data-l="Choose when">{e(c)}</td><td data-l="Avoid when">{e(a)}</td>'
                   f'<td data-l="IBM products">{pchips(p)}</td><td data-l="Typical freshness"><span class="fd" style="--c:{FCOL.get(f, "#6f6f6f")}"></span>{ {"s": "Seconds", "m": "Minutes", "h": "Hours", "f": "As fresh as the source"}[f]}</td></tr>'
                   for n, w, c, a, p, f in PATTERNS)
repo_rows = "".join(f'<tr><th scope="row">{e(n)}</th><td data-l="Use it for">{e(u)}</td><td data-l="Not for">{e(a)}</td><td data-l="IBM option">{pchips(p)}</td></tr>' for n, u, a, p in REPOS)
used = []
for s in STEPS: used += s["src"]
for j in JOURNEYS: used += j["src"]
for v in INFO.values(): used += v[2]
for row in PATTERNS: used += [k for _, k in row[4]]
for row in REPOS: used += [k for _, k in row[3]]
src_html = "".join(f'<li><a href="{e(SRC[k][1])}">{e(SRC[k][0])}</a></li>' for k in dict.fromkeys(used))
ind_btns = "".join(f'<button class="ib" type="button" data-i="{i}" aria-pressed="{"true" if i == 0 else "false"}">{e(I["name"])}</button>' for i, I in enumerate(INDUSTRIES))
wb_link = (f'<p class="cta"><a class="btn pri" href="{e(WB_URL)}">Open the blank Whiteboard template</a></p>' if WB_URL else "")

CSS = r"""
:root{color-scheme:light;--bg:#fff;--ink:#161616;--ink2:#525252;--l1:#f4f4f4;--line:#e0e0e0;--blue:#0f62fe;--blue2:#0043ce;--pur:#8a3ffc;--teal:#007d79}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 'IBM Plex Sans','Helvetica Neue',Arial,sans-serif;overflow-x:clip}
a{color:var(--blue2)}
.wrap{max-width:1360px;margin:0 auto}
.band{padding:clamp(28px,4vw,56px) max(4vw,16px)}
.gray{background:var(--l1)}
.top{border-bottom:1px solid var(--line);padding:14px max(4vw,16px);font-size:14px}.tb{display:flex;gap:12px;flex-wrap:wrap;justify-content:space-between}.top b{font-weight:600}
h1{font-weight:300;font-size:clamp(32px,4.6vw,46px);line-height:1.1;margin:0 0 16px;max-width:22ch;text-wrap:balance}
h2{font-weight:300;font-size:clamp(26px,3.2vw,32px);line-height:1.15;margin:0 0 12px;text-wrap:balance}
.lead{font-size:17px;max-width:68ch;margin:0 0 12px}
.hg{display:grid;grid-template-columns:minmax(0,1fr) 230px;gap:24px 56px;align-items:end}
.toc{display:flex;flex-direction:column;gap:2px;font-size:14px;border-left:1px solid var(--line);padding-left:20px}
.toc::before{content:'On this page';color:var(--ink2);font-size:13px;margin-bottom:4px}
.toc a{text-decoration:none;padding:6px 0;align-self:flex-start}
.parts{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:20px 0 0;padding:0;list-style:none}
.parts li{border-top:2px solid var(--ink);padding-top:8px;font-size:14px}.parts b{display:block;font-size:15px}
.btn,.tab,.ib,.pbtn{font:inherit;font-size:14px;min-height:44px;padding:0 14px;border:1px solid #8d8d8d;background:#fff;color:var(--ink);cursor:pointer;border-radius:0;flex:none}
.btn.pri{background:var(--blue);border-color:var(--blue);color:#fff;text-decoration:none;display:inline-flex;align-items:center}
.btn:focus-visible,.tab:focus-visible,.ib:focus-visible,.pbtn:focus-visible,.dot:focus-visible,.b:focus-visible{outline:2px solid var(--blue);outline-offset:2px}
.btn[disabled]{opacity:.4;cursor:default}
.ctl{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;margin-bottom:10px}
.tabs,.inds{display:flex;overflow-x:auto;scrollbar-width:none;max-width:100%}
.tab,.ib{margin-left:-1px}.tab:first-child,.ib:first-child{margin-left:0}
.tab[aria-pressed=true]{background:var(--blue);border-color:var(--blue);color:#fff;position:relative;z-index:1}
.ib[aria-pressed=true]{background:#161616;border-color:#161616;color:#fff;position:relative;z-index:1}
.tab .n{opacity:.7;margin-right:6px}
.il{font-size:14px;font-weight:600}
.wb{display:grid;grid-template-columns:minmax(0,1fr) 400px;gap:16px;align-items:start}
.cwrap{position:relative}
.cv{position:relative;height:clamp(420px,calc(100vh - 310px),680px);background:#fff;border:1px solid var(--line);overflow:hidden;touch-action:none;cursor:grab;
  background-image:radial-gradient(#d4d4d4 1px,transparent 1px);background-size:22px 22px}
.cv.drag{cursor:grabbing}
.cv svg{width:100%;height:100%;display:block}
#cam{transform-origin:0 0}
.paper{fill:transparent}
.tools{display:flex;justify-content:space-between;align-items:center;gap:10px;margin:8px 0 0;flex-wrap:wrap}
.zoom{display:flex;gap:6px}.zoom .btn{min-height:40px;min-width:40px;padding:0 10px}
.hint{margin:0;font-size:13px;color:var(--ink2)}
.legend{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:13px;margin:0;padding:0;list-style:none}
.legend li{display:flex;align-items:center;gap:6px}.legend i{display:inline-block;width:24px;border-top:3px solid}
svg text{font-family:'IBM Plex Sans','Helvetica Neue',Arial,sans-serif}
.rowl{font-size:11px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;fill:#6f6f6f;paint-order:stroke;stroke:#fff;stroke-width:5px;stroke-linejoin:round}
.t1{font-size:13px;font-weight:600;fill:#161616}.t2{font-size:11.5px;fill:#525252}.t3{font-size:12px;fill:#393939}
.lt{font-size:16px}.bt{font-size:13px}.ft{font-size:10px;font-weight:600;letter-spacing:.04em;text-transform:uppercase}
.b{cursor:pointer;opacity:0;transition:opacity .45s}
.b.on{opacity:1}.b.on.dim{opacity:.36}.strong .b.on.dim{opacity:.14}
.b .bx{fill:#fff;stroke:none}
.b .mk{fill:none;stroke:#525252;stroke-width:1.3;stroke-dasharray:1;stroke-dashoffset:1;transition:stroke-dashoffset .9s ease,stroke .2s,stroke-width .2s}
.b.on .mk{stroke-dashoffset:0}
.b.hl .mk{stroke:var(--blue);stroke-width:2.6}
.k-c .bx{fill:#fff}.k-s .bx{fill:#edf5ff}.k-r .bx{fill:#f4f4f4}.k-i .bx{fill:#f6f2ff}.k-src .bx{fill:#fff}.k-m .bx{fill:#fff}
.k-lake .bx{fill:#edf5ff}.k-lake .mk{stroke:#0f62fe}
.k-band .bx{fill:#d9fbfb}.k-band .mk{stroke:#007d79}.k-foot .bx{fill:#fcf4d6}.k-foot .mk{stroke:#8e6a00}
.k-src .mk{stroke-dasharray:1}
.e{opacity:0;transition:opacity .4s}.e.on{opacity:1}.e.on.dim{opacity:.22}.strong .e.on{opacity:.12}
.e .ln{fill:none;stroke-width:1.8}
.e:not(.f-f):not(.f-z) .ln{stroke-dasharray:1;stroke-dashoffset:1;transition:stroke-dashoffset .8s ease .25s}
.e.on:not(.f-f):not(.f-z) .ln{stroke-dashoffset:0}
.f-s .ln{stroke:#8a3ffc}.f-m .ln{stroke:#007d79}.f-h .ln{stroke:#0f62fe}.f-v .ln{stroke:#6f6f6f}
.f-f .ln{stroke:#6f6f6f;stroke-dasharray:6 5}.f-z .ln{stroke:#393939;stroke-dasharray:2 3;stroke-width:2.2}
.fr,.note{opacity:0;transition:opacity .5s}.fr.on,.note.on{opacity:1}.fr.on.dim{opacity:.36}
#trail{fill:none;stroke:#0f62fe;stroke-width:3;stroke-dasharray:2 7;stroke-linecap:round;opacity:.9}
#dot{fill:#0f62fe;stroke:#fff;stroke-width:3;display:none}
.card{background:#fff;border:1px solid #c6c6c6;padding:18px 18px 12px;max-height:clamp(480px,calc(100vh - 220px),760px);overflow:auto}
.kick{font-size:13px;color:var(--ink2);margin:0 0 4px}
.card h3{font-size:21px;font-weight:400;line-height:1.25;margin:0 0 10px}
.card p{margin:0 0 10px;font-size:15px}
.plain{font-size:16px!important}
.opts{display:grid;gap:8px;margin:0 0 12px}
.opt{border-left:3px solid var(--blue);background:var(--l1);padding:8px 10px;font-size:14px}
.opt b{display:block;font-size:14.5px}.opt span{display:block;color:#393939}
.pcs{margin-top:4px;display:flex;flex-wrap:wrap;gap:4px}
.pc{display:inline-block;font-size:12.5px;padding:2px 8px;border:1px solid #a6c8ff;background:#edf5ff;color:#0043ce;text-decoration:none}
.pc:hover{text-decoration:underline}
.rule b,.avoid b,.ask b,.ex b{font-weight:600}
.rule{border-left:3px solid var(--teal);padding-left:10px}
.avoid{border-left:3px solid #da1e28;padding-left:10px}
.ask{background:#fcf4d6;padding:8px 10px}
.ex{background:#edf5ff;padding:8px 10px}
details{border-top:1px solid var(--line);padding-top:8px;margin:6px 0 8px}
summary{cursor:pointer;font-weight:600;font-size:14px;min-height:32px}
details ul{margin:8px 0;padding-left:18px;font-size:14px}details li{margin:0 0 6px}
.srcs{font-size:13px!important;color:var(--ink2)}.srcs a{margin-right:8px}
.arch{display:inline-block;font-size:14px;margin:2px 0 8px}
.cnav{display:flex;justify-content:space-between;gap:8px;border-top:1px solid var(--line);padding-top:10px;margin-top:6px;position:sticky;bottom:-12px;background:#fff;padding-bottom:12px}
.dots{display:flex;flex-wrap:wrap}.dot{width:26px;height:36px;border:0;background:none;cursor:pointer;display:grid;place-items:center;padding:0}
.dot::before{content:'';width:9px;height:9px;border-radius:50%;border:1.5px solid var(--blue);background:#fff}
.dot.done::before{background:#393939;border-color:#393939}.dot.cur::before{background:var(--blue);width:12px;height:12px}
.phases{margin:0 0 12px;padding-left:0;list-style:none}
.phases>li{border-left:3px solid var(--blue);padding:4px 0 4px 10px;margin:0 0 8px}
.phases b{display:block;font-size:14.5px}.phases ul{margin:4px 0 0;padding-left:18px;font-size:14px}
.pbtns{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 12px}
.pbtn{min-height:36px;font-size:13px;padding:0 10px}.pbtn[aria-pressed=true]{background:#161616;color:#fff;border-color:#161616}
.pop{position:absolute;z-index:8;width:300px;background:#fff;border:1px solid #c6c6c6;box-shadow:0 6px 24px rgba(0,0,0,.16);padding:12px 14px;font-size:14px;line-height:1.45}
.pop[hidden]{display:none}.pop .k{font-size:12px;color:var(--ink2);margin:0}.pop h4{margin:0 0 6px;font-size:16px}.pop p{margin:0 0 6px}
.pop .x{position:absolute;right:4px;top:4px;min-width:36px;min-height:36px;border:0;background:none;font-size:20px;cursor:pointer}
.pop a{display:block;font-size:13px;margin-top:4px}
table{width:100%;border-collapse:collapse;font-size:14px;background:#fff}
th,td{text-align:left;vertical-align:top;padding:10px 12px;border-bottom:1px solid var(--line)}
thead th{background:var(--l1);font-weight:600;border-bottom:1px solid #c6c6c6}
tbody th{font-weight:600;width:16%}
.fd{display:inline-block;width:10px;height:10px;border-radius:50%;background:var(--c);margin-right:6px;vertical-align:-1px}
.tw{overflow-x:auto}
.steps{counter-reset:s;list-style:none;padding:0;margin:16px 0 0;display:grid;gap:12px;grid-template-columns:repeat(auto-fill,minmax(280px,1fr))}
.steps li{counter-increment:s;background:#fff;border:1px solid var(--line);padding:14px 16px;font-size:15px}
.steps li::before{content:counter(s);display:block;font-size:28px;font-weight:300;color:var(--blue);line-height:1;margin-bottom:6px}
.cta{margin:18px 0 0}
.srclist{columns:2 360px;font-size:14px;padding-left:18px}.srclist li{margin:0 0 6px;break-inside:avoid}
footer{border-top:1px solid var(--line);padding:18px max(4vw,16px);font-size:14px;color:var(--ink2)}
@media (max-width:1100px){.wb{grid-template-columns:1fr}.card{max-height:none}.cv{height:clamp(360px,62vh,620px)}.cnav{position:static}}
@media (max-width:760px){.hg{grid-template-columns:1fr}.parts{grid-template-columns:1fr 1fr}.cv{height:380px}
 table,thead,tbody,tr,th,td{display:block}thead{display:none}tr{border:1px solid var(--line);margin:0 0 10px;background:#fff}tbody th{width:auto;background:var(--l1)}
 td{border:0;padding:6px 12px}td::before{content:attr(data-l);display:block;font-size:12px;color:var(--ink2)}}
@media (prefers-reduced-motion:reduce){.b,.e,.b .mk,.e .ln,.fr,.note{transition:none!important}#cam{transition:none!important}}
"""

JS = r"""
(()=>{
const D=JSON.parse(document.getElementById('wbdata').textContent);
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
const MODES=[{id:'back',name:'Work back',part:'Part 1'},{id:'trust',name:'Add trust',part:'Part 2'},{id:'forward',name:'Walk forward',part:'Part 3'},{id:'path',name:'Choose a path',part:'Part 4'}];
let mode=0,idx=0,ind=0;
const stepsOf=m=>m===0?D.steps.filter(s=>s.mode==='back'):m===1?D.steps.filter(s=>s.mode==='trust'):m===2?D.inds[ind].walk:D.journeys;
const cv=$('#cv'),cam=$('#cam'),svg=$('#svg'),card=$('#card'),pop=$('#pop');

function drawnSet(){
  if(mode>=2)return new Set(D.all);
  const s=new Set(),back=stepsOf(0),lim=mode===0?idx:back.length-1;
  for(let i=0;i<=lim;i++)back[i].draw.forEach(x=>s.add(x));
  if(mode===1){const tr=stepsOf(1);for(let i=0;i<=idx;i++)tr[i].draw.forEach(x=>s.add(x))}
  return s;
}
function focusList(){const st=stepsOf(mode)[idx];return mode<2?st.hl:mode===2?st.p:st.lit}
function curDraw(){const st=stepsOf(mode)[idx];return mode<2?new Set(st.draw):new Set()}

/* camera */
let Z={s:1,x:0,y:0};
function bboxOf(ids){let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;ids.forEach(i=>{const b=D.box[i];if(!b)return;x0=Math.min(x0,b[0]);y0=Math.min(y0,b[1]);x1=Math.max(x1,b[0]+b[2]);y1=Math.max(y1,b[1]+b[3])});
  return x0>x1?[0,0,1200,780]:[x0,y0,x1-x0,y1-y0]}
const fitAll=()=>Math.min((cv.clientWidth-24)/1200,(cv.clientHeight-24)/780);
const minS=()=>cv.clientWidth<700?Math.max(fitAll(),0.8):fitAll();
function clampXY(s,x,y){const W=cv.clientWidth,H=cv.clientHeight,bw=1200*s,bh=780*s;
  x=bw<=W?(W-bw)/2:Math.min(16,Math.max(W-bw-16,x));y=bh<=H?(H-bh)/2:Math.min(16,Math.max(H-bh-16,y));return[x,y]}
function setCam(s,x,y,anim){[x,y]=clampXY(s,x,y);Z={s,x,y};cam.style.transition=anim&&!RM?'transform .65s ease':'none';cam.style.transform=`translate(${x}px,${y}px) scale(${s})`}
function camTo(bb,anim){const W=cv.clientWidth,H=cv.clientHeight,p=22;let s=Math.min((W-2*p)/bb[2],(H-2*p)/bb[3]);
  s=Math.max(Math.min(s,mode===2?1.05:1.3),minS());const cx=bb[0]+bb[2]/2,cy=bb[1]+bb[3]/2;setCam(s,W/2-s*cx,H/2-s*cy,anim)}
function zoomBy(f){const W=cv.clientWidth,H=cv.clientHeight,s2=Math.max(fitAll(),Math.min(2.2,Z.s*f));
  setCam(s2,W/2-(W/2-Z.x)*(s2/Z.s),H/2-(H/2-Z.y)*(s2/Z.s),true)}
$('#zin').onclick=()=>zoomBy(1.25);$('#zout').onclick=()=>zoomBy(0.8);$('#zfit').onclick=()=>camTo([0,0,1200,780],true);
$('#zfoc').onclick=()=>camTo(bboxOf(focusList()),true);

/* drag to pan, click to open details */
let drag=null;
cv.addEventListener('pointerdown',ev=>{if(ev.button!==0)return;drag={x:ev.clientX,y:ev.clientY,zx:Z.x,zy:Z.y,moved:false,t:ev.target}});
addEventListener('pointermove',ev=>{if(!drag)return;const dx=ev.clientX-drag.x,dy=ev.clientY-drag.y;
  if(!drag.moved&&Math.hypot(dx,dy)>5){drag.moved=true;cv.classList.add('drag');try{cv.setPointerCapture(ev.pointerId)}catch(e){}}
  if(drag.moved)setCam(Z.s,drag.zx+dx,drag.zy+dy,false)});
addEventListener('pointerup',ev=>{if(!drag)return;const d=drag;drag=null;cv.classList.remove('drag');
  if(!d.moved){const g=d.t.closest&&d.t.closest('.b.on');if(g)openPop(g.dataset.k,g);else hidePop()}});

function openPop(k,g){const I=D.info[k],b=D.box[k];if(!I)return;
  const sub=g.querySelector('.t2')?g.querySelector('.t2').textContent:b[5];
  pop.innerHTML=`<button class="x" type="button" aria-label="Close">&times;</button><p class="k">${esc(I[0])}</p><h4>${esc(b[4])}</h4><p class="c">${esc(sub)}</p><p>${esc(I[1])}</p>`+I[2].map(s=>`<a href="${esc(s[1])}">${esc(s[0])}</a>`).join('');
  pop.hidden=false;const wr=$('.cwrap').getBoundingClientRect(),r=g.getBoundingClientRect();
  let left=r.right-wr.left+8,top=r.top-wr.top;if(left+300>wr.width)left=Math.max(8,r.left-wr.left-308);
  if(left<8)left=8;top=Math.max(8,Math.min(top,cv.clientHeight-pop.offsetHeight-8));
  pop.style.left=left+'px';pop.style.top=top+'px';pop.querySelector('.x').onclick=hidePop;pop.querySelector('.x').focus({preventScroll:true})}
function hidePop(){pop.hidden=true}
$$('#cam .b').forEach(g=>g.addEventListener('keydown',ev=>{if(ev.key==='Enter'||ev.key===' '){ev.preventDefault();if(g.classList.contains('on'))openPop(g.dataset.k,g)}}));
addEventListener('keydown',ev=>{if(ev.key==='Escape')hidePop()});

/* forward dot */
let raf=0;
function runDot(){cancelAnimationFrame(raf);const dot=$('#dot'),trail=$('#trail');
  if(mode!==2){dot.style.display='none';trail.setAttribute('points','');return}
  const pts=stepsOf(2)[idx].p.map(i=>{const b=D.box[i];return[b[0]+b[2]/2,b[1]+b[3]/2]});
  trail.setAttribute('points',pts.map(p=>p.join(',')).join(' '));dot.style.display='block';
  if(RM){const p=pts[pts.length-1];dot.setAttribute('cx',p[0]);dot.setAttribute('cy',p[1]);return}
  const seg=800,run=seg*(pts.length-1),total=run+900,t0=performance.now();
  const f=now=>{const t=Math.max(0,now-t0)%total;let k,u;if(t>=run){k=pts.length-2;u=1}else{k=Math.floor(t/seg);u=(t-k*seg)/seg}
    u=u<.5?2*u*u:1-Math.pow(-2*u+2,2)/2;const a=pts[k],b=pts[k+1];
    dot.setAttribute('cx',a[0]+(b[0]-a[0])*u);dot.setAttribute('cy',a[1]+(b[1]-a[1])*u);raf=requestAnimationFrame(f)};
  raf=requestAnimationFrame(f)}

/* industry */
function applyInd(){const I=D.inds[ind];
  for(const k in D.box){if(!/^(c_|src_)/.test(k))continue;const t=document.querySelector('#b-'+k+' .t2');if(t)t.textContent=(I.c[k]||I.s[k]||D.box[k][5])}
  $$('.ib').forEach((b,i)=>b.setAttribute('aria-pressed',i===ind))}

/* card */
const srcs=l=>l.length?`<p class="srcs">Sources: ${l.map(s=>`<a href="${esc(s[1])}">${esc(s[0])}</a>`).join('')}</p>`:'';
const archLink=(h,txt)=>`<a class="arch" href="${esc(D.arch)}#trace-${esc(h)}">${esc(txt)}</a>`;
function cardHTML(){const list=stepsOf(mode),st=list[idx],M=MODES[mode],I=D.inds[ind];
  const kick=`${M.part}: ${M.name}${mode===2?' in '+esc(I.name.toLowerCase()):''} · ${mode===3?'Path':'Step'} ${idx+1} of ${list.length}`;
  let h=`<p class="kick">${kick}</p>`;
  if(mode<2){
    const ex=I.ex[st.id];
    h+=`<h3 id="ctitle" tabindex="-1">${esc(st.t)}</h3><p class="plain">${esc(st.p)}</p><div class="opts">`+
      st.o.map(o=>`<div class="opt"><b>${esc(o[0])}</b><span>${esc(o[1])}</span>${o[2].length?`<span class="pcs">${o[2].map(c=>`<a class="pc" href="${esc(c[1])}">${esc(c[0])}</a>`).join('')}</span>`:''}</div>`).join('')+'</div>'+
      `<p class="rule"><b>Decide.</b> ${esc(st.r)}</p><p class="avoid"><b>Avoid.</b> ${esc(st.a)}</p>`+
      (ex?`<p class="ex"><b>In ${esc(I.name.toLowerCase())}.</b> ${esc(ex)}</p>`:'')+
      `<p class="ask"><b>Ask the room.</b> ${esc(st.q)}</p>`+
      `<details><summary>Architect detail</summary><ul>${st.d.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>${srcs(st.src)}</details>`+
      archLink(st.arch,'See this step in the full architecture');
  }else if(mode===2){
    h+=`<h3 id="ctitle" tabindex="-1">${esc(st.t)}</h3><p class="plain">${esc(st.x)}</p>`+
      `<p class="hint">The blue dot carries one record across the board. Switch the industry above to follow another.</p>`+
      (idx===list.length-1?`<p class="rule"><b>Check the loop.</b> The record started at a source and reached a consumer through the same pieces you chose in Part 1. If a step needed something missing from the board, add it now.</p>`:'')+
      archLink(I.arch+'-1',`Follow the ${I.id==='cross'?'customer 360':I.name.toLowerCase()} tour in the full architecture`);
  }else{
    h+=`<div class="pbtns" role="group" aria-label="Paths">${list.map((j,i)=>`<button type="button" class="pbtn" data-j="${i}" aria-pressed="${i===idx}">${esc(j.name)}</button>`).join('')}</div>`+
      `<h3 id="ctitle" tabindex="-1">${esc(st.name)}</h3><p class="plain"><b>Fits when.</b> ${esc(st.fits)}</p>`+
      `<ol class="phases">${st.ph.map(p=>`<li><b>${esc(p[0])}</b><ul>${p[1].map(x=>`<li>${esc(x)}</li>`).join('')}</ul></li>`).join('')}</ol>`+
      `<p class="rule"><b>Defer.</b> ${esc(st.defer)}</p><p class="rule"><b>Move on when.</b> ${esc(st.sig)}</p><p class="avoid"><b>Watch for.</b> ${esc(st.watch)}</p>`+
      `<details><summary>Sources</summary>${srcs(st.src)}</details>`+
      (st.id==='sovereign'?`<a class="arch" href="${esc(D.arch)}#reading-government">See the UAE and GCC regulation cards</a>`:'');
  }
  const last=mode===3&&idx===list.length-1,first=mode===0&&idx===0;
  const nxt=idx<list.length-1?'Next':mode<3?`Next: ${MODES[mode+1].name}`:'Next';
  h+=`<div class="cnav"><button class="btn" type="button" id="cprev" ${first?'disabled':''}>Back</button><button class="btn pri" type="button" id="cnext" ${last?'disabled':''}>${nxt}</button></div>`;
  return h}

function render(anim=true,focusCard=false){
  const list=stepsOf(mode);idx=Math.max(0,Math.min(idx,list.length-1));
  const drawn=drawnSet(),foc=new Set(focusList()),cd=curDraw();
  svg.classList.toggle('strong',mode>=2);
  $$('#cam [data-k]').forEach(el=>{const k=el.dataset.k,on=drawn.has(k),isE=el.classList.contains('e');
    el.classList.toggle('on',on);
    const hl=on&&(isE?cd.has(k):foc.has(k)||(k==='fresh'&&mode===0&&idx===1));
    el.classList.toggle('hl',hl&&!isE);
    el.classList.toggle('dim',on&&!hl&&!(k==='lakenote'||(k==='fresh'&&mode<2)))});
  $$('.tab').forEach((t,i)=>t.setAttribute('aria-pressed',i===mode));
  $('#dots').innerHTML=list.map((s,i)=>`<button class="dot ${i<idx?'done':''} ${i===idx?'cur':''}" type="button" data-i="${i}" aria-label="${mode===3?'Path':'Step'} ${i+1}: ${esc(s.t||s.name)}" ${i===idx?'aria-current="step"':''}></button>`).join('');
  card.innerHTML=cardHTML();
  $('#cprev').onclick=prev;$('#cnext').onclick=next;
  $$('.pbtn').forEach(b=>b.onclick=()=>{idx=+b.dataset.j;render(true,true)});
  hidePop();runDot();
  requestAnimationFrame(()=>camTo(bboxOf([...foc]),anim));
  const h=mode===0?`#back-${idx+1}`:mode===1?`#trust-${idx+1}`:mode===2?`#forward-${D.inds[ind].id}-${idx+1}`:`#path-${list[idx].id}`;
  if(location.hash!==h)history.replaceState(null,'',h);
  if(focusCard){card.scrollTop=0;const t=$('#ctitle');if(t)t.focus({preventScroll:true})}
}
function next(){const list=stepsOf(mode);if(idx<list.length-1)idx++;else if(mode<3){mode++;idx=0}render(true,true)}
function prev(){if(idx>0)idx--;else if(mode>0){mode--;idx=stepsOf(mode).length-1}render(true,true)}
$$('.tab').forEach((t,i)=>t.onclick=()=>{mode=i;idx=0;render(true,true)});
$('#dots').addEventListener('click',ev=>{const b=ev.target.closest('.dot');if(b){idx=+b.dataset.i;render(true,true)}});
$$('.ib').forEach((b,i)=>b.onclick=()=>{ind=i;applyInd();render(true)});
addEventListener('keydown',ev=>{if(ev.target.closest('input,textarea,select,summary'))return;
  if(ev.key==='ArrowRight'&&ev.target.closest('#wb')){next();ev.preventDefault()}if(ev.key==='ArrowLeft'&&ev.target.closest('#wb')){prev();ev.preventDefault()}});
let rt=0;addEventListener('resize',()=>{clearTimeout(rt);rt=setTimeout(()=>camTo(bboxOf(focusList()),false),120)});

function fromHash(){const h=location.hash;let m;
  if((m=h.match(/^#(back|trust)-(\d+)$/))){mode=m[1]==='back'?0:1;idx=+m[2]-1;return true}
  if((m=h.match(/^#forward-([a-z]+)-(\d+)$/))){const i=D.inds.findIndex(x=>x.id===m[1]);if(i>=0)ind=i;mode=2;idx=+m[2]-1;return true}
  if((m=h.match(/^#path-([a-z-]+)$/))){const i=D.journeys.findIndex(j=>j.id===m[1]);if(i>=0){mode=3;idx=i;return true}}
  if((m=h.match(/^#reading-([a-z]+)$/))){const i=D.inds.findIndex(x=>x.id===m[1]);if(i>=0)ind=i;return true}
  return false}
fromHash();applyInd();render(false);
addEventListener('hashchange',()=>{if(fromHash()){applyInd();render(true)}});
if(document.fonts&&document.fonts.ready)document.fonts.ready.then(()=>camTo(bboxOf(focusList()),false));
})();
"""

page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Architecture whiteboarding: from the decision back to the data</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@300;400;600&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<header class="top"><div class="wrap tb"><span><b>IBM</b> data and AI platform</span><span>Architecture whiteboarding · <a href="{e(ARCH)}">Full architecture</a></span></div></header>
<main>
<section class="band"><div class="wrap hg"><div>
<h1>Draw the architecture backwards, from the decision to the data</h1>
<p class="lead">Most data platforms are designed from the sources up, and end with tables nobody uses. This board starts with the people and systems that use data. Each step asks one question, explains the reasoning, and draws the piece that answers it, until you reach the source systems. Then one record walks forward to prove the design holds.</p>
<ol class="parts"><li><b>1. Work back</b>From consumers to sources in eight decisions.</li><li><b>2. Add trust</b>Data intelligence, security, AI governance, build and run.</li><li><b>3. Walk forward</b>Follow one record end to end, per industry.</li><li><b>4. Choose a path</b>Start small, start big, modernize or stay sovereign.</li></ol>
</div><nav class="toc" aria-label="Sections"><a href="#wb">Whiteboard</a><a href="#patterns">Integration patterns</a><a href="#repos">Repository chooser</a><a href="#session">Run a live session</a><a href="#sources">Sources</a><a href="{e(ARCH)}">Full architecture</a></nav></div></section>
<section class="band gray" id="wb" aria-label="Whiteboard"><div class="wrap">
<div class="ctl"><div class="tabs" role="group" aria-label="Parts">{''.join(f'<button class="tab" type="button" aria-pressed="{"true" if i == 0 else "false"}"><span class="n">{i + 1}</span>{n}</button>' for i, n in enumerate(["Work back", "Add trust", "Walk forward", "Choose a path"]))}</div>
<div class="dots" id="dots" role="group" aria-label="Steps"></div></div>
<div class="ctl"><span class="il" id="indl">Industry</span><div class="inds" role="group" aria-labelledby="indl">{ind_btns}</div></div>
<div class="wb"><div class="cwrap"><div class="cv" id="cv">{board()}</div>
<div class="pop" id="pop" hidden role="dialog" aria-label="Details"></div>
<div class="tools"><ul class="legend"><li><i style="border-color:#8a3ffc"></i>Seconds</li><li><i style="border-color:#007d79"></i>Minutes</li><li><i style="border-color:#0f62fe"></i>Hours</li><li><i style="border-color:#6f6f6f;border-top-style:dashed"></i>Query in place</li><li><i style="border-color:#393939;border-top-style:dotted"></i>Same copy, no move</li><li><i style="border-color:#6f6f6f"></i>Serving</li></ul>
<div class="zoom"><button class="btn" id="zout" type="button" aria-label="Zoom out">&minus;</button><button class="btn" id="zin" type="button" aria-label="Zoom in">+</button><button class="btn" id="zfoc" type="button">This step</button><button class="btn" id="zfit" type="button">Whole board</button></div></div>
<p class="hint">Drag to move around the board. Click or tap any box for details and sources.</p></div>
<aside class="card" id="card" aria-live="polite"></aside></div>
</div></section>
<section class="band" id="patterns"><div class="wrap"><h2>Integration and access patterns</h2>
<p class="lead">Each pattern answers one question from the board. Pick by the consumer's freshness budget and the source type, then map to the IBM product.</p>
<div class="tw"><table><thead><tr><th scope="col">Pattern</th><th scope="col">What it does</th><th scope="col">Choose when</th><th scope="col">Avoid when</th><th scope="col">IBM products</th><th scope="col">Typical freshness</th></tr></thead><tbody>{pat_rows}</tbody></table></div></div></section>
<section class="band gray" id="repos"><div class="wrap"><h2>Repository chooser: when to use which store</h2>
<p class="lead">Store each fact once as the source of truth, in the store that fits how it is read and written. Everything else is a derived view with lineage.</p>
<div class="tw"><table><thead><tr><th scope="col">Store</th><th scope="col">Use it for</th><th scope="col">Not for</th><th scope="col">IBM option</th></tr></thead><tbody>{repo_rows}</tbody></table></div></div></section>
<section class="band" id="session"><div class="wrap"><h2>Run it as a live whiteboarding session</h2>
<p class="lead">The same board works in a workshop. The architect draws; the room supplies the decisions. Plan for about 90 minutes.</p>
<ol class="steps">
<li>Before the session, choose the industry reading and share this page, so attendees can see where the board ends up.</li>
<li>Start with five empty rows: who uses the data, how they reach it, where it lives, how it gets in, and where it comes from.</li>
<li>Fill the top row first. Use each step's "Ask the room" question and write the answers on sticky notes before naming any product.</li>
<li>Give each consumer a freshness colour. Most rooms find fewer needs measured in seconds than they expected.</li>
<li>Only then place IBM building blocks on the rows, one decision at a time, saying why out loud.</li>
<li>Wrap the board in data intelligence, security, AI governance, build and run, then walk one real record forward to find gaps.</li>
<li>Close by choosing a path (start small, start big, modernize or sovereign) and agreeing on the first 90 days and their owners.</li>
</ol>{wb_link}</div></section>
<section class="band gray" id="sources"><div class="wrap"><h2>Sources</h2>
<p class="lead">Product statements link to IBM, Red Hat, Confluent and HashiCorp pages. Regulations are on the full architecture page, linked to official government sources.</p>
<ol class="srclist">{src_html}</ol></div></section>
</main>
<footer><div class="wrap">Companion to the <a href="{e(ARCH)}">interactive reference architecture</a>. Industry examples use generic roles, not real organizations.</div></footer>
<script type="application/json" id="wbdata">{json.dumps(D, ensure_ascii=False).replace("</", "<\\/")}</script>
<script>{JS}</script>
</body></html>"""
OUT.write_text(page, encoding="utf-8")
print("wrote", OUT, len(page.encode()), "bytes")
