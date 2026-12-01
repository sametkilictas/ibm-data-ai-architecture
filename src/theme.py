"""Shared header, light and dark themes, and the selector hint for both pages."""
import re

REPO = "https://github.com/sametkilictas/ibm-data-ai-architecture"

# light value, dark value
VARS = {
    "s0": ("#fff", "#262626"), "s1": ("#f4f4f4", "#333333"),
    "ink3": ("#393939", "#e0e0e0"), "ink4": ("#6f6f6f", "#a8a8a8"),
    "b1": ("#c6c6c6", "#525252"), "b2": ("#8d8d8d", "#6f6f6f"),
    "link": ("#0043ce", "#78a9ff"), "bt": ("#0f62fe", "#78a9ff"), "pt": ("#6929c4", "#be95ff"),
    "tt": ("#005d5d", "#3ddbd9"), "gt": ("#198038", "#42be65"), "rt": ("#da1e28", "#ff8389"),
    "sb": ("#edf5ff", "#0e2a55"), "sb2": ("#d0e2ff", "#163a75"), "sb3": ("#a6c8ff", "#2557a7"), "lb": ("#a6c8ff", "#2557a7"),
    "sp": ("#f6f2ff", "#2a1a4a"), "sp2": ("#fcfaff", "#1f1733"), "st": ("#d9fbfb", "#0b3536"),
    "sr": ("#fff8f8", "#351416"), "sr2": ("#ffd7d9", "#5c1f24"), "sy": ("#fcf4d6", "#332a05"), "sg": ("#a7f0ba", "#0f3d1e"),
    "inv": ("#161616", "#f4f4f4"), "inv2": ("#262626", "#e0e0e0"), "inv3": ("#393939", "#c6c6c6"), "oninv": ("#fff", "#161616"),
}
DARK_BASE = "--bg:#161616;--ink:#f4f4f4;--ink2:#c6c6c6;--l1:#1c1c1c;--line:#393939;--blue:#0f62fe;--blue2:#78a9ff;--pur:#a56eff;--teal:#08bdba"

BG = {"fff": "s0", "ffffff": "s0", "f4f4f4": "s1", "edf5ff": "sb", "d0e2ff": "sb2", "a6c8ff": "sb3", "f6f2ff": "sp", "fcfaff": "sp2",
      "d9fbfb": "st", "fff8f8": "sr", "ffd7d9": "sr2", "fcf4d6": "sy", "a7f0ba": "sg", "e0e0e0": "line", "e4e4e4": "line",
      "d4d4d4": "line", "c6c6c6": "b1", "a8a8a8": "b2"}
BG_DARK = {"161616": "inv", "262626": "inv2", "393939": "inv3", "525252": "inv3"}
TEXT = {"161616": "ink", "262626": "ink", "525252": "ink2", "393939": "ink3", "6f6f6f": "ink4", "0043ce": "link", "0f62fe": "bt",
        "6929c4": "pt", "005d5d": "tt", "198038": "gt", "da1e28": "rt"}
LINE = {"e0e0e0": "line", "e4e4e4": "line", "d4d4d4": "line", "c6c6c6": "b1", "8d8d8d": "b2", "161616": "ink", "393939": "ink3",
        "525252": "ink2", "6f6f6f": "ink4", "fff": "s0", "ffffff": "s0", "a6c8ff": "lb", "d0e2ff": "lb", "f4f4f4": "s1", "edf5ff": "sb"}
HEX = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![\w-])")
DARKS = {"161616", "262626", "393939", "525252"}


def _v(name):
    return f"var(--{name})"


def themify(css):
    """Swap fixed colours for theme variables, reading each property in context."""
    def block(m):
        sel, body = m.group(1), m.group(2)
        decls = body.split(";")
        has_dark_bg = any(re.match(r"\s*background(-color)?\s*:", d) and any(h.lower() in DARKS for h in HEX.findall(d)) for d in decls)
        text_sel = bool(re.search(r"(^|[\s,>])text\b|\.(t1|t2|ct|cs|lb|pn|sl-t|sl-n)\b", sel))
        shape_keep = "circle" in sel
        out = []
        for d in decls:
            if ":" not in d or d.strip().startswith("--"):
                out.append(d); continue
            prop, val = d.split(":", 1)
            p = prop.strip().lower()

            def sub(h):
                c = h.group(1).lower()
                if p in ("background", "background-color", "background-image"):
                    if c in BG: return _v(BG[c])
                    if c in BG_DARK and p != "background-image": return _v(BG_DARK[c])
                elif p == "fill":
                    if shape_keep: return h.group(0)
                    if c in ("fff", "ffffff") and text_sel: return h.group(0)
                    if c in BG: return _v(BG[c])
                    if c in TEXT: return _v(TEXT[c])
                elif p == "color":
                    if c in ("fff", "ffffff") and has_dark_bg: return _v("oninv")
                    if c in TEXT: return _v(TEXT[c])
                elif p.startswith(("border", "outline", "box-shadow", "text-decoration", "column-rule")) or p == "stroke":
                    if p == "stroke" and shape_keep: return h.group(0)
                    if c in LINE: return _v(LINE[c])
                return h.group(0)
            out.append(prop + ":" + HEX.sub(sub, val))
        return sel + "{" + ";".join(out) + "}"
    return re.sub(r"([^{}]*)\{([^{}]*)\}", block, css)


