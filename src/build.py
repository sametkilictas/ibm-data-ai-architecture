#!/usr/bin/env python3
"""Builds index.html: interactive IBM data and AI reference architecture."""
import sys as _sys
WB_HREF = _sys.argv[1] if len(_sys.argv) > 1 else "whiteboarding.html"
import html, json, pathlib
from model import W, H, NODES, EDGES, INFO, UCS
from industries import INDUSTRIES, R as REGSRC
from samples import GENERIC, industry_samples
from screens import CSS as SCR_CSS
from theme import themify, theme_vars, HEADER_CSS, header, HEAD_JS, PAGE_JS, FONT_HEAD, SOURCES_PAGE, footer_line, meta_tags, page_title, write_site_files
from facts import FACTS
from answers import ANSWERS
from rulesteps import RULE_STEPS

OUT = pathlib.Path(__file__).resolve().parent.parent / "index.html"
esc = lambda s: html.escape(s, quote=True)

SHORT = {"p_ocp": "Red Hat OpenShift", "p_people": "People and apps", "p_models": "Models", "p_build": "Build and secure"}

def defs():
    cols = {"data": "#0f62fe", "meta": "#8a3ffc", "pol": "#007d79"}
    return "<defs>" + "".join(
        f'<marker id="h-{k}" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="8" '
        f'markerHeight="8" orient="auto-start-reverse"><path d="M0,1 L10,5 L0,9 z" fill="{c}"/></marker>'
        for k, c in cols.items()) + "</defs>"

def render_node(i, n):
    x, y, w, h, t, s, k = n["x"], n["y"], n["w"], n["h"], n["t"], n["s"], n["k"]
    name = SHORT.get(i, t)
    if n["c"]:
        out = [f'<g class="n ctn c-{k}" data-id="{i}" tabindex="0" role="button" aria-label="{esc(name)}">',
               f'<rect x="{x}" y="{y}" width="{w}" height="{h}"/>',
               f'<text class="ct" x="{x+12}" y="{y+26}">{esc(t)}</text>',
               f'<text class="cs" x="{x+12}" y="{y+44}">{esc(s)}</text>']
        if i == "p_mdm":
            out.append(f'<text class="badge" x="{x+w-12}" y="{y+26}" text-anchor="end">needs watsonx.data intelligence</text>')
        out.append("</g>")
        return "".join(out)
    out = [f'<g class="n k-{k}" data-id="{i}" tabindex="0" role="button" aria-label="{esc(name)}">',
           f'<rect x="{x}" y="{y}" width="{w}" height="{h}"/>']
    if k == "s":
        out.append(f'<text class="t2 st" x="{x+w/2:.0f}" y="{y+h/2+4:.0f}" text-anchor="middle">{esc(t)}</text>')
    elif s:
        ty = y + h / 2 - 3
        sm = " sm" if w <= 130 else ""
        out.append(f'<text class="t1{sm}" x="{x+12}" y="{ty:.0f}">{esc(t)}</text>')
        out.append(f'<text class="t2" x="{x+12}" y="{ty+17:.0f}">{esc(s)}</text>')
    else:
        out.append(f'<text class="t1" x="{x+12}" y="{y+h/2+5:.0f}">{esc(t)}</text>')
    out.append("</g>")
    return "".join(out)

def render_edge(i, e):
    d = " ".join(f"{a},{b}" for a, b in e["pts"])
    m = f' marker-end="url(#h-{e["k"]})"' if e["head"] else ""
    if e["head"] == "both":  # a two-way line carries a head at each end
        m += f' marker-start="url(#h-{e["k"]})"'
    labels = "".join(f'<text class="lb lb-{e["k"]}" x="{x}" y="{y}" text-anchor="{a}">{esc(t)}</text>'
                     for x, y, t, a in e["labels"])
    return (f'<g class="e k-{e["k"]}" data-e="{i}"><title>{esc(e["title"])}</title>'
            f'<polyline class="hit" points="{d}"/><polyline class="ln" points="{d}"{m}/>{labels}</g>')

def svg():
    parts = [defs()]
    parts += [render_node(i, n) for i, n in NODES.items() if n["c"]]
    parts += [render_edge(i, e) for i, e in EDGES.items()]
    parts += [render_node(i, n) for i, n in NODES.items() if not n["c"]]
    parts.append('<text class="ct" id="srch" x="20" y="312">Sources</text>')
    kids = lambda p: ", ".join(n["t"] for n in NODES.values() if n["p"] == p)
    below = "; ".join(f'{NODES[p]["t"]} ({kids(p)})' for p in ("p_gov", "p_orch", "p_people", "p_models", "p_build"))
    aria = ("Interactive reference architecture. Sources and IBM Content Cortex feed watsonx.data integration, IBM Confluent "
            "and IBM Master Data Management, which land data in the watsonx.data lakehouse. watsonx.data intelligence governs "
            f"data above them. Below them sit {below}.")
    return f'<svg id="dg" class="dg" viewBox="0 0 {W} {H}" role="group" aria-label="{esc(aria)}">' + "".join(parts) + "</svg>"

# ---------- detailed lines: the designer's part-to-part connections, routed when the page is built
DESIGNER = pathlib.Path(__file__).resolve().with_name("designer")
_sys.path.insert(0, str(DESIGNER))
import dz_rules  # noqa: E402

KINDS = {"s": ("Seconds", "Events and changes arrive within seconds."), "m": ("Minutes", "Micro-batches or schedules every few minutes."),
         "h": ("Hours", "Batch loads every hour or less often."), "v": ("Serving", "Answers queries or requests; data is not copied."),
         "meta": ("Metadata and context", "Definitions, lineage and context, not the data itself."), "pol": ("Policy", "Rules and policies applied at this hop."),
         "f": ("Query in place", "The engine reads the data where it lives."), "z": ("Same copy, no move", "Both sides read the same stored copy."),
         "plain": ("Plain", "No freshness class yet.")}
# parts the designer splits finer than this page: Red Hat OpenShift AI serves and registers the models here
DMAP = {"ai_serve": "m_osai", "ai_reg": "m_osai"}


def detail_lines():
    import hashlib, shutil, subprocess
    nodes = [dict(id=k, x=n["x"], y=n["y"], w=n["w"], h=n["h"], shape="group" if n["c"] else "box", t=n["t"], s=n["s"], p=n["p"]) for k, n in NODES.items()]
    edges, seen = [], set()
    for i, c in enumerate(dz_rules.CONN):
        a, b = DMAP.get(c[0], c[0]), DMAP.get(c[1], c[1])
        if a not in NODES or b not in NODES or a == b or (a, b) in seen:
            continue
        seen.add((a, b))
        edges.append(dict(id=f"c{i}", a=a, b=b, k=c[2], l=c[3], w=c[4]))
    inp = json.dumps({"nodes": nodes, "edges": [{k: e[k] for k in ("id", "a", "b", "k", "l")} for e in edges]}, sort_keys=True)
    key = hashlib.sha256((inp + (DESIGNER / "dz_route.js").read_text(encoding="utf-8") + (DESIGNER / "dz_detail.js").read_text(encoding="utf-8")).encode()).hexdigest()[:16]
    cache = DESIGNER / "detail_lines.json"
    old = json.loads(cache.read_text(encoding="utf-8")) if cache.exists() else {}
    if old.get("key") != key:
        node = shutil.which("node")
        if not node:
            raise SystemExit("The detailed lines are out of date and Node.js is not installed. Install Node.js and build again.")
        r = subprocess.run([node, str(DESIGNER / "dz_detail.js")], input=inp, capture_output=True, text=True, check=True)
        old = {"key": key, "out": json.loads(r.stdout)}
        cache.write_text(json.dumps(old, separators=(",", ":")) + "\n", encoding="utf-8")
    out = old["out"]
    E = {e["id"]: e for e in edges}
    assert {l["id"] for l in out["lines"]} == set(E), "every detailed line must be routed"
    return {"W": out["W"], "H": out["H"], "nodes": out["nodes"], "kinds": {k: v[0] for k, v in KINDS.items()},
            "lines": [{"a": E[l["id"]]["a"], "b": E[l["id"]]["b"], "k": E[l["id"]]["k"], "l": E[l["id"]]["l"], "w": E[l["id"]]["w"], "d": l["d"], "lab": l["lab"]} for l in out["lines"]]}


