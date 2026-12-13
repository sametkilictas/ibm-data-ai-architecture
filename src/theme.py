"""Shared header, light and dark themes, and the selector hint for both pages."""
import re
from deploy import payload_js, CHECKED
from changes import RELEASES, GROUPS, VERSION, UPDATED_ISO, human
import json
import countries

# The newest entry in changes.py gives every page its version and its date: the top bar, the footers, the README, the sitemap and the structured data.
UPDATED = human(UPDATED_ISO)

REPO = "https://github.com/sametkilictas/ibm-data-ai-architecture"
# The published pages as one archive: unzip it and open index.html. It is the branch the live site is served from.
OFFLINE_ZIP = REPO + "/archive/refs/heads/gh-pages.zip"
SOURCES_PAGE = "sources.html"
# IBM Plex is served from the fonts folder next to the pages, so a page calls no other site. An installed copy is used first.
_FACES = [("IBM Plex Sans", 300, "IBMPlexSans-Light", "IBM Plex Sans Light"), ("IBM Plex Sans", 400, "IBMPlexSans-Regular", "IBM Plex Sans"),
          ("IBM Plex Sans", 600, "IBMPlexSans-SemiBold", "IBM Plex Sans SemiBold"), ("IBM Plex Mono", 400, "IBMPlexMono-Regular", "IBM Plex Mono"),
          ("IBM Plex Mono", 600, "IBMPlexMono-SemiBold", "IBM Plex Mono SemiBold")]
FONT_FILES = [f"fonts/{f}-Latin1.woff2" for _, _, f, _ in _FACES]
FONT_CSS = "".join(f"@font-face{{font-family:'{fam}';font-style:normal;font-weight:{w};font-display:swap;src:local('{loc}'),url({FONT_FILES[i]}) format('woff2')}}"
                   for i, (fam, w, f, loc) in enumerate(_FACES)) + "\n"
# No preload: a preloaded font needs cross-origin approval, which a page opened from disk (the offline copy) cannot get.
FONT_HEAD = ""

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


