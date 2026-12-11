"""Check public-site basics in the built artifact; no network required."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree
import json
import sys
from fixture_test import check_public

root = Path(sys.argv[1])
pages = ("index.html", "categories/index.html", "tags/index.html", "archives/index.html",
         "about/index.html", "search/index.html", "subscribe/index.html", "404.html")
for page in pages:
    assert (root / page).is_file(), page

class Targets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []
        self.scripts = []

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "a" and "href" in attrs:
            self.hrefs.append(attrs["href"])
        if tag == "script" and "src" in attrs:
            self.scripts.append(attrs["src"])

def scan(path):
    targets = Targets()
    targets.feed(path.read_text(encoding="utf-8"))
    return targets

home = scan(root / "index.html")
for path in ("/categories/", "/tags/", "/archives/", "/search/", "/subscribe/"):
    assert path in home.hrefs, path

search_page = scan(root / "search/index.html")
assert any(src.startswith("/assets/js/sideway-search.js?v=") for src in search_page.scripts), search_page.scripts

feed = ElementTree.parse(root / "feed.xml").getroot()
assert feed.tag == "{http://www.w3.org/2005/Atom}feed", feed.tag
index = json.loads((root / "assets/js/data/search.json").read_text(encoding="utf-8"))
check_public(root, empty=not index)
for row in index:
    path = unquote(urlsplit(row["url"]).path)
    assert path.startswith("/posts/") and ".." not in path.split("/"), path
    destination = root / path.lstrip("/") / "index.html"
    assert destination.is_file() and row["title"] and "content" in row, row["url"]
    assert row["url"] in scan(root / "archives/index.html").hrefs, row["url"]
    scripts = scan(destination).scripts
    if "/assets/lib/mathjax/tex-chtml.js" in scripts:
        assert (root / "assets/math-fonts/mathjax-newcm-font/chtml/woff2/mjx-ncm-n.woff2").is_file()
        assert not any("cdn.jsdelivr.net" in src for src in scripts), scripts

print(f"Navigation, Atom feed and search index verified ({len(index)} articles).")