# ---------- data for script
def step(s):
    """A tour step for the page. Its optional fifth field names the facts it states (f) and gives the wording, title and parts of the self-managed route (sx, st, sn)."""
    d = {"t": s[0], "x": s[1], "n": s[2], "e": s[3]}
    x = s[4] if len(s) > 4 else {}
    assert set(x) <= {"f", "sx", "st", "sn"}, x
    if x.get("f"):
        for k in x["f"]: assert k in FACTS, k
        d["f"] = x["f"]
    for k in ("sx", "st", "sn"):
        if x.get(k): d[k] = x[k]
    for n in x.get("sn", []): assert n in NODES, n
    return d


DETAIL = detail_lines()
_KIDS = {}
for _i, _n in NODES.items():
    if _n["p"]: _KIDS.setdefault(_n["p"], []).append(_i)


def step_lines(parts, edges, tour_parts):
    """The connections a tour step lights in the detailed view, in the order the step names its parts.

    Every line between two of the step's parts counts, and so does a line from one of them into a layer the step names.
    When the step follows a flow whose line ends outside its own parts, the line is added if the tour visits that
    other part in another step. The sink connector line needs the table it writes to."""
    L = DETAIL["lines"]
    S = set(parts)
    T = S | set(tour_parts)
    K = {k for x in S for k in _KIDS.get(x, [])}
    ok = lambda l: not (l["a"] == "cf_kafka" and l["b"] == "cf_conn" and "wx_ice" not in S)
    out = [i for i, l in enumerate(L) if ok(l) and ((l["a"] in S and l["b"] in S) or (l["a"] in S and l["b"] in K) or (l["a"] in K and l["b"] in S))]
    for e in edges:
        en = set(EDGES[e]["ends"])
        if any(L[i]["a"] in en and L[i]["b"] in en for i in out): continue
        out += [i for i, l in enumerate(L) if i not in out and ok(l) and l["a"] in en and l["b"] in en
                and (l["a"] in S or l["b"] in S) and l["a"] in T and l["b"] in T]
    pos = {x: k for k, x in enumerate(parts)}
    # a line that comes in from outside the step sits just before the part it reaches
    at = lambda i: (pos[L[i]["a"]] if L[i]["a"] in pos else pos.get(L[i]["b"], 99) - .5, pos.get(L[i]["b"], 99))
    return sorted(out, key=lambda i: (at(i), i))


def tour_steps(u):
    """A tour's steps for the page, each with the detailed connections it lights (l), and those of its self-managed route (sl)."""
    route = lambda st: st[4].get("sn") if len(st) > 4 and st[4].get("sn") else st[2]
    visited = {n for st in u["steps"] for n in st[2]}
    visited_self = {n for st in u["steps"] for n in route(st)}
    out = []
    local = RULE_STEPS.get(u["id"], [])
    assert set(local) <= {st[0] for st in u["steps"]}, ("rulesteps.py names a step this tour does not have", u["id"], local)
    for st in u["steps"]:
        d = step(st)
        d["l"] = step_lines(st[2], st[3], visited)
        if d.get("sn"): d["sl"] = step_lines(d["sn"], st[3], visited_self)
        if st[0] in local: d["r"] = 1      # its point depends on local rules: the card points to the location picker
        out.append(d)
    return out


data = {"srcpage": SOURCES_PAGE, 
    "W": W, "H": H,
    "nodes": {i: dict({"n": SHORT.get(i, n["t"]), "p": n["p"], "t": INFO[i][0], "d": INFO[i][1], "r": INFO[i][2], "r0": INFO[i][2], "u": INFO[i][3]},
                      **({"bt": n["t"], "bs": n["s"]} if not n["c"] and n["k"] != "s" else {}))
              for i, n in NODES.items()},
    "edges": {i: {"a": e["ends"], "t": e["title"]} for i, e in EDGES.items()},
    "detail": DETAIL,
    "ucs": [{"id": u["id"], "name": u["name"], "q": u["q"], "a": ANSWERS[u["id"]], "intro": u["intro"], "who": u["who"],
             "steps": tour_steps(u)} for u in UCS],
    "samples": GENERIC,
    "inds": [{"id": I["id"], "name": I["name"], "sum": I["sum"], "labels": I["labels"], "roles": I["roles"], "regs": I["regs"], "note": I.get("regnote"),
              "samp": industry_samples(I["id"]),
              "tours": None if I["tours"] is None else [dict({"id": u["id"], "name": u["name"], "q": u["q"], "a": ANSWERS[u["id"]], "intro": u["intro"], "who": u["who"],
                        "steps": tour_steps(u)}, **({"acts": u["acts"]} if u.get("acts") else {})) for u in I["tours"]]}
             for I in INDUSTRIES],
}
assert set(RULE_STEPS) <= {u["id"] for u in UCS} | {u["id"] for I in INDUSTRIES for u in (I["tours"] or [])}, "rulesteps.py names a tour that is gone"
_TOUR_IDS = {u["id"] for u in UCS} | {u["id"] for I in INDUSTRIES for u in (I["tours"] or [])}
assert set(ANSWERS) == _TOUR_IDS, ("every tour needs a short answer, and only tours have one", sorted(set(ANSWERS) ^ _TOUR_IDS))
for _k, _v in ANSWERS.items(): assert 8 <= len(_v.split()) <= 40, ("a short answer is one or two sentences", _k, len(_v.split()))
for I in INDUSTRIES:
    for k in I["labels"]: assert k in NODES, (I["id"], k)
    for k in I["roles"]: assert k in NODES, (I["id"], k)
    for r in I["regs"]:
        for n in r["n"]: assert n in NODES, (I["id"], n)
    for u in (I["tours"] or []):
        for st in u["steps"]:
            for n in st[2]: assert n in NODES, (u["id"], n)
            for e in st[3]: assert e in EDGES, (u["id"], e)
for e in EDGES: assert e in GENERIC or e in industry_samples("banking"), e
# sanity: references exist
for u in UCS:
    for s in u["steps"]:
        for n in s[2]: assert n in NODES, n
        for e in s[3]: assert e in EDGES, e
for i, e in EDGES.items():
    for n in e["ends"]: assert n in NODES, (i, n)
for i in NODES: assert i in INFO, i

DATA_JSON = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")

chips = '<button type="button" class="chip" data-u="-1" aria-pressed="true">Explore</button>' + "".join(
    f'<button type="button" class="chip" data-u="{k}" aria-pressed="false">{esc(u["name"])}</button>' for k, u in enumerate(UCS))

ind_btns = "".join(f'<button type="button" class="ib" data-i="{k}" aria-pressed="{str(k==0).lower()}">{esc(I["name"])}</button>' for k, I in enumerate(INDUSTRIES))
uc_cards = "".join(
    f'<article class="uc"><p class="who">{esc(u["who"])}</p><h3>{esc(u["q"])}</h3>'
    f'<p class="meta">{esc(u["name"])}, {len(u["steps"])} steps</p>'
    f'<button type="button" class="trace" data-u="{k}">Take the tour</button></article>'
    for k, u in enumerate(UCS))