HEADER_CSS = FONT_CSS + """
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
/* selection box: a quiet summary button, segmented controls on a soft track, and the tours as tabs */
.vbar .vsum{min-height:40px;padding:0 12px;gap:8px;font-size:14px;border-color:var(--b2);background:var(--s0)}
.vbar .vsum .vk{font-size:12px;letter-spacing:.04em;text-transform:uppercase}
.pick{border-color:var(--line);padding:12px 16px 6px}
.pick .indrow,.pick .ctl{display:grid;grid-template-columns:116px minmax(0,1fr);align-items:center;gap:4px 12px;margin:0 0 8px}
.pick .il{font-size:13px;font-weight:400;color:var(--ink2)}
.pick .inds,.pick .rbtns{display:inline-flex;flex-wrap:nowrap;gap:2px;padding:3px;background:var(--l1);border-radius:6px;max-width:100%;overflow-x:auto;scrollbar-width:none;justify-self:start}
.pick .ib,.pick .runrow .rbtn{min-height:34px;padding:0 12px;margin:0;border:1px solid transparent;border-radius:4px;background:transparent;color:var(--ink2);font-size:14px;flex:none}
.pick .ib:hover,.pick .runrow .rbtn:hover{color:var(--ink);border-color:transparent}
.pick .ib[aria-pressed=true],.pick .runrow .rbtn[aria-pressed=true]{background:var(--s0);color:var(--ink);border-color:var(--b2);font-weight:600}
.pick .runrow .rbtns{flex-wrap:nowrap}.pick .lnote,.pick .runrow .rnote{flex-basis:auto;grid-column:2;margin:0 0 2px;font-size:12px;color:var(--ink2)}.pick .rnote:empty{display:none}
@media (max-width:700px){.pick .indrow,.pick .ctl{grid-template-columns:1fr}.pick .lnote,.pick .runrow .rnote{grid-column:1}.pick .ib,.pick .runrow .rbtn{min-height:40px}}
.chips{gap:2px}
.chips .chip{border:0;border-bottom:2px solid transparent;background:transparent;color:var(--ink2);min-height:40px;padding:0 12px;white-space:nowrap}
.chips .chip:hover{color:var(--ink)}
.chips .chip[aria-pressed=true]{background:transparent;color:var(--ink);border-bottom-color:var(--blue);font-weight:600}
.hsel{position:relative;padding:0 12px;gap:6px}.hsel select{position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:pointer;font:inherit;font-size:16px;border:0;appearance:none;-webkit-appearance:none}
.hsel .hc{font-size:13px;font-weight:600;letter-spacing:.03em}.hsel .hc:empty{display:none}.hsel:focus-within{outline:2px solid var(--blue);outline-offset:-2px}
.hsel.on{border-color:#6929c4;color:#6929c4}.hres{padding:0 12px}.hres[aria-pressed=true]{background:#6929c4;border-color:#6929c4;color:#fff}
.hres:disabled{opacity:.45;cursor:not-allowed}html[data-theme=dark] .hsel.on{border-color:#be95ff;color:#be95ff}
.resm rect{stroke-width:1px}.resm text{font-size:8.5px;font-weight:600;letter-spacing:.02em;text-transform:uppercase}
.resm.in rect{fill:#6929c4;stroke:#6929c4}.resm.in text{fill:#fff}
.resm.cond rect{fill:var(--s0);stroke:#6929c4;stroke-dasharray:3 2}.resm.cond text{fill:#6929c4}
html[data-theme=dark] .resm.cond rect{stroke:#be95ff}html[data-theme=dark] .resm.cond text{fill:#be95ff}
#reskey{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:13px;margin:10px 0 0;color:var(--ink2);text-align:left}#reskey[hidden]{display:none}
#reskey .rk{display:inline-flex;gap:8px;align-items:baseline}#reskey .rk b{color:var(--ink)}
#reskey i{flex:none;width:22px;height:10px;border-radius:5px;display:inline-block}
#reskey.dzres{margin:0 0 10px}#reskey .rk-in{background:#6929c4}#reskey .rk-cd{border:1px dashed #6929c4}#reskey .rkn{flex-basis:100%}
.crules{flex-basis:100%}.crules summary{cursor:pointer;font-weight:600;color:var(--ink);min-height:32px}
.crules ul{list-style:none;margin:8px 0;padding:0;display:grid;gap:10px;grid-template-columns:repeat(auto-fill,minmax(280px,1fr))}
.crules li{font-size:13px;line-height:1.45}.crules li b{display:block;color:var(--ink);margin-bottom:2px}.crules .cn{margin:6px 0}
.rc{font-style:normal;font-size:11px;font-weight:600;padding:1px 8px;border-radius:9px;margin-right:6px;white-space:nowrap}
.rc.in{background:#6929c4;color:#fff}.rc.cd{border:1px dashed #6929c4;color:#6929c4}
html[data-theme=dark] .rc.cd,html[data-theme=dark] #reskey .rk-cd{border-color:#be95ff;color:#be95ff}
@media (max-width:1319px){.hbtn .hl{display:none}.hbtn{padding:0 12px}}
@media (max-width:1239px){.switch a small{display:none}.hbtn .hl{display:none}.hbtn{padding:0 12px}.brand{font-size:15px}}
@media (max-width:899px){.top{position:static;padding:8px 12px}html{scroll-padding-top:0}.tb{flex-wrap:wrap}.brand{flex:1;min-width:0;white-space:normal;font-size:14px}
  .switch{order:3;width:100%;margin:0}.switch a{flex:1;text-align:center;padding:4px 8px}}
.hilite{position:relative;animation:hintpulse 1.4s ease-out 4;box-shadow:0 0 0 3px #0f62fe}
@keyframes hintpulse{0%{box-shadow:0 0 0 0 rgba(15,98,254,.7)}70%{box-shadow:0 0 0 12px rgba(15,98,254,0)}100%{box-shadow:0 0 0 3px #0f62fe}}
.hintb{position:absolute;z-index:70;max-width:280px;background:#0f62fe;color:#fff;font-size:14px;line-height:1.35;padding:10px 12px;box-shadow:0 6px 18px rgba(0,0,0,.25);transition:opacity .4s}
.hintb::before{content:"";position:absolute;top:-6px;left:22px;width:12px;height:12px;background:#0f62fe;transform:rotate(45deg)}
.hintb.side::before{top:calc(50% - 6px);left:-6px}
.hintb.out{opacity:0}

.brand .bt{display:block}.bsub{display:block;font-size:12px;color:var(--ink2);font-weight:400;margin-top:2px}
.ver{color:inherit;text-decoration:underline;text-decoration-color:var(--b2);text-underline-offset:3px;padding:6px 2px;margin:-6px -2px -6px 6px;white-space:nowrap}.ver:hover{color:var(--link);text-decoration-color:currentColor}
.ver:focus-visible{outline:2px solid var(--blue);outline-offset:-3px}
.ver.fresh{color:var(--link);text-decoration-color:currentColor}.ver.fresh::after{content:"";display:inline-block;width:7px;height:7px;border-radius:50%;background:#0f62fe;margin-left:5px;vertical-align:1px}
.runrow .rbtn{font:inherit;font-size:14px;min-height:40px;padding:0 14px;border:1px solid var(--b2);background:var(--s0);color:var(--ink);cursor:pointer;margin:0 6px 6px 0}
.runrow .rbtn:hover{border-color:var(--blue)}.runrow .rbtn[aria-pressed=true]{background:#0f62fe;border-color:#0f62fe;color:#fff}
.runrow .rnote{flex-basis:100%;font-size:13px;color:var(--ink2);margin:2px 0 6px}
.runrow .rbtns{display:flex;flex-wrap:wrap}
.vsum .vk{flex:none}#vsumt{min-width:0;flex:0 1 auto}#vrun{white-space:nowrap;flex:none;margin-left:-4px}
g.swapped>rect:first-of-type,g.swapped>.bx{stroke:#b28600!important;stroke-dasharray:5 3;stroke-width:2px}
.dtag{font-size:9.5px;font-weight:600;letter-spacing:.02em;text-transform:uppercase;pointer-events:none}
.dtag.sw{fill:#8e6a00}.dtag.co{fill:var(--bt)}
html[data-theme=dark] .dtag.sw{fill:#f1c21b}
.runinfo{border-top:1px solid var(--line);margin-top:8px;padding-top:8px;font-size:13.5px}.runinfo p{margin:0 0 6px}
.runinfo .runsrc{font-size:12.5px;color:var(--ink2)}.runinfo a{color:var(--link)}
.runmore summary{cursor:pointer;color:var(--link);font-size:13px;padding:6px 0;width:fit-content}.runmore[open] summary{margin-bottom:4px}
.foot-links{display:block;margin-top:6px;font-size:13px}.foot-links a{color:var(--link)}
.srcl{font-size:13px;color:var(--ink2);white-space:nowrap}
.runb{font-size:12.5px;color:var(--ink2);margin:6px 0 0}
.runnote{border-left:3px solid #b28600;padding:6px 10px;background:var(--sy);font-size:14px;margin:10px 0}
.run-self{display:none}.run-swap .run-self{display:inline}.run-swap .run-any{display:none}
.foot-upd{font-size:13px;color:var(--ink2)}
h1 .eyebrow{display:block;font-size:14px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--bt);margin-bottom:12px;line-height:1.3}
g.swapped>rect:first-of-type,g.swapped>.bx{fill:var(--sy)!important}
g.cloudonly>rect:first-of-type,g.cloudonly>.bx{stroke:#0f62fe!important;stroke-width:2px}

.dtagp rect{fill:var(--s0);stroke-width:1px}.dtagp.ok rect{stroke:#198038}.dtagp.sa rect,.dtagp.co rect{stroke:#0f62fe}.dtagp.sw rect{stroke:#b28600;fill:#fcf4d6}
html[data-theme=dark] .dtagp.sw rect{fill:#332a05;stroke:#f1c21b}html[data-theme=dark] .dtagp.ok rect{stroke:#42be65}
.dtag{font-size:8.5px!important}
.dtag.ok{fill:#198038}.dtag.sa{fill:var(--bt)}html[data-theme=dark] .dtag.ok{fill:#42be65}
g.eswap .ln{stroke:#b28600!important;stroke-dasharray:none!important;stroke-width:2.4px}g.eswap .lb{fill:#8e6a00!important;font-weight:600}
html[data-theme=dark] g.eswap .ln{stroke:#f1c21b!important}html[data-theme=dark] g.eswap .lb{fill:#f1c21b!important}
g.rflash{animation:rflash 1.5s ease-out}
@keyframes rflash{0%{opacity:.25}30%{opacity:1}55%{opacity:.55}100%{opacity:1}}
#runkey{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:13px;color:var(--ink2);margin:6px 0 0}
#runkey .rk{display:inline-flex;align-items:center;gap:6px}#runkey i{display:inline-block;width:26px;height:14px}
#runkey .rk-sw{border:2px dashed #b28600;background:var(--sy)}#runkey .rk-swl{height:0;border-top:3px solid #b28600}
#runkey .rk-ok{width:auto;height:auto;font-style:normal}#runkey .rk-ok::before{content:"SELF-MANAGED";font-size:9.5px;font-weight:600;color:#198038}
#runkey .rk-co{border:2px solid #0f62fe}#runkey .rk-sa{width:auto;height:auto;font-style:normal}#runkey .rk-sa::before{content:"SAAS";font-size:9.5px;font-weight:600;color:var(--bt)}
html[data-theme=dark] #runkey .rk-ok::before{color:#42be65}
.run-swap a[href*="topics/tableflow"]:not(.runinfo a):not(.runsrc a)::after,.run-swap a[href*="real-time-context-engine"]:not(.runinfo a):not(.runsrc a)::after,.run-swap a[href*="confluent-intelligence"]:not(.runinfo a):not(.runsrc a)::after{content:" \\00b7 cloud only";font-size:.85em;color:#8e6a00}
@media (prefers-reduced-motion:reduce){g.rflash{animation:none}}

@page poster{size:A3 landscape;margin:10mm}
#posterprint{display:none}
@media print{body.printposter>*{display:none!important}body.printposter #posterprint{display:block!important;page:poster}
  #posterprint svg{width:100%;height:auto;max-height:245mm}#posterprint .phead h1{font-size:20pt;font-weight:300;margin:0;white-space:nowrap}#posterprint .phead p{font-size:9pt;margin:2pt 0 6pt;color:#525252}
  #posterprint .legend{display:flex;gap:18pt;font-size:9pt;list-style:none;padding:0;margin:4pt 0 0}}
footer.pfoot{padding:22px max(4vw,16px);border-top:1px solid var(--line);font-size:13px;color:var(--ink2);background:var(--bg)}footer.pfoot .wrap{max-width:1240px;margin:0 auto}
@media (prefers-reduced-motion:reduce){.hilite{animation:none}.hintb{transition:none}}
"""

