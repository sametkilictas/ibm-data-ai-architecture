import json, sys, pathlib, html, math
_here = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_here))
sys.path.insert(0, str(_here.parent))
import wb2_model as M
from theme import themify, theme_vars, HEADER_CSS, header, HEAD_JS, PAGE_JS, FONT_HEAD, SOURCES_PAGE, footer_line, meta_tags, page_title
import wb2_content as C
A = M.A
from industries import INDUSTRIES as ARCH_INDS
from answers import ANSWERS
from rulesteps import RULE_STEPS
from facts import FACTS

VIEWER = "--artifact" in sys.argv
sys.argv = [a for a in sys.argv if a != "--artifact"]
ARCH = sys.argv[1] if len(sys.argv) > 1 else "index.html"
OUT = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else _here / "whiteboarding.html"
e = lambda s: html.escape(str(s), quote=True)
N, E, SRC = M.N, M.E, C.SRC
FCOL = {"s": "#d02670", "m": "#198038", "h": "#0f62fe", "v": "#6f6f6f", "meta": "#8a3ffc", "pol": "#007d79", "f": "#6f6f6f", "z": "#393939"}

def depth(k):
    d, p = 0, N[k]["p"]
    while p: d += 1; p = N[p]["p"]
    return d

def tlines(n):
    x, y, w, h = n["x"], n["y"], n["w"], n["h"]
    sub = (n.get("s") or "").split("\n")
    cyl = 4 if n.get("_cyl") else 0
    if h >= 100:
        ty = y + 26 + cyl
    else:
        ty = y + h / 2 - (3 if sub[0] else -4) - (len(sub) - 1) * 7 + cyl
    out = f'<text class="t1" x="{x + 10}" y="{ty}">{e(n["t"])}</text>'
    for i, s in enumerate(sub):
        if s: out += f'<text class="t2" x="{x + 10}" y="{ty + 16 + i * 14}">{e(s)}</text>'
    return out