ROLES = [
    ("IBM Confluent", "Moves events in real time, enforces schemas and serves live state to agents", "Streaming and platform engineers"),
    ("watsonx.data integration", "Moves batch, CDC, streaming and document data into the lakehouse", "Data engineers"),
    ("IBM Master Data Management", "Resolves customer records into master entities", "Data stewards, MDM engineers"),
    ("IBM Content Cortex", "Stores and governs documents, and lets agents act on them over MCP", "Records managers, content teams"),
    ("watsonx.data", "Keeps one open copy of each table and runs the engines", "Platform teams, analysts"),
    ("watsonx.data intelligence", "Defines meaning, quality, lineage, access rules and data products", "Chief data officer, data stewards"),
    ("watsonx.governance", "Registers, evaluates and monitors models and agents against risk", "Model risk, compliance"),
    ("Red Hat OpenShift AI", "Curates, registers and serves models", "ML engineers"),
    ("watsonx Orchestrate", "Runs agents and controls what they can reach", "AI engineers, business teams"),
    ("IBM Bob", "Turns specs into plans, code and tests", "The whole delivery team"),
    ("IBM Concert Secure Coder", "Flags and fixes risky code before commit", "Developers, security teams"),
    ("HashiCorp Vault", "Holds the credentials every connection uses", "Security and platform teams"),
    ("IBM Integration", "Gives applications managed APIs and events, and governs agent calls to models and MCP servers", "Integration and API teams"),
    ("IBM Guardium", "Watches how data and AI are used, and flags risky access", "Security operations"),
    ("Data warehouses (Db2 Warehouse, Netezza)", "Serve curated and summarised tables to reports, fast and for many users", "Warehouse and BI teams"),
    ("IBM Data Virtualization", "Queries data in place, rules applied", "Data engineers, analysts"),
    ("Business automation (Workflow, Decisions)", "Runs long processes with approvals", "Process owners"),
    ("Reporting and planning (Cognos Analytics, Planning Analytics)", "Turn tables into dashboards, reports and plans", "Analysts, finance"),
    ("Red Hat OpenShift", "Runs the self-managed stack", "Platform engineering"),
]
# every product on the diagram has a row: the layers that are products, and the products drawn as single parts
_products = [n["t"] for i, n in NODES.items() if n["c"] and n["k"] in ("ctrl", "data")] + [NODES[i]["t"] for i in ("p_cc", "m_osai", "b_bob", "b_sc", "b_vault", "b_guard", "pe_int")]
for _p in _products:
    assert any(_p in r[0] or r[0] in _p for r in ROLES), ("no row in Who does what for", _p)
roles_html = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>" for a, b, c in ROLES)

# (what to settle, why, the facts in facts.py that back it)
DECISIONS = [
    ("Register lakehouse tables through the watsonx.data connection.",
     "IBM documents the watsonx.data Presto connection as required for the integration with watsonx.data intelligence, so that data masking and protection rules apply inside watsonx.data. The generic Presto connection reaches the same engine without that integration.",
     ["presto_conn"]),
    ("Choose, per topic, whether Tableflow or a pipeline owns the table.",
     "Tableflow tables stay in Confluent-managed or your own storage, and watsonx.data queries them in place with nothing copied. StreamSets flows write tables that watsonx.data manages. Record which path owns each table, or two copies will drift.",
     ["tableflow", "wxd_tableflow"]),
    ("Buy watsonx.data intelligence with MDM.",
     "IBM lists watsonx.data intelligence as a required service for IBM Master Data Management. Without it, profiling, automapping, data quality workflows and governance do not work; matching and the other capabilities do.",
     ["mdm_needs"]),
    ("Decide where embeddings live.",
     "Content Cortex extends retention, deletion and permissions to the AI-derived data it manages. Embeddings that a pipeline copies into Milvus need their own deletion path when a contract is disposed.",
     ["cortex_ai"]),
    ("Make Vault secrets mandatory for connections.",
     "IBM Software Hub supports HashiCorp Vault as an external vault, and an OpenShift administrator can require secrets for every connection. The list of services that accept vault secrets changes by release, so check it for your version.",
     ["vault"]),
    ("Make inventory registration a deployment gate.",
     "Register OpenShift AI model versions and externally hosted models in watsonx.governance, linked to an approved AI use case, before any agent can call them.",
     ["external_models"]),
    ("Check preview status before you commit.",
     "IBM previewed the integration between watsonx Orchestrate and watsonx.governance at Think 2026, so check whether it has shipped for your edition. Concert Secure Coder, Content Cortex and IBM Bob are generally available.",
     ["gov_orch", "secure_coder", "cortex", "bob"]),
    ("Test masking against changing source data.",
     "IBM documents that after source data in watsonx.data changes, masked assets can appear unmasked until the rules are reapplied. Run that path with production-like change volumes before go-live.",
     ["masking"]),
]


def src_link(keys):
    """One short link from a claim to its facts on the facts page, which holds the sources, the status and the dates."""
    for k in keys: assert k in FACTS, k
    href = SOURCES_PAGE + ("#fact-" + keys[0] if len(keys) == 1 else "#f=" + ",".join(keys))
    return f' <a class="srcl" href="{esc(href)}">{"Sources" if len(keys) > 1 else "Source"}</a>'


dec_html = "".join(f"<li><h3>{esc(t)}</h3><p>{esc(b)}{src_link(k)}</p></li>" for t, b, k in DECISIONS)


NUMW = ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve"]
count_word = lambda n: NUMW[n] if n < len(NUMW) else str(n)