def theme_vars():
    light = ";".join(f"--{k}:{v[0]}" for k, v in VARS.items())
    dark = ";".join(f"--{k}:{v[1]}" for k, v in VARS.items())
    return (f":root{{{light}}}\n"
            f"html[data-theme=dark]{{color-scheme:dark;{DARK_BASE};{dark}}}\n"
            "html[data-theme=dark] img.keep-light,html[data-theme=dark] .scr{color-scheme:light}\n"
            "html[data-theme=dark] [style*=\"border-color:#393939\"]{border-color:var(--ink3)!important}"
            "html[data-theme=dark] [style*=\"border-color:#6f6f6f\"]{border-color:var(--ink4)!important}\n")


HEADER_CSS = """
.top{position:sticky;top:0;z-index:60;background:var(--s0);border-bottom:1px solid var(--line);padding:8px max(4vw,16px);font-size:14px}
.tb{display:flex;align-items:center;gap:10px 18px;flex-wrap:nowrap;justify-content:space-between;max-width:1240px;margin:0 auto}
.brand{display:flex;align-items:center;gap:10px;font-size:16px;line-height:1.2;color:var(--ink);white-space:nowrap}
.brand::before{content:"";width:4px;height:26px;background:var(--blue);flex:none}
.brand b{font-weight:600}.brand span{font-weight:400}
.switch{display:flex;border:1px solid var(--b2);background:var(--s0);margin:0 auto}
.switch a{display:flex;flex-direction:column;justify-content:center;min-height:44px;padding:4px 16px;color:var(--ink);text-decoration:none;font-size:14px;font-weight:600;line-height:1.25}
.switch a+a{border-left:1px solid var(--b2)}
.switch a small{font-size:12px;font-weight:400;color:var(--ink2)}
.switch a:hover{background:var(--sb);color:var(--link)}
.switch a:focus-visible,.hbtn:focus-visible{outline:2px solid var(--blue);outline-offset:-2px}
.switch a[aria-current=page]{background:#0f62fe;color:#fff;cursor:default}.switch a[aria-current=page] small{color:#d0e2ff}
.htools{display:flex;gap:8px;flex:none}
.hbtn{font:inherit;font-size:14px;display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:0 14px;border:1px solid var(--b2);background:var(--s0);color:var(--ink);text-decoration:none;cursor:pointer}
.hbtn:hover{background:var(--sb);color:var(--link)}
.hbtn svg{width:18px;height:18px;flex:none}
html{scroll-padding-top:76px}
@media (max-width:1179px){.switch a small{display:none}.hbtn .hl{display:none}.hbtn{padding:0 12px}.brand{font-size:15px}}
@media (max-width:899px){.top{position:static;padding:8px 12px}html{scroll-padding-top:0}.tb{flex-wrap:wrap}.brand{flex:1;min-width:0;white-space:normal;font-size:14px}
  .switch{order:3;width:100%;margin:0}.switch a{flex:1;text-align:center;padding:4px 8px}}
.hilite{position:relative;animation:hintpulse 1.4s ease-out 4;box-shadow:0 0 0 3px #0f62fe}
@keyframes hintpulse{0%{box-shadow:0 0 0 0 rgba(15,98,254,.7)}70%{box-shadow:0 0 0 12px rgba(15,98,254,0)}100%{box-shadow:0 0 0 3px #0f62fe}}
.hintb{position:absolute;z-index:70;max-width:280px;background:#0f62fe;color:#fff;font-size:14px;line-height:1.35;padding:10px 12px;box-shadow:0 6px 18px rgba(0,0,0,.25);transition:opacity .4s}
.hintb::before{content:"";position:absolute;top:-6px;left:22px;width:12px;height:12px;background:#0f62fe;transform:rotate(45deg)}
.hintb.side::before{top:calc(50% - 6px);left:-6px}
.hintb.out{opacity:0}
@media (prefers-reduced-motion:reduce){.hilite{animation:none}.hintb{transition:none}}
"""

