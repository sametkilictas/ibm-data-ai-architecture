"""Check that the built pages agree with their sources, with the README and with each other.

Usage, after the three build commands:  python3 scripts/check_site.py
Exit code 1 when a check fails. Reminders do not fail the check: claims that are due for review, which the monthly link
check (scripts/check_links.py) reports, source links that no page uses, and a commit newer than the change log.

The build already refuses to run when the model is inconsistent (a tour names a part that does not exist, a product
has no row in "Who does what", the designer refuses a connection a part needs, the blank board prints a question in
the wrong box). This script checks what only shows up after the build: counts, dates, links, fonts and how much each page holds.
It needs Python 3 only.
"""
import html
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
import changes  # noqa: E402
import check_links  # noqa: E402
import facts  # noqa: E402
import regs  # noqa: E402

PAGES = ["index.html", "whiteboarding.html", "designer.html", "sources.html"]
# How much a working page may hold before reference material has to move to sources.html: the words a reader can
# see without opening anything, and the sections on the page. The word budgets are about a tenth above the pages as they
# stood on 8 December 2026 (1,917, 2,141 and 384 words); the section budgets are the counts of that day, with room for
# one more on the designer. Raise a budget on purpose, not to make a failing check pass.
# The count includes the diagram's own labels, so a new layer raises it: 2,100 grew to 2,200 with the data virtualization and business automation layers.
# The version in the top bar and the footer adds three words to every page: 2,200 grew to 2,210 for it.
BUDGET = {"index.html": dict(words=2210, sections=8), "whiteboarding.html": dict(words=2350, sections=6), "designer.html": dict(words=450, sections=2)}
NUMW = ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve"]
OWN = ("https://sametkilictas.github.io", "https://github.com/sametkilictas", "https://fonts.googleapis.com", "https://fonts.gstatic.com")
failures, notes, unused = [], [], []


def check(ok, message):
    if not ok:
        failures.append(message)


def embedded(page, element_id):
    m = re.search(r'<script type="application/json" id="%s">(.*?)</script>' % element_id, page, re.S)
    return json.loads(m.group(1)) if m else None


text = {p: (ROOT / p).read_text(encoding="utf-8") for p in PAGES}
readme = (ROOT / "README.md").read_text(encoding="utf-8")

# ---- counts that the pages state in words
data = embedded(text["index.html"], "dgdata")
heading = re.search(r'<h2 id="uch">(.*?)</h2>', text["index.html"]).group(1)
tours = len(data["ucs"])
want = NUMW[tours] if tours < len(NUMW) else str(tours)
check(heading.startswith(want + " "), f'The use case heading says "{heading}" and there are {tours} cross-industry tours.')
wb = embedded(text["whiteboarding.html"], "wbdata")
for n in re.findall(r"Decision points? 1 to (\d+)", readme):
    check(int(n) == len(wb["steps"]), f"The README counts {n} decision points and the whiteboard has {len(wb['steps'])}.")
# the numbers the README states in its own words
tours_all = tours + sum(len(i["tours"] or []) for i in data["inds"])
for pattern, have, what in [(r"(\d+) guided tours", tours_all, "guided tours"),
                            (r"all (\d+) connections", len(data["detail"]["lines"]), "connections in the detailed view"),
                            (r"(\d+) decision points", len(wb["steps"]), "decision points on the whiteboard")]:
    said = re.findall(pattern, readme)
    check(bool(said), f"The README no longer states the number of {what}.")
    for n in said:
        check(int(n) == have, f"The README says {n} {what} and the pages have {have}.")
for n in re.findall(r"All (\d+) parts", text["designer.html"]):
    check(int(n) == len(embedded(text["designer.html"], "dzdata")["cat"]), f"The designer says {n} parts and its catalogue has another number.")