def box(k):
    n = N[k]; x, y, w, h, kind = n["x"], n["y"], n["w"], n["h"], n["k"]
    a = f'id="b-{k}" data-k="{k}" tabindex="0" role="button" aria-label="{e(n["t"])}{": " + e(n["s"].replace(chr(10), " ")) if n.get("s") else ""}"'
    if n["c"] and kind == "slab":
        S = M.SLAB; x0, x1, y0, y1, y2, sk = S["x0"], S["x1"], S["y0"], S["y1"], S["y2"], S["skew"]
        return (f'<g class="b ctn k-slab" {a}><polygon class="sl-top" points="{x0 + sk},{y0} {x1 + sk},{y0} {x1},{y1} {x0},{y1}"/>'
                f'<polygon class="sl-front" points="{x0},{y1} {x1},{y1} {x1},{y2} {x0},{y2}"/><polygon class="sl-side" points="{x1},{y1} {x1 + sk},{y0} {x1 + sk},{y0 + 42} {x1},{y2}"/>'
                f'<path class="mk" d="M{x0 + sk},{y0} L{x1 + sk},{y0} L{x1 + sk},{y0 + 42} L{x1},{y2} L{x0},{y2} L{x0},{y1} Z" pathLength="1"/>'
                f'<text class="ct sl-t" x="{x0 + 14}" y="{y1 + 17}">{e(n["t"])}</text><text class="cs sl-n" x="{x0 + 14}" y="{y1 + 34}">{e(M.SLAB_NOTE)}</text></g>')
    if n["c"]:
        return (f'<g class="b ctn k-{kind}" {a}><rect class="sh" x="{x + 5}" y="{y + 5}" width="{w}" height="{h}"/><rect class="bx" x="{x}" y="{y}" width="{w}" height="{h}"/>'
                f'<rect class="band" x="{x}" y="{y}" width="{w}" height="4"/><rect class="mk" x="{x}" y="{y}" width="{w}" height="{h}" pathLength="1"/>'
                f'<text class="ct" x="{x + 14}" y="{y + 25}">{e(n["t"])}</text><text class="cs" x="{x + 14}" y="{y + 42}">{e(n.get("s") or "")}</text></g>')
    if kind == "cube":
        cx, cy, s = n["cx"], 1372, 26
        top = f"{cx},{cy - 14} {cx + s},{cy - 1} {cx},{cy + 12} {cx - s},{cy - 1}"
        left = f"{cx - s},{cy - 1} {cx},{cy + 12} {cx},{cy + 40} {cx - s},{cy + 27}"
        right = f"{cx + s},{cy - 1} {cx},{cy + 12} {cx},{cy + 40} {cx + s},{cy + 27}"
        return (f'<g class="b k-cube cb-{k}" {a}><rect class="bx hit" x="{n["x"]}" y="{n["y"]}" width="{n["w"]}" height="{n["h"]}"/>'
                f'<polygon class="cf-l" points="{left}"/><polygon class="cf-r" points="{right}"/><polygon class="cf-t" points="{top}"/>'
                f'<path class="mk" d="M{cx},{cy - 14} L{cx + s},{cy - 1} L{cx + s},{cy + 27} L{cx},{cy + 40} L{cx - s},{cy + 27} L{cx - s},{cy - 1} Z" pathLength="1"/>'
                f'<text class="t1" x="{cx}" y="1428" text-anchor="middle">{e(n["t"])}</text><text class="t2" x="{cx}" y="1442" text-anchor="middle">{e(n["s"])}</text></g>')
    if kind == "s":
        return (f'<g class="b k-s" {a}><rect class="bx" x="{x}" y="{y}" width="{w}" height="{h}"/><rect class="mk" x="{x}" y="{y}" width="{w}" height="{h}" pathLength="1"/>'
                f'<text class="t1" x="{x + w / 2}" y="{y + h / 2 + 4}" text-anchor="middle">{e(n["t"])}</text></g>')
    if k in M.CYL:
        n["_cyl"] = True; ry = 6
        body = f"M{x},{y + ry} A{w / 2},{ry} 0 0 0 {x + w},{y + ry} L{x + w},{y + h - ry} A{w / 2},{ry} 0 0 1 {x},{y + h - ry} Z"
        return (f'<g class="b k-{kind} cyl" {a}><path class="bx" d="{body}"/><path class="mk" d="{body}" pathLength="1"/>'
                f'<path class="lid" d="M{x},{y + ry} A{w / 2},{ry} 0 0 0 {x + w},{y + ry}"/>{tlines(n)}</g>')
    return (f'<g class="b k-{kind}" {a}><rect class="bx" x="{x}" y="{y}" width="{w}" height="{h}"/><rect class="mk" x="{x}" y="{y}" width="{w}" height="{h}" pathLength="1"/>'
            f'{tlines(n)}</g>')

def rpath(pts, r=16):
    if len(pts) == 2:
        return f"M{pts[0][0]},{pts[0][1]} L{pts[1][0]},{pts[1][1]}"
    d = f"M{pts[0][0]},{pts[0][1]}"
    for i in range(1, len(pts) - 1):
        (ax, ay), (bx, by), (cx, cy) = pts[i - 1], pts[i], pts[i + 1]
        l1, l2 = math.hypot(bx - ax, by - ay), math.hypot(cx - bx, cy - by)
        rr = min(r, l1 / 2, l2 / 2)
        p = (bx - (bx - ax) / l1 * rr, by - (by - ay) / l1 * rr); q = (bx + (cx - bx) / l2 * rr, by + (cy - by) / l2 * rr)
        d += f" L{p[0]:.1f},{p[1]:.1f} Q{bx},{by} {q[0]:.1f},{q[1]:.1f}"
    return d + f" L{pts[-1][0]},{pts[-1][1]}"

def edge(k):
    ed = E[k]; kind = ed["k"]
    pl = ' pathLength="1"' if kind not in ("f", "z", "meta") else ""
    head = A.EDGES[k]["head"] if k in A.EDGES else True
    mk = f' marker-end="url(#ar-{kind})"' if head else ""
    if head == "both": mk += f' marker-start="url(#ar-{kind})"'
    labs = ""
    if k in A.EDGES:
        for lx, ly, txt, anc in A.EDGES[k]["labels"]:
            if ly >= 1050: ly += M.DY
            labs += f'<text class="lb" x="{lx}" y="{ly}" text-anchor="{anc}">{e(txt)}</text>'
    return f'<g class="e f-{kind}" id="e-{k}" data-k="{k}"><path class="ln" d="{rpath(ed["pts"])}"{pl}{mk}/>{labs}</g>'

