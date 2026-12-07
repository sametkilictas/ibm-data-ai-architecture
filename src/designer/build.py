"""Build designer.html: design a data and AI architecture part by part.

Usage: python3 designer/build.py ARCH_HREF WB_HREF OUT [--artifact]
Reads the shared model, whiteboard content and deployment facts; changes none of them.
"""
import json
import pathlib
import sys

_here = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_here.parent))
sys.path.insert(0, str(_here.parent / "whiteboarding"))

VIEWER = "--artifact" in sys.argv
sys.argv = [a for a in sys.argv if a != "--artifact"]
ARCH = sys.argv[1] if len(sys.argv) > 1 else "index.html"
WB = sys.argv[2] if len(sys.argv) > 2 else "whiteboarding.html"
OUT = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else _here.parent / "designer.html"

import model as A  # noqa: E402
import wb2_model as M  # noqa: E402
import wb2_content as C  # noqa: E402
import deploy as DP  # noqa: E402
from theme import (themify, theme_vars, HEADER_CSS, header, HEAD_JS, PAGE_JS, footer_line, meta_tags, page_title, SITE)  # noqa: E402

N = M.N
info = {k: list(v) for k, v in A.INFO.items() if k in N}
info.update({k: list(v) for k, v in C.INFO2.items()})

COL_BY_KIND = {"b": "blue", "m": "purple", "p": "teal", "s": "purple", "src": "gray", "cube": "blue", "ai": "red"}
COL_BY_PARENT = {"data": "blue", "ctrl": "purple", "ai": "red", "g": "gray", "slab": "blue"}


def colour(k):
    n = N[k]
    if n["k"] in COL_BY_KIND:
        return COL_BY_KIND[n["k"]]
    if n["c"]:
        return COL_BY_PARENT.get(n["k"], "gray")
    par = N.get(n["p"]) if n.get("p") else None
    return COL_BY_PARENT.get(par["k"], "gray") if par else "gray"


def group_name(k):
    n = N[k]
    if n["c"]:
        return "Layers"
    if n.get("p") and n["p"] in N:
        return N[n["p"]]["t"]
    return "Sources" if n["k"] == "src" else "Other parts"


cat = []
for k, n in N.items():
    I = info.get(k, ["", "", "", None])
    cat.append(dict(id=k, n=n["t"].replace("\n", " "), s=(n.get("s") or "").replace("\n", " "), g=group_name(k), col=colour(k),
                    shape="group" if n["c"] else ("cyl" if k in M.CYL else "box"), x=n["x"], y=n["y"], w=n["w"], h=n["h"], p=n.get("p"),
                    t=I[0], d=I[1], r=I[2], u=I[3]))
# the infrastructure layer is drawn as a slab on the whiteboard; here it is an ordinary layer
for c in cat:
    if c["id"] == "p_infra":
        S = M.SLAB
        c.update(x=S["x0"], y=S["y0"] - 32, w=S["x1"] - S["x0"], h=S["y1"] - S["y0"] + 58)
for c in cat:  # leave room for the layer's title above the infrastructure parts
    if c["p"] == "p_infra":
        c["y"] += 12

# decision points each part belongs to
dec = {}
for s in C.STEPS:
    for o in s["opts"]:
        for nid in C.DMAP[s["id"]].get(o[0], []):
            d = dec.setdefault(nid, [])
            if not d or d[-1]["st"] != s["id"]:
                d.append(dict(st=s["id"], o=[]))
            d[-1]["o"].append(o[0])

import dz_rules as R  # noqa: E402

conn = [list(c) for c in R.CONN]
seen = set()
for a_, b_, k_, l_, w_ in conn:
    assert a_ in N and b_ in N, ("unknown part in CONN", a_, b_)
    assert k_ in ("s", "m", "h", "v", "meta", "pol", "f", "z", "plain"), k_
    assert (a_, b_) not in seen, ("duplicate", a_, b_)
    seen.add((a_, b_))
for k_, v_ in R.DEPS.items():
    assert k_ in N, k_
    for d_ in v_:
        assert all(x in N for x in d_[0].split("|")) and d_[1] in ("need", "want"), d_
nei = {}
for a_, b_, k_, l_, w_ in conn:
    nei.setdefault(a_, []).append(dict(to=b_, k=k_, l=l_, t=w_, dir="out"))
    nei.setdefault(b_, []).append(dict(to=a_, k=k_, l=l_, t=w_, dir="in"))
deps = {k_: [list(d_) for d_ in v_] for k_, v_ in R.DEPS.items()}
# Some parts take only what the reference connects to them (dz_core.js refuses the rest). Whatever such a part
# needs, or whatever needs it, must therefore be a reference connection, or the designer would refuse its own advice.
import re  # noqa: E402
STRICT = set(re.findall(r"if\(b==='(\w+)'\)return r\('no'", (_here / "dz_core.js").read_text(encoding="utf-8")))
assert STRICT, "expected the parts with strict inputs in dz_core.js"
_pairs = {(a_, b_) for a_, b_, *_ in conn} | {(b_, a_) for a_, b_, *_ in conn}
for k_, v_ in R.DEPS.items():
    for d_ in v_:
        for x_ in d_[0].split("|"):
            if d_[1] == "need" and (k_ in STRICT or x_ in STRICT):
                assert (k_, x_) in _pairs, f"{N[k_]['t']} needs {N[x_]['t']}, but the designer refuses that connection. Add the pair to CONN in dz_rules.py."

