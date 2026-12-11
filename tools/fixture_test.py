"""Build disposable post fixtures; uses only Python's standard library and CI's Bundler."""
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile


class Node:
    def __init__(self, tag="", attrs=()):
        self.tag, self.attrs, self.children = tag, dict(attrs), []

    def find(self, tag=None, css=None):
        result = []
        for child in self.children:
            if isinstance(child, Node):
                if (tag is None or child.tag == tag) and (
                    css is None or css in child.attrs.get("class", "").split()
                ):
                    result.append(child)
                result.extend(child.find(tag, css))
        return result

    def text(self):
        return "".join(c.text() if isinstance(c, Node) else c for c in self.children)

    def links(self):
        return [n.attrs["href"] for n in self.find("a") if "href" in n.attrs]


class Document(HTMLParser):
    VOID = set("area base br col embed hr img input link meta param source track wbr".split())

    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.root = Node()
        self.stack = [self.root]
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs)
        self.stack[-1].children.append(node)
        if tag not in self.VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in self.VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def read(path):
    return Document(path.read_text(encoding="utf-8")).root


def one(nodes, context):
    assert len(nodes) == 1, (context, len(nodes))
    return nodes[0]


def destination(root, url):
    parsed = urlsplit(url)
    assert not parsed.scheme and not parsed.netloc, url
    path = unquote(parsed.path)
    assert path.startswith("/") and ".." not in path.split("/"), url
    target = root / path.lstrip("/")
    return target / "index.html" if path.endswith("/") else target


def check_public(root, empty=False):
    """Protect the agreed public UI without altering any templates or styling."""
    count = 0
    for path in root.rglob("*.html"):
        doc = read(path)
        headers = doc.find("header", "sw-header")
        # Admin and standalone theme resources are not public-layout pages.
        if not headers:
            assert not any(n.attrs.get("id") == "sw-main" for n in doc.find("main")), path
            continue
        count += 1
        header = one(headers, path)
        assert {"/search/", "/subscribe/"} <= set(header.links()), path
        footer = one(doc.find("footer", "sw-footer"), path)
        assert not any("search" in url for url in footer.links()), path
        assert not footer.find("input") and "搜索" not in footer.text(), path
        viewport = one([n for n in doc.find("meta")
                        if n.attrs.get("name") == "viewport"], path)
        assert viewport.attrs["content"].split(",") == [
            "width=device-width", " initial-scale=1", " viewport-fit=cover"
        ], (path, viewport.attrs)
    assert count >= 8, count
    for url, title in (("/", "首页"), ("/categories/", "分类"), ("/tags/", "标签"),
                       ("/archives/", "归档"), ("/search/", "搜索"),
                       ("/subscribe/", "RSS 订阅"), ("/about/", "关于")):
        doc = read(destination(root, url))
        one(doc.find("header", "sw-header"), url)
        assert one(doc.find("title"), url).text() == title + " | Go Sideway", url
    about = read(root / "about/index.html")
    assert one(about.find("title"), "about title").text() == "关于 | Go Sideway"
    body = one(about.find("article", "sw-about-page"), "about body")
    assert "rss" not in body.text().lower()
    assert not any("subscribe" in url or "feed.xml" in url for url in body.links())
    if empty:
        home = read(root / "index.html")
        assert not home.find("a", "sw-feature") and not home.find("a", "sw-entry")
        preview = one(read(root / "subscribe/index.html").find("details", "sw-feed-preview"),
                      "empty RSS preview")
        assert not preview.find("li")
        assert "".join(preview.text().split()) == "查看订阅源下载原始XML", preview.text()
    print(f"Public layout, viewport, About title and RSS state verified ({count} pages).")


def write_fixtures(source):
    posts = source / "_posts"
    posts.mkdir()
    fixtures = []
    for i in range(5):
        slug = "taylor-order" if i == 0 else f"fixture-{i}"
        item = {
            "title": f'测试 {i} <检查> & "引号"',
            "permalink": f"/posts/fixture-{i}/",
            "categories": ["fixture-category", "fixture-child"],
            "tags": ["fixture-tag"],
        }
        if i == 4:
            item["math"] = True
        token = f"bodyonlyuniquetoken{i}"
        # The search token occurs only in body text, beyond the excerpt.
        body = f"开篇段落。\n\n<!--more-->\n\n{token} 正文检索验证。\n"
        if item.get("math"):
            body += "\n$$\\int_0^1 x^2\\,dx = \\frac{1}{3}$$\n"
        path = posts / f"2020-01-{i + 1:02d}-{slug}.md"
        # JSON scalars/arrays are valid YAML, avoiding a YAML dependency.
        front = "\n".join(f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in item.items())
        path.write_text(f"---\n{front}\n---\n\n{body}", encoding="utf-8")
        fixtures.append(dict(item, token=token, path=path))
    (source / "_tabs/fixture-title.md").write_text(
        '---\nlayout: page\ntitle: \'未翻译 <标签> & "引号"\'\n'
        'permalink: /fixture-title/\n---\n临时标题回退样例。\n', encoding="utf-8"
    )
    return fixtures


