# -*- coding: utf-8 -*-
"""站点构建校验：内部链接/资源是否存在、sitemap 一致性、页面元信息、JSON-LD、孤立页面。
用法：python3 check.py [--root DIR]
"""
import os, sys, re, json, argparse, html
from urllib.parse import unquote, urlparse, urldefrag

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

RE_HREF = re.compile(r'(?:href|src)="([^"#]+)(?:#[^"]*)?"', re.I)
RE_LD = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
RE_TITLE = re.compile(r"<title>(.*?)</title>", re.S)
RE_DESC = re.compile(r'<meta name="description" content="([^"]*)"', re.S)
RE_CANON = re.compile(r'<link rel="canonical" href="([^"]*)"')
RE_H1 = re.compile(r"<h1[^>]*>(.*?)</h1>", re.S)


def url_to_path(root, url):
    url = unquote(url).split("?")[0]
    p = os.path.join(root, url.lstrip("/"))
    if url.endswith("/"):
        p = os.path.join(p, "index.html")
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=ROOT)
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    html_files = []
    for dp, dn, fn in os.walk(root):
        rel = os.path.relpath(dp, root)
        if rel.split(os.sep)[0] in ("_build", "_src", ".git", ".github"):
            continue
        for f in fn:
            if f.endswith(".html"):
                html_files.append(os.path.join(dp, f))
    problems = dict(broken_links=[], missing_assets=[], bad_ld=[], meta=[], sitemap_missing=[], empty_href=[])
    checked = {}
    all_urls = set()
    for fp in html_files:
        s = open(fp, encoding="utf-8").read()
        rel = "/" + os.path.relpath(fp, root).replace(os.sep, "/")
        if rel.endswith("/index.html"):
            url = rel[:-10]
        else:
            url = rel
        all_urls.add(url)
        # 元信息
        t = RE_TITLE.search(s); d = RE_DESC.search(s); c = RE_CANON.search(s); h1 = RE_H1.search(s)
        if not t or not t.group(1).strip():
            problems["meta"].append((rel, "no title"))
        if url != "/404.html" and (not d or len(html.unescape(d.group(1)).strip()) < 15):
            problems["meta"].append((rel, "short desc"))
        if not c:
            problems["meta"].append((rel, "no canonical"))
        elif url != "/404.html":
            exp = "https://dianjie.nhpwr.com" + url
            if c.group(1) != exp:
                problems["meta"].append((rel, "canonical mismatch %s" % c.group(1)))
        if not h1:
            problems["meta"].append((rel, "no h1"))
        if "@@PAGES@@" in s:
            problems["meta"].append((rel, "unfilled @@PAGES@@"))
        # JSON-LD
        for m in RE_LD.finditer(s):
            try:
                json.loads(m.group(1))
            except Exception as e:
                problems["bad_ld"].append((rel, str(e)[:60]))
        # 链接
        base = "https://dianjie.nhpwr.com" + url
        for m in RE_HREF.finditer(s):
            raw = m.group(1).strip()
            if not raw or raw.startswith(("tel:", "mailto:", "data:", "javascript:")):
                continue
            if raw.startswith(("http://", "https://")):
                if "dianjie.nhpwr.com" not in raw:
                    continue
                u = urlparse(raw).path
            else:
                if raw.startswith("#"):
                    continue
                if raw.startswith("/"):
                    u = raw
                else:
                    # 相对路径
                    from urllib.parse import urljoin
                    u = urlparse(urljoin(base, raw)).path
            u = unquote(urldefrag(u)[0])
            key = u
            if key not in checked:
                p = url_to_path(root, u)
                checked[key] = os.path.exists(p)
            if not checked[key]:
                if u.startswith("/assets/"):
                    problems["missing_assets"].append((rel, u))
                else:
                    problems["broken_links"].append((rel, u))
    # sitemap
    for sm in ("sitemap-pages.xml", "sitemap-products.xml", "sitemap-apps.xml", "sitemap-tech.xml", "sitemap-news.xml", "sitemap-en.xml"):
        s = open(os.path.join(root, sm), encoding="utf-8").read()
        for loc in re.findall(r"<loc>(.*?)</loc>", s):
            u = loc.replace("https://dianjie.nhpwr.com", "")
            if not os.path.exists(url_to_path(root, u)):
                problems["sitemap_missing"].append((sm, u))
    # 孤立页面（存在但未进 sitemap / 未在 urls.json）
    urls_json = set(x["url"] for x in json.load(open(os.path.join(HERE, "logs", "urls.json"), encoding="utf-8")))
    orphans = sorted(u for u in all_urls if u not in urls_json and u != "/404.html")
    res = dict(html_files=len(html_files), unique_internal_targets=len(checked),
               broken_links=len(problems["broken_links"]), missing_assets=len(problems["missing_assets"]),
               bad_ld=len(problems["bad_ld"]), meta=len(problems["meta"]), sitemap_missing=len(problems["sitemap_missing"]),
               orphans=len(orphans))
    print(json.dumps(res, ensure_ascii=False))
    for k in ("broken_links", "missing_assets", "bad_ld", "meta", "sitemap_missing"):
        for x in problems[k][:25]:
            print(" ", k, x)
    for o in orphans[:20]:
        print("  orphan", o)
    return 0 if not any(problems.values()) and not orphans else 1


if __name__ == "__main__":
    sys.exit(main())