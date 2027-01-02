#!/usr/bin/env python3
"""Checks a built site: python3 scripts/check.py public

Finds broken internal links, missing anchors, files and image sizes,
duplicate ids and titles, invalid structured data, analytics on legal
pages, pages that are too heavy, app pages without a full row of 4 screenshots, hidden information in images, and old
addresses that stopped working.
"""
import gzip
import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

import clean_images

# Addresses used by the App Store, search engines and other sites. Never remove one.
KEEP = """
/
/.well-known/apple-app-site-association
/.well-known/assetlinks.json
/apps/
/blog/
/clock-plus/
/clock-plus/privacy/
/clock-plus/support/
/country-lookup/
/country-lookup/privacy/
/country-lookup/support/
/designing-clock-plus/
/efficiency-work-and-time-management/
/fandom-dom/
/fandom-dom/match/
/fandom-dom/privacy/
/fandom-dom/support/
/getting-started-with-ios-development/
/haptic-engine/
/haptic-engine/privacy/
/haptic-engine/support/
/ip-widget/
/ip-widget/privacy/
/ip-widget/support/
/ip-widgets/
/ip-widgets/privacy/
/lite-qr/
/lite-qr/privacy/
/lite-qr/support/
/magic-mousepad/
/magic-mousepad/privacy/
/magic-mousepad/support/
/privacy/
/random-now/
/random-now/privacy/
/random-now/support/
/stay-focused-and-self-discipline/
/tags/
/tally-counter-click/
/tally-counter-click/privacy/
/tally-counter-click/support/
/text-count/
/text-count/privacy/
/text-count/support/
/work-on-things-you-are-passionate/
/feed.xml
/sitemap.xml
/robots.txt
""".split()

# HTML, CSS and JavaScript of one page together, compressed. Images don't count.
MAX_CODE = 20_000

root = Path(sys.argv[1] if len(sys.argv) > 1 else "public").resolve()
problems = []


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.links, self.h1 = [], [], 0
        self.redirect = False
        self.code = []
        self.og_image = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        self.h1 += tag == "h1"
        if tag == "meta" and a.get("http-equiv") == "refresh":
            self.redirect = True
            self.links.append(a["content"].split("url=", 1)[1])
        if tag == "meta" and a.get("property") == "og:image":
            self.og_image = True
            self.links.append(urlsplit(a["content"]).path)
        if tag == "script" and a.get("src", "").startswith("/"):
            self.code.append(a["src"])
        if tag == "link" and a.get("rel") == "stylesheet":
            self.code.append(a["href"])
        for key in ("href", "src", "data-full"):
            if key in a:
                self.links.append(a[key] or "")
        for part in a.get("srcset", "").split(","):
            if part.strip():
                self.links.append(part.split()[0])
        if tag == "img" and not {"alt", "width", "height"} <= a.keys():
            self.links.append("!image without alt, width or height: " + a.get("src", ""))
        if tag == "a" and a.get("target") == "_blank" and "noopener" not in a.get("rel", "").split():
            self.links.append("!target=_blank link without rel=noopener: " + a.get("href", ""))


def target(path):
    path = unquote(path)
    file = root / path.lstrip("/")
    return file / "index.html" if path.endswith("/") else file


def compressed(file):
    return len(gzip.compress(file.read_bytes())) if file.is_file() else 0


pages, titles = {}, {}
for file in root.rglob("*.html"):
    page = pages[file] = Page()
    page.html = file.read_text(encoding="utf-8")
    page.feed(page.html)

for file, page in pages.items():
    name = "/" + str(file.relative_to(root))
    title = re.search(r"<title>(.+?)</title>", page.html)
    if not title:
        problems.append(f"{name}: no title")
    elif not page.redirect and "/page/" not in name:
        first = titles.setdefault(title[1], name)
        if first != name:
            problems.append(f"{name}: same title as {first}")
    if name.endswith(("/privacy/index.html", "/support/index.html", "/match/index.html")) and "googletagmanager" in page.html:
        problems.append(f"{name}: legal pages must not load analytics")
    size = compressed(file) + sum(compressed(target(urlsplit(c).path)) for c in page.code)
    if size > MAX_CODE:
        problems.append(f"{name}: {size:,} bytes of compressed HTML, CSS and JavaScript (at most {MAX_CODE:,})")
    for gallery in re.findall(r'<div class="?gallery"?[ >].*?</div>', page.html, re.S):
        if gallery.count("<img") != 4:
            problems.append(f"{name}: {gallery.count('<img')} portrait screenshots (expected 4, to fill the row)")
    facts = re.search(r'<dl class="?facts"?[ >](.*?)</dl>', page.html, re.S)
    if facts:
        slug = name.removeprefix("/").removesuffix("/index.html")
        dts = re.findall(r"<dt>(.*?)</dt>", facts[1])
        for label in ("Price", "Works on", "Requires", "Category", "Privacy", "Help"):
            if label not in dts:
                problems.append(f"{name}: app facts missing {label}")
        if f'href="/{slug}/privacy/"' not in facts[1] and f"href=/{slug}/privacy/" not in facts[1]:
            problems.append(f"{name}: Privacy must link to /{slug}/privacy/")
        if f'href="/{slug}/support/"' not in facts[1] and f"href=/{slug}/support/" not in facts[1]:
            problems.append(f"{name}: Help must link to /{slug}/support/ (not mailto)")
    for data in re.findall(r'<script type="?application/ld\+json"?>(.*?)</script>', page.html, re.S):
        try:
            json.loads(data)
        except ValueError as e:
            problems.append(f"{name}: invalid structured data: {e}")
    if not page.redirect and not page.h1:
        problems.append(f"{name}: no main heading")
    elif not page.redirect and page.h1 > 1:
        problems.append(f"{name}: {page.h1} main headings (expected 1)")
    if not page.redirect and name != "/404.html" and not page.og_image:
        problems.append(f"{name}: missing og:image")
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

for file in clean_images.unclean():
    problems.append(f"{file.relative_to(clean_images.ROOT)}: has hidden information; run python3 scripts/clean_images.py")

for xml in ("feed.xml", "sitemap.xml"):
    if (root / xml).is_file():
        ET.parse(root / xml)
for item in json.loads((root / "search.json").read_text(encoding="utf-8")):
    for link in filter(None, (item["u"], item.get("i"))):
        if not target(link).is_file():
            problems.append(f"search.json: {link} does not exist")

print("\n".join(problems) or f"{len(pages)} pages checked, no problems")
sys.exit(bool(problems))