CSS = r"""

#zfull{white-space:nowrap}
#architecture.full{position:fixed;inset:0;z-index:100;overflow:hidden;padding:8px 12px 10px!important;background:var(--l1)}
#architecture.full>.wrap{max-width:none;height:100%;display:flex;flex-direction:column;padding:0}
#architecture.full .vbar,#architecture.full .pick,#architecture.full .regs,#architecture.full figcaption,#architecture.full .exbar,#architecture.full .tools .hint{display:none!important}
#architecture.full .stagehead{position:static;padding:4px 0 8px}
#architecture.full .stage{flex:1;min-height:0;display:flex;flex-direction:column;margin-top:6px}
#architecture.full .tools{margin-bottom:6px;justify-content:flex-end}
#architecture.full .cwrap{flex:1;min-height:0;display:flex;flex-direction:column}
#architecture.full .canvas,#architecture.full .canvas.scrolly{flex:1;min-height:0;height:auto;max-height:none}
#architecture.full .canvas svg{display:block;margin:0 auto}
#architecture.full .tcard:not(.dock){flex:none;max-height:50%;overflow:auto;margin-top:8px;padding-bottom:0}
#architecture.full .tcard .tnav{position:sticky;bottom:0;background:#fff;z-index:1}
#architecture.full .legend{margin-top:6px;font-size:13px}
body.archfull .tip,body.archfull .info{z-index:130}
@media (max-width:600px){#architecture.full .legend{display:none}}
.vbar{display:flex;flex-wrap:wrap;gap:10px 14px;align-items:center;margin:4px 0 10px}
.vsum{font:inherit;font-size:15px;display:flex;align-items:center;gap:10px;min-height:44px;padding:0 14px;background:#fff;border:1px solid #8d8d8d;cursor:pointer;text-align:left;color:var(--ink);max-width:100%}
.vsum:hover{border-color:var(--blue)}.vsum:focus-visible{outline:2px solid var(--blue);outline-offset:2px}
.vsum .vk{font-size:13px;color:var(--ink2)}
#vsumt{font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.chev{width:9px;height:9px;border-right:2px solid var(--ink);border-bottom:2px solid var(--ink);transform:rotate(45deg) translateY(-3px);flex:none;transition:transform .2s}
.vsum[aria-expanded=true] .chev{transform:rotate(-135deg) translateY(-2px)}
.vbar .acts{margin-left:auto;display:flex;gap:8px}
.pick{background:#fff;border:1px solid var(--line);padding:10px 14px 2px;margin-bottom:12px}
.pick[hidden]{display:none}.pick .indrow{margin:0 0 10px}.pick .chips{flex:1;min-width:0}
.filt{font-size:14px;color:var(--ink2);margin:0 0 8px}
.linkbtn{font:inherit;font-size:14px;background:none;border:0;color:var(--blue2);cursor:pointer;padding:6px 0;min-height:36px;text-decoration:underline}
.ib[hidden],.chip[hidden],.uc[hidden]{display:none}
.ib.db[aria-pressed=true],.ib.lnb[aria-pressed=true]{background:var(--blue);border-color:var(--blue)}
.exec .tip pre.code,.exec .info pre.code,.exec .tip .fmt,.exec .info .fmt{display:none}
.dlg{border:0;padding:0;width:min(780px,94vw);max-height:90vh;overflow:auto;box-shadow:0 18px 60px rgba(0,0,0,.35);color:var(--ink)}
.dlg::backdrop{background:rgba(22,22,22,.55)}
.dlgin{padding:22px 24px 16px;position:relative}
.dlgin .x{position:absolute;right:8px;top:8px;min-width:44px;min-height:44px;border:0;background:none;font-size:24px;cursor:pointer}
.dlgin h3{font-size:24px;font-weight:300;margin:0 0 10px;line-height:1.2;padding-right:40px}
.dlgin .kick{font-size:13px;color:var(--ink2);margin:0 0 4px}
.dlgin .why{font-size:16px;margin:0 0 14px;border-left:3px solid #0f62fe;padding-left:12px}
.dlgin h4{font-size:14px;margin:16px 0 6px;text-transform:uppercase;letter-spacing:.04em;color:var(--ink2)}
.dlgin .row{display:flex;gap:8px;justify-content:flex-end;margin-top:16px;flex-wrap:wrap}
.setgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:2px 16px;margin:0 0 6px}
.chk{display:flex;align-items:flex-start;gap:8px;font-size:14.5px;padding:6px 0;cursor:pointer;min-height:36px}
.chk input{width:18px;height:18px;margin:2px 0 0;flex:none;accent-color:#0f62fe}
.chk small{display:block;color:var(--ink2);font-size:12.5px}
.presets{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:8px;margin:0 0 6px}
.preset{font:inherit;text-align:left;background:#fff;border:1px solid #c6c6c6;padding:10px 12px;cursor:pointer;color:var(--ink);min-height:44px}
.preset:hover{border-color:var(--blue)}.preset b{display:block;font-size:14.5px}.preset span{font-size:13px;color:var(--ink2)}
.preset[aria-pressed=true]{border-color:var(--blue);box-shadow:inset 0 0 0 1px var(--blue);background:#edf5ff}
.linkrow{display:flex;gap:8px;flex-wrap:wrap}.linkrow input{flex:1;min-width:200px;font:13px 'IBM Plex Mono',Menlo,monospace;padding:10px;border:1px solid #8d8d8d;background:#f4f4f4;color:var(--ink)}
.copied{font-size:13px;color:#198038;margin:6px 0 0;min-height:18px}
.subh{font-size:13px;font-weight:600;color:var(--ink2);margin:8px 0 0}
.indrow{display:flex;align-items:center;gap:12px;margin:4px 0 6px;flex-wrap:wrap}
.il{font-size:14px;font-weight:600}
.inds{display:flex;overflow-x:auto;scrollbar-width:none;max-width:100%}
.ib{font:inherit;font-size:14px;min-height:44px;padding:0 14px;border:1px solid #8d8d8d;margin-left:-1px;background:#fff;color:var(--ink);cursor:pointer;border-radius:0;flex:none}
.ib:first-child{margin-left:0}.ib[aria-pressed=true]{background:#161616;color:#fff;border-color:#161616;position:relative;z-index:1}
.ib:focus-visible{outline:2px solid var(--blue);outline-offset:2px;position:relative;z-index:2}
.tip.wide,.info.wide{width:440px}
.fmt{font-size:12px;font-weight:600;color:#0043ce;margin:8px 0 4px}
pre.code{font:12px/1.45 'IBM Plex Mono',Menlo,Consolas,monospace;background:#f4f4f4;border-left:3px solid #0f62fe;padding:8px 10px;margin:0 0 6px;white-space:pre-wrap;overflow-wrap:anywhere;overflow:auto;max-height:260px}
.tip pre.code{overflow:hidden}
.tcard.dock{max-height:calc(100% - 24px);overflow:auto}
.pchip.flow{background:#edf5ff;border-color:#a6c8ff}
.regs{margin-top:28px}
.regs h3{font-size:20px;font-weight:400;margin:0 0 4px}
.disc{font-size:13px;color:var(--ink2);margin:0 0 14px}
.reglist{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}
.reg{background:#fff;border:1px solid var(--line);padding:16px;display:flex;flex-direction:column}
.reg.on{border-color:var(--teal);box-shadow:inset 0 0 0 1px var(--teal)}
.reg .sc{font-size:12px;color:var(--ink2);margin:0 0 4px}
.reg h4{font-size:15px;font-weight:600;margin:0 0 6px;line-height:1.3}
.reg p{font-size:14px;margin:0 0 10px;flex:1}
.ra{display:flex;gap:14px;align-items:center;flex-wrap:wrap}.ra a{font-size:14px}
.btn.sm{min-height:40px;font-size:13px;padding:0 12px}
.reg .btn[aria-pressed=true]{background:var(--teal);border-color:var(--teal);color:#fff}
@media (max-width:600px){.tip.wide,.info.wide{width:auto}.figband .indrow,.figband .regs{padding:0 8px}}

.exbar{margin:10px 0 0;font-size:15px;color:var(--ink2)}
.tourbar{display:flex;align-items:center;gap:8px 16px;flex-wrap:wrap;margin-top:10px}
.tourbar[hidden],.exbar[hidden]{display:none}
.tname{margin:0;font-weight:600;font-size:16px}#tstep{font-weight:400;color:var(--ink2);margin-left:10px;font-size:14px}
.dots{display:flex}.dot{width:30px;height:40px;border:0;background:none;cursor:pointer;display:grid;place-items:center;padding:0}
.dot::before{content:'';width:10px;height:10px;border-radius:50%;border:1.5px solid var(--blue);background:#fff;transition:all .2s}
.dot.done::before{background:#393939;border-color:#393939}.dot.cur::before{background:var(--blue);width:13px;height:13px}
.dot.a1{margin-left:10px}
.chips .chip small{font-size:11px;font-weight:400;letter-spacing:.05em;text-transform:uppercase;color:var(--blue2);margin-left:8px}
.tcard .actl{font-size:12px;line-height:1.3;letter-spacing:.05em;text-transform:uppercase;color:var(--ink2);margin:8px 0 0}
.actl+.recap button{min-height:30px;padding:3px 0}.tcard.dock .actl+.recap button{min-height:26px;padding:2px 0}
.tcard h3.tq{font-size:17px}.tcard .ta{margin:0 0 12px}.tcard .rt{font-size:13px;color:var(--ink2);margin:0 0 2px}.rt+.recap button{min-height:32px;padding:4px 0}
.dot:focus-visible{outline:2px solid var(--blue)}
.tctl{display:flex;gap:8px;margin-left:auto}
#play[aria-pressed=true]{background:var(--ink);color:#fff;border-color:var(--ink)}
.cwrap{position:relative}
.tcard{position:absolute;top:12px;width:360px;max-width:calc(100% - 32px);background:#fff;border:1px solid #c6c6c6;box-shadow:0 8px 28px rgba(0,0,0,.16);padding:18px 18px 0;z-index:4;transition:top .35s ease}
.tcard[data-side=right]{right:16px}.tcard[data-side=left]{left:16px}
.tcard:not(.dock){position:static;width:auto;max-width:none;box-shadow:none;margin-top:10px}
.tcard[hidden],.tdetail[hidden],.parts[hidden]{display:none}
.tk{font-size:13px;color:var(--ink2);margin:0 0 4px}
.tcard h3{font-size:19px;line-height:1.25;margin:0 0 8px}
.tcard p{font-size:15px;margin:0 0 10px}
.tcard .tw{font-size:14px;color:var(--ink2)}
.parts{display:flex;flex-wrap:wrap;gap:6px;margin:2px 0 4px;align-items:center}
.parts .pl{font-size:12px;color:var(--ink2);width:100%}
.pchip{font:inherit;font-size:13px;min-height:36px;padding:0 10px;border:1px solid #c6c6c6;background:var(--l1);color:var(--ink);cursor:pointer;border-radius:0}
.pchip:hover{border-color:var(--blue)}
.dv{margin:2px 0 4px}.dv[hidden]{display:none}
.dvt{display:flex;border-bottom:1px solid var(--line);margin:0 0 8px}
.dvt button{font:inherit;font-size:13px;min-height:38px;padding:0 9px;background:none;border:0;border-bottom:2px solid transparent;margin-bottom:-1px;color:var(--ink2);cursor:pointer;white-space:nowrap}
.dvt button:first-child{padding-left:0}.dvt button[aria-selected=true]{color:var(--ink);border-bottom-color:var(--blue);font-weight:600}
.dvt small{font-size:11px;font-weight:400;color:var(--ink2);margin-left:4px}
.dvp .pl{display:block;font-size:12px;color:var(--ink2);margin:0 0 2px}.tcard .dvp p.pl{font-size:13px;margin:0 0 8px}
.crow{display:grid;grid-template-columns:10px 1fr;column-gap:9px;width:100%;text-align:left;font:inherit;font-size:13.5px;line-height:1.3;background:none;border:0;border-top:1px solid var(--line);padding:5px 0;min-height:42px;align-items:center;color:var(--ink);cursor:pointer}
.dvp .pl+.crow{border-top:0}.crow small{display:block;font-size:12px;color:var(--ink2)}.crow:hover>span,.crow:focus-visible>span{color:var(--blue2)}
.crow i{width:10px;height:10px;border-radius:50%;background:#6f6f6f}
.crow i.k-s{background:#d02670}.crow i.k-m{background:#198038}.crow i.k-h{background:#0f62fe}.crow i.k-meta{background:#8a3ffc}.crow i.k-pol{background:#007d79}.crow i.k-z{background:#393939}
html[data-theme=dark] .crow i{background:#a8a8a8}html[data-theme=dark] .crow i.k-s{background:#ff7eb6}html[data-theme=dark] .crow i.k-m{background:#42be65}html[data-theme=dark] .crow i.k-h{background:#78a9ff}html[data-theme=dark] .crow i.k-meta{background:#be95ff}html[data-theme=dark] .crow i.k-pol{background:#08bdba}html[data-theme=dark] .crow i.k-z{background:#c6c6c6}
#tdet[aria-pressed=true]{background:var(--blue);border-color:var(--blue);color:#fff}
.tdetail pre.code.mini{max-height:118px}
.tcard p.rl{font-size:13px;line-height:1.4;color:var(--ink2);margin:-2px 0 10px}
.tcard .linkbtn.inl{padding:0;min-height:0;font-size:inherit}
.tdetail{border-top:1px solid var(--line);margin-top:8px;padding-top:10px}
.tdetail .k{font-size:12px;color:var(--ink2);margin:0 0 2px}.tdetail h4{margin:0 0 6px;font-size:16px}.tdetail p{font-size:14px;margin:0 0 6px}.tdetail .r{color:#0043ce}.tdetail .c{color:var(--ink2);font-size:13px}.tdetail a{font-size:14px}
.linkbtn{font:inherit;font-size:14px;background:none;border:0;color:var(--blue2);cursor:pointer;padding:8px 0;min-height:40px;text-decoration:underline}
.tnav{display:flex;gap:8px;justify-content:flex-end;flex-wrap:wrap;padding:12px 0 14px}
.tprog{height:3px;background:var(--line);margin:0 -18px}.tprog span{display:block;height:100%;width:0;background:var(--blue)}
.recap{padding-left:22px;margin:4px 0 0}
.recap button{font:inherit;font-size:15px;background:none;border:0;color:var(--blue2);cursor:pointer;text-align:left;padding:6px 0;min-height:38px}
.mk{cursor:pointer}.mk circle{fill:#fff;stroke:#0f62fe;stroke-width:1.6}.mk text{font-size:11.5px;font-weight:600;fill:#0f62fe}
.mk.done circle{fill:#393939;stroke:#393939}.mk.done text{fill:#fff}.mk.cur circle{fill:#0f62fe;stroke:#fff;stroke-width:2}.mk.cur text{fill:#fff}
.mk:focus-visible circle{stroke:#161616;stroke-width:3}
.dg.tour .e.on .ln{stroke-dasharray:7 5;animation:flow .9s linear infinite}
.n.ping rect{animation:ping .9s ease-out}
@keyframes ping{0%{stroke-width:8}100%{stroke-width:2.5}}
@media (prefers-reduced-motion:reduce){.dg.tour .e.on .ln{animation:none}.n.ping rect{animation:none}.tcard{transition:none}}
@media (max-width:600px){.touring .canvas.scrolly{max-height:42vh}.touring .tools .hint{display:none}.touring .tools{justify-content:flex-end}.tcard h3{font-size:17px}.tcard p{font-size:14px}.tcard{padding:14px 14px 0}.tprog{margin:0 -14px}.tname{font-size:15px}.tctl{margin-left:0}.tourbar{gap:4px 12px}.figband .exbar{padding:0 8px}}

/* VOICE: an IBM reference architecture for architects who must defend it to auditors.
   IDEA: a system drawing you can interrogate, like a Redbook figure with a guide beside it.
   PICTURE: the full stack, every part hoverable, use cases traced step by step.
   COLOUR and TYPE: white and Gray 10; Blue 60 data, Purple 60 metadata and context, Teal 60 policy; IBM Plex Sans.
   LAYOUT: question, explorer with sticky guide, problem, use cases, roles, decisions, payoff on Blue 60. */
:root{color-scheme:light;--bg:#fff;--ink:#161616;--ink2:#525252;--l1:#f4f4f4;--line:#e0e0e0;--blue:#0f62fe;--blue2:#0043ce;--pur:#8a3ffc;--teal:#007d79}
:root[data-theme=light],:root[data-theme=dark]{color-scheme:light}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 'IBM Plex Sans','Helvetica Neue',Arial,sans-serif;overflow-x:clip}
a{color:var(--blue2)}
.wrap{max-width:1240px;margin:0 auto}
.band{padding:clamp(28px,4vw,64px) max(5vw,16px)}
.top{border-bottom:1px solid var(--line);padding:8px max(5vw,16px);font-size:14px}html{scroll-padding-top:76px}.tb{display:flex;gap:12px;flex-wrap:wrap;justify-content:space-between}.top b{font-weight:600}
h1{font-weight:300;font-size:clamp(34px,5vw,48px);line-height:1.08;margin:0 0 18px;text-wrap:balance;max-width:20ch}
h2{font-weight:300;font-size:clamp(26px,3.4vw,32px);line-height:1.15;margin:0 0 16px;text-wrap:balance}
h3{font-size:17px;font-weight:600;margin:0 0 8px;line-height:1.3}
.lead{font-size:17px;max-width:66ch;margin:0}
.hero{padding-bottom:24px}
.hg{display:grid;grid-template-columns:minmax(0,1fr) 220px;gap:24px 64px;align-items:end}
.toc{display:flex;flex-direction:column;gap:2px;font-size:14px;border-left:1px solid var(--line);padding-left:20px}
.toc::before{content:'On this page';color:var(--ink2);font-size:13px;margin-bottom:4px}
.toc a{text-decoration:none;padding:6px 0;align-self:flex-start}
.gray{background:var(--l1)}
.stagehead{position:sticky;top:var(--hh,0px);z-index:6;background:var(--l1);padding:10px 0 12px;border-bottom:1px solid var(--line)}
.chips{display:flex;gap:8px;overflow-x:auto;scrollbar-width:none;padding-bottom:2px}@media (min-width:900px){.chips{flex-wrap:wrap;overflow:visible}}
.chip,.btn{font:inherit;font-size:14px;min-height:44px;padding:0 14px;border:1px solid #8d8d8d;background:#fff;color:var(--ink);cursor:pointer;border-radius:0;flex:none}
.chip[aria-pressed=true]{background:var(--blue);border-color:var(--blue);color:#fff}
.chip:focus-visible,.btn:focus-visible,.trace:focus-visible,.n:focus-visible{outline:2px solid var(--blue);outline-offset:2px}
.btn[disabled]{opacity:.4;cursor:default}
.guide{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px 24px;align-items:end;margin-top:10px}
.guide .meta{font-size:13px;color:var(--ink2);margin:0}
.guide h3{margin:2px 0 4px}
.guide p.x{margin:0;font-size:15px;max-width:92ch}
.nav{display:flex;gap:8px}
.btn.pri{background:var(--blue);border-color:var(--blue);color:#fff}
.stage{position:relative;margin-top:14px}
.canvas{background:#fff;border:1px solid var(--line);overflow:auto;position:relative;cursor:default;overscroll-behavior:contain}
.canvas.scrolly{max-height:min(78vh,1000px);scrollbar-gutter:stable}
.canvas.drag{cursor:grabbing}
.canvas svg{display:block}
.tools{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:8px}.zoom{flex:none}.hint{margin:0;font-size:13px;color:var(--ink2)}
.zoom{display:flex;gap:6px}
.zoom .btn{min-height:40px;min-width:40px;padding:0 10px}
.legend{display:flex;flex-wrap:wrap;gap:8px 24px;font-size:14px;margin:12px 0 0;padding:0;list-style:none}
.legend li{display:flex;align-items:center;gap:8px}
.legend i{display:inline-block;width:28px;border-top:2px solid}
.legend i.lg-d{border-color:var(--blue)}.legend i.lg-m{border-color:var(--pur);border-top-style:dashed!important}.legend i.lg-p{border-color:var(--teal);border-top-width:3px!important}
figure{margin:0}figcaption{font-size:15px;color:var(--ink2);margin-top:8px;max-width:95ch}
svg text{font-family:'IBM Plex Sans','Helvetica Neue',Arial,sans-serif}
.t1{font-size:13px;font-weight:600;fill:#161616}.t1.sm{font-size:12.5px}.t2{font-size:11.5px;fill:#525252}.st{fill:#393939}
.ct{font-size:15px;font-weight:600;fill:#161616}.cs{font-size:11.5px;fill:#525252}
.badge{font-size:11px;fill:#6929c4;font-weight:600}
.lb{font-size:11px}.lb-data{fill:#0043ce}.lb-meta{fill:#6929c4}.lb-pol{fill:#005d5d;font-weight:600}
.n{cursor:pointer;transition:opacity .2s}.n rect{fill:#f4f4f4;stroke:#e0e0e0;transition:stroke-width .15s}
.n:hover rect,.n.pin rect{stroke-width:2.5}
.k-src rect{fill:#fff;stroke:#8d8d8d}.k-b rect{fill:#edf5ff;stroke:#0f62fe}.k-m rect{fill:#f6f2ff;stroke:#8a3ffc}.k-p rect{fill:#d9fbfb;stroke:#007d79}.k-s rect{fill:#fff;stroke:#c6c6c6;stroke-dasharray:3 3}
.ctn rect{fill:#fff;stroke-width:1.5}.c-data rect{stroke:#0f62fe}.c-ctrl rect{stroke:#8a3ffc;fill:#fcfaff}.c-g rect{stroke:#8d8d8d}
.ctn:hover rect{stroke-width:2.5}
.e{transition:opacity .2s}.e .ln{fill:none;stroke-width:1.6}.e .hit{fill:none;stroke:transparent;stroke-width:12;pointer-events:stroke}
.k-data .ln{stroke:#0f62fe}.k-meta .ln{stroke:#8a3ffc;stroke-dasharray:5 4;animation:flow 1.4s linear infinite}.k-pol .ln{stroke:#007d79;stroke-width:2.2}
@keyframes flow{to{stroke-dashoffset:-18}}
.dg.focus .n,.dg.focus .e{opacity:.12}.dg.focus .ctn{opacity:.35}
.dg.focus .ctx{opacity:.5}.dg.focus .on,.dg.focus .ctn.onp{opacity:1}
.dg.focus .n.on:not(.ctn) rect{stroke-width:2.5}
.dg.focus .e.on .ln{stroke-width:2.6}
@media (prefers-reduced-motion:reduce){.k-meta .ln{animation:none}.n,.e{transition:none}}
.tip,.info{background:#fff;border:1px solid #c6c6c6;box-shadow:0 6px 24px rgba(0,0,0,.14);font-size:14px;line-height:1.45}
.tip{position:fixed;z-index:20;width:300px;padding:12px 14px;pointer-events:none}
.tip[hidden],.info[hidden]{display:none}
.tip .k,.info .k{font-size:12px;color:var(--ink2);margin:0 0 2px}
.tip h4,.info h4{margin:0 0 6px;font-size:16px;font-weight:600}
.tip p,.info p{margin:0 0 6px}
.tip .r,.info .r{color:#0043ce}
.tip .c,.info .c{color:var(--ink2);font-size:13px;margin:0}
.info{position:fixed;z-index:21;right:24px;bottom:24px;width:360px;max-height:60vh;overflow:auto;padding:16px 18px 14px}
.info .x{position:absolute;right:6px;top:6px;min-height:40px;min-width:40px;border:0;background:none;font:inherit;font-size:22px;cursor:pointer;color:var(--ink)}
.info a{display:inline-block;margin-top:8px;font-size:14px}
.prose{max-width:70ch}.prose p{margin:0 0 14px}
.ucs{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px;margin-top:24px}
.uc{background:var(--l1);padding:20px;display:flex;flex-direction:column}
.uc .who{font-size:13px;color:var(--ink2);margin:0 0 6px}.uc h3{flex:1}.uc .meta{font-size:13px;color:var(--ink2);margin:6px 0 12px}
.trace{font:inherit;font-size:14px;align-self:flex-start;min-height:44px;padding:0 14px;background:none;border:1px solid var(--blue);color:var(--blue2);cursor:pointer;border-radius:0}
table{border-collapse:collapse;width:100%;margin-top:20px;font-size:15px}
th{text-align:left;font-weight:600;background:var(--l1);padding:12px 14px;border-bottom:1px solid #c6c6c6}
td{padding:12px 14px;border-bottom:1px solid var(--line);vertical-align:top}td:first-child{font-weight:600;white-space:nowrap}
.dec{list-style:none;padding:0;margin:24px 0 0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px 40px}
.dec li{border-top:1px solid #c6c6c6;padding-top:14px}.dec p{margin:0;font-size:15px}
.regnote{font-size:14px;margin:0 0 14px;padding:8px 12px;border-left:3px solid var(--teal);background:#fff}.regnote[hidden]{display:none}
.pay{background:var(--blue);color:#fff}
.pay .wrap{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:0 56px;align-items:start}.pay h2{grid-column:1/-1}
.pay p{font-size:17px;margin:0 0 14px}
.pay .share{font-weight:300;font-size:clamp(22px,2.6vw,28px);line-height:1.3;margin:0;padding-left:32px;border-left:1px solid rgba(255,255,255,.55)}
.src ol{margin:12px 0 0;padding-left:20px;font-size:14px;columns:2;column-gap:40px}.src li{margin-bottom:6px;break-inside:avoid}
.note{font-size:13px;color:var(--ink2);margin-top:20px}
@media (max-width:1100px){.ucs{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:900px){.hg{grid-template-columns:minmax(0,1fr)}.toc{flex-direction:row;flex-wrap:wrap;gap:6px 18px;border-left:0;padding-left:0}.toc::before{display:none}.toc a{border-bottom:1px solid currentColor}
 .stagehead{position:static}.guide{grid-template-columns:minmax(0,1fr)}}
@media (max-width:600px){.ucs,.dec{grid-template-columns:minmax(0,1fr)}.src ol{columns:1}
 .figband{padding-left:8px;padding-right:8px}.figband .stagehead,.figband .legend,.figband figcaption,.figband .tools{padding-left:8px;padding-right:8px}
 .canvas.scrolly{max-height:60vh}.guide p.x{font-size:14px}
 .info{left:0;right:0;bottom:0;width:auto;max-height:52vh;border-left:0;border-right:0}
 .pay .wrap{grid-template-columns:minmax(0,1fr)}.pay .share{padding:22px 0 0;border-left:0;border-top:1px solid rgba(255,255,255,.55);margin-top:12px}
 table{font-size:14px}.stack thead{display:none}.stack tr{display:grid;padding-block:10px;border-bottom:1px solid var(--line)}.stack td{display:flow-root;border:0;padding:3px 0;padding-inline-start:7em;text-align:start;white-space:normal}.stack td::before{content:attr(data-l);float:inline-start;width:6.5em;margin-inline-start:-7em;color:var(--ink2);font-weight:400}}
"""

