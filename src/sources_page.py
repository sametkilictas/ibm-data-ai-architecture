"""Assemble sources.html: the facts with their sources and review dates, every source the pages cite, and what changed.

Reference material lives on this page so that the working pages stay short. Each claim has an anchor
(#fact-<key>), and a link can show a few claims at once (#f=<key>,<key>). The Source links on the full
architecture use both forms. src/build.py calls build() after it writes index.html.
"""
import html
import pathlib
import re
import sys

_here = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_here))
sys.path.insert(0, str(_here / "whiteboarding"))
from changes import RELEASES, GROUPS as REL_GROUPS, VERSION, human  # noqa: E402
from deploy import S as DEPLOY_SRC  # noqa: E402
from facts import FACTS, PRODUCT, STATUS  # noqa: E402
from industries import INDUSTRIES  # noqa: E402
from model import SOURCES  # noqa: E402
from theme import (BASE_JS, FONT_HEAD, HEAD_JS, HEADER_CSS, SOURCES_PAGE, footer_line, header, meta_tags, page_title,  # noqa: E402
                   theme_vars, themify)
import wb2_content as WB  # noqa: E402

esc = lambda s: html.escape(str(s), quote=True)

# Which product a source belongs to, read from its title and address. The first rule that matches wins, so the
# narrow names come before the wide ones (watsonx.data integration before watsonx.data).
GROUPS = [
    ("watsonx.data", r"what's new in watsonx\.data|whats_new-wdp|whats-new-in-watsonxdata"),
    ("watsonx.data intelligence", r"wkc-wxd-integration"),
    ("watsonx.data integration", r"watsonx\.data integration|watsonx-data-integration|/wxd-integ\.html|datastage|streamsets|data replication|data-replication|/idr/|unstructured|openlineage"),
    ("IBM Confluent", r"confluent|kafka|tableflow|flink|cluster.linking|data.gate|warpstream"),
    ("watsonx.data intelligence", r"watsonx\.data intelligence|watsonx-data-intelligence|knowledge catalog|masking|wkc-|agentic data intelligence|data product hub|data-product-hub|feature-differences"),
    ("IBM Master Data Management", r"master data|match 360|match360|/mdm/"),
    ("IBM Content Cortex", r"content cortex|content-cortex|filenet"),
    ("watsonx.governance", r"watsonx\.governance|watsonxgovernance|xgov|ai governance|ai-governance"),
    ("watsonx Orchestrate", r"orchestrate|control plane|control-plane"),
    ("Red Hat OpenShift AI", r"openshift ai|openshift_ai|openshift-ai|watsonxai"),
    ("HashiCorp Vault", r"vault|hashicorp|secrets"),
    ("IBM Bob", r"\bbob\b"),
    ("IBM Concert", r"concert|secure.coder"),
    ("IBM Guardium", r"guardium"),
    ("IBM Integration", r"webmethods|hybrid integration|hybrid-integration|ibm integration|api connect|products/integration"),
    ("watsonx.data", r"watsonx\.data|watsonxdata|watsonx-data|wx-data|lakehouse|presto|milvus|iceberg|netezza|db2|data virtualization|dvaas"),
    ("Red Hat OpenShift, IBM Software Hub and infrastructure", r"openshift|software hub|software-hub|ssnfh6|ssqnuz|cloud-paks|fusion|ceph|sovereign"),
]
OTHER = "Other sources"
REGS = "Regulations and official guidance"
# The order the groups are listed in: the layers of the architecture, top to bottom, then the platform and the rules.
ORDER = ["watsonx.data intelligence", "watsonx.data integration", "IBM Confluent", "IBM Master Data Management", "watsonx.data", "IBM Content Cortex",
         "watsonx.governance", "watsonx Orchestrate", "Red Hat OpenShift AI", "IBM Bob", "IBM Concert", "HashiCorp Vault", "IBM Guardium", "IBM Integration",
         "Red Hat OpenShift, IBM Software Hub and infrastructure", OTHER, REGS]
assert {g for g, _ in GROUPS} <= set(ORDER)


