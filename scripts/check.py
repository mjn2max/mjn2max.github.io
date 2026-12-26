#!/usr/bin/env python3
"""Checks a built site: python3 scripts/check.py public

Finds broken internal links, missing anchors, files and image sizes,
duplicate ids and titles, and old addresses that stopped working.
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

# Addresses used by the App Store, search engines and other sites. Never remove one.
KEEP = """
/
/about/
/blog/
/clock/
/clock/privacy/
/clock/support/
/efficiency-work-and-time-management/
/fandom-dom/
/fandom-dom/privacy/
/getting-started-with-ios-development/
/lite-qr/
/lite-qr/privacy/
/magic-mousepad/
/projects/
/random-now/
/random-now/privacy/
/stay-focused-and-self-discipline/
/tags/
/tally-counter-click/
/text-count/
/work-on-things-you-are-passionate/
/feed.xml
/sitemap.xml
/robots.txt
""".split()

root = Path(sys.argv[1] if len(sys.argv) > 1 else "public").resolve()
problems = []


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.links, self.h1 = [], [], 0
        self.redirect = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        self.h1 += tag == "h1"
        if tag == "meta" and a.get("http-equiv") == "refresh":
            self.redirect = True
            self.links.append(a["content"].split("url=", 1)[1])
        if tag == "meta" and a.get("property") == "og:image":
            self.links.append(urlsplit(a["content"]).path)
        for key in ("href", "src"):
            if key in a:
                self.links.append(a[key] or "")
        for part in a.get("srcset", "").split(","):
            if part.strip():
                self.links.append(part.split()[0])
        if tag == "img" and not {"alt", "width", "height"} <= a.keys():
            self.links.append("!image without alt, width or height: " + a.get("src", ""))


def target(path):
    path = unquote(path)
    file = root / path.lstrip("/")
    return file / "index.html" if path.endswith("/") else file


pages, titles = {}, {}
for file in root.rglob("*.html"):
    page = pages[file] = Page()
    page.feed(file.read_text(encoding="utf-8"))

for file, page in pages.items():
    name = "/" + str(file.relative_to(root))
    title = re.search(r"<title>(.+?)</title>", file.read_text(encoding="utf-8"))
    if not title:
        problems.append(f"{name}: no title")
    elif not page.redirect and "/page/" not in name:
        first = titles.setdefault(title[1], name)
        if first != name:
            problems.append(f"{name}: same title as {first}")
    if not page.redirect and not page.h1:
        problems.append(f"{name}: no main heading")
    for i in {i for i in page.ids if page.ids.count(i) > 1}:
        problems.append(f"{name}: id {i!r} is used twice")
    for link in page.links:
        if link.startswith("!"):
            problems.append(f"{name}: {link[1:]}")
            continue
        url = urlsplit(link)
        if url.scheme or url.netloc:
            continue
        if not link:
            problems.append(f"{name}: empty link")
            continue
        goal = target(url.path) if url.path else file
        if not goal.is_file():
            problems.append(f"{name}: {link} does not exist")
        elif url.fragment and goal in pages and unquote(url.fragment) not in pages[goal].ids:
            problems.append(f"{name}: {link} has no such section")

for path in KEEP:
    if not target(path).is_file():
        problems.append(f"{path}: this address must keep working")

for xml in ("feed.xml", "sitemap.xml"):
    if (root / xml).is_file():
        ET.parse(root / xml)
for item in json.loads((root / "search.json").read_text(encoding="utf-8")):
    for link in filter(None, (item["u"], item.get("i"))):
        if not target(link).is_file():
            problems.append(f"search.json: {link} does not exist")

print("\n".join(problems) or f"{len(pages)} pages checked, no problems")
sys.exit(bool(problems))