def check_title(root, url, title):
    path = destination(root, url)
    raw = path.read_text(encoding="utf-8")
    expected = title + " | Go Sideway"
    node = one(Document(raw).root.find("title"), url)
    assert not node.find() and node.text() == expected, (url, node.text())
    encoded = re.search(r"<title>(.*?)</title>", raw, re.S)
    assert encoded and encoded.group(1) == escape(expected, quote=True), url


def check_fixtures(root, fixtures, featured):
    home = read(root / "index.html")
    feature = one(home.find("a", "sw-feature"), "featured card")
    assert feature.attrs["href"] == featured, feature.attrs
    recent = [n.attrs["href"] for n in home.find("a", "sw-entry")]
    expected = [p["permalink"] for p in reversed(fixtures) if p["permalink"] != featured][:3]
    assert recent == expected and len(set([featured] + recent)) == 4, recent
    index = json.loads((root / "assets/js/data/search.json").read_text(encoding="utf-8"))
    rows = {row["url"]: row for row in index}
    assert len(index) == len(rows) == len(fixtures), rows.keys()
    archive = read(root / "archives/index.html")
    for kind, names in (("categories", fixtures[0]["categories"]),
                        ("tags", fixtures[0]["tags"])):
        listing = read(root / kind / "index.html")
        for name in names:
            url = f"/{kind}/{name}/"
            assert url in listing.links(), (kind, url)
            detail = read(destination(root, url))
            for item in fixtures:
                assert item["permalink"] in detail.links(), (url, item["permalink"])
    assert "/categories/fixture-category/" in home.links()
    for item in fixtures:
        url = item["permalink"]
        assert url in archive.links(), url
        assert rows[url]["title"] == item["title"], url
        assert item["token"] in rows[url]["content"], (url, "body missing from search")
        doc = read(destination(root, url))
        assert item["token"] in doc.text(), url
        for kind, names in (("categories", item["categories"]), ("tags", item["tags"])):
            for name in names:
                assert f"/{kind}/{name}/" in doc.links(), (url, name)
        scripts = [n.attrs["src"] for n in doc.find("script") if "src" in n.attrs]
        math = [src for src in scripts if "mathjax" in src.lower()]
        if item.get("math"):
            assert "/assets/lib/mathjax/tex-chtml.js" in math, scripts
            assert any(src.startswith("/assets/js/data/mathjax.js?v=") for src in math), scripts
            assert len(math) == 2 and all(src.startswith("/") and not src.startswith("//")
                                          for src in math), math
            for src in math:
                assert destination(root, src).stat().st_size > 0, src
            config = (root / "assets/js/data/mathjax.js").read_text(encoding="utf-8")
            assert re.search(r"fonts\s*:\s*['\"]/assets/math-fonts['\"]", config), config
            for asset in ("chtml/woff2/mjx-ncm-n.woff2", "chtml/dynamic/arrows.js"):
                assert (root / "assets/math-fonts/mathjax-newcm-font" / asset).stat().st_size > 0
        else:
            assert not math, (url, math)
        check_title(root, url, item["title"])
    check_title(root, "/fixture-title/", '未翻译 <标签> & "引号"')
    print("Five fixtures: featured/recent, taxonomy, archives, body search, titles and local math verified.")


def main():
    repo = Path(__file__).resolve().parents[1]
    # Both source and output are outside the checkout and the deployment artifact.
    with tempfile.TemporaryDirectory(prefix="sideway-fixtures-") as temporary:
        workspace = Path(temporary)
        source, output = workspace / "source", workspace / "built"
        shutil.copytree(repo, source, ignore=shutil.ignore_patterns(
            ".git", ".bundle", "vendor", "node_modules", "_site", "_posts", "_drafts",
            ".jekyll-cache", ".jekyll-metadata", "__pycache__"
        ))
        fixtures = write_fixtures(source)
        env = dict(os.environ, JEKYLL_ENV="production", BUNDLE_GEMFILE=str(repo / "Gemfile"))
        # Keep the installed bundle in the real checkout, while all Jekyll writes
        # (including its cache) occur in the temporary copy.
        for featured in (fixtures[0]["permalink"], fixtures[-1]["permalink"]):
            subprocess.run(["bundle", "exec", "jekyll", "build", "--source", str(source),
                            "--destination", str(output)], cwd=source, env=env, check=True)
            subprocess.run([sys.executable, str(repo / "tools/smoke-test.py"), str(output)],
                           cwd=source, env=env, check=True)
            check_fixtures(output, fixtures, featured)
            if featured == fixtures[0]["permalink"]:
                # Exercise the latest-post fallback as well as the explicit featured slug.
                fixtures[0]["path"].rename(source / "_posts/2020-01-01-fixture-0.md")


if __name__ == "__main__":
    main()
