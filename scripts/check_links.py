#!/usr/bin/env python3
"""Checks links to other sites: python3 scripts/check_links.py [address]

Reads every page in the live sitemap. Fails on links that are gone (404, 410
or no such site). Sites that block scripts or are down are only listed.
"""
import socket
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from urllib.parse import urldefrag, urlsplit

SITE = (sys.argv[1] if len(sys.argv) > 1 else "https://mjn2max.github.io").rstrip("/")
# Share buttons and scripts, not pages to read.
SKIP = ("https://twitter.com/intent/", "https://www.facebook.com/sharer/")
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; link-check)", "Accept": "text/html,*/*"}


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.found = set()

    def handle_starttag(self, tag, attrs):
        href = dict(attrs).get("href") or ""
        if tag == "a" and urlsplit(href).scheme in ("http", "https"):
            self.found.add(urldefrag(href)[0])


def fetch(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=15)


def links(page):
    parser = Links()
    with fetch(page) as r:
        parser.feed(r.read().decode("utf-8"))
    return page, parser.found


def check(url):
    """Returns "ok", "broken: why" or "unsure: why"."""
    result = ""
    for wait in (0, 3):
        time.sleep(wait)
        try:
            with fetch(url):
                return "ok"
        except urllib.error.HTTPError as e:
            result = f"{'broken' if e.code in (404, 410) else 'unsure'}: {e.code}"
        except urllib.error.URLError as e:
            gone = isinstance(e.reason, socket.gaierror)
            result = f"{'broken' if gone else 'unsure'}: {e.reason}"
        except (OSError, ValueError) as e:
            result = f"unsure: {e}"
    return result


with fetch(f"{SITE}/sitemap.xml") as r:
    pages = [e.text for e in ET.parse(r).iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]

where = {}
with ThreadPoolExecutor(8) as pool:
    for page, found in pool.map(links, pages):
        for url in found:
            if not url.startswith((SITE + "/", *SKIP)):
                where.setdefault(url, []).append(page)
    results = dict(zip(where, pool.map(check, where)))

for url, result in sorted(results.items(), key=lambda x: x[1]):
    if result != "ok":
        print(f"{result}  {url}\n    on {', '.join(sorted(where[url])[:3])}")
broken = sum(r.startswith("broken") for r in results.values())
print(f"{len(pages)} pages, {len(results)} outside links, {broken} broken")
if not results:
    sys.exit("No outside links found, so something is wrong with this check")
sys.exit(bool(broken))