JS = pathlib.Path(__file__).with_name("tour3.js").read_text(encoding="utf-8")

USED = {l["k"] for l in data["detail"]["lines"]}
det_legend = "".join(f'<li class="ld"><i class="lk-{k}"></i>{esc(v[0])}</li>' for k, v in KINDS.items() if k in USED)
HEADER = header("arch", "#architecture", WB_HREF, wb_cls=' class="wbl"')
DET_CSS = """
/* detailed lines */
.dg.det g.e{display:none}
.lnrow .lnote{flex-basis:100%;font-size:13px;color:var(--ink2);margin:0}
.legend .ld,.capdet{display:none}body.lndet .legend .ld{display:flex}body.lndet .legend .ls{display:none}body.lndet .capdet{display:inline}
.dle{cursor:pointer;transition:opacity .2s}.dle:focus{outline:none}
.dle .ln{fill:none;stroke-width:1.6}.dle .hit{fill:none;stroke:transparent;stroke-width:12;pointer-events:stroke}
.dle .dlab rect{fill:var(--s0);stroke-opacity:.45;stroke-width:1}.dle .dlab text{font-size:11px;fill:var(--ink2)}
.dle.on .ln,.dle.pin .ln,.dle:focus-visible .ln{stroke-width:2.8}
.dg.focus .dle{opacity:.12}.dg.focus .dle.ctx{opacity:.5}.dg.focus .dle.on,.dg.focus .dle.pin{opacity:1}
.dle.k-meta .ln,.dle.k-f .ln{stroke-dasharray:6 4}.dle.k-z .ln{stroke-dasharray:2 4}
.legend i.lk-meta,.legend i.lk-f{border-top-style:dashed}.legend i.lk-z{border-top-style:dotted;border-top-width:3px}
.dle.k-s .ln,.dle.k-s .dlab rect{stroke:#d02670}.dmh.k-s{fill:#d02670}.legend i.lk-s{border-color:#d02670}
html[data-theme=dark] .dle.k-s .ln,html[data-theme=dark] .dle.k-s .dlab rect{stroke:#ff7eb6}html[data-theme=dark] .dmh.k-s{fill:#ff7eb6}html[data-theme=dark] .legend i.lk-s{border-color:#ff7eb6}
.dle.k-m .ln,.dle.k-m .dlab rect{stroke:#198038}.dmh.k-m{fill:#198038}.legend i.lk-m{border-color:#198038}
html[data-theme=dark] .dle.k-m .ln,html[data-theme=dark] .dle.k-m .dlab rect{stroke:#42be65}html[data-theme=dark] .dmh.k-m{fill:#42be65}html[data-theme=dark] .legend i.lk-m{border-color:#42be65}
.dle.k-h .ln,.dle.k-h .dlab rect{stroke:#0f62fe}.dmh.k-h{fill:#0f62fe}.legend i.lk-h{border-color:#0f62fe}
html[data-theme=dark] .dle.k-h .ln,html[data-theme=dark] .dle.k-h .dlab rect{stroke:#78a9ff}html[data-theme=dark] .dmh.k-h{fill:#78a9ff}html[data-theme=dark] .legend i.lk-h{border-color:#78a9ff}
.dle.k-v .ln,.dle.k-v .dlab rect{stroke:#6f6f6f}.dmh.k-v{fill:#6f6f6f}.legend i.lk-v{border-color:#6f6f6f}
html[data-theme=dark] .dle.k-v .ln,html[data-theme=dark] .dle.k-v .dlab rect{stroke:#a8a8a8}html[data-theme=dark] .dmh.k-v{fill:#a8a8a8}html[data-theme=dark] .legend i.lk-v{border-color:#a8a8a8}
.dle.k-meta .ln,.dle.k-meta .dlab rect{stroke:#8a3ffc}.dmh.k-meta{fill:#8a3ffc}.legend i.lk-meta{border-color:#8a3ffc}
html[data-theme=dark] .dle.k-meta .ln,html[data-theme=dark] .dle.k-meta .dlab rect{stroke:#be95ff}html[data-theme=dark] .dmh.k-meta{fill:#be95ff}html[data-theme=dark] .legend i.lk-meta{border-color:#be95ff}
.dle.k-pol .ln,.dle.k-pol .dlab rect{stroke:#007d79}.dmh.k-pol{fill:#007d79}.legend i.lk-pol{border-color:#007d79}
html[data-theme=dark] .dle.k-pol .ln,html[data-theme=dark] .dle.k-pol .dlab rect{stroke:#08bdba}html[data-theme=dark] .dmh.k-pol{fill:#08bdba}html[data-theme=dark] .legend i.lk-pol{border-color:#08bdba}
.dle.k-f .ln,.dle.k-f .dlab rect{stroke:#6f6f6f}.dmh.k-f{fill:#6f6f6f}.legend i.lk-f{border-color:#6f6f6f}
html[data-theme=dark] .dle.k-f .ln,html[data-theme=dark] .dle.k-f .dlab rect{stroke:#a8a8a8}html[data-theme=dark] .dmh.k-f{fill:#a8a8a8}html[data-theme=dark] .legend i.lk-f{border-color:#a8a8a8}
.dle.k-z .ln,.dle.k-z .dlab rect{stroke:#393939}.dmh.k-z{fill:#393939}.legend i.lk-z{border-color:#393939}
html[data-theme=dark] .dle.k-z .ln,html[data-theme=dark] .dle.k-z .dlab rect{stroke:#c6c6c6}html[data-theme=dark] .dmh.k-z{fill:#c6c6c6}html[data-theme=dark] .legend i.lk-z{border-color:#c6c6c6}
.dle.k-plain .ln,.dle.k-plain .dlab rect{stroke:#525252}.dmh.k-plain{fill:#525252}.legend i.lk-plain{border-color:#525252}
html[data-theme=dark] .dle.k-plain .ln,html[data-theme=dark] .dle.k-plain .dlab rect{stroke:#c6c6c6}html[data-theme=dark] .dmh.k-plain{fill:#c6c6c6}html[data-theme=dark] .legend i.lk-plain{border-color:#c6c6c6}
"""
CSS_ALL = theme_vars() + themify(CSS + HEADER_CSS) + DET_CSS
page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{page_title("arch")}</title>{meta_tags("arch")}
{FONT_HEAD}
<style>{CSS_ALL}{SCR_CSS}</style>{HEAD_JS}
<script>new MutationObserver(()=>{{for(const c of document.querySelectorAll('.stack td:not([data-l])')){{let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}}}}).observe(document,{{childList:true,subtree:true}})</script>
</head><body>
{HEADER}