MOON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M20.6 14.3A8.6 8.6 0 0 1 9.7 3.4a.75.75 0 0 0-1-.9A10.1 10.1 0 1 0 21.5 15.3a.75.75 0 0 0-.9-1z"/></svg>'
SUN = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.5" fill="currentColor"/><g stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M12 1.8v2.4M12 19.8v2.4M1.8 12h2.4M19.8 12h2.4M4.8 4.8l1.7 1.7M17.5 17.5l1.7 1.7M4.8 19.2l1.7-1.7M17.5 6.5l1.7-1.7"/></g></svg>'
CODE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M8 7l-5 5 5 5M16 7l5 5-5 5M13.5 4l-3 16"/></svg>'


GLOBE = '<svg viewBox="0 0 24 24" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.9 3 2.9 15 0 18M12 3c-2.9 3-2.9 15 0 18"/></g></svg>'
PIN = '<svg viewBox="0 0 24 24" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M12 21s-6.5-6.2-6.5-11a6.5 6.5 0 0 1 13 0c0 4.8-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.4"/></g></svg>'
# A globe that picks the country (its list opens the full names) and a pin that switches the residency marks on.
COUNTRY_TOOLS = (f'<span class="hbtn hsel" id="ctryw" title="Rules by location">{GLOBE}<span class="hc" id="ctryc"></span><select id="ctry" aria-label="Rules by location">'
                 + "".join(f'<option value="{c}">{n}</option>' for c, n, _ in countries.COUNTRIES)
                 + f'</select></span><button class="hbtn hres" type="button" id="resb" aria-pressed="false" aria-label="Residency marks on the diagram" title="Residency marks" disabled>{PIN}</button>')


def header(current, arch_href, wb_href, arch_cls="", wb_cls="", dz_href="designer.html"):
    a = f'<a href="{arch_href}"{arch_cls}' + (' aria-current="page"' if current == "arch" else "") + '>Full architecture<small>Every part and connection</small></a>'
    w = f'<a href="{wb_href}"{wb_cls}' + (' aria-current="page"' if current == "wb" else "") + '>Architecture whiteboarding<small>Decisions, step by step</small></a>'
    z = f'<a href="{dz_href}"' + (' aria-current="page"' if current == "dz" else "") + '>Design your own<small>Add parts, get guidance</small></a>'
    return ('<header class="top"><div class="tb"><span class="brand"><span><span class="bt"><b>IBM</b> Data and AI Platform Architecture</span><small class="bsub">Not an official IBM publication '
            f'<a class="ver" id="ver" href="{SOURCES_PAGE}#changes" data-v="{VERSION}" aria-label="Version {VERSION}. What changed">v{VERSION}</a></small></span></span>'
            f'<nav class="switch" aria-label="Switch between the views">{a}{w}{z}</nav>'
            f'<div class="htools">{COUNTRY_TOOLS if current in ("arch", "wb", "dz") else ""}<a class="hbtn" href="{REPO}" target="_blank" rel="noopener" aria-label="GitHub repository (opens in a new tab)">{CODE}<span class="hl">GitHub</span></a>'
            f'<button class="hbtn" type="button" id="thm" aria-pressed="false" aria-label="Dark theme">{MOON}<span class="hl">Dark</span></button></div></div>'
            + '</header><script>' + VERSION_JS + '</script>')


# A first visit remembers the version quietly. A later visit to a newer version marks the number until the reader opens what changed.
VERSION_JS = ("(function(){var a=document.getElementById('ver');if(!a)return;var cur=a.dataset.v,seen=null,n=function(v){var p=String(v).split('.');return (+p[0]||0)*1000+(+p[1]||0)};"
              "try{seen=localStorage.getItem('seenVersion')}catch(e){}"
              "if(!seen){try{localStorage.setItem('seenVersion',cur)}catch(e){}return}"
              "if(n(seen)<n(cur)){a.classList.add('fresh');a.setAttribute('aria-label','Version '+cur+', new since your last visit. What changed')}})();")

HEAD_JS = "<script>try{if(localStorage.getItem('theme')==='dark')document.documentElement.dataset.theme='dark'}catch(e){}</script>"