STEPS = C.STEPS
PINS = "".join(f'<g class="pin" id="pin-{i}" data-i="{i}" tabindex="0" role="button" aria-label="Decision point {i + 1}: {e(s["title"])}"><circle class="pr" cx="{s["pin"][0]}" cy="{s["pin"][1]}" r="20"/>'
               f'<circle cx="{s["pin"][0]}" cy="{s["pin"][1]}" r="13"/><text x="{s["pin"][0]}" y="{s["pin"][1] + 4.5}" text-anchor="middle">{i + 1}</text></g>' for i, s in enumerate(STEPS))

def board():
    defs = "".join(f'<marker id="ar-{k}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse"><path d="M0,0.5 L9,5 L0,9.5 Q2,5 0,0.5 z" fill="{c}"/></marker>' for k, c in FCOL.items())
    ctn = sorted([k for k in N if N[k]["c"]], key=lambda k: (0 if N[k]["k"] == "slab" else 1, depth(k)))
    bxs = [k for k in N if not N[k]["c"]]
    fresh = '<g class="fr" data-k="fresh">' + "".join(f'<rect x="{N[k]["x"]}" y="{N[k]["y"]}" width="7" height="{N[k]["h"]}" fill="{FCOL[v]}"/>' for k, v in M.FRESH.items()) + "</g>"
    return (f'<svg id="svg" role="img" aria-labelledby="svgt"><title id="svgt">Whiteboard with the same containers as the full architecture: watsonx.data intelligence on top, sources on the left, integration, IBM Confluent and master data in the middle, watsonx.data on the right, governance, Orchestrate, people and apps, models, build and secure below, on a Red Hat OpenShift infrastructure layer.</title>'
            f'<defs>{defs}</defs><g id="cam"><rect class="paper" x="-600" y="-400" width="2600" height="2400"/>'
            + "".join(box(k) for k in ctn) + "".join(edge(k) for k in E) + "".join(box(k) for k in bxs) + fresh +
            f'<circle id="dot" r="9" cx="-50" cy="-50"/><g id="pins">{PINS}</g><g id="co"></g></g></svg>')

# ---------- client data ----------
def chips(lst): return [[lab, SRC[k][1]] for lab, k in lst]
info = {}
for k, v in A.INFO.items():
    if k in N: info[k] = [v[0], v[1], v[2], v[3]]
info.update({k: list(v) for k, v in C.INFO2.items()})
steps = [dict(id=s["id"], mode=s["mode"], t=s["title"], p=s["plain"], o=[[n, w, chips(c)] for n, w, c in s["opts"]], r=s["rule"], a=s["avoid"], q=s["ask"], d=s["detail"],
              draw=s["draw"], hl=s["hl"], arch=s["arch"], src=[[SRC[k][0], SRC[k][1]] for k in dict.fromkeys(s["src"])], co=s["co"], why=s["why"], cmp=s["cmp"], then=s["then"], dm=C.DMAP[s["id"]]) for s in STEPS]
# Part 3 walks the use cases of the full architecture, one list per industry reading. Two parts are drawn differently here:
# OpenShift AI is a container of its own, and the platform strip is the infrastructure slab.
BOARD_ID = {"m_osai": "p_osai", "p_ocp": "p_infra"}


def uc_step(u, st):
    x = st[4] if len(st) > 4 else {}
    on_board = lambda ids: list(dict.fromkeys(BOARD_ID.get(k, k) for k in ids))
    d = dict(t=st[0], x=st[1], p=on_board(st[2]), e=list(st[3]))
    if x.get("f"):
        for k in x["f"]: assert k in FACTS, (u["id"], k)
        d["f"] = x["f"]
    if x.get("st"): d["st"] = x["st"]
    if x.get("sx"): d["sx"] = x["sx"]
    if x.get("sn"): d["sp"] = on_board(x["sn"])
    if st[0] in RULE_STEPS.get(u["id"], []): d["r"] = 1
    for k in d["p"] + d.get("sp", []): assert k in N, ("The board has no part for this tour step", u["id"], st[0], k)
    for k in d["e"]: assert k in E, ("The board has no connection for this tour step", u["id"], st[0], k)
    return d