<section class="band hero"><div class="wrap hg"><div>
<h1><span class="eyebrow">IBM data and AI platform reference architecture</span>Your AI agent just recommended declining a loan. Can you show what it read?</h1>
<p class="lead">A defensible answer needs records from every layer: the event stream that carried the transaction, the customer record the agent matched, the contract it quoted, the model it called and the rules that applied to each query. This page maps how IBM's data, content and AI products split that work. Switch the industry to read the same architecture for banking, telecom, airports, government, energy or healthcare. Every part explains itself, every connection shows an example of what flows through it, and guided tours walk through each use case.</p></div>
<nav class="toc" aria-label="Sections"><a href="#architecture">Architecture</a><a href="#problem">Where the trail breaks</a><a href="#usecases">Use cases</a><a href="#roles">Who does what</a><a href="#decisions">Decisions</a><a class="wbl" href="{WB_HREF}">Whiteboard it step by step</a></nav>
</div></section>

<section class="band gray figband" id="architecture" style="padding-top:16px"><div class="wrap">
<div class="vbar"><button class="vsum" id="vsum" type="button" data-hint="Switch the industry reading and depth here" aria-expanded="false" aria-controls="pick"><span class="vk">Showing</span><span id="vsumt"></span><span class="chev" aria-hidden="true"></span></button><div class="acts"><button class="btn" type="button" id="poster">Print A3 poster</button><button class="btn" type="button" id="setup">Set up this session</button></div></div>
<div class="pick" id="pick" hidden>
<div class="indrow"><span class="il" id="ilabel">Industry reading</span><div class="inds" id="inds" role="group" aria-labelledby="ilabel">{ind_btns}</div></div>
<div class="indrow"><span class="il" id="dlabel">Depth</span><div class="inds" role="group" aria-labelledby="dlabel"><button class="ib db" type="button" data-d="exec">Executive</button><button class="ib db" type="button" data-d="arch">Architect</button></div></div>
<div class="indrow lnrow"><span class="il" id="llabel">Lines</span><div class="inds" role="group" aria-labelledby="llabel"><button class="ib lnb" type="button" data-l="sum" aria-pressed="true">Summary</button><button class="ib lnb" type="button" data-l="det" aria-pressed="false">Detailed</button></div><p class="lnote" id="lnote">One line per flow between layers.</p></div>
<p class="filt" id="filt" hidden><span id="filtt"></span> <button class="linkbtn" type="button" id="showall">Show everything</button></p></div>
<div class="stagehead">
<div class="chips" id="chips" role="group" aria-label="Guided tours" data-hint="Pick a use case to take its guided tour"></div>
<p class="exbar" id="exbar"></p>
<div class="tourbar" id="tourbar" hidden><p class="tname"><span id="tname"></span><span id="tstep"></span></p>
<div class="dots" id="dots" role="group" aria-label="Tour steps"></div>
<div class="tctl"><button type="button" class="btn" id="tdet" aria-pressed="false" title="Show every connection, and more on each step">Detailed lines</button><button type="button" class="btn" id="play" aria-pressed="false">Play</button><button type="button" class="btn" id="exit">Exit tour</button></div></div>
</div>
<figure class="stage" id="stage">
<div class="tools"><p class="hint">Drag to move around. Hover or tap a connection to see what flows through it.</p><div class="zoom"><button type="button" class="btn" id="zout" aria-label="Zoom out">&minus;</button><button type="button" class="btn" id="zin" aria-label="Zoom in">+</button><button type="button" class="btn" id="zfit">Fit</button><button type="button" class="btn" id="zfull" aria-pressed="false" aria-label="Show the diagram full screen">Full screen</button></div></div>
<div class="cwrap" id="cwrap"><div class="canvas" id="cv" tabindex="0" aria-label="Architecture diagram. During a tour, use the left and right arrow keys to move between steps.">{svg()}</div>
<div class="tcard" id="tcard" hidden aria-live="polite"></div></div>
<ul class="legend"><li class="ls"><i class="lg-d"></i>Data moves</li><li class="ls"><i class="lg-m"></i>Metadata, lineage and agent context</li><li class="ls"><i class="lg-p"></i>Policy enforced</li>{det_legend}</ul>
<figcaption>Data moves left to right through streams, pipelines and master data into watsonx.data. watsonx.data intelligence governs the data from above. watsonx.governance governs the models and agents in the row below. Drag or use the zoom buttons to move around. Hover or tap a part for details, or a connection for a sample of what flows through it.<span class="capdet"> Detailed lines: each line is one connection between two parts, coloured by how fresh the data is. Hover or tap a line for what happens along it.</span></figcaption>
</figure>
<section class="regs" aria-labelledby="regh"><h3 id="regh"></h3><p class="disc">Summaries to guide architecture decisions, not legal advice. Check the current texts with your compliance and legal teams.</p><p class="regnote" id="regnote" hidden></p><div class="reglist" id="regs"></div></section>
</div></section>