# ---- the whiteboard walks the same use cases as the full architecture: same list per reading, same order, same words
for I in data["inds"]:
    W = next((x for x in wb["inds"] if x["id"] == I["id"]), None)
    check(W is not None, f'The whiteboard has no {I["name"]} reading.')
    if not W:
        continue
    A, B = I["tours"] or data["ucs"], W["ucs"]
    check([u["id"] for u in A] == [u["id"] for u in B], f'The {I["name"]} reading lists other use cases on the whiteboard than on the full architecture.')
    for a, b in zip(A, B):
        same = (a["name"], a["q"], a["a"], a["who"], [(s["t"], s["x"], s.get("st"), s.get("sx")) for s in a["steps"]]) == \
               (b["name"], b["q"], b["a"], b["who"], [(s["t"], s["x"], s.get("st"), s.get("sx")) for s in b["steps"]])
        check(same, f'The use case "{a["name"]}" reads differently on the whiteboard and on the full architecture.')
    check(W["arch"] in [u["id"] for u in B], f'The {I["name"]} reading opens the whiteboard with a use case it does not have.')
check(len(wb["inds"]) == len(data["inds"]), "The whiteboard and the full architecture list a different number of industry readings.")

# ---- versions: every entry in changes.py has a number that only goes up, a title and something to say
RELS = changes.RELEASES
for i, r in enumerate(RELS):
    check(re.fullmatch(r"[1-9]\d*\.\d+", r["v"]) is not None, f'src/changes.py: "{r["v"]}" is not a version like 1.9.')
    check(bool(r["title"].strip()), f'src/changes.py: version {r["v"]} has no title.')
    check(bool(changes.items(r)), f'src/changes.py: version {r["v"]} lists no change.')
    if i:
        newer = RELS[i - 1]
        check(changes.vnum(newer["v"]) > changes.vnum(r["v"]), f'src/changes.py: version {newer["v"]} stands above {r["v"]} but is not newer.')
        check(newer["date"] >= r["date"], f'src/changes.py: version {newer["v"]} is dated before {r["v"]}.')
ver = changes.VERSION
src_page = text["sources.html"]
for p, t in text.items():
    check(f'<meta name="version" content="{ver}">' in t, f"{p}: the page does not carry version {ver}.")
    check(f'id="ver" href="sources.html#changes" data-v="{ver}"' in t and f">v{ver}</a>" in t, f"{p}: the top bar does not show v{ver}.")
    check(f"Version {ver}. Last updated" in t, f"{p}: the footer does not say Version {ver}.")
for r in RELS:
    check(f'<details class="rel" id="v{r["v"]}"' in src_page, f'sources.html: version {r["v"]} is missing from What changed.')
check(len(re.findall(r'<details class="rel" ', src_page)) == len(RELS), "sources.html lists another number of versions than src/changes.py.")
check(f"Version {ver}" in readme, f"README.md does not say Version {ver}.")

# ---- dates: the newest entry in changes.py dates everything
iso = changes.UPDATED_ISO
day = changes.human(iso)
for p in PAGES:
    check(f"Last updated {day}." in text[p], f"{p}: the footer does not say Last updated {day}.")
    check(f'"dateModified": "{iso}"' in text[p], f"{p}: the structured data is not dated {iso}.")
    check(f'article:modified_time" content="{iso}"' in text[p], f"{p}: the share tags are not dated {iso}.")
check(f"Last updated {day}." in readme, f"README.md does not say Last updated {day}.")
sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
check(set(re.findall(r"<lastmod>(.*?)</lastmod>", sitemap)) == {iso}, f"sitemap.xml is not dated {iso}. Run python3 src/build.py.")
feed = ROOT / "feed.xml"
check(feed.exists() and f"<updated>{iso}T" in feed.read_text(encoding="utf-8"), f"feed.xml is missing or not dated {iso}. Run python3 src/build.py.")
check(feed.exists() and feed.read_text(encoding="utf-8").count("<entry>") == len(RELS) and f"<title>Version {ver}:" in feed.read_text(encoding="utf-8"),
      "feed.xml does not list the versions of src/changes.py. Run python3 src/build.py.")
try:
    last = subprocess.run(["git", "log", "-1", "--format=%ad", "--date=short", "--", "src", *PAGES], cwd=ROOT, capture_output=True, text=True, timeout=20).stdout.strip()
    if last and last > iso:
        # a later commit is not proof that readers see something new (a merge can carry an older change), so this is a reminder
        notes.append(f"The pages or their sources were last committed on {last}, after the newest entry in src/changes.py ({iso}). If that commit changed what readers see, add an entry.")
except Exception:
    notes.append("git is not available, so the commit date was not compared with src/changes.py.")

