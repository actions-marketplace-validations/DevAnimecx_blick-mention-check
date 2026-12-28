#!/usr/bin/env python3
"""Score a site's AI-answer readiness (0-100). Stdlib only.

Checks, 25 points each:
  * llms.txt present at the site root
  * Schema.org JSON-LD on the homepage
  * sitemap.xml present (or referenced from robots.txt)
  * meta description / Open Graph tags on the homepage
"""
import argparse, os, re, sys
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

def fetch(url):
    try:
        req = Request(url, headers={"User-Agent": "blick-mention-check/1.0"})
        with urlopen(req, timeout=15) as r:
            return r.status, r.read(1000000).decode("utf-8", "ignore")
    except Exception as e:
        return getattr(e, "code", 0) or 0, ""

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("url", nargs="?", default=os.environ.get("INPUT_URL", ""))
    p.add_argument("--min-score", type=int, default=int(os.environ.get("INPUT_MIN_SCORE", "50")))
    a = p.parse_args()
    if not a.url:
        p.error("a site URL is required")
    url = a.url if "://" in a.url else "https://" + a.url
    root = f"{urlparse(url).scheme}://{urlparse(url).netloc}/"
    _, home = fetch(url)
    results = {}
    status, llms = fetch(urljoin(root, "llms.txt"))
    results["llms.txt"] = status == 200 and bool(llms.strip())
    results["schema"] = bool(re.search(r'application/ld\+json', home, re.I)) and "schema.org" in home.lower()
    status, smap = fetch(urljoin(root, "sitemap.xml"))
    if status != 200:
        _, robots = fetch(urljoin(root, "robots.txt"))
        m = re.search(r"(?im)^sitemap:\s*(\S+)", robots)
        if m:
            status, smap = fetch(m.group(1))
    results["sitemap"] = status == 200 and "<" in smap
    results["meta"] = bool(re.search(r'<meta[^>]+name=["\']description["\']', home, re.I)) and bool(re.search(r'property=["\']og:', home, re.I))
    score = sum(25 for ok in results.values() if ok)
    lines = [f"{'PASS' if ok else 'FAIL'}  {k}  ({25 if ok else 0}/25)" for k, ok in results.items()]
    print(f"AI-answer readiness for {url}: {score}/100")
    print("\n".join(lines))
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"score={score}\n")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write(f"## Blick Mention Check: {score}/100 for {url}\n\n" + "\n".join("- " + l for l in lines) + "\n")
    return 0 if score >= a.min_score else 1

if __name__ == "__main__":
    sys.exit(main())