<div class="tip" id="tip" hidden></div>
<dialog id="sdlg" class="dlg" aria-labelledby="sdlgt"><div class="dlgin" id="sdlgin"></div></dialog>
<aside class="info" id="info" hidden aria-live="polite"><button type="button" class="x" id="infox" aria-label="Close details">&times;</button><div id="infobody"></div></aside>

<section class="band" id="problem"><div class="wrap"><div class="prose">
<h2>Where the trail usually breaks</h2>
<p>Each layer tends to live in its own tool with its own logs. Streams run on one platform and batch jobs on another. Customer records sit in three systems with three IDs. Contracts sit in an archive that no agent can reach safely, and nobody can say which model version an agent called last Tuesday.</p>
<p>IBM's <a href="{esc(FACTS["survey"]["src"][0][1])}">watsonx.data integration solution brief</a> cites a survey in which 87% of organizations use three or more data integration tools, and that figure counts integration alone. The architecture above splits the work along clearer lines. Streams, pipelines and master data move and shape data. watsonx.data keeps one copy. watsonx.data intelligence governs the data, and watsonx.governance governs the models and agents that use it.</p>
</div></div></section>

<section class="band gray" id="usecases"><div class="wrap">
<h2 id="uch">{count_word(len(UCS))} questions the architecture has to answer</h2>
<p class="prose" style="margin:0">Each tour zooms to the parts involved, one step at a time, and ends with a summary of what you traced. Switch the industry above the diagram to change the tours.</p>
<div class="ucs" id="ucs"></div>
</div></section>