RUN_JS = r"""
(function(){
var DEP=__DEP__;
var MODES=[['any','Any'],['cloud','Managed cloud'],['self','Self-managed'],['country','In-country']];
var NOTES={any:'',cloud:'Cloud-only parts are marked.',self:'Cloud-only parts are replaced by their self-managed routes.',country:'Self-managed routes are shown. For cloud services, check each provider’s regions before relying on them for in-country data.'};
function get(){try{var v=new URLSearchParams(location.search).get('run');for(var i=0;i<MODES.length;i++)if(MODES[i][0]===v)return v}catch(e){}return 'any'}
var mode=get(),orig={};
function esc(x){return String(x).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function grp(id){return document.querySelector('svg g[data-id="'+id+'"],svg g[data-k="'+id+'"]')}
function swapOn(){return mode==='self'||mode==='country'}
function links(keys){var seen={};return keys.filter(function(k){if(seen[k]||!DEP.src[k])return false;seen[k]=1;return true}).map(function(k){var x=DEP.src[k];return '<a href="'+esc(x[1])+'" target="_blank" rel="noopener">'+esc(x[0])+'</a>'}).join(' · ')}
function cap(x){return x.charAt(0).toUpperCase()+x.slice(1)}
var LONG=18;function words(x){return (String(x).match(/\S+/g)||[]).length}
function lead(p){return p.lead||(p.runs==='self'?'Self-managed software.':'Runs as SaaS or self-managed.'+(p.ed?' Features differ by edition.':''))}
function info(id,sw){var k=DEP.node[id];if(!k)return '';var p=DEP.p[k],on=sw===undefined?swapOn():!!sw;
  var head='<b>'+(p.runs==='cloud'?(p.alt&&on?'Why this route: '+esc(p.name)+' is cloud only.':'Cloud only.'):esc(lead(p)))+'</b>';
  var text=p.runs==='cloud'&&p.alt&&on?cap(p.text.replace(/^Confluent Cloud only:\s*/,'').replace(/^Fully managed in Confluent Cloud only,?\s*/,'Only in Confluent Cloud, ')):p.text;
  var route=p.alt&&!on?'<p><b>Self-managed route: '+esc(p.alt.name)+'.</b> '+esc(cap(p.alt.text.replace(/^Self-managed route:\s*/,'')))+'</p>':'';
  var src='<p class="runsrc">'+links(p.src.concat(p.alt?p.alt.src:[]))+' · checked '+esc(DEP.checked)+'</p>';
  /* a card stays short: a long note opens on request, and the first line still says what matters */
  if(words(text)+(route?words(p.alt.text):0)<=LONG)return '<div class="runinfo"><p>'+head+' '+esc(text)+'</p>'+route+src+'</div>';
  return '<div class="runinfo"><p>'+head+(route?' Self-managed route: '+esc(p.alt.name)+'.':'')+'</p><details class="runmore"><summary>More on where it runs</summary><p>'+esc(text)+'</p>'+route+src+'</details></div>'}
function brief(id){var k=DEP.node[id];if(!k)return '';var p=DEP.p[k];return '<p class="runb">'+(p.runs==='cloud'?(swapOn()&&p.alt?'Self-managed route shown in place of '+esc(p.name):'Cloud only'):esc(lead(p).replace(/\.$/,'')))+'</p>'}
function note(ids){if(!swapOn()||!ids)return '';var out=[];ids.forEach(function(id){var k=DEP.node[id],p=k&&DEP.p[k];if(p&&p.alt&&out.indexOf(p)<0)out.push(p)});
  return out.map(function(p){return '<p class="runnote"><b>Self-managed:</b> '+esc(p.name)+' runs only in the cloud, so this shows '+esc(p.alt.name)+' instead.</p>'}).join('')}
/* one line on where a part runs, for lists: the standard lead, or the route that stands in for a cloud-only part */
function where(id){var k=DEP.node[id],p=k&&DEP.p[k];if(!p)return null;var sw=swapOn()&&!!p.alt;
  return {lead:p.runs==='cloud'?(sw?'Self-managed route, shown in place of '+p.name:'Cloud only'):lead(p).replace(/\.$/,''),alt:p.alt&&!sw?p.alt.name:null,cloud:p.runs==='cloud'}}
function alt(id){if(!swapOn())return null;var k=DEP.node[id],p=k&&DEP.p[k];if(!p||!p.alt)return null;var a=p.alt,u=DEP.src[a.src[0]];
  var d=a.text.replace(/^Self-managed route:\s*/,'');d=d.charAt(0).toUpperCase()+d.slice(1);
  return {t:'Self-managed route, shown instead of '+p.name,n:a.title,d:d,r:'',u:u?u[1]:null,s:a.s}}
function edgeAlt(eid){if(!swapOn())return null;for(var k in DEP.p){var p=DEP.p[k];if(p.alt&&p.alt.edges&&p.alt.edges[eid]){var x=p.alt.edges[eid];return {title:x.title,text:x.text,label:x.label,name:p.name,ends:x.ends||null}}}return null}
function step(id){var x=DEP.step&&DEP.step[id];if(!x)return '';return '<h4>Where it runs</h4><p>'+esc(x[0])+'</p><p class="runsrc">'+links(x[1])+' · checked '+esc(DEP.checked)+'</p>'}
function tag(g,txt,cls){var old=g.querySelector('.dtagp');if(old)old.parentNode.removeChild(old);if(!txt)return;var b;try{b=g.getBBox()}catch(e){return}
  var NS='http://www.w3.org/2000/svg',w=document.createElementNS(NS,'g');w.setAttribute('class','dtagp '+cls);
  var r=document.createElementNS(NS,'rect'),t=document.createElementNS(NS,'text');t.setAttribute('class','dtag '+cls);t.textContent=txt;w.appendChild(r);w.appendChild(t);g.appendChild(w);
  var tw=0;try{tw=t.getComputedTextLength()}catch(e){}if(!tw)tw=txt.length*6.2;
  var off=(g.hasAttribute('data-k')&&g.classList.contains('ctn'))?44:10,x1=b.x+b.width-off,x0=x1-tw-10;
  r.setAttribute('x',x0);r.setAttribute('y',b.y-7);r.setAttribute('width',tw+10);r.setAttribute('height',14);r.setAttribute('rx',7);
  t.setAttribute('x',x0+5);t.setAttribute('y',b.y+3.4)}
var STAND={b_bob:1,b_sc:1,b_vault:1,b_guard:1,pe_int:1,m_osai:1,p_cc:1},oedge={},ogeo={},prev=null;
function egrp(eid){return document.querySelector('svg g[data-e="'+eid+'"],svg g#e-'+eid)}
/* a swapped connection can end at another part: redraw it along its own points, and put it back when the view changes */
function geo(g,eid,x,sw){var pl=g.querySelectorAll('polyline'),pa=g.querySelector('path.ln');
  if(!ogeo[eid])ogeo[eid]=[pl.length?pl[0].getAttribute('points'):'',pa?pa.getAttribute('d'):''];
  var P=x.pts.map(function(q){return q[0]+','+q[1]});
  for(var i=0;i<pl.length;i++)pl[i].setAttribute('points',sw?P.join(' '):ogeo[eid][0]);
  if(pa)pa.setAttribute('d',sw?'M'+P.join(' L'):ogeo[eid][1])}
function paintEdges(){for(var k in DEP.p){var p=DEP.p[k];if(!p.alt||!p.alt.edges)continue;for(var eid in p.alt.edges){var g=egrp(eid);if(!g)continue;var x=p.alt.edges[eid],sw=swapOn();
    var ti=g.querySelector('title'),lb=g.querySelector('.lb');if(!oedge[eid])oedge[eid]=[ti?ti.textContent:'',lb?lb.textContent:''];
    if(ti)ti.textContent=sw?x.title:oedge[eid][0];if(lb&&x.label)lb.textContent=sw?x.label:oedge[eid][1];if(x.pts)geo(g,eid,x,sw);g.classList.toggle('eswap',sw)}}}
function selfOnly(){for(var id in DEP.node)if(DEP.p[DEP.node[id]].runs==='self'&&grp(id))return true;return false}
function paintTags(){Object.keys(DEP.node).forEach(function(id){var p=DEP.p[DEP.node[id]];if(p.runs==='cloud')return;var g=grp(id);if(!g)return;
    var self=p.runs==='self',saas=mode==='cloud'&&!self,show=id.indexOf('p_')===0||STAND[id]||(self&&mode==='cloud');
    tag(g,!show||mode==='any'?'':saas?'saas':'self-managed',saas?'sa':'ok')})}
function key(){var lg=document.querySelector('ul.legend,ul.legend2'),k=document.getElementById('runkey');
  if(mode==='any'){if(k)k.remove();return}if(!lg)return;if(!k){k=document.createElement('div');k.id='runkey';lg.parentNode.insertBefore(k,lg.nextSibling)}
  k.innerHTML=mode==='cloud'?'<span class="rk"><i class="rk-co"></i>Cloud-only service</span><span class="rk"><i class="rk-sa"></i>Also offered as SaaS</span>'+(selfOnly()?'<span class="rk"><i class="rk-ok"></i>Not offered as SaaS</span>':'')
    :'<span class="rk"><i class="rk-sw"></i>Self-managed route in place of a cloud-only service</span><span class="rk"><i class="rk-swl"></i>Its data path</span><span class="rk"><i class="rk-ok"></i>Runs self-managed</span>'}
function flash(){if(prev===null||prev===mode)return;var sel=document.querySelectorAll('svg g.swapped, svg g.cloudonly, svg g.eswap');
  sel.forEach(function(g){g.classList.remove('rflash');void g.getBBox;g.classList.add('rflash')});setTimeout(function(){sel.forEach(function(g){g.classList.remove('rflash')})},1600)}
function paint(){Object.keys(DEP.node).forEach(function(id){var p=DEP.p[DEP.node[id]];if(p.runs!=='cloud')return;var g=grp(id);if(!g)return;
    var t1=g.querySelector('.t1'),t2=g.querySelector('.t2');if(!orig[id])orig[id]=[t1?t1.textContent:'',t2?t2.textContent:''];
    var sw=!!(p.alt&&swapOn());if(t1)t1.textContent=sw?p.alt.t:orig[id][0];if(t2)t2.textContent=sw?p.alt.s:orig[id][1];
    g.classList.toggle('swapped',sw);g.classList.toggle('cloudonly',mode==='cloud');tag(g,sw?'self-managed route':mode==='cloud'?'cloud only':'',sw?'sw':'co');
    var al=sw?p.alt.title+': '+p.alt.s:null;if(!g.dataset.al)g.dataset.al=g.getAttribute('aria-label')||'';g.setAttribute('aria-label',al||g.dataset.al)});
  paintEdges();paintTags();key();document.body.classList.toggle('run-swap',swapOn());flash();prev=mode;
  var row=document.getElementById('runrow');if(row){row.querySelectorAll('.rbtn').forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.run===mode))});row.querySelector('.rnote').textContent=NOTES[mode]}
  var vr=document.getElementById('vrun');if(vr)vr.textContent=mode==='any'?'':' · '+MODES.filter(function(m){return m[0]===mode})[0][1]}
function set(m,push){if(!m)m='any';mode=m;paint();if(push!==false){try{var u=new URL(location.href);if(m==='any')u.searchParams.delete('run');else u.searchParams.set('run',m);history.replaceState(null,'',u.pathname+u.search.replace(/%2C/g,',')+u.hash)}catch(e){}}
  dispatchEvent(new CustomEvent('runchange',{detail:m}))}
window.RUN={info:info,brief:brief,note:note,where:where,step:step,set:set,alt:alt,edgeAlt:edgeAlt,get mode(){return mode},get swap(){return swapOn()},modes:MODES};
var pick=document.getElementById('pick');
if(pick){var arch=!!pick.querySelector('.indrow'),row=document.createElement('div');row.id='runrow';row.className=(arch?'indrow':'ctl')+' runrow';
  row.innerHTML='<span class="il" id="runl">Where it runs</span><div class="rbtns" role="group" aria-labelledby="runl">'+MODES.map(function(m){return '<button type="button" class="rbtn" data-run="'+m[0]+'" aria-pressed="false">'+m[1]+'</button>'}).join('')+'</div><p class="rnote"></p>';
  var f=document.getElementById('filt');pick.insertBefore(row,f||null);
  row.querySelectorAll('.rbtn').forEach(function(b){b.addEventListener('click',function(){set(b.dataset.run)})})}
var vs=document.getElementById('vsum');if(vs){var t=document.getElementById('vsumt'),sp=document.createElement('span');sp.id='vrun';sp.style.fontWeight='600';if(t&&t.parentNode)t.parentNode.insertBefore(sp,t.nextSibling)}
function start(){paint();if(mode!=='any')dispatchEvent(new CustomEvent('runchange',{detail:mode}))}
if(document.readyState==='loading')addEventListener('DOMContentLoaded',start);else start();
})();
""".replace("__DEP__", payload_js())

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
var used=false,targets=[],bubbles=[],done=false,timer=0;try{used=localStorage.getItem('pickUsed')==='1'}catch(e){}
vs.addEventListener('click',function(){try{localStorage.setItem('pickUsed','1')}catch(e){}clear()});
if(used)return;
targets=[[vs,vs.dataset.hint||'Open this to switch the industry and the depth']];
var ch=document.getElementById('chips');if(ch&&ch.dataset.hint)targets.push([ch,ch.dataset.hint]);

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
BASE_JS = PAGE_JS
PAGE_JS = PAGE_JS + RUN_JS