def group_of(title, url):
    text = (title + " " + url).lower()
    return next((g for g, pat in GROUPS if re.search(pat, text)), OTHER)


def all_sources():
    """{group: [(title, url)]} for every source on the three pages, each address once, in the order of GROUPS."""
    regs = []
    for ind in INDUSTRIES:
        for r in ind["regs"]:
            if r["u"] not in [u for _, u in regs]:
                regs.append((f'{r["t"]} ({r["sc"]})', r["u"]))
    reg_urls = {u for _, u in regs}
    out = {g: [] for g in ORDER}
    seen = set()
    product = SOURCES + [tuple(v) for v in DEPLOY_SRC.values()] + [s for f in FACTS.values() for s in f["src"]] + WB.used_sources()
    for title, url in product:
        if url in seen or url in reg_urls:
            continue
        seen.add(url)
        out[group_of(title, url)].append((title, url))
    out[REGS] = regs
    return {g: v for g, v in out.items() if v}


def fact_html(key, f):
    status = STATUS[f["status"]] + (f', {f["since"]}' if f["since"] else "")
    srcs = "".join(f'<li><a href="{esc(u)}">{esc(n)}</a></li>' for n, u in f["src"])
    note = f'<p class="fnote">{esc(f["note"])}</p>' if f["note"] else ""
    return (f'<details class="fact" id="fact-{key}" data-p="{esc(f["product"])}" data-s="{f["status"]}">'
            f'<summary><span class="fc">{esc(f["claim"])}</span><span class="fst">{esc(status)}</span></summary>'
            f'<div class="fbody">{note}<dl><div><dt>Checked</dt><dd>{human(f["checked"])}</dd></div><div><dt>Review by</dt><dd>{human(f["review"])}</dd></div>'
            f'<div class="fsrc"><dt>{"Sources" if len(f["src"]) > 1 else "Source"}</dt><dd><ul>{srcs}</ul></dd></div></dl></div></details>')


