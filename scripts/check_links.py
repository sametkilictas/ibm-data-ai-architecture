"""Check every source link in the built pages, list the claims that are due for another look, and write a Markdown report.

Usage: python3 scripts/check_links.py index.html whiteboarding.html designer.html > report.md
Exit code 1 when a link is broken or a claim in src/facts.py is past its review day, so a workflow can open an issue.
"""
import concurrent.futures
import datetime
import pathlib
import re
import sys
import urllib.error
import urllib.request

# A link runs to the next space, quote or angle bracket. Brackets are allowed, because some regulators use them
# in file names; a closing bracket that has no partner belongs to the text around the link and is cut off.
URL = re.compile(r"https://[^\s\"'<>\\]+")
SKIP = ("https://sametkilictas.github.io", "https://github.com/sametkilictas", "https://fonts.googleapis.com", "https://fonts.gstatic.com")
UA = "Mozilla/5.0 (compatible; source-link-check; +https://github.com/sametkilictas/ibm-data-ai-architecture)"


ALL_PAGES = ["index.html", "whiteboarding.html", "designer.html", "sources.html"]


def clean(u):
    u = u.replace("&amp;", "&").rstrip(".,;")
    while u.endswith(")") and u.count(")") > u.count("("):
        u = u[:-1].rstrip(".,;")
    return u


def links(paths):
    found = []
    for p in paths:
        with open(p, encoding="utf-8") as f:
            for u in URL.findall(f.read()):
                u = clean(u)
                if not u.startswith(SKIP) and u not in found:
                    found.append(u)
    return found


def check(url):
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                return url, r.status, "ok"
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (403, 405, 400, 501):
                continue
            if e.code in (401, 403, 429):
                return url, e.code, "manual"
            return url, e.code, "broken"
        except Exception as e:  # timeouts, DNS, TLS
            if method == "HEAD":
                continue
            return url, 0, "manual" if "timed out" in str(e) else "broken"
    return url, 0, "broken"


def due_facts(today=None):
    """Claims in src/facts.py whose review day has passed."""
    src = pathlib.Path(__file__).resolve().parent.parent / "src"
    if not (src / "facts.py").exists():
        return []
    sys.path.insert(0, str(src))
    import facts
    return facts.due(today or datetime.date.today().isoformat())


def main(paths):
    # The workflow names the pages it was written for. A page added since, such as sources.html, is checked too,
    # because most source links now live there.
    root = pathlib.Path(__file__).resolve().parent.parent
    paths = list(paths)
    for extra in ALL_PAGES:
        if (root / extra).exists() and not any(pathlib.Path(p).name == extra for p in paths):
            paths.append(str(root / extra))
    urls = links(paths)
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(check, urls))
    broken = [r for r in results if r[2] == "broken"]
    manual = [r for r in results if r[2] == "manual"]
    due = due_facts()
    print(f"Checked {len(results)} source links: {len(results) - len(broken) - len(manual)} fine, "
          f"{len(broken)} broken, {len(manual)} to check by hand. {len(due)} claims are due for review.\n")
    if broken:
        print("## Broken\n")
        for u, code, _ in broken:
            print(f"- [ ] {u} ({code or 'no response'})")
        print()
    if manual:
        print("## Could not be checked automatically\n")
        print("These sites refused or timed out on an automated request. Open them in a browser.\n")
        for u, code, _ in manual:
            print(f"- [ ] {u} ({code or 'timed out'})")
        print()
    if due:
        print("## Claims to read again\n")
        print("Each claim below was last checked more than its review period ago. Open its source, confirm the claim still holds, then set `CHECK`, or the claim's own `checked` date, in `src/facts.py`.\n")
        for key, f in due:
            print(f"- [ ] `{key}`: {f['claim']} Checked {f['checked']}, review by {f['review']}. " + ", ".join(u for _, u in f["src"]))
        print()
    print("When a link moves or a claim changes, re-read the claim, correct it in `src/`, add a line to `src/changes.py`, "
          "set `CHECK` in `src/facts.py` to the day you checked, and rebuild the pages.")
    return 1 if broken or due else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or ALL_PAGES))