<section class="band" id="roles"><div class="wrap">
<h2>Who does what</h2>
<p class="prose" style="margin:0">One job per product. Where two products share a concern, the diagram shows which one defines a rule and which one enforces it.</p>
<table class="stack"><thead><tr><th>Product</th><th>Job in this architecture</th><th>Who works in it</th></tr></thead><tbody>{roles_html}</tbody></table>
</div></section>

<section class="band gray" id="decisions"><div class="wrap">
<h2>Decisions to settle before the first pipeline</h2>
<ol class="dec">{dec_html}</ol>
</div></section>

<section class="band pay"><div class="wrap">
<h2>Back to the declined loan</h2>
<div><p>Each part of the agent's answer now has an owner who can show evidence. The customer record came from a master entity in IBM Master Data Management. The transaction pattern came from a Flink job on IBM Confluent, and its history sits in <span class="run-any">a Tableflow table that watsonx.data queries in place</span><span class="run-self">Iceberg tables that the Apache Iceberg Sink Connector writes into watsonx.data</span>. The contract text came from Content Cortex, which records agent interactions next to the document's retention rules. The tables behind the decision trace back to their sources in the lineage graph.</p>
<p>The model is a registered asset in watsonx.governance with its evaluations in a factsheet, and the Orchestrate control plane shows which data sources that agent could reach. The trail still breaks wherever data leaves the governed paths, such as an exported file or an unregistered model, so the decisions above matter more than any single product.</p></div>
<p class="share">Streams and pipelines move the data. watsonx.data keeps one open copy. watsonx.data intelligence governs the data, watsonx.governance governs the models and agents, and both keep a record you can show an auditor.</p>
</div></section>
<footer class="pfoot"><div class="wrap">{footer_line()} Industry examples use generic roles, not real organizations.</div></footer>

<script type="application/json" id="dgdata">{DATA_JSON}</script>
<script>{JS}</script>
<script>{PAGE_JS}</script>
</body></html>
"""
OUT.write_text(page, encoding="utf-8")
write_site_files(OUT.parent)
import sources_page  # noqa: E402
_src, _n = sources_page.build(OUT.parent, wb_href=WB_HREF)
print("wrote", _src, _n, "bytes")
print("wrote", OUT, len(page), "bytes")
