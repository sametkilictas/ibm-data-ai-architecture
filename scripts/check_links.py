"""Check every source link in the built pages and write a Markdown report.

Usage: python3 scripts/check_links.py index.html whiteboarding.html designer.html > report.md
Exit code 1 when at least one link is broken, so a workflow can open an issue.
"""
import concurrent.futures
import re
import sys
import urllib.error
import urllib.request

URL = re.compile(r"https://[^\s\"'<>\\)]+")
SKIP = ("https://sametkilictas.github.io", "https://github.com/sametkilictas", "https://fonts.googleapis.com", "https://fonts.gstatic.com")
UA = "Mozilla/5.0 (compatible; source-link-check; +https://github.com/sametkilictas/ibm-data-ai-architecture)"


def links(paths):
    found = []
    for p in paths:
        with open(p, encoding="utf-8") as f:
            for u in URL.findall(f.read()):
                u = u.rstrip(".,;").replace("&amp;", "&")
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


def main(paths):
    urls = links(paths)
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(check, urls))
    broken = [r for r in results if r[2] == "broken"]
    manual = [r for r in results if r[2] == "manual"]
    print(f"Checked {len(results)} source links: {len(results) - len(broken) - len(manual)} fine, "
          f"{len(broken)} broken, {len(manual)} to check by hand.\n")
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
    print("When a link moves, also re-read the claim it supports and update the checked date in src/deploy.py or src/theme.py.")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or ["index.html", "whiteboarding.html", "designer.html"]))