CSS = """
:root{color-scheme:light;--bg:#fff;--ink:#161616;--ink2:#525252;--l1:#f4f4f4;--line:#e0e0e0;--blue:#0f62fe;--blue2:#0043ce;--pur:#8a3ffc;--teal:#007d79}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 'IBM Plex Sans','Helvetica Neue',Arial,sans-serif;overflow-x:clip}
a{color:var(--blue2)}
.wrap{max-width:1040px;margin:0 auto}
.band{padding:clamp(28px,4vw,56px) max(5vw,16px)}
.gray{background:var(--l1)}
h1{font-weight:300;font-size:clamp(34px,5vw,48px);line-height:1.08;margin:0 0 18px}
h2{font-weight:300;font-size:clamp(26px,3.4vw,32px);line-height:1.15;margin:0 0 12px}
h3{font-size:17px;font-weight:600;margin:0 0 8px;line-height:1.3}
.eyebrow{display:block;font-size:14px;font-weight:600;letter-spacing:.32px;text-transform:uppercase;color:var(--blue2);margin-bottom:14px}
.lead{font-size:17px;max-width:66ch;margin:0}
.sub{max-width:70ch;margin:0;color:var(--ink2)}
.hero{padding-bottom:24px}
.hg{display:grid;grid-template-columns:minmax(0,1fr) 220px;gap:24px 64px;align-items:end}
.toc{display:flex;flex-direction:column;gap:2px;font-size:14px;border-left:1px solid var(--line);padding-left:20px}
.toc::before{content:'On this page';color:var(--ink2);font-size:13px;margin-bottom:4px}
.toc a{text-decoration:none;padding:6px 0;align-self:flex-start}.toc a:hover{text-decoration:underline}
.ffilter{display:flex;flex-wrap:wrap;gap:12px 20px;align-items:end;margin:20px 0 4px}
.ffilter label{display:flex;flex-direction:column;gap:4px;font-size:13px;color:var(--ink2)}
.ffilter select{font:inherit;font-size:15px;min-height:44px;padding:0 36px 0 12px;border:1px solid #8d8d8d;border-radius:0;background:var(--bg);color:var(--ink);max-width:100%}
#fcount{margin:0 0 10px;font-size:14px;color:var(--ink2)}
#fall{font:inherit;font-size:14px;min-height:44px;padding:0 14px;background:none;border:1px solid var(--blue);color:var(--blue2);cursor:pointer;border-radius:0}
.fgroup{margin:28px 0 0;padding-bottom:8px;font-size:14px;font-weight:600;letter-spacing:.32px;text-transform:uppercase;color:var(--ink2)}
.fact{border-top:1px solid #c6c6c6;scroll-margin-top:96px}
.fact summary{display:flex;gap:10px 24px;align-items:baseline;cursor:pointer;list-style:none;padding:14px 0 14px 22px;position:relative}
.fact summary::-webkit-details-marker{display:none}
.fact summary::before{content:'';position:absolute;left:3px;top:21px;width:7px;height:7px;border-right:2px solid var(--ink2);border-bottom:2px solid var(--ink2);transform:rotate(-45deg);transition:transform .15s}
.fact[open] summary::before{transform:rotate(45deg);top:19px}
.fc{flex:1 1 0}.fst{flex:0 0 230px;font-size:14px;color:var(--ink2)}
.fbody{padding:0 0 16px 22px;font-size:14px}
.fnote{margin:0 0 10px;color:var(--ink2);max-width:70ch}
.fbody dl{display:grid;grid-template-columns:150px 150px minmax(0,1fr);gap:8px 24px;margin:0}
.fbody dt{font-size:12.5px;color:var(--ink2)}.fbody dd{margin:0}
.fbody ul,.sgroup ul,.chg ul{margin:0;padding:0;list-style:none}.fbody li{margin-bottom:4px}
.fact:target{box-shadow:inset 3px 0 0 var(--blue)}
.sgroup,.chg details{border-top:1px solid #c6c6c6}
.sgroup summary,.chg summary{cursor:pointer;min-height:48px;display:flex;align-items:center;gap:10px;font-weight:600}
.sgroup summary span,.chg summary span{font-weight:400;font-size:14px;color:var(--ink2)}
.sgroup ul{columns:2 340px;column-gap:40px;font-size:14px;padding:0 0 16px}.sgroup li{margin:0 0 8px;break-inside:avoid}
.chg ul{padding:0 0 14px 20px;list-style:disc;font-size:15px;max-width:80ch}.chg li{margin-bottom:4px}
.slist,.chg{margin-top:20px;border-bottom:1px solid #c6c6c6}
.chg .rel summary{flex-wrap:wrap;gap:2px 12px;padding:8px 0}
.chg .rel .rt{color:var(--ink);font-size:15px}.chg .rel .rd{margin-left:auto}
.chg .rel .rn{font-style:normal;font-size:12px;font-weight:600;color:#0043ce;border:1px solid #0f62fe;padding:1px 8px}
.chg .rel h3{font-size:13px;font-weight:600;color:var(--ink2);margin:4px 0 6px}
.chg .rel:target,.chg .rel.fresh{box-shadow:inset 3px 0 0 var(--blue);padding-left:14px}
.vnew{border-left:3px solid var(--blue);padding:4px 0 4px 12px;margin:14px 0 0;max-width:80ch}
[hidden]{display:none!important}
@media (max-width:900px){.hg{grid-template-columns:minmax(0,1fr)}.toc{flex-direction:row;flex-wrap:wrap;gap:6px 18px;border-left:0;padding-left:0}.toc::before{display:none}.toc a{border-bottom:1px solid currentColor}}
@media (max-width:760px){.chg .rel .rd{margin-left:0;flex-basis:100%}.fact summary{flex-direction:column;gap:2px;padding-top:11px;padding-bottom:11px}.fact summary::before{top:18px}.fact[open] summary::before{top:16px}.fc{font-size:15px;line-height:1.45}.fst{flex:none;font-size:13px}.fgroup{margin-top:22px}.fbody dl{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}.fsrc{grid-column:1/-1}.ffilter label{flex:1 1 150px}}
@media print{header.top,.ffilter,#fall,.toc{display:none}}
"""