# ---- links: every source in src/ is on a page, and the link check reads every link whole
built = html.unescape("".join(text.values()))
for path in sorted((ROOT / "src").rglob("*")):
    if path.suffix not in (".py", ".js"):
        continue
    for u in check_links.URL.findall(path.read_text(encoding="utf-8")):
        u = check_links.clean(u)
        if u.startswith(OWN) or "w3.org" in u or "schema.org" in u or "{" in u:
            continue
        if u not in built:
            unused.append(u)
if unused:
    notes.append(f"{len(unused)} source link{'s' if len(unused) != 1 else ''} in src/ {'are' if len(unused) != 1 else 'is'} not used on any page, so the link check does not test {'them' if len(unused) != 1 else 'it'}: " + ", ".join(sorted(set(unused))))
seen = set(check_links.links([ROOT / p for p in PAGES]))
for key, u in regs.U.items():
    check(u in seen, f"The link check does not read the regulation link '{key}' whole: {u}")

# ---- facts: each has its claim and its sources on the facts page; overdue reviews are reminders
for key, f in facts.FACTS.items():
    check(f'id="fact-{key}"' in text["sources.html"], f"The fact '{key}' has no entry on sources.html.")
    for _, u in f["src"]:
        check(html.escape(u, quote=True) in text["sources.html"], f"The source of fact '{key}' is not on sources.html: {u}")
for n in re.findall(r"(\d+) claims, grouped by product", text["sources.html"]):
    check(int(n) == len(facts.FACTS), f"sources.html says {n} claims and src/facts.py has {len(facts.FACTS)}.")
# every Source link on the other pages opens a claim that exists
for p in PAGES:
    keys = re.findall(r"sources\.html#fact-([a-z0-9_]+)", text[p])
    for group in re.findall(r"sources\.html#f=([a-z0-9_,]+)", text[p]):
        keys += group.split(",")
    for group in re.findall(r'"f": \[([^\]]*)\]', text[p]):
        keys += re.findall(r'"([a-z0-9_]+)"', group)
    for k in sorted(set(keys)):
        check(k in facts.FACTS, f"{p}: a Source link points to the fact '{k}', which src/facts.py does not have.")

# ---- nothing loads from another site, and the fonts the pages name are in the repository
for p in PAGES:
    for found in re.findall(r'<(?:script|img|iframe)[^>]+src="(https?://[^"]+)"|<link[^>]+rel="(?:stylesheet|preload|preconnect)"[^>]+href="(https?://[^"]+)"|url\((https?://[^)]+)\)|@import', text[p]):
        check(False, f"{p} loads from another site: {next((x for x in found if x), '@import')}")
    for f in sorted(set(re.findall(r"url\((fonts/[^)]+)\)", text[p]))):
        check((ROOT / f).exists(), f"{p} names the font file {f}, which is not in the repository.")

# ---- density: a working page stays within its budget
def visible(page):
    """Words and sections a reader meets without opening anything: no scripts, styles, closed details or dialogs."""
    t = re.sub(r"<(script|style|dialog|template)\b.*?</\1>", " ", page, flags=re.S)
    t = re.sub(r"<details(?![^>]*\bopen\b)[^>]*>.*?</details>", " ", t, flags=re.S)
    sections = len(re.findall(r"<section\b", t))
    return len(re.findall(r"\S+", html.unescape(re.sub(r"<[^>]+>", " ", t)))), sections


for p, b in BUDGET.items():
    words, sections = visible(text[p])
    check(words <= b["words"], f"{p} shows {words} words, over its budget of {b['words']}. Move reference material to sources.html, or raise the budget in this script on purpose.")
    check(sections <= b["sections"], f"{p} has {sections} sections, over its budget of {b['sections']}. Move reference material to sources.html, or raise the budget in this script on purpose.")
for key, f in facts.due():
    notes.append(f"Fact '{key}' was due for review on {f['review']}: {f['claim']}")

# ---- ids are unique and links inside a page land on something
for p in PAGES:
    static = re.sub(r"<script\b.*?</script>", "", text[p], flags=re.S)
    static = re.sub(r"<style\b.*?</style>", "", static, flags=re.S)
    ids = re.findall(r'\sid="([^"]+)"', static)
    for i in sorted({i for i in ids if ids.count(i) > 1}):
        check(False, f"{p}: the id {i} is used more than once.")
    for a in sorted(set(re.findall(r'href="#([^"]+)"', static))):
        check(a in ids, f"{p}: a link points to #{a}, which is not on the page.")