COUNTRY_JS = r"""
(function(){
var CT=__CT__;
var sel=document.getElementById('ctry'),rb=document.getElementById('resb');if(!sel||!rb)return;
function esc(x){return String(x).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function row(c){for(var i=0;i<CT.list.length;i++)if(CT.list[i][0]===c)return CT.list[i];return null}
var code='global',res=false,ind='cross',allOn=false,hasInd=!!document.getElementById('regs'),follows=hasInd;
try{var q=new URLSearchParams(location.search),qc=q.get('country'),ls=localStorage.getItem('country');code=qc&&row(qc)?qc:(ls&&row(ls)?ls:'global');
  var qr=q.get('res');res=qr!==null?qr==='1':localStorage.getItem('res')==='1'}catch(e){}
function cards(i,c){c=c||code;return CT.cards.filter(function(x){return x.c===c&&(!i||x.ind.indexOf(i)>=0)})}
/* the strictest rule among the cards of a reading decides the mark; an in-country rule reaches the processing parts only when its text covers processing */
function level(i){var cs=cards(i||ind),a=[],b=[],proc=false;cs.forEach(function(x){if(x.res==='in'){a.push(x);if(x.rs==='proc')proc=true}else if(x.res==='cond')b.push(x)});
  return {store:a.length?'in':b.length?'cond':'',proc:a.length&&proc?'in':b.length?'cond':'',ins:a,conds:b,n:cs.length}}
/* rules of the picked location that name any of these parts, their layer or a part inside them; the whiteboard and the designer draw some layers under other ids */
var ALIAS={p_osai:'m_osai',ai_reg:'m_osai',ai_serve:'m_osai',ai_wb:'m_osai',p_infra:'p_ocp',inf_hub:'p_ocp',inf_ocp:'p_ocp',inf_cpu:'p_ocp',inf_gpu:'p_ocp',inf_sto:'p_ocp',inf_net:'p_ocp'};
function match(ids,o){o=o||{};if(code==='global'||!ids||!ids.length)return [];var want={};
  ids.forEach(function(id){var a=[id],p=o.par?o.par(id):null;if(p)a.push(p);(o.kids?o.kids(id):[]).forEach(function(k){a.push(k)});a.forEach(function(k){want[k]=1;if(ALIAS[k])want[ALIAS[k]]=1})});
  return cards(o.ind||null).filter(function(x){return x.n.some(function(k){return want[k]})})}
function chip(x){return x.res==='in'?'<em class="rc in">'+(code==='eu'?'In the EU':'In-country')+'</em>':x.res==='cond'?'<em class="rc cd">Conditions</em>':''}
var NS='http://www.w3.org/2000/svg',TXT={'in':'in-country',cond:'conditions'},busy=false;
function els(id){return document.querySelectorAll('svg g[data-id="'+id+'"],svg g[data-k="'+id+'"],svg g[data-cid="'+id+'"]')}
function mark(g,kind,why){var r=g.querySelector('rect'),b;try{b=(r||g).getBBox()}catch(e){return}if(!b||!b.width)return;
  var w=document.createElementNS(NS,'g'),bx=document.createElementNS(NS,'rect'),t=document.createElementNS(NS,'text'),ti=document.createElementNS(NS,'title');
  w.setAttribute('class','resm '+kind);ti.textContent=why;var lab=kind==='in'&&code==='eu'?'in the EU':TXT[kind];t.textContent=lab;w.appendChild(ti);w.appendChild(bx);w.appendChild(t);g.appendChild(w);
  var tw=0;try{tw=t.getComputedTextLength()}catch(e){}if(!tw)tw=lab.length*5.6;var x0=b.x+10;
  bx.setAttribute('x',x0);bx.setAttribute('y',b.y-7);bx.setAttribute('width',tw+12);bx.setAttribute('height',14);bx.setAttribute('rx',7);t.setAttribute('x',x0+6);t.setAttribute('y',b.y+3.2)}
function paintMarks(){busy=true;var old=document.querySelectorAll('svg .resm');for(var i=0;i<old.length;i++)old[i].parentNode.removeChild(old[i]);
  if(res&&code!=='global'){var L=level(),nm=row(code)[2];
    var why=function(k){return (k==='in'?'Kept in '+nm+': ':'Leaves '+nm+' only under conditions: ')+(k==='in'?L.ins:L.conds).map(function(x){return x.t}).join('; ')};
    var put=function(ids,kind){if(!kind)return;ids.forEach(function(id){var e=els(id);for(var j=0;j<e.length;j++)mark(e[j],kind,why(kind))});
      Object.keys(CT.par).forEach(function(ch){if(ids.indexOf(CT.par[ch])<0||els(CT.par[ch]).length)return;var e=els(ch);for(var j=0;j<e.length;j++)mark(e[j],kind,why(kind))})};
    put(CT.store,L.store);put(CT.proc,L.proc)}
  setTimeout(function(){busy=false},0)}
function names(a){return a.map(function(x){return esc(x.t)}).join('; ')}
function key(){var k=document.getElementById('reskey');
  if(!k){var a=document.querySelector('ul.legend,ul.legend2'),w=document.querySelector('.dzwrap');if(!a&&!w)return;k=document.createElement('div');k.id='reskey';
    if(a)a.parentNode.insertBefore(k,a.nextSibling);else{k.className='dzres';w.parentNode.insertBefore(k,w)}}
  if(code==='global'){k.innerHTML='';k.hidden=true;return}
  var L=level(),nm=row(code)[2],h=hasInd?'<span class="rk rkn">'+cards(null).length+' rules for '+esc(nm)+', from official sources. <a href="#regh">See the rules</a></span>':'';
  if(res){if(L.ins.length)h+='<span class="rk"><i class="rk-in"></i><span><b>Kept in '+esc(nm)+':</b> '+names(L.ins)+'</span></span>';
    if(L.conds.length)h+='<span class="rk"><i class="rk-cd"></i><span><b>Leaves '+esc(nm)+' only under conditions:</b> '+names(L.conds)+'</span></span>';
    if(!L.ins.length&&!L.conds.length)h+='<span class="rk">No rule on where data is kept was confirmed from an official text for this reading in '+esc(nm)+'.</span>';
    h+='<span class="rk rkn">Marks sit on the parts that hold or process the data. '+(follows?'They follow the industry reading you pick.':'They show the rules that reach every sector; the full architecture shows each sector.')+'</span>'}
  if(!hasInd){var every=cards(null),mine=follows&&ind!=='cross'?cards(ind):every,all=allOn||mine.length===every.length?every:mine,od=k.querySelector('details.crules'),wasOpen=od&&od.open;
    h+='<details class="crules"'+(wasOpen?' open':'')+'><summary>Rules in '+esc(nm)+(all.length<every.length?' for this reading ('+all.length+' of '+every.length+')':' ('+every.length+')')+'</summary>'+(CT.note[code]?'<p class="cn">'+esc(CT.note[code])+'</p>':'')
    +(mine.length<every.length?'<p class="cn"><button type="button" class="linkbtn" id="rall">'+(allOn?'Show only this reading':'Show all '+every.length)+'</button></p>':'')
    +'<ul>'+all.map(function(x){return '<li><b>'+esc(x.t)+'</b>'+chip(x)+esc(x.x)+' <a href="'+esc(x.u)+'" target="_blank" rel="noopener">Source</a></li>'}).join('')+'</ul><p class="cn">Summaries to guide architecture decisions, not legal advice. Checked '+esc(CT.checked)+'.</p></details>'}
  k.hidden=!h;k.innerHTML=h;var ra=document.getElementById('rall');if(ra)ra.onclick=function(){allOn=!allOn;key()}}
function bar(){sel.value=code;var on=code!=='global',r=row(code),w=document.getElementById('ctryw'),c=document.getElementById('ctryc');
  rb.disabled=!on;rb.setAttribute('aria-pressed',String(res&&on));rb.title=on?'Residency marks for '+r[2]:'Residency marks: pick a location first';
  if(c)c.textContent=on?code.toUpperCase():'';if(w){w.classList.toggle('on',on);w.title='Rules by location: '+r[1]}}
function save(){try{localStorage.setItem('country',code);localStorage.setItem('res',res?'1':'0');var u=new URL(location.href);
    if(code==='global')u.searchParams.delete('country');else u.searchParams.set('country',code);if(res&&code!=='global')u.searchParams.set('res','1');else u.searchParams.delete('res');
    history.replaceState(null,'',u.pathname+u.search+u.hash)}catch(e){}}
function paint(){bar();paintMarks();key()}
function fire(){dispatchEvent(new CustomEvent('countrychange',{detail:{code:code,res:res}}))}
sel.addEventListener('change',function(){code=row(sel.value)?sel.value:'global';save();paint();fire()});
rb.addEventListener('click',function(){res=!res;save();paint();fire()});
addEventListener('runchange',function(){setTimeout(paintMarks,0)});
window.CTRY={cards:cards,level:level,chip:chip,paint:paint,match:match,checked:CT.checked,note:function(){return CT.note[code]||''},setInd:function(i){ind=i||'cross';follows=true;paintMarks();key()},
  /* how a rule that keeps data in place reads for this location, and what a design that runs elsewhere should do */
  get keep(){return code==='eu'?'in the EU':'in country'},get advice(){return code==='eu'?'Check that each managed service runs in an EU region, or set Where it runs to In-country.':'Set Where it runs to In-country, or record why this design can differ.'},
  get code(){return code},get name(){var r=row(code);return r?r[2]:''},get label(){var r=row(code);return r?r[1]:''},get res(){return res&&code!=='global'}};
function start(){paint();fire();var dz=document.getElementById('dzsvg');
  if(dz&&window.MutationObserver){var t=0;new MutationObserver(function(){if(busy||t)return;t=requestAnimationFrame(function(){t=0;paintMarks()})}).observe(dz,{childList:true,subtree:true})}}
if(document.readyState==='loading')addEventListener('DOMContentLoaded',start);else start();
})();
"""