lit = {k: (v if v else [c["id"] for c in cat]) for k, v in C.LIT.items()}
journeys = [dict(id=j["id"], name=j["name"], fits=j["fits"]) for j in C.JOURNEYS]
steps = [dict(id=s["id"], t=s["title"], mode=s["mode"], ask=s.get("ask", ""), rule=s.get("rule", ""), avoid=s.get("avoid", ""),
              opts=[[o[0], o[1]] for o in s["opts"]]) for s in C.STEPS]
dep = {k: DP.P[v]["runs"] for k, v in DP.NODE.items()}
alt = {k: dict(t=DP.P[v]["alt"]["t"], s=DP.P[v]["alt"]["s"], name=DP.P[v]["alt"]["title"], of=DP.P[v]["name"])
       for k, v in DP.NODE.items() if DP.P[v].get("alt")}

D = dict(cat=cat, dec=dec, conn=conn, deps=deps, nei=nei, lit=lit, journeys=journeys, steps=steps, dmap=C.DMAP, dep=dep, alt=alt,
         site=SITE, arch=ARCH, wb=WB, checked=DP.CHECKED, W=M.W, H=M.H + 160)
DATA = json.dumps(D, ensure_ascii=False).replace("</", "<\\/")

CSS = (_here / "designer.css").read_text(encoding="utf-8")
JS = "(()=>{\n" + (_here / "dz_route.js").read_text(encoding="utf-8") + "\n" + (_here / "dz_core.js").read_text(encoding="utf-8") + "\n" + (_here / "dz_io.js").read_text(encoding="utf-8") + "\n})();"
if VIEWER and (_here / "dz_viewer.js").exists():  # optional hook for hosts that only allow downloads through their own save prompt
    JS = (_here / "dz_viewer.js").read_text(encoding="utf-8") + "\n" + JS
CSS_ALL = theme_vars() + themify(CSS + HEADER_CSS)
HEADER = header("dz", ARCH, WB, dz_href="#dz")
e = lambda x: str(x).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
legend = "".join(f'<li><i class="lk-{k}"></i>{e(t)}</li>' for k, t in [("s", "Seconds"), ("m", "Minutes"), ("h", "Hours"), ("v", "Serving"), ("meta", "Metadata and context"), ("pol", "Policy"), ("f", "Query in place"), ("z", "Same copy, no move"), ("plain", "Plain")])