def use_cases(tours):
    return [dict(dict(id=u["id"], name=u["name"], q=u["q"], a=ANSWERS[u["id"]], who=u["who"], steps=[uc_step(u, st) for st in u["steps"]]),
                 **({"acts": u["acts"]} if u.get("acts") else {})) for u in tours]


UCS = {I["id"]: use_cases(I["tours"] or A.UCS) for I in ARCH_INDS}
assert [I["id"] for I in ARCH_INDS] == [I["id"] for I in C.INDUSTRIES], "The whiteboard and the full architecture list the same industry readings, in the same order."
for I in C.INDUSTRIES:
    assert I["arch"] in [u["id"] for u in UCS[I["id"]]], ("The use case a reading opens with has to be one of its own", I["id"], I["arch"])
inds = [dict(id=I["id"], name=I["name"], c=I["c"], s=I["s"], ex=I["ex"], arch=I["arch"], ucs=UCS[I["id"]]) for I in C.INDUSTRIES]
jour = [dict(id=j["id"], name=j["name"], fits=j["fits"], ph=j["phases"], lit=j["lit"], defer=j["defer"], sig=j["signal"], watch=j["watch"], src=[[SRC[k][0], SRC[k][1]] for k in dict.fromkeys(j["src"])]) for j in C.JOURNEYS]
box_d = {k: [n["x"], n["y"], n["w"], n["h"], n["t"], n.get("s") or "", n["k"], n["p"], 1 if n["c"] else 0] for k, n in N.items()}
for k in N:
    if N[k]["k"] == "cube": box_d[k] = [N[k]["cx"] - 90, 1356, 180, 100, N[k]["t"], N[k]["s"], "cube", N[k]["p"], 0]
allk = list(N) + list(E) + ["fresh"]
for s in STEPS:
    for k in s["draw"] + s["hl"] + [c[0] for c in s["co"]]: assert k in allk, (s["id"], k)
for I in C.INDUSTRIES:
    for k in list(I["c"]) + list(I["s"]): assert k in N, k
for j in C.JOURNEYS:
    for k in (j["lit"] or []): assert k in N, (j["id"], k)
from theme import SITE
FLOWSRC = [N[k]["t"] for k in N if N[k]["k"] == "src"]
FLOWCON = [N[k]["t"] for k in N if N[k].get("p") == "p_people"] + ["Agents", "Data scientists", "Models"]
FLOWPAT = [p[0] for p in C.PATTERNS] + [x[0] for x in C.BLENDS]
D = dict(flowsrc=FLOWSRC, flowcon=FLOWCON, flowpat=FLOWPAT, box=box_d, info=info, steps=steps, inds=inds, journeys=jour, all=allk, arch=ARCH, site=SITE, W=M.W, H=M.H, cubes=[k for k in N if N[k]["k"] == "cube"],
         ends={k: v["ends"] for k, v in E.items()}, srcpage=SOURCES_PAGE)

def pchips(lst): return " ".join(f'<a class="pc" href="{e(SRC[k][1])}">{e(lab)}</a>' for lab, k in lst)
FN = {"s": "Seconds", "m": "Minutes", "h": "Hours", "f": "As fresh as the source"}
pat_rows = "".join(f'<tr><th scope="row">{e(n)}</th><td data-l="What it does">{e(w)}</td><td data-l="Choose when">{e(c)}</td><td data-l="Avoid when">{e(a)}</td><td data-l="IBM products">{pchips(p)}</td>'
                   f'<td data-l="Typical freshness"><span class="fd" style="--c:{FCOL.get(f, "#6f6f6f")}"></span>{FN[f]}</td></tr>' for n, w, c, a, p, f in C.PATTERNS)