def country_js(nodes):
    data = countries.payload(nodes)
    data["cards"] = [dict(c=c["c"], t=c["t"], x=c["x"], u=c["u"], n=c["n"], res=c["res"], rs=c["rs"], sec=c["sec"], ind=c["ind"]) for c in countries.check(nodes)]
    return COUNTRY_JS.replace("__CT__", json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))


import model as _model  # noqa: E402
PAGE_JS = PAGE_JS + country_js(_model.NODES)


def footer_line(here=""):
    """The line every page ends with. Reference material sits one link away, on the facts page, so the working pages stay short."""
    ref = "" if here == "src" else f'<a href="{SOURCES_PAGE}">Facts and sources</a> · <a href="{SOURCES_PAGE}#changes">What changed</a> · '
    return (f'<span class="foot-upd">Version {VERSION}. Last updated {UPDATED}. Deployment facts checked {CHECKED}. Not an official IBM publication.</span>'
            f'<span class="foot-links">{ref}<a href="{OFFLINE_ZIP}">Offline copy (zip)</a></span>')


SITE = "https://sametkilictas.github.io/ibm-data-ai-architecture/"


FAVICON = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 48 48'><rect width='48' height='48' rx='9' fill='#0f62fe'/>"
           "<path d='M13 33 L24 14 L35 33 Z' fill='none' stroke='#fff' stroke-width='3' stroke-linejoin='round'/>"
           "<circle cx='13' cy='33' r='5' fill='#fff'/><circle cx='24' cy='14' r='5' fill='#fff'/><circle cx='35' cy='33' r='5' fill='#fff'/></svg>")