JS = """
(function(){
var facts=[].slice.call(document.querySelectorAll('details.fact')),groups=[].slice.call(document.querySelectorAll('.fgroup'));
var fp=document.getElementById('fp'),fs=document.getElementById('fs'),cnt=document.getElementById('fcount'),all=document.getElementById('fall'),only=null;
/* on a wide screen every claim shows its detail; on a phone a claim is one line that opens */
if(matchMedia('(min-width:761px)').matches)facts.forEach(function(d){d.open=true});
function apply(){var n=0;facts.forEach(function(d){var ok=(!fp.value||d.dataset.p===fp.value)&&(!fs.value||d.dataset.s===fs.value)&&(!only||only.indexOf(d.id.slice(5))>=0);d.hidden=!ok;if(ok)n++});
  groups.forEach(function(h){h.hidden=!facts.some(function(d){return !d.hidden&&d.dataset.p===h.dataset.p})});
  cnt.textContent=n===facts.length?'All '+n+' claims':n+' of '+facts.length+' claims';all.hidden=n===facts.length}
function fromHash(){var h=decodeURIComponent(location.hash.slice(1));only=null;
  if(h.indexOf('f=')===0){only=h.slice(2).split(',');fp.value='';fs.value='';apply();var shown=facts.filter(function(d){return !d.hidden});shown.forEach(function(d){d.open=true});if(shown[0])document.getElementById('facts').scrollIntoView()}
  else{apply();var d=h.indexOf('fact-')===0&&document.getElementById(h);if(d){d.open=true;d.scrollIntoView()}}}
fp.addEventListener('change',function(){only=null;apply()});fs.addEventListener('change',function(){only=null;apply()});
all.addEventListener('click',function(){only=null;fp.value='';fs.value='';if(location.hash.indexOf('#f=')===0)history.replaceState(null,'',location.pathname+location.search);apply()});
fromHash();addEventListener('hashchange',fromHash);
})();
/* versions: open the one a link names, mark those that are new since the reader's last visit, and remember this visit once the list has been seen */
(function(){
var sec=document.getElementById('changes'),chip=document.getElementById('ver');if(!sec||!chip)return;
var cur=chip.dataset.v,seen=null,n=function(v){var p=String(v).split('.');return (+p[0]||0)*1000+(+p[1]||0)};
try{seen=localStorage.getItem('seenVersion')}catch(e){}
var rels=[].slice.call(sec.querySelectorAll('details.rel'));
if(seen&&n(seen)<n(cur)){var fresh=rels.filter(function(d){return n(d.dataset.v)>n(seen)});
  fresh.forEach(function(d){d.open=true;d.classList.add('fresh');var m=d.querySelector('.rn');if(m)m.hidden=false});
  var msg=document.getElementById('vnew');msg.textContent='You last saw version '+seen+'. '+(fresh.length===1?'One version is':fresh.length+' versions are')+' new for you, marked below.';msg.hidden=false}
function mark(){try{localStorage.setItem('seenVersion',cur)}catch(e){}chip.classList.remove('fresh');chip.setAttribute('aria-label','Version '+cur+'. What changed')}
function open(){var h=decodeURIComponent(location.hash.slice(1)),d=/^v[0-9]/.test(h)?document.getElementById(h):null;
  if(d&&d.tagName==='DETAILS'){d.open=true;d.scrollIntoView()}if(h==='changes'||d)mark()}
open();addEventListener('hashchange',open);
if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){if(es.some(function(e){return e.isIntersecting})){mark();io.disconnect()}});io.observe(sec.querySelector('.chg'))}
})();
"""