blend_rows = "".join(f'<tr><th scope="row">{e(n)}</th><td data-l="What it does">{e(w)}</td><td data-l="Use it when">{e(c)}</td><td data-l="Watch for">{e(r)}</td><td data-l="IBM products">{pchips(p)}</td></tr>' for n, w, c, r, p in C.BLENDS)
blend_rules = "".join(f'<li>{e(x)}</li>' for x in C.BLEND_RULES)
repo_rows = "".join(f'<tr><th scope="row">{e(n)}</th><td data-l="Use it for">{e(u)}</td><td data-l="Not for">{e(a)}</td><td data-l="IBM option">{pchips(p)}</td></tr>' for n, u, a, p in C.REPOS)
# The sources the board cites are listed on the facts page: see used_sources() in wb2_content.py.
ind_btns = "".join(f'<button class="ib" type="button" data-i="{i}" aria-pressed="{"true" if i == 0 else "false"}">{e(I["name"])}</button>' for i, I in enumerate(C.INDUSTRIES))
LEG = [("#d02670", "solid", "Seconds"), ("#198038", "solid", "Minutes"), ("#0f62fe", "solid", "Hours"), ("#6f6f6f", "solid", "Serving"), ("#8a3ffc", "dashed", "Metadata and context"), ("#007d79", "solid;border-top-width:4px", "Policy"), ("#6f6f6f", "dashed", "Query in place"), ("#393939", "dotted", "Same copy, no move")]
legend = "".join(f'<li><i style="border-color:{c};border-top-style:{s}"></i>{t}</li>' for c, s, t in LEG)
# blank board for live sessions: the same containers, empty, with the question each one answers
BLANK_Q = {"p_people": [1, 2], "p_ba": [1], "p_orch": [3], "p_bi": [4], "p_dv": [5], "p_dw": [6], "p_wxd": [3, 5, 6, 7], "p_mdm": [6], "p_int": [8], "p_cf": [8], "p_dint": [10],
           "p_build": [11, 13], "p_gov": [12], "p_models": [12], "p_infra": [14]}
# a question is printed in the box where its pin sits on the live board
for _i, _s in enumerate(C.STEPS, 1):
    for _k, _n in N.items():
        if _n["c"] and _n["p"] is None and _n["k"] != "slab" and _n["x"] <= _s["pin"][0] <= _n["x"] + _n["w"] and _n["y"] <= _s["pin"][1] <= _n["y"] + _n["h"]:
            assert _i in BLANK_Q.get(_k, []), f"The blank board should print question {_i} in {_n['t']}, where its pin sits on the board."
NBACK = sum(1 for st in C.STEPS if st["mode"] == "back")