ABOUT = ["watsonx.data", "watsonx.data integration", "watsonx.data intelligence", "IBM Confluent", "Apache Kafka", "Apache Iceberg",
         "watsonx.governance", "watsonx Orchestrate", "Red Hat OpenShift AI", "data lakehouse", "data governance", "AI agents"]
PAGES = {
    "arch": dict(title="IBM Data and AI Platform Architecture | watsonx reference",
                 url=SITE, img=SITE + "og-architecture.png", type="TechArticle",
                 desc="Interactive reference architecture for watsonx.data, IBM Confluent, data integration, governance and AI agents, with guided tours by industry.",
                 og="IBM Data and AI Platform Architecture",
                 ogdesc="Interactive reference architecture for watsonx.data, watsonx.data integration and intelligence, IBM Confluent, watsonx.governance and watsonx Orchestrate, with guided tours by industry and where each part can run. Not an official IBM publication."),
    "wb": dict(title="Architecture Whiteboarding Guide | IBM Data and AI Platform",
               url=SITE + "whiteboarding.html", img=SITE + "og-whiteboarding.png", type="TechArticle",
               desc="Whiteboard a data and AI architecture step by step: from consumers back to sources, with decision guides, deployment options and a session record.",
               og="Architecture whiteboarding: IBM Data and AI Platform Architecture",
               ogdesc="Whiteboard the data and AI architecture step by step, from the people who use data back to the sources, with decision guides, deployment options and a session record. Not an official IBM publication."),
    "dz": dict(title="Architecture Designer | IBM Data and AI Platform",
               url=SITE + "designer.html", img=SITE + "og-designer.png", type="WebApplication",
               desc="Design a data and AI architecture part by part, with decision points and guidance for each IBM part, then export to draw.io, PNG and a decision record.",
               og="Design your own: IBM Data and AI Platform Architecture",
               ogdesc="Design a data and AI architecture part by part. Each IBM part brings its decision points, guidance and where it can run; export to draw.io, PNG, SVG and a decision record. Not an official IBM publication."),
    "src": dict(title="Facts and Sources | IBM Data and AI Platform Architecture",
                url=SITE + SOURCES_PAGE, img=SITE + "og-architecture.png", type="WebPage",
                desc="Every dated claim on the IBM data and AI architecture pages, with its status, source, the day it was checked and the day to check it again.",
                og="Facts and sources: IBM Data and AI Platform Architecture",
                ogdesc="Every dated or versioned claim the architecture pages make, with its status, its source, the day it was checked and what changed. Not an official IBM publication."),
}
CRUMB = {"wb": "Architecture whiteboarding", "dz": "Design your own", "src": "Facts and sources"}