page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{page_title("dz")}</title>{meta_tags("dz")}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@300;400;600&display=swap" rel="stylesheet">
<style>{CSS_ALL}</style>{HEAD_JS}</head><body class="dzpage">
{HEADER}
<main id="dz">
<div class="dzhead"><h1><span class="eyebrow">Data and AI architecture designer</span><span class="dzh1">Design your own architecture, one part at a time</span></h1>
<p class="dzlead">Add parts from the catalogue or draw your own. Each IBM part brings its decision points, guidance and where it can run. Save it as draw.io, a picture and a decision record.</p></div>
<div class="dzbar" role="toolbar" aria-label="Design tools">
<label class="dztitle"><span class="sr">Design name</span><input id="dztitle" type="text" value="" placeholder="Untitled design" autocomplete="off"></label>
<span class="dzgrp"><button class="btn" type="button" id="dznew">New</button><button class="btn" type="button" id="dztpl" aria-haspopup="true" aria-expanded="false">Start from</button><button class="btn" type="button" id="dzopen">Open file</button><input type="file" id="dzfile" accept=".json,.drawio,.xml,.svg" hidden></span>
<span class="dzgrp"><button class="btn" type="button" id="dzundo" aria-label="Undo" title="Undo (Ctrl+Z)">Undo</button><button class="btn" type="button" id="dzredo" aria-label="Redo" title="Redo (Ctrl+Y)">Redo</button><button class="btn" type="button" id="dzdup" title="Duplicate (Ctrl+D)">Duplicate</button><button class="btn" type="button" id="dzdel" title="Delete (Del)">Delete</button><button class="btn" type="button" id="dzconn" aria-pressed="false" title="Click one part, then another">Connect</button></span>
<label class="dzrun">Where it runs <select id="dzrun"><option value="any">Any</option><option value="cloud">Managed cloud</option><option value="self">Self-managed</option><option value="country">In-country</option></select></label>
<span class="dzgrp dzright"><button class="btn" type="button" id="dzshare">Share link</button><button class="btn pri" type="button" id="dzexp" aria-haspopup="true" aria-expanded="false">Save and export</button></span>
<div class="dzmenu" id="dztplmenu" hidden></div><div class="dzmenu" id="dzexpmenu" hidden></div>
</div>
<div class="dzwrap">
<aside class="dzpal" aria-label="Parts and shapes"><label class="dzsearch"><span class="sr">Search parts</span><input id="dzq" type="search" placeholder="Search parts" autocomplete="off"></label><div id="dzlist"></div></aside>
<div class="dzcv" id="dzcv"><svg id="dzsvg" role="application" aria-label="Design canvas" tabindex="0"><defs id="dzdefs"></defs><g id="dcam"><g id="gL"></g><g id="eL"></g><g id="nL"></g><g id="xL"></g><g id="oL"></g></g></svg>
<div class="dzempty" id="dzempty"></div><div class="dzcoach" id="dzcoach" role="status" aria-live="polite" hidden></div>
<div class="dzarrg" id="dzarrg" role="group" aria-label="Layout" hidden><button class="btn sm" type="button" id="dzarr" title="Place every part where the full architecture puts it, each in its own layer, with even spacing">Arrange</button><span class="dzsp" role="group" aria-label="Spacing for Arrange"><button type="button" data-sp="standard" aria-pressed="true" title="Compact: parts, layers and lines close but clear">Standard</button><button type="button" data-sp="spacious" aria-pressed="false" title="More room between parts, layers and lines">Spacious</button></span><label class="dzauto" title="Place each new part by the full architecture and keep the layout tidy"><input type="checkbox" id="dzauto"> Keep arranged</label></div>
<div class="dzzoom" role="group" aria-label="Zoom"><button class="btn" type="button" id="dzzout" aria-label="Zoom out" title="Zoom out">&minus;</button><button class="btn" type="button" id="dzzin" aria-label="Zoom in" title="Zoom in">+</button><button class="btn" type="button" id="dzfit" title="Show the whole design">Fit</button></div>
<p class="dzhint" id="dzhint">Drag to move. Pull a blue dot to connect. Shift-click to select several. Drag the background to pan; Ctrl or pinch to zoom.</p></div>
<aside class="dzside" aria-label="Guidance and properties"><div class="dztabs" role="tablist"><button role="tab" class="dztab" id="tab-guide" aria-selected="true" aria-controls="pan-guide">Guide</button><button role="tab" class="dztab" id="tab-style" aria-selected="false" aria-controls="pan-style">Style</button><button role="tab" class="dztab" id="tab-review" aria-selected="false" aria-controls="pan-review">Review <span class="dzbadge" id="dzbadge"></span></button></div>
<div class="dzpanel" role="tabpanel" id="pan-guide" aria-labelledby="tab-guide"></div><div class="dzpanel" role="tabpanel" id="pan-style" aria-labelledby="tab-style" hidden></div><div class="dzpanel" role="tabpanel" id="pan-review" aria-labelledby="tab-review" hidden></div></aside>
</div>
<div class="dzlegrow"><ul class="legend dzleg">{legend}</ul><label class="dzlbl"><input type="checkbox" id="dzlabels" checked> Labels on arrows</label></div>
<p class="dzsave" id="dzsave" aria-live="polite"></p>
</main>
<section class="band gray" id="dzabout"><div class="wrap"><h2>How the designer works</h2>
<ul class="dzhow"><li><b>Parts with guidance.</b> Every IBM part on the full architecture is in the catalogue. Add one and the Guide tab shows what it is, the decision points it belongs to, where it can run and the parts it usually connects to, one click away.</li>
<li><b>Your own shapes.</b> Boxes, data stores, actors, decisions, layers, notes and free text for anything outside the catalogue. Link a shape to a catalogue part later to get its guidance.</li>
<li><b>A design review.</b> The Review tab checks the design as you build: agents without guardrails, tables without a catalog, sources that reach people without data protection rules, and more.</li>
<li><b>Save and share.</b> Export a draw.io file you can keep editing in diagrams.net, Confluence or VS Code, a PNG or SVG picture, a decision record in Markdown, or print to PDF. A share link reopens the same design. Your work also saves in this browser as you go.</li></ul>
<p>The designer reads the same parts, connections and deployment facts as the <a href="{e(ARCH)}">full architecture</a> and the <a href="{e(WB)}">whiteboarding guide</a>. Designs stay in your browser unless you export or share them.</p></div></section>
<footer class="pfoot"><div class="wrap">{footer_line()} Companion to the <a href="{e(ARCH)}">interactive reference architecture</a>.</div></footer>
<dialog id="dzdlg" class="dlg" aria-labelledby="dzdlgt"><div class="dlgin" id="dzdlgin"></div></dialog>
<div id="dzprint" aria-hidden="true"></div>
<script type="application/json" id="dzdata">{DATA}</script>
<script>{PAGE_JS}</script>
<script>{JS}</script>
</body></html>
"""
OUT.write_text(page, encoding="utf-8")
print("wrote", OUT, len(page))