def blank_svg():
    T = {i + 1: st["title"] for i, st in enumerate(C.STEPS)}
    col = {"ctrl": "#8a3ffc", "data": "#0f62fe", "g": "#525252", "slab": "#da1e28"}
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -96 {M.W} {M.H + 150}" width="{M.W}" height="{M.H + 150}" font-family="IBM Plex Sans, Helvetica Neue, Arial, sans-serif">',
           f'<rect x="0" y="-96" width="{M.W}" height="{M.H + 150}" fill="#fff"/>',
           '<text x="20" y="-58" font-size="26" font-weight="300" fill="#161616">Data and AI architecture whiteboard</text>',
           f'<text x="20" y="-28" font-size="14" fill="#525252">Start at People and apps (1) and work back to the sources ({NBACK}). Then add trust ({NBACK + 1} to {len(C.STEPS)}). Draw a part only when a question needs it.</text>']
    def qs(x, y, nums, wmax):
        # narrow layers wrap their questions, so no line runs past the frame
        import textwrap
        r, yy, fit = [], y, max(18, int((wmax - 46) / 6.4))
        for n in nums:
            lines = textwrap.wrap(T[n], fit) or [T[n]]
            r.append(f'<circle cx="{x + 9}" cy="{yy - 4}" r="9" fill="#0f62fe"/><text x="{x + 9}" y="{yy}" font-size="11" font-weight="600" fill="#fff" text-anchor="middle">{n}</text>'
                     f'<text x="{x + 24}" y="{yy}" font-size="13" fill="#393939">' + "".join(f'<tspan x="{x + 24}" dy="{0 if j == 0 else 16}">{e(t)}</tspan>' for j, t in enumerate(lines)) + '</text>')
            yy += 20 + 16 * (len(lines) - 1)
        return "".join(r)
    for k, n in N.items():
        if n["p"] is not None or not n["c"]: continue
        if n["k"] == "slab":
            S = M.SLAB; x, y, w, h = S["x0"], S["y0"], S["x1"] - S["x0"] + S["skew"], S["y2"] - S["y0"]
        else:
            x, y, w, h = n["x"], n["y"], n["w"], n["h"]
        c = col.get(n["k"], "#525252")
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{c}" stroke-width="1.5"/><rect x="{x}" y="{y}" width="{w}" height="4" fill="{c}"/>'
                   f'<text x="{x + 14}" y="{y + 25}" font-size="15" font-weight="600" fill="#161616">{e(n["t"])}</text>' + qs(x + 14, y + 50, BLANK_Q.get(k, []), w))
    sx = [n for n in N.values() if n["k"] == "src"] + [N["p_cc"]]
    y0, y1 = min(n["y"] for n in sx) - 46, max(n["y"] + n["h"] for n in sx)
    out.append(f'<rect x="20" y="{y0}" width="170" height="{y1 - y0}" fill="none" stroke="#6f6f6f" stroke-width="1.5" stroke-dasharray="6 5"/>'
               f'<text x="34" y="{y0 + 25}" font-size="15" font-weight="600" fill="#161616">Sources</text>'
               f'<circle cx="43" cy="{y0 + 44}" r="9" fill="#0f62fe"/><text x="43" y="{y0 + 48}" font-size="11" font-weight="600" fill="#fff" text-anchor="middle">{NBACK}</text>'
               f'<text x="58" y="{y0 + 48}" font-size="13" fill="#393939">Who owns each?</text>')
    lx, ly = 20, M.H + 24
    out.append(f'<text x="{lx}" y="{ly}" font-size="13" font-weight="600" fill="#161616">Arrow colours</text>')
    xx = lx + 110
    for c, dash, t in LEG:
        d = ' stroke-dasharray="6 4"' if dash == "dashed" else (' stroke-dasharray="2 4"' if dash == "dotted" else "")
        out.append(f'<line x1="{xx}" y1="{ly - 4}" x2="{xx + 28}" y2="{ly - 4}" stroke="{c}" stroke-width="3"{d}/><text x="{xx + 36}" y="{ly}" font-size="13" fill="#393939">{e(t)}</text>')
        xx += 46 + len(t) * 7.2
    out.append("</svg>")
    return "".join(out)
BLANK = blank_svg()
import urllib.parse as _up
_blank_uri = "data:image/svg+xml;charset=utf-8," + _up.quote(BLANK)
wb_link = (f'<figure class="blankfig"><img src="{_blank_uri}" alt="Blank whiteboard: the same containers as the board, empty, each labelled with the numbered question it answers." loading="lazy"></figure>'
           f'<p class="cta"><a class="btn pri" href="{_blank_uri}" download="data-ai-architecture-whiteboard.svg">Download the blank board (SVG)</a> '
           f'<button class="btn" type="button" id="printblank">Print the blank board</button></p>'
           f'<p class="note">The SVG opens in any whiteboard tool that imports images, and prints on A3 landscape.</p><p class="note" id="dlmsg" aria-live="polite"></p>')

CSS = (_here / "wb2.css").read_text()
JS = (_here / "wb2.js").read_text()
if VIEWER and (_here / "wb2_viewer_dl.js").exists():  # optional hook for hosts that only allow downloads through their own save prompt
    JS = JS.replace("{const pbtn=$('#printblank');", (_here / "wb2_viewer_dl.js").read_text() + "{const pbtn=$('#printblank');", 1)