def page_title(page):
    return PAGES[page]["title"]


def meta_tags(page, favicon_href="favicon.svg"):
    """Search and share tags for one page: description, canonical, robots, Open Graph, Twitter, icons and JSON-LD."""
    import json as _json
    P = PAGES[page]
    e = lambda x: x.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")
    graph = [{"@type": "WebSite", "@id": SITE + "#website", "url": SITE, "name": "IBM Data and AI Platform Architecture", "inLanguage": "en"},
             {"@type": P["type"], "@id": P["url"] + "#page", "url": P["url"], "headline": P["og"], "name": P["title"], "description": P["desc"],
              "inLanguage": "en", "isPartOf": {"@id": SITE + "#website"}, "image": P["img"], "dateModified": UPDATED_ISO, "version": VERSION,
              "about": [{"@type": "Thing", "name": a} for a in ABOUT], "isAccessibleForFree": True}]
    if P["type"] == "WebApplication":
        graph[1].update(applicationCategory="DesignApplication", operatingSystem="Any, in a web browser")
    if page in CRUMB:
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Full architecture", "item": SITE},
            {"@type": "ListItem", "position": 2, "name": CRUMB[page], "item": P["url"]}]})
    ld = _json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")
    return (f'<meta name="description" content="{e(P["desc"])}"><meta name="version" content="{VERSION}">'
            f'<link rel="canonical" href="{P["url"]}">'
            '<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">'
            '<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#161616" media="(prefers-color-scheme: dark)">'
            f'<link rel="icon" href="{favicon_href}" type="image/svg+xml"><link rel="apple-touch-icon" href="apple-touch-icon.png">'
            f'<link rel="sitemap" type="application/xml" href="{SITE}sitemap.xml">'
            f'<link rel="alternate" type="application/atom+xml" title="Changes to the IBM Data and AI Platform Architecture" href="{SITE}feed.xml">'
            '<meta property="og:type" content="article"><meta property="og:site_name" content="IBM Data and AI Platform Architecture"><meta property="og:locale" content="en_US">'
            f'<meta property="og:title" content="{e(P["og"])}"><meta property="og:description" content="{e(P["ogdesc"])}"><meta property="og:url" content="{P["url"]}">'
            f'<meta property="og:image" content="{P["img"]}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:type" content="image/png">'
            f'<meta property="og:image:alt" content="{e(P["og"])}: diagram preview"><meta property="article:modified_time" content="{UPDATED_ISO}">'
            f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(P["og"])}"><meta name="twitter:description" content="{e(P["desc"])}">'
            f'<meta name="twitter:image" content="{P["img"]}"><meta name="twitter:image:alt" content="{e(P["og"])}: diagram preview">'
            f'<script type="application/ld+json">{ld}</script>')


def sitemap():
    urls = [(SITE, "1.0"), (SITE + "whiteboarding.html", "0.8"), (SITE + "designer.html", "0.8"), (SITE + SOURCES_PAGE, "0.5")]
    body = "".join(f"<url><loc>{u}</loc><lastmod>{UPDATED_ISO}</lastmod><changefreq>monthly</changefreq><priority>{p}</priority></url>" for u, p in urls)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>\n'


def feed():
    """Atom feed of changes.py, one entry per version, for readers who want to know when a claim changes."""
    x = lambda t: t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    body = lambda r: "".join(f"<h4>{label}</h4><ul>" + "".join("<li>" + x(i) + "</li>" for i in r[g]) + "</ul>" for g, label in GROUPS if r[g])
    # versions of one day keep their order: each is stamped an hour after the one before it that day
    stamp = lambda i, r: f'{r["date"]}T{sum(1 for q in RELEASES[i + 1:] if q["date"] == r["date"]):02d}:00:00Z'
    entries = "".join(
        f'<entry><title>Version {r["v"]}: {x(r["title"])}</title><id>{SITE}#v{r["v"]}</id><link href="{SITE}{SOURCES_PAGE}#v{r["v"]}"/><updated>{stamp(i, r)}</updated>'
        f'<content type="html">{x(body(r))}</content></entry>' for i, r in enumerate(RELEASES))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom"><title>IBM Data and AI Platform Architecture: versions</title>'
            f'<subtitle>Not an official IBM publication.</subtitle><id>{SITE}</id><link href="{SITE}"/><link rel="self" href="{SITE}feed.xml"/>'
            f'<updated>{stamp(0, RELEASES[0])}</updated><author><name>IBM Data and AI Platform Architecture</name></author>{entries}</feed>\n')


def write_site_files(root):
    """sitemap.xml and feed.xml follow the dates in changes.py, so the build writes them with the pages."""
    import pathlib
    root = pathlib.Path(root)
    (root / "sitemap.xml").write_text(sitemap(), encoding="utf-8")
    (root / "feed.xml").write_text(feed(), encoding="utf-8")