MOON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M20.6 14.3A8.6 8.6 0 0 1 9.7 3.4a.75.75 0 0 0-1-.9A10.1 10.1 0 1 0 21.5 15.3a.75.75 0 0 0-.9-1z"/></svg>'
SUN = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.5" fill="currentColor"/><g stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M12 1.8v2.4M12 19.8v2.4M1.8 12h2.4M19.8 12h2.4M4.8 4.8l1.7 1.7M17.5 17.5l1.7 1.7M4.8 19.2l1.7-1.7M17.5 6.5l1.7-1.7"/></g></svg>'
CODE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M8 7l-5 5 5 5M16 7l5 5-5 5M13.5 4l-3 16"/></svg>'


def header(current, arch_href, wb_href, arch_cls="", wb_cls=""):
    a = f'<a href="{arch_href}"{arch_cls}' + (' aria-current="page"' if current == "arch" else "") + '>Full architecture<small>Every part and connection</small></a>'
    w = f'<a href="{wb_href}"{wb_cls}' + (' aria-current="page"' if current == "wb" else "") + '>Architecture whiteboarding<small>Decisions, step by step</small></a>'
    return ('<header class="top"><div class="tb"><span class="brand"><span><b>IBM</b> Data and AI Platform Architecture</span></span>'
            f'<nav class="switch" aria-label="Switch between the two views">{a}{w}</nav>'
            f'<div class="htools"><a class="hbtn" href="{REPO}" target="_blank" rel="noopener" aria-label="GitHub repository (opens in a new tab)">{CODE}<span class="hl">GitHub</span></a>'
            f'<button class="hbtn" type="button" id="thm" aria-pressed="false" aria-label="Dark theme">{MOON}<span class="hl">Dark</span></button></div></div></header>')


HEAD_JS = "<script>try{if(localStorage.getItem('theme')==='dark')document.documentElement.dataset.theme='dark'}catch(e){}</script>"

PAGE_JS = """
(function(){
var root=document.documentElement,b=document.getElementById('thm');
var MOON=%s,SUN=%s;
function show(){var d=root.dataset.theme==='dark';if(!b)return;b.setAttribute('aria-pressed',String(d));b.setAttribute('aria-label',d?'Light theme':'Dark theme');
  b.innerHTML=(d?SUN:MOON)+'<span class="hl">'+(d?'Light':'Dark')+'</span>'}
if(b)b.addEventListener('click',function(){var d=root.dataset.theme!=='dark';if(d)root.dataset.theme='dark';else delete root.dataset.theme;
  try{localStorage.setItem('theme',d?'dark':'light')}catch(e){}show()});
show();
/* point out the selectors the first time they come into view */
var vs=document.getElementById('vsum');if(!vs||!('IntersectionObserver' in window))return;
var used=false;try{used=localStorage.getItem('pickUsed')==='1'}catch(e){}
vs.addEventListener('click',function(){try{localStorage.setItem('pickUsed','1')}catch(e){}clear()});
if(used)return;
var targets=[[vs,vs.dataset.hint||'Open this to switch the industry and the depth']];
var ch=document.getElementById('chips');if(ch&&ch.dataset.hint)targets.push([ch,ch.dataset.hint]);
var bubbles=[],done=false,timer=0;
function clear(){targets.forEach(function(t){t[0].classList.remove('hilite')});bubbles.forEach(function(x){x.classList.add('out');setTimeout(function(){x.remove()},450)});bubbles=[];clearTimeout(timer);removeEventListener('pointerdown',clear,true);removeEventListener('keydown',clear,true)}
function place(el,x){var r=el.getBoundingClientRect(),w=x.offsetWidth;
  if(r.right+w+28<innerWidth&&r.height<70){x.classList.add('side');x.style.left=(r.right+scrollX+16)+'px';x.style.top=(r.top+scrollY+r.height/2-x.offsetHeight/2)+'px'}
  else{x.style.left=Math.max(8,Math.min(r.left+scrollX,scrollX+innerWidth-w-8))+'px';x.style.top=(r.bottom+scrollY+12)+'px'}}
function step(i){if(i>=targets.length){clear();return}
  targets.forEach(function(t){t[0].classList.remove('hilite')});bubbles.forEach(function(x){x.remove()});bubbles=[];
  var el=targets[i][0];if(!el.getBoundingClientRect().width){step(i+1);return}
  el.classList.add('hilite');var x=document.createElement('div');x.className='hintb';x.setAttribute('role','status');x.textContent=targets[i][1];
  document.body.appendChild(x);place(el,x);bubbles.push(x);timer=setTimeout(function(){step(i+1)},3800)}
function go(){if(done)return;done=true;step(0);setTimeout(function(){addEventListener('pointerdown',clear,true);addEventListener('keydown',clear,true)},400)}
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting&&e.intersectionRatio>=.9){io.disconnect();setTimeout(go,500)}})},{threshold:[.9]});
io.observe(vs);
})();
""" % ("'" + MOON.replace("'", "\\'") + "'", "'" + SUN.replace("'", "\\'") + "'")