# Country rules: the three diagram pages offer the same countries, carry every card, and link only official sources.
import countries  # noqa: E402
import model  # noqa: E402
cards = countries.check(model.NODES)
for n in re.findall(r"(\d+) cards in all", readme):
    check(int(n) == len(cards), f"The README says {n} rule cards and there are {len(cards)}.")
for _, name, _s in countries.COUNTRIES:
    check(name == "Global" or name in readme, f"The README does not list {name} among the locations.")
for p in ("index.html", "whiteboarding.html", "designer.html"):
    t = (ROOT / p).read_text(encoding="utf-8")
    for code, name, _ in countries.COUNTRIES:
        check(f'<option value="{code}">{name}</option>' in t, f"{p}: the country selector has no option for {name}.")
    check('id="resb"' in t, f"{p}: the residency marks switch is missing.")
    for c in cards:
        check(json.dumps(c["u"])[1:-1] in t, f"{p}: the rule {c['t']} ({c['sc']}) is not on the page.")
check('id="ctry"' not in (ROOT / "sources.html").read_text(encoding="utf-8"), "sources.html: the country selector belongs on the diagram pages only.")
for code in countries.CODES:
    for ind in countries.ALL:
        check(any(c["c"] == code and ind in c["ind"] for c in cards), f"{countries.NAME[code]} has no rule for the {ind} reading.")

# ---- tours and readings stay neutral about place: no country, regulator or law by name. The rules of a place come from its rule cards.
import answers  # noqa: E402
import industries  # noqa: E402
PLACES = [n for _, n, _ in countries.COUNTRIES if n != "Global"] + sorted({c["sc"] for c in cards})
NAMED = re.compile(r"\b(" + "|".join(re.escape(x) for x in sorted(set(PLACES), key=len, reverse=True)) + r"|Emirat\w*|Saudi|Turkish|Türkiye|European|Federal (?:Decree-)?Law|Decree-Law|Royal Decree|Law No\.|Resolution No\.|Circular \d|Regulation \(EU\)|Directive|"
                   r"CBUAE|TDRA|NESA|GCAA|DoH|ADHICS|CIIP|SAMA|NCA|SDAIA|QCB|NCSA|BDDK|KVKK|BTK|CITRA|CBK|CBJ|NCSC|MTCIT|CBO|PDPL|PDPPL|GDPR|DORA|NIS2|EHDS|AI Act)\b")
for u in list(model.UCS) + [t for I in industries.INDUSTRIES for t in (I["tours"] or [])]:
    texts = [u["name"], u["q"], u["intro"], u["who"], answers.ANSWERS[u["id"]]]
    for st in u["steps"]:
        texts += [st[0], st[1]] + ([st[4][k] for k in ("sx", "st") if st[4].get(k)] if len(st) > 4 else [])
    for t in texts:
        m = NAMED.search(t)
        check(not m, f'The tour "{u["name"]}" names "{m.group(0) if m else ""}". Tour text stays country-neutral; the rule belongs in a rule card.')
# the same holds for what a reading says about itself and about its parts
for I in industries.INDUSTRIES:
    for t in [I["sum"]] + list(I["roles"].values()):
        m = NAMED.search(t)
        check(not m, f'The {I["name"]} reading names "{m.group(0) if m else ""}" in its own text. It stays neutral about place; the rule belongs in a rule card.')

# the whiteboard and the designer speak of locations in general; the names live in the rule cards
for f in ("src/whiteboarding/wb2.js", "src/designer/dz_core.js", "src/designer/dz_io.js"):
    m = NAMED.search((ROOT / f).read_text(encoding="utf-8"))
    check(not m, f'{f} names "{m.group(0) if m else ""}". The page script stays neutral about place; the name comes from the picked location.')

for n in notes:
    print("note:", n)
if failures:
    print(f"{len(failures)} problem{'s' if len(failures) != 1 else ''}:")
    for f in failures:
        print(" -", f)
    sys.exit(1)
print(f"Checked {', '.join(PAGES)}: counts, versions, dates, links, facts, fonts, anchors, rules by location, neutral tours, the same use cases on both pages and page budgets agree. Version {ver}, last updated {day}.")