HEADER = header("wb", e(ARCH), "#wb", arch_cls=' class="archl"')
CSS_ALL = theme_vars() + themify(CSS + HEADER_CSS)
page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{page_title("wb")}</title>{meta_tags("wb")}
{FONT_HEAD}
<style>{CSS_ALL}</style>{HEAD_JS}</head><body>
{HEADER}
<main>
<section class="band"><div class="wrap hg"><div>
<h1><span class="eyebrow">Architecture whiteboarding guide for data and AI</span>Draw the architecture backwards, from the decision to the data</h1>
<p class="lead">Most data platforms are designed from the sources up and end with tables nobody uses. This board starts with the people and systems that use data, on the same containers as the full architecture. Each step asks one question, explains the reasoning and draws the part that answers it, down to the source systems and the OpenShift platform underneath. Then a use case walks forward to prove the design holds: the same use cases as the full architecture, picked above the board.</p>
<ol class="parts"><li><b>1. Work back</b>From consumers to sources in nine decisions.</li><li><b>2. Add trust</b>Data intelligence, security, models, build and the platform.</li><li><b>3. Walk forward</b>Follow a use case across the board, step by step.</li><li><b>4. Choose a path</b>Start small, start big, modernize or stay sovereign.</li></ol>
</div><nav class="toc" aria-label="Sections"><a href="#wb">Whiteboard</a><a href="#patterns">Integration patterns</a><a href="#repos">Repository chooser</a><a href="#session">Run a live session</a><a href="{e(ARCH)}">Full architecture</a></nav></div></section>
<section class="band gray" id="wb" aria-label="Whiteboard"><div class="wrap">
<div class="vbar"><button class="vsum" id="vsum" type="button" data-hint="Switch the industry reading and depth here" aria-expanded="false" aria-controls="pick"><span class="vk">Showing</span><span id="vsumt"></span><span class="chev" aria-hidden="true"></span></button>
<div class="acts"><button class="btn" type="button" id="startchk">Where to start?</button><button class="btn" type="button" id="setup">Set up this session</button><button class="btn" type="button" id="record">Your session</button><button class="btn" type="button" id="howto">How to read the board</button><button class="btn" type="button" id="notes" hidden aria-pressed="true">Notes</button><button class="btn pri" type="button" id="present" aria-pressed="false">Present full screen</button></div></div>
<div class="pick" id="pick" hidden>
<div class="ctl"><span class="il" id="indl">Industry</span><div class="inds" role="group" aria-labelledby="indl">{ind_btns}</div></div>
<p class="filt" id="filt" hidden><span id="filtt"></span> <button class="linkbtn" type="button" id="showall">Show everything</button></p></div>
<div class="ucrow"><div class="chips" id="chips" role="group" aria-label="Use cases" data-hint="Pick a use case to walk it on the board"></div>
<p class="ucbar" id="ucbar" aria-live="polite"></p></div>
<div class="ctl partrow"><span class="il" id="partl">Part</span><div class="tabs" role="group" aria-labelledby="partl">{''.join(f'<button class="tab" type="button" data-m="{i}" aria-pressed="{"true" if i == 0 else "false"}"><span class="n">{i + 1}</span>{n}</button>' for i, n in enumerate(["Work back", "Add trust", "Walk forward", "Choose a path"]))}</div>
<div class="dots" id="dots" role="group" aria-label="Steps"></div></div>
<div class="wb"><div class="cwrap"><div class="cv" id="cv">{board()}</div>
<div class="pop" id="pop" hidden role="dialog" aria-label="Details"></div>
<div class="tools"><ul class="legend">{legend}</ul>
<div class="zoom"><button class="btn" id="zout" type="button" aria-label="Zoom out">&minus;</button><button class="btn" id="zin" type="button" aria-label="Zoom in">+</button><button class="btn" id="zfoc" type="button">This step</button><button class="btn" id="zfit" type="button">Whole board</button><button class="btn" id="decview" type="button" aria-pressed="true" hidden>Decisions on board</button></div></div>
<p class="hint">Drag to move around. Click a box for details, or a numbered pin to open its decision guide. Arrow keys step through.</p></div>
<aside class="card" id="card" aria-live="polite"></aside></div>
<div class="pbar" id="pbar"><button class="btn" type="button" id="pprev">Back</button><p class="plab" id="plab" aria-live="polite"></p>
<div class="pzoom"><button class="btn" type="button" id="pkey" aria-expanded="false">Key</button><button class="btn" type="button" id="pzout" aria-label="Zoom out">&minus;</button><button class="btn" type="button" id="pzin" aria-label="Zoom in">+</button><button class="btn" type="button" id="pzfit">Whole board</button></div>
<button class="btn pri" type="button" id="pnext">Next</button></div>
<div class="keypop" id="keypop" hidden><ul class="legend2">{legend}</ul></div>
</div></section>
<section class="band" id="patterns"><div class="wrap"><h2>Integration and access patterns</h2>
<p class="lead">Each pattern answers one question from the board. Pick by the consumer's freshness budget and the source type, then map it to the IBM product.</p>
<div class="tw"><table><thead><tr><th scope="col">Pattern</th><th scope="col">What it does</th><th scope="col">Choose when</th><th scope="col">Avoid when</th><th scope="col">IBM products</th><th scope="col">Typical freshness</th></tr></thead><tbody>{pat_rows}</tbody></table></div></div></section>
<section class="band gray" id="blends"><div class="wrap"><h2>Common blends: one source, many paths</h2>
<p class="lead">A pattern is chosen per flow, not per source. One database can feed analysts in minutes, an agent in seconds and a rare question in place, and one agent can read through four paths in a single answer. These blends come up again and again.</p>
<div class="tw"><table><thead><tr><th scope="col">Blend</th><th scope="col">What it does</th><th scope="col">Use it when</th><th scope="col">Watch for</th><th scope="col">IBM products</th></tr></thead><tbody>{blend_rows}</tbody></table></div>
<h3 class="subh3">Rules that keep blends safe</h3><ul class="rules">{blend_rules}</ul>
<p class="lead small">Record the flows of a session in the flow sheet of <a href="#wb">your session</a>: one row per source, consumer, pattern, freshness and owner.</p></div></section>
<section class="band" id="repos"><div class="wrap"><h2>Repository chooser: when to use which store</h2>
<p class="lead">Store each fact once as the source of truth, in the store that fits how it is read and written. Everything else is a derived view with lineage.</p>
<div class="tw"><table><thead><tr><th scope="col">Store</th><th scope="col">Use it for</th><th scope="col">Not for</th><th scope="col">IBM option</th></tr></thead><tbody>{repo_rows}</tbody></table></div></div></section>
<section class="band gray" id="session"><div class="wrap"><h2>Run it as a live whiteboarding session</h2>
<p class="lead">The same board works in a workshop. Use full screen, step with the arrow keys, and open each decision pin when the room debates a choice. Plan for about 90 minutes.</p>
<ol class="steps">
<li>Before the session, choose the industry reading and the use case above the board, and share this page so attendees can see where the board ends up.</li>
<li>Start with the people and apps container. Use each step's "Ask the room" question and capture answers before naming any product.</li>
<li>Give each consumer a freshness colour. Most rooms find fewer needs measured in seconds than they expected.</li>
<li>Open the decision pin for each step and let the room compare the options and what each one leads to.</li>
<li>Add trust: data intelligence, security, models and the OpenShift platform, then walk the use case forward to find gaps.</li>
<li>Close by choosing a path (start small, start big, modernize or sovereign) and agreeing on the first 90 days and their owners.</li>
</ol>{wb_link}</div></section>
</main>
<div id="blankprint" aria-hidden="true"><img src="{_blank_uri}" alt=""></div>
<footer><div class="wrap">{footer_line()} Companion to the <a href="{e(ARCH)}">interactive reference architecture</a>. Industry examples use generic roles, not real organizations.</div></footer>
<dialog id="dlg" class="dlg" aria-labelledby="dlgt"><div class="dlgin" id="dlgin"></div></dialog>
<script type="application/json" id="wbdata">{json.dumps(D, ensure_ascii=False).replace("</", "<\\/")}</script>
<script>{JS}</script>
<script>{PAGE_JS}</script>
</body></html>"""
OUT.write_text(page, encoding="utf-8")
print("wrote", OUT, len(page.encode()), "bytes")