def build(root, arch_href="index.html", wb_href="whiteboarding.html", dz_href="designer.html"):
    order = [g for g in ORDER if g in PRODUCT]
    assert set(order) == set(PRODUCT), set(PRODUCT) - set(order)
    facts = sorted(FACTS.items(), key=lambda kv: order.index(kv[1]["product"]))
    rows, last = [], None
    for key, f in facts:
        if f["product"] != last:
            last = f["product"]
            rows.append(f'<h3 class="fgroup" data-p="{esc(last)}">{esc(last)}</h3>')
        rows.append(fact_html(key, f))
    products = "".join(f'<option value="{esc(p)}">{esc(p)}</option>' for p in order)
    statuses = "".join(f'<option value="{k}">{esc(v)}</option>' for k, v in STATUS.items() if any(f["status"] == k for f in FACTS.values()))
    groups = all_sources()
    total = sum(len(v) for v in groups.values())
    src_html = "".join(f'<details class="sgroup"><summary>{esc(g)} <span>{len(v)}</span></summary><ul>'
                       + "".join(f'<li><a href="{esc(u)}">{esc(t)}</a></li>' for t, u in v) + "</ul></details>" for g, v in groups.items())
    # one block per version: the newest is open, and each has its own link (#v1.9)
    def rel_html(i, r):
        groups = "".join(f'<h3>{label}</h3><ul>' + "".join(f"<li>{esc(x)}</li>" for x in r[g]) + "</ul>" for g, label in REL_GROUPS if r[g])
        return (f'<details class="rel" id="v{r["v"]}" data-v="{r["v"]}"{" open" if i == 0 else ""}><summary><b>Version {r["v"]}</b><span class="rt">{esc(r["title"])}</span>'
                f'<em class="rn" hidden>New for you</em><span class="rd">{human(r["date"])}</span></summary>{groups}</details>')
    chg_html = "".join(rel_html(i, r) for i, r in enumerate(RELEASES))
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{page_title("src")}</title>{meta_tags("src")}
{FONT_HEAD}
<style>{theme_vars() + themify(CSS + HEADER_CSS)}</style>{HEAD_JS}
</head><body>
{header("src", esc(arch_href), esc(wb_href), dz_href=esc(dz_href))}
<main>
<section class="band hero"><div class="wrap hg"><div>
<h1><span class="eyebrow">Reference for the architecture pages</span>Facts and sources</h1>
<p class="lead">Every dated or versioned claim the pages make, with its status, its source, the day it was checked and the day to check it again. Products change faster than diagrams, so read the status and the date before you rely on a claim.</p></div>
<nav class="toc" aria-label="Sections"><a href="#facts">Facts</a><a href="#sources">All sources</a><a href="#changes">What changed</a><a href="{esc(arch_href)}">Full architecture</a></nav>
</div></section>

<section class="band gray" id="facts"><div class="wrap">
<h2>Facts</h2>
<p class="sub">{len(FACTS)} claims, grouped by product. A Source link on the other pages opens the claim it belongs to.</p>
<div class="ffilter"><label>Product<select id="fp"><option value="">All products</option>{products}</select></label>
<label>Status<select id="fs"><option value="">Any status</option>{statuses}</select></label>
<button type="button" id="fall" hidden>Show all claims</button></div>
<p id="fcount" role="status"></p>
<div id="flist">{"".join(rows)}</div>
</div></section>

<section class="band" id="sources"><div class="wrap">
<h2>All sources</h2>
<p class="sub">The {total} pages and documents cited on the full architecture, the whiteboard and the designer, by product. Regulation cards link only to official government and regulator pages.</p>
<div class="slist">{src_html}</div>
</div></section>

<section class="band gray" id="changes"><div class="wrap">
<h2>What changed</h2>
<p class="sub">This is version {VERSION}, of {human(RELEASES[0]["date"])}. Each version lists what is new, changed and fixed, newest first. The second number goes up with each release. The first changes only when older links or saved sessions would stop working. The same list is available as a <a href="feed.xml">feed</a>.</p>
<p class="vnew" id="vnew" role="status" hidden></p>
<div class="chg">{chg_html}</div>
</div></section>
</main>
<footer class="pfoot"><div class="wrap">{footer_line("src")}</div></footer>
<script>{JS}</script>
<script>{BASE_JS}</script>
</body></html>
"""
    out = pathlib.Path(root) / SOURCES_PAGE
    out.write_text(page, encoding="utf-8")
    return out, len(page.encode("utf-8"))


if __name__ == "__main__":
    for g, v in all_sources().items():
        print(f"{len(v):3d}  {g}")
    for t, u in all_sources().get(OTHER, []):
        print("   other:", t, "|", u)
