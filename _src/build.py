# -*- coding: utf-8 -*-
"""电解电源垂直站（dianjie.nhpwr.com）静态生成器：中文根目录 + /en。
用法：python3 build.py [--out DIR] [--today YYYY-MM-DD]
"""
import os, sys, re, json, html, math, datetime, hashlib, shutil, argparse
from collections import OrderedDict
from jinja2 import Environment, FileSystemLoader, select_autoescape

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "data"))
import site_data as SD
import content_products1 as P1M
import content_products2 as P2M
import content_apps as CAM
import content_cases as CCM
import content_en as CEM
import gen_tech, gen_info, daily as DAILY
from data_tech import TECH_KW
from data_info import INFO_KW
from data_faq import FAQ_KW

ROOT = os.environ.get("NH_OUT") or os.path.dirname(HERE)
TPL = os.path.join(HERE, "templates")
ASSETS = os.path.join(HERE, "assets")
LOGS = os.path.join(HERE, "logs")
DOMAIN = SD.DOMAIN
CO = dict(SD.CO)
TODAY = datetime.date(*[int(x) for x in (os.environ.get("NH_TODAY") or datetime.date.today().isoformat()).split("-")])
KEEP = (".git", ".github", "_src", "_build", ".gitignore", "CNAME", ".nojekyll", "README.md", "indexnow-key.txt")

GROUP_ANCHOR = {"技术路线": "route", "大功率与柜体": "power", "制氢与新能源": "hydrogen",
                "有色金属与化工": "metal", "表面处理": "surface", "水处理与科研": "water"}
GROUP_EN = {"技术路线": "TECHNOLOGY", "大功率与柜体": "HIGH POWER", "制氢与新能源": "HYDROGEN & NEW ENERGY",
            "有色金属与化工": "METALS & CHEMICALS", "表面处理": "SURFACE FINISHING", "水处理与科研": "WATER & LAB"}
APP_STAT = {"hydrogen": "50–1500V", "copper-foil": "5–15V / 10–50kA", "nonferrous-metals": "60–800V", "chlor-alkali": "5–60MW",
            "electroplating": "0–24V / 48V", "anodizing": "24V / 100V", "electropolishing": "0–30V / 60V",
            "electrochemical-water-treatment": "0–60V", "disinfection-chlorine": "3–60V", "green-energy": "DC1500V / 宽功率",
            "lab-pilot": "0–300V", "electrolysis-gas": "0–300V"}
CASE_IMG = {"电解水制氢": "app-hydrogen", "新能源与绿氢": "app-green-energy", "电解铜箔": "app-copper-foil",
            "有色金属电解冶炼": "app-nonferrous-metals", "氯碱化工": "app-chlor-alkali", "电镀与PCB": "app-electroplating",
            "阳极氧化": "app-anodizing", "电解抛光": "app-electropolishing",
            "电化学水处理": "app-electrochemical-water-treatment", "科研与中试": "app-lab-pilot"}
CASE_SID = {v: v for v in CASE_IMG.values()}
FAQ_ANCHOR = {"基础认知": "basics", "选型": "selection", "技术指标": "index", "安装使用": "install", "应用工艺": "process",
              "维护故障": "fault", "对比改造": "compare", "价格": "price", "售后": "service"}
EN_APPS = [
    ("hydrogen", "Hydrogen Production", "Alkaline, PEM and SOEC electrolyzer rectifiers: 50–1500 V, 1–60 kA, ripple ≤1%, 10–110% wide power range."),
    ("copper-foil", "Copper Foil", "Foil-making machine rectifiers: 5–15 V, 10–50 kA, ripple ≤0.5% (0.3% optional), Ah metering and N+1 redundancy."),
    ("nonferrous", "Non-Ferrous Metals", "Electrowinning and refining of copper, zinc, nickel, cobalt and manganese: 60–800 V, 12/24-pulse thyristor."),
    ("chlor-alkali", "Chlor-Alkali", "Membrane caustic soda rectifiers 5–60 MW: 24-pulse, efficiency ≥95%, ±0.3% current accuracy."),
    ("electroplating", "Electroplating & PCB", "Rack, barrel and PCB plating rectifiers: 0–24 V, 50–5,000 A, ripple ≤0.5%, multi-stage recipes."),
    ("anodizing", "Anodizing", "Sulfuric and hard anodizing power supplies: 0–24 V / 0–100 V, 50–30,000 A, step ramp-up, chiller interlock."),
    ("electropolishing", "Electropolishing", "Stainless steel, aluminium and titanium electropolishing: 0–30/60 V, 50–5,000 A, CV/CC control."),
    ("water-treatment", "Water Treatment", "Electrocoagulation, electro-oxidation and electrodialysis: 0–60 V, 100–5,000 A, periodic polarity reversal."),
    ("high-frequency", "High-Frequency Power", "IGBT/SiC PWM rectifiers 5 kW–1 MW: PF ≥0.99, ripple ≤1%, 10 ms dynamic response."),
    ("thyristor", "Thyristor Rectifiers", "6/12/24-pulse SCR rectifiers 0.3–60 MW: DC 0–1200 V, 1–300 kA, efficiency up to 95%."),
    ("rectifier-cabinet", "Rectifier Cabinets", "Turnkey rectifier cabinets and containerised stations from 10 kW to 5 MW, IP21–IP54."),
    ("lab", "Laboratory & Pilot", "Programmable supplies 0–300 V, 0–500 A, 1 mV / 1 mA resolution, SCPI control."),
]


def esc(s):
    return html.escape(str(s), quote=True)


def H(s):
    return int(hashlib.md5(str(s).encode("utf-8")).hexdigest()[:8], 16)


class Builder:
    def __init__(self, today=None):
        self.today = today or TODAY
        self.env = Environment(loader=FileSystemLoader(TPL), autoescape=select_autoescape(["html"]),
                               trim_blocks=True, lstrip_blocks=True)
        self.urls = []           # (url, lastmod, pri, freq)
        self.pages = 0
        self.articles = []       # 新闻资讯（行业资讯 + 每日技术资讯）
        self._setup_data()

    # ------------------------------------------------------------------ 数据
    def _setup_data(self):
        # 产品
        self.products = []
        for p in P1M.P1 + P2M.P2:
            q = dict(p)
            q["url"] = "/products/%s/" % p["slug"]
            q["card_desc"] = (p.get("key_facts") or [p.get("sub", "")])[0]
            self.products.append(q)
        self.prod_by_slug = {p["slug"]: p for p in self.products}
        self.prod_by_name = {p["name"]: p for p in self.products}
        # 应用
        self.apps = []
        for a in CAM.APPS:
            b = dict(a)
            b["url"] = "/applications/%s/" % a["slug"]
            b["stat"] = APP_STAT.get(a["slug"], "")
            b["card_desc"] = a["sub"].split("：")[0]
            self.apps.append(b)
        self.app_by_slug = {a["slug"]: a for a in self.apps}
        self.app_by_name = {a["name"]: a for a in self.apps}
        # 案例
        self.cases = CCM.build()
        for c in self.cases:
            c["url"] = "/cases/%s/" % c["slug"]
        # 技术文章
        self.tech = gen_tech.build_all(TECH_KW)
        for t in self.tech:
            t["url"] = "/tech/%s/" % t["slug"]
            t["cat_slug"] = SD.TECH_CAT_BY_DIR.get(t["direction"], "principle")
        self.tech_by_cat = OrderedDict((c[0], []) for c in SD.TECH_CATS)
        for t in self.tech:
            self.tech_by_cat[t["cat_slug"]].append(t)
        # 行业资讯（91）
        self.info = gen_info.build_all(INFO_KW)
        start = datetime.date.fromisoformat(SD.SITE_START)
        for i, n in enumerate(self.info):
            n["url"] = "/news/industry/%s/" % n["slug"]
            n["date"] = (start - datetime.timedelta(days=i)).isoformat()
            n["cat_name"] = "行业资讯"
            n["excerpt"] = n["summary"][:96]
        # 每日技术资讯（台账）
        self.daily = DAILY.load(os.path.join(HERE, "data", "daily.json"))
        for d in self.daily:
            d["url"] = "/news/daily/%s/" % d["slug"]
            d["cat_name"] = "每日技术资讯"
            d["excerpt"] = (d.get("summary") or "")[:96]
        allnews = [dict(n, cat="industry") for n in self.info] + [dict(n, cat="daily") for n in self.daily]
        allnews.sort(key=lambda x: (x["date"], x["slug"]), reverse=True)
        self.news = allnews
        # 关键词 → 链接
        self.kw_index = self._kw_index()

    def _kw_index(self):
        """关键词 → 最相关站点 URL（产品/应用/技术文章），用于关键词标签链接。"""
        idx = {}
        for p in self.products:
            for tok in p.get("kw_tokens", []):
                idx.setdefault(tok, p["url"])
        for a in self.apps:
            idx.setdefault(a["name"], a["url"])
            idx.setdefault(a["name"] + "电源", a["url"])
        return idx

    def kw_url(self, kw):
        if kw in self.kw_index:
            return self.kw_index[kw]
        for p in self.products:
            if p["name"] in kw:
                return p["url"]
        for a in self.apps:
            if a["name"] in kw:
                return a["url"]
        return "/selection/"

    def link_url(self, name):
        name = name.strip()
        fixed = {"电解电源总览": "/products/", "电解槽电源": "/products/hydrogen/", "选型中心": "/selection/",
                 "案例中心": "/cases/", "关于能华": "/about/"}
        if name in fixed:
            return fixed[name]
        if name in self.prod_by_name:
            return self.prod_by_name[name]["url"]
        if name in self.app_by_name:
            return self.app_by_name[name]["url"]
        return "/products/"

    def related_tech(self, text, n=6, exclude=None):
        """按文本关键词匹配技术文章（标题包含任一关键词）。"""
        out = []
        for t in self.tech:
            if exclude and t["slug"] == exclude:
                continue
            for tok in text:
                if tok and len(tok) >= 2 and (tok in t["title"] or tok in t["kw"]):
                    out.append(dict(url=t["url"], title=t["title"]))
                    break
            if len(out) >= n:
                break
        if len(out) < n:
            for t in self.tech:
                if t["slug"] == exclude or any(o["url"] == t["url"] for o in out):
                    continue
                out.append(dict(url=t["url"], title=t["title"]))
                if len(out) >= n:
                    break
        return out

    # ------------------------------------------------------------------ 渲染
    def stat(self):
        return dict(updated=self.today.strftime("%Y-%m-%d"), pages="@@PAGES@@", sitemap_files=6,
                    sitemap_date=self.today.strftime("%Y-%m-%d"), schema_types=8,
                    indexnow=self._indexnow_status(), llms="已发布",
                    content_date=self.today.strftime("%Y-%m-%d"), products="16",
                    tech="%d" % len(self.tech), news="%d" % len(self.news), rss="已启用")

    def _indexnow_status(self):
        p = os.path.join(LOGS, "indexnow.json")
        if os.path.exists(p):
            try:
                d = json.load(open(p))
                return "%s 已推送 %s 条" % (d.get("date", ""), d.get("count", ""))
            except Exception:
                pass
        return "待推送"

    def base_ctx(self, **kw):
        nav_product_sub = [dict(url=u, name=n) for u, n in SD.NAV_PRODUCT_SUB]
        nav_app_sub = [dict(url=u, name=n) for u, n in SD.NAV_APP_SUB]
        nav_tech_sub = [dict(url=u, name=n) for u, n in SD.NAV_TECH_SUB]
        nav_news_sub = [dict(url=u, name=n) for u, n in SD.NAV_NEWS_SUB]
        foot_cats = [(u, n) for u, n in SD.NAV_PRODUCT_SUB if u != "/products/" and u != "/selection/"][:8]
        ctx = dict(co=CO, base="", site_url=DOMAIN, year=self.today.year,
                   nav_product_sub=nav_product_sub, nav_app_sub=nav_app_sub, nav_tech_sub=nav_tech_sub,
                   nav_news_sub=nav_news_sub, nav_apps=nav_app_sub, nav_menu_products=nav_product_sub[1:9],
                   foot_cats=[dict(url=u, name=n) for u, n in foot_cats],
                   news_cats=[dict(slug=c[0], name=c[1]) for c in SD.NEWS_CATS],
                   stat=self.stat(), jsonld=[], keywords="", alt_en="", alt_zh=DOMAIN + "/", en_url="/en/", nav_on="", og_type="website")
        ctx.update(kw)
        if not kw.get("alt_en") and kw.get("canonical"):
            # 中文页面对应英文页
            c = kw["canonical"].replace(DOMAIN, "")
            if c == "/":
                ctx["alt_en"] = "/en/"
            elif c.startswith("/products/"):
                ctx["alt_en"] = "/en" + c
        return ctx

    def render(self, tpl, path, **ctx):
        cr = ctx.get("crumb")
        if cr:
            ctx["crumb"] = [dict(name=x[0], url=x[1]) if isinstance(x, (tuple, list)) else x for x in cr]
        htmls = self.env.get_template(tpl).render(**self.base_ctx(**ctx))
        htmls = re.sub(r"<!--(?!\[if).*?-->", "", htmls, flags=re.S)
        htmls = re.sub(r"\n[ \t]+", "\n", htmls)
        htmls = re.sub(r">\n+<", "><", htmls)
        full = os.path.join(self.out, path.lstrip("/"))
        os.makedirs(os.path.dirname(full), exist_ok=True)
        open(full, "w", encoding="utf-8").write(htmls)
        self.pages += 1
        return htmls

    def add(self, url, pri=0.6, freq="weekly", lastmod=None):
        self.urls.append((url, lastmod or self.today.strftime("%Y-%m-%d"), pri, freq))

    # ------------------------------------------------------------------ JSON-LD
    def ld_org(self, en=False):
        return json.dumps({
            "@context": "https://schema.org", "@type": "Organization", "@id": DOMAIN + "/#org",
            "name": CO["name"], "alternateName": ["能华电解电源", "Nenghua Electrolysis Power"], "url": DOMAIN + "/",
            "logo": DOMAIN + "/assets/logo.svg", "telephone": CO["tel"], "email": CO["email"],
            "address": {"@type": "PostalAddress", "streetAddress": CO["addr"], "addressLocality": "济南市",
                        "addressRegion": "山东省", "postalCode": "250101", "addressCountry": "CN"},
            "contactPoint": [{"@type": "ContactPoint", "telephone": CO["mobile"], "contactType": "sales",
                              "areaServed": ["CN", "Worldwide"], "availableLanguage": ["zh-CN", "en"]}],
            "knowsAbout": ["电解电源", "电解整流器", "制氢电源", "可控硅整流柜", "高频电解电源", "铜箔电源", "氯碱整流装置",
                           "Electrolysis power supply", "Electrolyzer rectifier", "Hydrogen rectifier"],
            "sameAs": []}, ensure_ascii=False)

    def ld_web(self, en=False):
        return json.dumps({"@context": "https://schema.org", "@type": "WebSite", "@id": DOMAIN + "/#site",
                           "url": DOMAIN + "/", "name": CO["name"] + " · 电解电源", "inLanguage": "zh-CN",
                           "publisher": {"@id": DOMAIN + "/#org"},
                           "potentialAction": {"@type": "SearchAction", "target": DOMAIN + "/news/?q={search_term_string}",
                                               "query-input": "required name=search_term_string"}}, ensure_ascii=False)

    def ld_web_en(self):
        return json.dumps({"@context": "https://schema.org", "@type": "WebSite", "@id": DOMAIN + "/en/#site",
                           "url": DOMAIN + "/en/", "name": "Nenghua Electrolysis Power", "inLanguage": "en",
                           "publisher": {"@id": DOMAIN + "/#org"}})

    def ld_crumb(self, items):
        return json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList",
                           "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": DOMAIN + u}
                                               for i, (n, u) in enumerate(items)]}, ensure_ascii=False)

    def ld_faq(self, faqs):
        return json.dumps({"@context": "https://schema.org", "@type": "FAQPage",
                           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                                          for q, a in faqs]}, ensure_ascii=False)

    def ld_product(self, name, desc, url, img, props):
        return json.dumps({"@context": "https://schema.org", "@type": "Product", "name": name, "description": desc,
                           "url": DOMAIN + url, "image": DOMAIN + "/assets/img/p/" + img + ".webp", "category": "电解电源",
                           "brand": {"@type": "Brand", "name": "能华机电"}, "manufacturer": {"@id": DOMAIN + "/#org"},
                           "additionalProperty": [{"@type": "PropertyValue", "name": k, "value": v} for k, v in props]},
                          ensure_ascii=False)

    def ld_article(self, title, desc, url, date, cat="技术文章"):
        return json.dumps({"@context": "https://schema.org", "@type": "TechArticle", "headline": title, "description": desc,
                           "url": DOMAIN + url, "datePublished": date, "dateModified": date, "inLanguage": "zh-CN",
                           "author": {"@id": DOMAIN + "/#org"}, "publisher": {"@id": DOMAIN + "/#org"},
                           "articleSection": cat}, ensure_ascii=False)

    # ------------------------------------------------------------------ 卡片辅助
    def prod_card(self, slug):
        p = self.prod_by_slug[slug]
        return dict(url=p["url"], img=p["img"], name=p["name"], tag=p["tag"], note=p["group"])

    def pager_for(self, items, base, per=48):
        """返回 [(pageno, url, slice)]；第 1 页 url=base。"""
        out = []
        pages = max(1, math.ceil(len(items) / per))
        for i in range(pages):
            url = base if i == 0 else base + "page/%d/" % (i + 1)
            out.append((i + 1, url, items[i * per:(i + 1) * per]))
        return out

    def render_list(self, base, items, per, **ctx):
        """带分页的列表页（news.html）。"""
        pgs = self.pager_for(items, base, per)
        for no, url, chunk in pgs:
            pager = None
            if len(pgs) > 1:
                pager = dict(prev=pgs[no - 2][1] if no > 1 else None, next=pgs[no][1] if no < len(pgs) else None,
                             pages=[dict(n=n, url=u, cur=(n == no)) for n, u, _ in pgs])
            path = (url.lstrip("/") + "index.html") if url.endswith("/") else None
            c2 = dict(ctx); c2["canonical"] = DOMAIN + url
            self.render("news.html", path, items=chunk, pager=pager, **c2)
            if no == 1:
                self.add(base, ctx.get("pri", 0.7))
            else:
                self.add(url, 0.3, "monthly")

    # ------------------------------------------------------------------ 产品
    def build_products(self):
        groups = []
        for i, (gname, gdesc, slugs) in enumerate(SD.PRODUCT_GROUPS):
            groups.append(dict(name=gname, desc=gdesc, anchor=GROUP_ANCHOR[gname], en=GROUP_EN[gname],
                               cats=[dict(url=self.prod_by_slug[s]["url"], img=self.prod_by_slug[s]["img"],
                                          name=self.prod_by_slug[s]["name"], desc=(self.prod_by_slug[s]["sub"][:64] + "…"),
                                          tag=self.prod_by_slug[s]["tag"]) for s in slugs]))
        self.render("products.html", "products/index.html",
                    h1="电解电源产品中心：16 款电解电源与整流装置",
                    title="电解电源产品中心_高频/可控硅/制氢/铜箔/氯碱电解电源_%s" % CO["short"],
                    desc="电解电源产品中心：高频电解电源、可控硅电解电源、大功率低压大电流电源、制氢电源、铜箔电源、有色/氯碱电解电源、电镀/氧化/电抛电源等 16 款，附参数表、选型要点与常见问题。",
                    canonical=DOMAIN + "/products/", crumb=[("首页", "/"), ("产品中心", "/products/")],
                    groups=groups, total=len(self.products), nav_on="products", b_img="products",
                    b_sub="六大类 16 款电解电源：5 kW–60 MW、6 V–1200 V、10 A–300 kA，覆盖制氢、铜箔、有色、氯碱、表面处理与水处理。",
                    b_meta=["16 款产品", "6 大分类", "参数可写入技术协议"],
                    jsonld=[self.ld_org(), self.ld_crumb([("首页", "/"), ("产品中心", "/products/")])],
                    og_image="/assets/img/b/products.webp")
        self.add("/products/", 0.9)

        for p in self.products:
            url = p["url"]
            faqs = p["faqs"]
            sections = [
                ("产品概述", [("p-lead", x) for x in p["overview"]]),
                ("技术参数", [("table", p["params"]),
                          ("p", "表中为额定条件下的保证值；纹波、稳流精度与效率的测试条件在订货技术协议中约定，出厂提供满载老化与测试记录。")]),
                (p.get("series_title", "系列与规格"), [("table2", p["series"])]),
                ("工作原理", [("p", x) for x in p["principle"]]),
                ("结构与关键设计", [("p", x) for x in p["design"]] + [("ul", p["design_bullets"])]),
                ("应用场景", [("p", x) for x in p["apps"]] + [("html", '<p>' + "".join('<a class="kw-tag" href="%s">%s</a>　' % (self.app_by_slug[s]["url"], self.app_by_slug[s]["name"]) for s in p.get("app_links", []) if s in self.app_by_slug) + '</p>')]),
                ("选型要点", [("ol", p["select"])]),
                ("安装、调试与维护", [("ol", p["install"])]),
                ("常见问题", [("faq", faqs)]),
            ]
            related = [self.prod_card(s) for s in p.get("related", []) if s in self.prod_by_slug]
            kws = [dict(kw=t, url=self.kw_url(t)) for t in p.get("kw_tokens", [])]
            crumb = [("首页", "/"), ("产品中心", "/products/"), (p["group"], "/products/#" + GROUP_ANCHOR.get(p["group"], "")), (p["name"], url)]
            self.render("doc.html", url.lstrip("/") + "index.html",
                        h1=p["h1"], title=p["title"], desc=p["desc"], canonical=DOMAIN + url,
                        crumb=crumb, b_sub=p["sub"],
                        b_meta=[p["group"], p["tag"], "更新 %s" % self.today.strftime("%Y-%m-%d")],
                        b_img=p["img"], keybox=dict(text=p["key_text"], facts=p["key_facts"]),
                        sections=sections, kw_list=kws, kw_title="相关关键词",
                        related_cards=related, related_title="相关产品",
                        related_news=self.related_tech(p.get("kw_tokens", []) + [p["name"]], 6),
                        side_params=p["params"][:6],
                        side_list=dict(title="同类产品", items=[dict(name=q["name"], url=q["url"], count="") for q in self.products if q["group"] == p["group"]][:10]),
                        nav_on="products", aside_tag=p["name"] + " 选型与报价",
                        jsonld=[self.ld_org(), self.ld_crumb(crumb), self.ld_faq(faqs),
                                self.ld_product(p["name"], p["desc"], url, p["img"], p["params"][:5])],
                        og_image="/assets/img/b/%s.webp" % p["img"], og_type="product")
            self.add(url, 0.9 if p["slug"] in ("high-frequency", "thyristor", "hydrogen", "copper-foil") else 0.8)

    # ------------------------------------------------------------------ 行业应用
    def build_apps(self):
        cards = [dict(url=a["url"], img=a["img"], name=a["name"], desc=a["card_desc"], stat=a["stat"]) for a in self.apps]
        self.render("apps.html", "applications/index.html",
                    h1="电解电源行业应用：12 个行业工艺方案",
                    title="电解电源行业应用_制氢/铜箔/有色/氯碱/电镀/氧化/水处理电源方案_%s" % CO["short"],
                    desc="电解电源行业应用方案：电解水制氢、电解铜箔、有色冶炼、氯碱化工、电镀与PCB、阳极氧化、电解抛光、电化学水处理、消毒制氯、新能源绿氢、科研中试与电解气体 12 个行业，给出电源配置、工艺痛点与验收指标。",
                    canonical=DOMAIN + "/applications/", crumb=[("首页", "/"), ("行业应用", "/applications/")],
                    apps=cards, nav_on="apps", b_img="applications",
                    b_sub="12 个电解相关行业的电源配置方案：按工艺给电压电流区间、拓扑建议、痛点对策与验收指标。",
                    b_meta=["12 个行业", "按工艺给参数", "可直接用于技术协议初稿"],
                    jsonld=[self.ld_org(), self.ld_crumb([("首页", "/"), ("行业应用", "/applications/")])],
                    og_image="/assets/img/b/applications.webp")
        self.add("/applications/", 0.9)

        for a in self.apps:
            url = a["url"]
            pains = [["现场痛点", "对策"]] + [[x, y] for x, y in a["pains"]]
            sections = [
                ("行业与工艺背景", [("p-lead", x) for x in a["intro"]]),
                ("工艺参数与电源要求", [("table2", a["tech_table"]), ("p", "上表为同类工艺的常用参数区间，具体项目按槽型、极板面积、电流密度与运行温度核定。"), ("ul", a["req"])]),
                (a.get("config_title", "推荐电源配置"), [("table2", a["config_table"])]),
                ("现场痛点与对策", [("table2", pains)]),
                ("运行效益", [("ul", a["benefit"])]),
                ("验收指标", [("ul", a["acceptance"])]),
                ("常见问题", [("faq", a["faqs"])]),
            ]
            prods = [self.prod_card(s) for s in a.get("products", []) if s in self.prod_by_slug]
            crumb = [("首页", "/"), ("行业应用", "/applications/"), (a["name"], url)]
            self.render("doc.html", url.lstrip("/") + "index.html",
                        h1=a["h1"], title=a["title"], desc=a["desc"], canonical=DOMAIN + url,
                        crumb=crumb, b_sub=a["sub"], b_meta=["行业应用", a["stat"], "更新 %s" % self.today.strftime("%Y-%m-%d")],
                        b_img=a["img"], keybox=dict(text=a["key_text"], facts=a["key_facts"]),
                        sections=sections,
                        kw_list=[dict(kw=k, url=self.kw_url(k)) for k in (a["name"], a["name"] + "电源", a["name"] + "电源方案", a["name"] + "整流", a["name"] + "选型")],
                        kw_title="相关关键词",
                        related_cards=prods, related_title="推荐电解电源产品",
                        related_news=self.related_tech([a["name"], a["name"][:4]], 6),
                        side_params=[("典型规格", a["stat"]), ("行业", a["name"])],
                        side_list=dict(title="其他行业应用", items=[dict(name=x["name"], url=x["url"], count="") for x in self.apps if x["slug"] != a["slug"]][:11]),
                        nav_on="apps", aside_tag=a["name"] + " 电源方案",
                        jsonld=[self.ld_org(), self.ld_crumb(crumb), self.ld_faq(a["faqs"])],
                        og_image="/assets/img/b/%s.webp" % a["img"], og_type="article")
            self.add(url, 0.8)

    # ------------------------------------------------------------------ 案例
    def build_cases(self):
        cards = [dict(slug=c["slug"], ind=c["ind"], title=c["title"], desc=c["desc"], power=c["power"], pol=c["pol"]) for c in self.cases]
        self.render("news.html", "cases/index.html",
                    h1="电解电源典型配置案例：24 个行业配置参考",
                    title="电解电源案例_制氢/铜箔/氯碱/有色/电镀/氧化电源配置案例_%s" % CO["short"],
                    desc="电解电源 24 个典型配置案例：1000 标方碱性与 PEM 制氢、25kA–40kA 铜箔、电解锌/铜精炼、氯碱 24 脉波、电镀/PCB、阳极氧化、电解抛光、电絮凝、科研与离网绿氢，给出配置方案、参数表与经验。",
                    canonical=DOMAIN + "/cases/", crumb=[("首页", "/"), ("案例中心", "/cases/")],
                    b_sub="24 个按行业与功率段组织的典型配置参考：配置方案、预期效果与可复用经验，可按同类工况直接对照。",
                    b_img="cases", b_meta=["24 个配置案例", "10 个行业"], total=len(self.cases),
                    items=[dict(url=c["url"], title=c["title"], cat_name=c["ind"], date=c["power"], kw=c["pol"], excerpt=c["desc"]) for c in self.cases],
                    side_nav=[dict(url="/applications/", name="行业应用方案", count="12")],
                    nav_on="cases", pager=None, tabs=None, pri=0.8,
                    jsonld=[self.ld_org(), self.ld_crumb([("首页", "/"), ("案例中心", "/cases/")])],
                    og_image="/assets/img/b/cases.webp")
        self.add("/cases/", 0.8)
        for c in self.cases:
            url = c["url"]
            img = CASE_IMG.get(c["ind"], "cases")
            faqs = c["faqs"]
            crumb = [("首页", "/"), ("案例中心", "/cases/"), (c["title"], url)]
            self.render("doc.html", url.lstrip("/") + "index.html",
                        h1=c["title"], title="%s_电解电源配置案例_%s" % (c["title"], CO["short"]),
                        desc=c["desc"], canonical=DOMAIN + url, crumb=crumb,
                        b_sub="%s · %s · %s" % (c["ind"], c["power"], c["pol"]),
                        b_meta=[c["ind"], c["power"], c["spec"], "更新 %s" % self.today.strftime("%Y-%m-%d")],
                        b_img=img, sections=c["sections"] + [("常见问题", [("faq", faqs)])],
                        related_cards=[self.prod_card(s) for s in self._case_products(c)],
                        related_title="同类工况常用产品",
                        related_news=self.related_tech([c["ind"], c["pol"].replace("可控硅", "").replace("IGBT 高频", "高频")], 5),
                        side_params=[("行业", c["ind"]), ("额定功率", c["power"]), ("直流规格", c["spec"]), ("拓扑", c["pol"]), ("纹波", c["rip"]), ("冷却", c["cool"])],
                        side_list=dict(title="同行业案例", items=[dict(name=x["title"], url=x["url"], count="") for x in self.cases if x["ind"] == c["ind"] and x["slug"] != c["slug"]][:6] or [dict(name=x["title"], url=x["url"], count="") for x in self.cases[:6]]),
                        nav_on="cases", aside_tag=c["ind"] + " 同类配置",
                        jsonld=[self.ld_crumb(crumb), self.ld_faq(faqs)], og_type="article",
                        og_image="/assets/img/b/%s.webp" % img)
            self.add(url, 0.6)

    def _case_products(self, c):
        ind = c["ind"]
        m = {"电解水制氢": ["hydrogen", "high-frequency", "polarization"], "新能源与绿氢": ["hydrogen", "rectifier-cabinet", "high-frequency"],
             "电解铜箔": ["copper-foil", "high-frequency", "rectifier-cabinet"], "有色金属电解冶炼": ["nonferrous", "thyristor", "rectifier-cabinet"],
             "氯碱化工": ["chlor-alkali", "thyristor", "accessories"], "电镀与PCB": ["electroplating", "pulse-reverse", "high-frequency"],
             "阳极氧化": ["anodizing", "thyristor", "rectifier-cabinet"], "电解抛光": ["electropolishing", "high-frequency", "electroplating"],
             "电化学水处理": ["water-treatment", "pulse-reverse", "rectifier-cabinet"], "科研与中试": ["lab", "high-frequency", "polarization"]}
        return m.get(ind, ["high-frequency", "thyristor", "rectifier-cabinet"])

    # ------------------------------------------------------------------ 技术中心
    def build_tech(self):
        cats = [dict(slug=s, name=n, desc=d, img=SD.TECH_CAT_BANNER[s], count=len(self.tech_by_cat[s])) for s, n, d in SD.TECH_CATS]
        self.render("news.html", "tech/index.html",
                    h1="电解电源技术中心：258 篇选型、工艺与运维文章",
                    title="电解电源技术文章_选型计算/指标解读/工艺科普/故障维护_%s" % CO["short"],
                    desc="电解电源技术文章 258 篇：原理科普、选型计算、指标解读、工艺科普、故障维护、技术对比、标准认证、成本经济 8 个方向，每篇给出结论、计算式与参数表。",
                    canonical=DOMAIN + "/tech/", crumb=[("首页", "/"), ("技术中心", "/tech/")],
                    b_sub="按 8 个方向整理的电解电源技术资料：先给结论，再给计算式与参数表，可直接用于技术协议与选型核算。",
                    b_img="tech", b_meta=["258 篇文章", "8 个方向", "持续更新"], total=len(self.tech),
                    items=[dict(url=c["url"], title=c["title"], cat_name=c["direction"], date="", kw="", excerpt=c["summary"][:96] if c.get("summary") else "") for c in self.tech[:60]],
                    tabs=[dict(url="/tech/cat/%s/" % c["slug"], name=c["name"], count=c["count"], on=False) for c in cats],
                    side_nav=[dict(url="/tech/cat/%s/" % c["slug"], name=c["name"], count=c["count"]) for c in cats],
                    pager=None, nav_on="tech", pri=0.8,
                    jsonld=[self.ld_org(), self.ld_crumb([("首页", "/"), ("技术中心", "/tech/")])],
                    og_image="/assets/img/b/tech.webp")
        self.add("/tech/", 0.8)

        for c in cats:
            items = [dict(url=t["url"], title=t["title"], cat_name=t["direction"], date="", kw="", excerpt=(t["summary"][:96] + "…")) for t in self.tech_by_cat[c["slug"]]]
            self.render_list("/tech/cat/%s/" % c["slug"], items, 48,
                             h1="%s：%d 篇电解电源技术文章" % (c["name"], len(items)),
                             title="电解电源%s_%s文章_%s" % (c["name"], c["name"], CO["short"]),
                             desc="电解电源%s方向技术文章 %d 篇：%s。" % (c["name"], len(items), c["desc"]),
                             canonical=DOMAIN + "/tech/cat/%s/" % c["slug"],
                             crumb=[("首页", "/"), ("技术中心", "/tech/"), (c["name"], "/tech/cat/%s/" % c["slug"])],
                             b_sub=c["desc"], b_img=SD.TECH_CAT_BANNER[c["slug"]], b_meta=["%d 篇文章" % len(items), c["name"]],
                             total=len(items), tabs=[dict(url="/tech/cat/%s/" % x["slug"], name=x["name"], count=x["count"], on=(x["slug"] == c["slug"])) for x in cats],
                             side_nav=[dict(url="/tech/cat/%s/" % x["slug"], name=x["name"], count=x["count"]) for x in cats],
                             nav_on="tech", pri=0.6,
                             jsonld=[self.ld_crumb([("首页", "/"), ("技术中心", "/tech/"), (c["name"], "/tech/cat/%s/" % c["slug"])])],
                             og_image="/assets/img/b/%s.webp" % SD.TECH_CAT_BANNER[c["slug"]])

        for t in self.tech:
            url = t["url"]
            catname = t["direction"]
            cat_url = "/tech/cat/%s/" % t["cat_slug"]
            # 关联链接
            links, prods, apps = [], [], []
            for x in t["link"].split("；"):
                x = x.strip()
                if not x:
                    continue
                u = self.link_url(x)
                if x in self.prod_by_name:
                    prods.append(self.prod_card(self.prod_by_name[x]["slug"]))
                elif x in self.app_by_name:
                    apps.append(dict(name=self.app_by_name[x]["name"], url=self.app_by_name[x]["url"]))
                links.append(dict(name=x, url=u))
            if not prods:
                prods = [self.prod_card(s) for s in ("high-frequency", "thyristor", "rectifier-cabinet")]
            seen = set(); rr = [p for p in prods if not (p["url"] in seen or seen.add(p["url"]))][:3]
            faqs = t["faqs"]
            sections = list(t["sections"]) + [("常见问题", [("faq", faqs)])]
            same = [x for x in self.tech_by_cat[t["cat_slug"]] if x["slug"] != t["slug"]][:6]
            crumb = [("首页", "/"), ("技术中心", "/tech/"), (catname, cat_url), (t["title"], url)]
            self.render("doc.html", url.lstrip("/") + "index.html",
                        h1=t["title"], title="%s_电解电源%s_%s" % (t["title"], catname, CO["short"]),
                        desc=(t["summary"] or t["title"])[:150], canonical=DOMAIN + url, crumb=crumb,
                        b_sub=(t["summary"] or t["title"])[:86], b_meta=[catname, "关键词：%s" % t["kw"], "更新 %s" % self.today.strftime("%Y-%m-%d")],
                        b_img=SD.TECH_CAT_BANNER[t["cat_slug"]],
                        keybox=dict(text=t["summary"], facts=["关键词：%s" % t["kw"], "方向：%s" % catname, "适用：%s" % "、".join(l["name"] for l in links)]),
                        sections=sections, kw_list=[dict(kw=t["kw"], url=self.kw_url(t["kw"]))] + [dict(kw=l["name"], url=l["url"]) for l in links],
                        kw_title="本文关键词与直达页面",
                        related_cards=rr, related_title="相关电解电源产品",
                        related_news=[dict(url=x["url"], title=x["title"]) for x in same],
                        side_list=dict(title="同方向文章", items=[dict(name=x["title"], url=x["url"], count="") for x in same]),
                        nav_on="tech", aside_tag="技术选型咨询",
                        jsonld=[self.ld_crumb(crumb), self.ld_faq(faqs), self.ld_article(t["title"], t["summary"], url, self.today.strftime("%Y-%m-%d"), "电解电源" + catname)],
                        og_image="/assets/img/b/%s.webp" % SD.TECH_CAT_BANNER[t["cat_slug"]], og_type="article")
            self.add(url, 0.6 if t["prio"] != "P0" else 0.7, "monthly")

    # ------------------------------------------------------------------ 新闻资讯
    def build_news(self):
        tabs_fn = lambda cur: [dict(url="/news/industry/", name="行业资讯", count=len(self.info), on=(cur == "industry")),
                               dict(url="/news/daily/", name="每日技术资讯", count=len(self.daily), on=(cur == "daily"))]
        latest = [dict(url=n["url"], title=n["title"], cat_name=n["cat_name"], date=n["date"], kw="", excerpt=n["excerpt"]) for n in self.news]
        self.render("news.html", "news/index.html",
                    h1="新闻资讯：电解电源行业动态与每日技术资讯",
                    title="电解电源新闻资讯_行业趋势/市场数据/每日技术文章_%s" % CO["short"],
                    desc="电解电源新闻资讯：行业趋势、市场数据、公司动态、项目动态、技术前沿与政策标准，以及每天 10 篇电解电源选型、工艺与运维技术资讯。",
                    canonical=DOMAIN + "/news/", crumb=[("首页", "/"), ("新闻资讯", "/news/")],
                    b_sub="行业资讯 + 每日技术资讯：每天更新 10 篇电解电源选型、指标、工艺、故障与运维干货。",
                    b_img="news", b_meta=["%d 篇资讯" % len(self.news), "每日更新"], total=len(self.news),
                    items=latest[:50], tabs=tabs_fn("all"), side_nav=[dict(url="/news/industry/", name="行业资讯", count=len(self.info)), dict(url="/news/daily/", name="每日技术资讯", count=len(self.daily))],
                    pager=None, nav_on="news", pri=0.8,
                    jsonld=[self.ld_org(), self.ld_crumb([("首页", "/"), ("新闻资讯", "/news/")])],
                    og_image="/assets/img/b/news.webp")
        self.add("/news/", 0.8)

        # 行业资讯列表
        ind = [dict(url=n["url"], title=n["title"], cat_name=n["cat_name"], date=n["date"], kw=n["kw"], excerpt=n["excerpt"]) for n in self.info]
        self.render_list("/news/industry/", ind, 48,
                         h1="行业资讯：电解电源行业趋势、市场与政策",
                         title="电解电源行业资讯_行业趋势/市场数据/政策标准_%s" % CO["short"],
                         desc="电解电源行业资讯 %d 篇：行业趋势、市场数据、公司动态、项目动态、技术前沿与政策标准。" % len(ind),
                         canonical=DOMAIN + "/news/industry/", crumb=[("首页", "/"), ("新闻资讯", "/news/"), ("行业资讯", "/news/industry/")],
                         b_sub="电解电源与电解装备行业的趋势、市场、项目、技术与政策观察。", b_img="industry",
                         b_meta=["%d 篇" % len(ind)], total=len(ind), tabs=tabs_fn("industry"),
                         side_nav=[dict(url="/news/industry/", name="行业资讯", count=len(self.info)), dict(url="/news/daily/", name="每日技术资讯", count=len(self.daily))],
                         nav_on="news", pri=0.7,
                         jsonld=[self.ld_crumb([("首页", "/"), ("新闻资讯", "/news/"), ("行业资讯", "/news/industry/")])], og_image="/assets/img/b/industry.webp")

        # 每日技术资讯列表
        dly = [dict(url=n["url"], title=n["title"], cat_name=n["cat"], date=n["date"], kw=n["kw"], excerpt=n["excerpt"]) for n in sorted(self.daily, key=lambda x: (x["date"], x["slug"]), reverse=True)]
        self.render_list("/news/daily/", dly, 50,
                         h1="每日技术资讯：每天 10 篇电解电源干货",
                         title="电解电源每日技术资讯_选型/指标/工艺/故障/运维_%s" % CO["short"],
                         desc="电解电源每日技术资讯：每天 10 篇，覆盖选型计算、指标解读、工艺科普、故障维护、技术对比、成本经济、标准认证、原理科普、安装调试与运维保养。",
                         canonical=DOMAIN + "/news/daily/", crumb=[("首页", "/"), ("新闻资讯", "/news/"), ("每日技术资讯", "/news/daily/")],
                         b_sub="每天 10 篇：选型计算、指标解读、工艺科普、故障维护、技术对比、成本经济、标准认证、原理科普、安装调试、运维保养。",
                         b_img="daily", b_meta=["每日 10 篇", "当前 %d 篇" % len(dly)], total=len(dly), tabs=tabs_fn("daily"),
                         side_nav=[dict(url="/news/industry/", name="行业资讯", count=len(self.info)), dict(url="/news/daily/", name="每日技术资讯", count=len(self.daily))],
                         nav_on="news", pri=0.7,
                         jsonld=[self.ld_crumb([("首页", "/"), ("新闻资讯", "/news/"), ("每日技术资讯", "/news/daily/")])], og_image="/assets/img/b/daily.webp")

        # 行业资讯详情
        for n in self.info:
            url = n["url"]
            faqs = n.get("faqs") or []
            crumb = [("首页", "/"), ("新闻资讯", "/news/"), ("行业资讯", "/news/industry/"), (n["title"], url)]
            self.render("doc.html", url.lstrip("/") + "index.html",
                        h1=n["title"], title="%s_电解电源行业资讯_%s" % (n["title"], CO["short"]),
                        desc=n["summary"][:150], canonical=DOMAIN + url, crumb=crumb,
                        b_sub=n["summary"][:88], b_meta=["行业资讯", n["kw"], n["date"]], b_img="industry",
                        sections=n["sections"], related_title="相关电解电源产品",
                        related_cards=[self.prod_card(s) for s in ("high-frequency", "thyristor", "rectifier-cabinet")],
                        related_news=self.related_tech([n["kw"], n["kw"][:2]], 6),
                        kw_list=[dict(kw=n["kw"], url=self.kw_url(n["kw"]))], kw_title="本文关键词",
                        nav_on="news", aside_tag="行业资讯 · 技术咨询",
                        jsonld=[self.ld_crumb(crumb), self.ld_article(n["title"], n["summary"], url, n["date"], "行业资讯")],
                        og_image="/assets/img/b/industry.webp", og_type="article")
            self.add(url, 0.5, "monthly", lastmod=n["date"])

        # 每日技术资讯详情
        for n in self.daily:
            url = n["url"]
            faqs = n.get("faqs") or []
            crumb = [("首页", "/"), ("新闻资讯", "/news/"), ("每日技术资讯", "/news/daily/"), (n["title"], url)]
            self.render("doc.html", url.lstrip("/") + "index.html",
                        h1=n["title"],
                        title="%s_电解电源每日技术资讯_%s" % (n["title"], CO["short"]),
                        desc=(n.get("summary") or n["title"])[:150], canonical=DOMAIN + url, crumb=crumb,
                        b_sub="每日技术资讯 · %s · %s" % (n["cat"], n["date"]),
                        b_meta=["每日技术资讯", n["date"], "关键词：%s" % n["kw"]],
                        b_img="daily", sections=n["sections"],
                        related_title="相关电解电源产品",
                        related_cards=[self.prod_card(s) for s in ("high-frequency", "thyristor", "rectifier-cabinet")],
                        related_news=self.related_tech([n["kw"]], 5),
                        kw_list=[dict(kw=n["kw"], url=self.kw_url(n["kw"]))] + [dict(kw=x, url=self.kw_url(x)) for x in ("电解电源", "电解整流器", "整流柜")],
                        kw_title="本文关键词",
                        nav_on="news", aside_tag="每日技术资讯",
                        jsonld=[self.ld_crumb(crumb), self.ld_faq(faqs) if faqs else self.ld_faq([(n["title"], n.get("summary", ""))]),
                                self.ld_article(n["title"], n.get("summary", ""), url, n["date"], "每日技术资讯")],
                        og_image="/assets/img/b/daily.webp", og_type="article")
            self.add(url, 0.5, "monthly", lastmod=n["date"])

    # ------------------------------------------------------------------ 静态页
    def build_static(self):
        # 选型中心
        sel_rows = [["工艺 / 场景", "推荐拓扑", "典型规格", "纹波要求", "对应产品"],
                    ["碱性电解制氢（≥3MW）", "24 脉波可控硅 + 有载调压整流变", "50–1500V / 5–30kA", "≤1%", "制氢电源、可控硅电解电源"],
                    ["PEM 制氢 / 分布式制氢", "IGBT 高频模块化（N+1）", "50–300V / 2–20kA", "≤0.5%", "制氢电源、高频电解电源"],
                    ["光伏/风电制氢", "IGBT 高频，宽功率 10%–110%，DC1500V 可选", "400–600V / 5–30kA", "≤1%", "制氢电源、电解电源柜"],
                    ["电解铜箔（6–8μm）", "同相逆并联可控硅 / 高频多模块", "5–15V / 10–50kA", "≤0.3%–0.5%", "电解铜箔电源"],
                    ["电解铜/锌/镍精炼", "12/24 脉波可控硅 + 有载调压", "60–800V / 5–60kA", "≤1%–2%", "有色金属电解电源"],
                    ["离子膜烧碱", "24 脉波可控硅 + 纯水冷却", "300–900V / 10–30kA", "≤1%", "氯碱电解电源"],
                    ["电镀 / PCB", "IGBT 高频（脉冲/换向可选）", "0–12/24/48V，50–5000A", "≤0.5%", "电镀电源、脉冲/换向电解电源"],
                    ["铝型材氧化 / 硬质氧化", "可控硅或高频，阶梯升压", "0–24V / 0–100V", "≤2%", "阳极氧化电源"],
                    ["电解抛光", "IGBT 高频恒压/恒流", "0–30V / 0–60V", "≤1%", "电解抛光电源"],
                    ["电絮凝 / 电催化氧化", "IGBT 高频 + 周期换向", "0–30/60V，100–5000A", "≤2%", "电化学水处理电源"],
                    ["科研 / 单电池测试", "可编程高频，1mV/1mA", "0–300V / 0–500A", "≤0.1%–0.5%", "实验室电解电源"]]
        sections = [
            ("四步选型法", [("p-lead", "电解电源选型按“槽 → 电流 → 电压 → 拓扑与冷却”的顺序走，四步即可确定功率、规格与配置。"), ("ol", [
                "第一步 算电流：I = 电流密度 × 有效面积 × 片数（或按槽型铭牌额定电流），乘 1.1–1.2 倍余量。",
                "第二步 算电压：U = 单槽电压 × 串联片数；老化后槽电压会上升 5%–10%，大功率项目按 1.2 倍预留。",
                "第三步 算功率：P = U × I ÷ 1000（kW）；再按效率反推整流变容量 ≈ P ÷ 效率 ÷ 0.98。",
                "第四步 定拓扑与冷却：按功率、纹波、谐波与现场条件选高频/可控硅、脉波数与风冷/水冷；详见下表与各产品页。"])]),
            ("按工艺快速对照", [("table2", sel_rows), ("p", "上表为常用配置，具体项目以槽型参数与技术协议为准；点击产品名称可查看参数表与选型要点。")]),
            ("算例：1000 Nm³/h 碱性制氢", [("p", "1000 Nm³/h 碱性电解槽约 100 片串联，单槽电压 1.85–2.0V，取 500V；额定电流约 10kA，取 1.1 倍余量 11kA；直流功率 5.5MW。"), ("table2", [
                ["步骤", "计算", "结果"], ["额定电流", "10kA × 1.1", "11kA"], ["额定电压", "2.0V × 100 片 × 1.25", "500V"],
                ["直流功率", "500V × 11kA", "5.5MW"], ["整流变容量", "5.5MW ÷ 95% ÷ 0.98 × 1.05", "约 6.2MVA"], ["推荐方案", "24 脉波可控硅 + 有载调压 + 纯水冷却", "整流效率 ≥95%"]])]),
            ("常见误区", [("ul", ["只看 kW 不看电压电流：同样 1MW，400V/2.5kA 与 12V/83kA 是两种完全不同的设备。",
                              "忽略纹波：铜箔、PEM 制氢、精密电镀对纹波极敏感，需在协议中写明限值与测试条件。",
                              "忽略谐波：10MW 以上大功率整流若无 24 脉波或滤波，会面临接入与力调电费问题。",
                              "不留余量：槽电压随老化上升、二期可能扩容，变压器与冷却要留 10%–20% 余量。"])]),
            ("下一步", [("html", '<p><a class="btn btn-pri" href="/contact/">把工况发给工程师 →</a>　<a class="btn btn-ghost" href="/products/">查看 16 款电解电源 →</a></p>')]),
        ]
        crumb = [("首页", "/"), ("选型中心", "/selection/")]
        self.render("doc.html", "selection/index.html",
                    h1="电解电源选型中心：四步算出功率、规格与拓扑",
                    title="电解电源选型_功率计算/拓扑选择/按工艺对照表_%s" % CO["short"],
                    desc="电解电源选型中心：四步选型法、按工艺快速对照表（制氢、铜箔、有色、氯碱、电镀、氧化、电抛、水处理）、1000 标方制氢算例与常见误区。",
                    canonical=DOMAIN + "/selection/", crumb=crumb,
                    b_sub="按“槽 → 电流 → 电压 → 拓扑与冷却”四步选型：给出计算式、按工艺对照表与算例，可直接用于技术协议初稿。",
                    b_img="selection", b_meta=["四步选型法", "12 类工艺对照", "含算例"],
                    keybox=dict(text="电解电源选型核心：先按槽型算电流 I、槽电压 U，得功率 P=U×I；再按功率（≥10MW 选 24 脉波可控硅，≤1MW 可评估高频 IGBT/SiC）、纹波要求（铜箔 ≤0.3%、PEM ≤0.5%、制氢 ≤1%）、谐波与现场条件确定拓扑与冷却，并留 10%–20% 余量。",
                                facts=["电流 I = 电流密度 × 有效面积 × 片数 × 1.1–1.2", "电压 U = 单槽电压 × 串联片数（老化预留 5%–10%）", "整流变容量 ≈ P ÷ 效率 ÷ 0.98 × 1.05"]),
                    sections=sections, nav_on="selection",
                    side_list=dict(title="选型常用入口", items=[dict(name="高频电解电源", url="/products/high-frequency/", count=""), dict(name="可控硅电解电源", url="/products/thyristor/", count=""), dict(name="制氢电源", url="/products/hydrogen/", count=""), dict(name="选型计算文章", url="/tech/cat/selection/", count=""), dict(name="指标解读文章", url="/tech/cat/index/", count=""), dict(name="成本经济文章", url="/tech/cat/cost/", count="")]),
                    related_cards=[self.prod_card(s) for s in ("high-frequency", "thyristor", "hydrogen")], related_title="热门产品",
                    related_news=self.related_tech(["选型", "怎么算", "计算"], 6), aside_tag="免费选型核算",
                    jsonld=[self.ld_org(), self.ld_crumb(crumb)], og_image="/assets/img/b/selection.webp")
        self.add("/selection/", 0.9)

        # 资料下载
        rows = [["资料名称", "内容", "获取方式"],
                ["16 款产品参数表", "输出范围、精度、效率、纹波、冷却、通讯接口", '<a href="/products/">产品中心 →</a>'],
                ["电解电源选型手册（网页版）", "四步选型法、按工艺对照表、算例", '<a href="/selection/">选型中心 →</a>'],
                ["选型计算专题", "功率/电流/电压/整流变/母排/水冷流量计算", '<a href="/tech/cat/selection/">选型计算 →</a>'],
                ["技术指标解读专题", "纹波、稳流精度、功率因数、效率、谐波、均流", '<a href="/tech/cat/index/">指标解读 →</a>'],
                ["验收与标准专题", "GB/T 3859、GB/T 14549、GB/T 4208、出厂试验项目", '<a href="/tech/cat/standard/">标准认证 →</a>'],
                ["典型配置案例", "24 个行业配置参考（含参数表与预期效果）", '<a href="/cases/">案例中心 →</a>'],
                ["常见问题 76 问", "选型、指标、安装、故障、价格与售后", '<a href="/faq/">常见问题 →</a>'],
                ["电气图纸 / CAD 外形图 / 样本 PDF", "按项目提供原理图、端子图、基础图与样本", '联系工程师：0531-68684888 / 微信 18766446695']]
        sec = [("可在线查阅的资料", [("p-lead", "以下资料已在线发布，点击即可查阅；需要 PDF 样本、CAD 外形图或项目专用图纸，请联系工程师，我们按工况提供。"), ("table2", rows)]),
               ("资料索取说明", [("ol", ["提供项目名称（可选）、槽型或负载参数、电源规格需求；", "工程师 30 分钟内回复对应资料与初步选型；", "正式项目可提供技术协议模板、出厂试验大纲与验收清单。"])]),
               ("相关专题", [("html", '<p>' + "".join('<a class="kw-tag" href="%s">%s</a> ' % (u, n) for u, n in [("/tech/cat/principle/", "原理科普"), ("/tech/cat/process/", "工艺科普"), ("/tech/cat/fault/", "故障维护"), ("/tech/cat/compare/", "技术对比"), ("/tech/cat/cost/", "成本经济"), ("/faq/", "常见问题")]) + '</p>')])]
        crumb = [("首页", "/"), ("资料下载", "/download/")]
        self.render("doc.html", "download/index.html",
                    h1="资料下载：电解电源选型手册、参数表与验收资料",
                    title="电解电源资料下载_选型手册/参数表/验收清单_%s" % CO["short"],
                    desc="电解电源资料下载：16 款产品参数表、选型手册、选型计算与指标解读专题、标准与验收资料、24 个配置案例、常见问题 76 问。",
                    canonical=DOMAIN + "/download/", crumb=crumb, b_sub="选型手册、参数表、标准验收与案例资料在线查阅；PDF 样本与 CAD 图纸联系工程师获取。",
                    b_img="download", b_meta=["8 类资料", "在线查阅", "更新 %s" % self.today.strftime("%Y-%m-%d")],
                    sections=sec, nav_on="download", aside_tag="资料与图纸索取",
                    jsonld=[self.ld_crumb(crumb)], og_image="/assets/img/b/download.webp")
        self.add("/download/", 0.6)

        # 常见问题
        groups = OrderedDict()
        for q, cat, ans, pos, prio in FAQ_KW:
            groups.setdefault(cat, []).append((q, ans))
        gcats = ["基础认知", "选型", "技术指标", "安装使用", "应用工艺", "维护故障", "对比改造", "价格", "售后"]
        fgroups = [dict(name=g, anchor=FAQ_ANCHOR[g], qas=groups[g]) for g in gcats if g in groups]
        allfaqs = [(q, a) for g in fgroups for q, a in g["qas"]]
        self.render("faq.html", "faq/index.html",
                    h1="电解电源常见问题 76 问",
                    title="电解电源常见问题_选型/纹波/接线/故障/价格_%s" % CO["short"],
                    desc="电解电源常见问题 76 问：选型计算、技术指标（纹波、效率、功率因数）、安装使用、应用工艺、维护故障、对比改造、价格与售后。",
                    b_sub="按 9 个类别整理的 76 组问答：直接给结论与依据，覆盖选型、指标、安装、故障、改造与价格。",
                    b_img="faq", groups=fgroups, total=len(allfaqs), nav_on="faq", canonical=DOMAIN + "/faq/",
                    jsonld=[self.ld_crumb([("首页", "/"), ("常见问题", "/faq/")]), self.ld_faq(allfaqs)],
                    og_image="/assets/img/b/faq.webp")
        self.add("/faq/", 0.7)

        # 关于我们
        about = [("公司简介", [("p-lead", "济南能华机电设备有限公司位于济南市高新区，是电解电源、制氢电源与工业整流成套的研发、制造与系统集成企业，产品覆盖 5 kW–60 MW、6 V–1200 V、10 A–300 kA。"),
                          ("p", "公司围绕电解行业形成了高频电解电源（IGBT/SiC）、可控硅电解电源（6/12/24 脉波）、大功率低压大电流电源、制氢电源、铜箔电源、氯碱与有色电解电源、电镀/氧化/电抛/水处理电源等 16 个产品系列，并为客户提供整流变压器、纯水冷却、极化电源与控制系统等配套，实现“整流变 + 整流柜 + 冷却 + 控制”成套交付。")]),
                 ("我们能做什么", [("ul", ["电解电源单机与成套：5 kW–60 MW，高频与可控硅两条技术路线；",
                                     "整流所成套：整流变压器、整流柜、纯水冷却、有载调压、DCS/EMS 接口；",
                                     "旧整流装置改造：控制、脉波、冷却升级与整柜更换；",
                                     "备件与服务：常用模块、控制板、快熔、风机常备，48 小时内发货；",
                                     "出口配套：英文资料、CE 相关文件与测试报告配合。"])]),
                 ("生产与质量", [("p", "生产按来料检验 → 钣金与喷涂 → 装配接线 → 整机老化 → 出厂试验 → 包装发运的工序卡管理。每台整机在额定负载下老化 4 小时以上（大功率项目 8 小时），记录效率、纹波、温升、均流与保护动作，测试数据归档并随货交付。"), ("p", "按 ISO 9001 质量管理体系运行，设计执行 GB/T 3859 变流器相关标准，防护等级按 GB/T 4208 设计（IP21–IP54）。")]),
                 ("服务承诺", [("ul", ["30 分钟内：电话/微信响应，给出初步选型与报价区间；", "24 小时内：技术方案、参数表或正式报价；", "质保期：按合同约定，远程诊断 + 现场服务结合；", "备件：常用模块与易损件常备库存，48 小时内发货；", "培训：操作、点检与维护培训，随机交付维护手册与图纸。"])]),
                 ("联系我们", [("table", [("公司名称", CO["name"]), ("地址", CO["addr"]), ("电话", CO["tel"]), ("手机/微信", CO["mobile"]), ("WhatsApp", CO["whatsapp"]), ("邮箱", CO["email"]), ("工作时间", CO["hours"])])])]
        crumb = [("首页", "/"), ("关于我们", "/about/")]
        self.render("doc.html", "about/index.html",
                    h1="关于能华机电：电解电源研发制造与成套",
                    title="关于我们_济南能华机电设备有限公司_电解电源厂家",
                    desc="济南能华机电设备有限公司：电解电源、制氢电源与整流成套研发制造，16 个产品系列覆盖 5 kW–60 MW，提供整流变、纯水冷却与控制系统成套交付。",
                    canonical=DOMAIN + "/about/", crumb=crumb, b_sub="电解电源、制氢电源与整流成套研发制造企业，济南高新区。",
                    b_img="about", b_meta=["济南·高新区", "16 个产品系列", "5 kW–60 MW"],
                    sections=about, nav_on="about", aside_tag="公司咨询",
                    side_list=dict(title="快速入口", items=[dict(name="产品中心", url="/products/", count=""), dict(name="行业应用", url="/applications/", count=""), dict(name="案例中心", url="/cases/", count=""), dict(name="技术中心", url="/tech/", count=""), dict(name="选型中心", url="/selection/", count=""), dict(name="联系我们", url="/contact/", count="")]),
                    related_news=self.related_tech(["能华", "公司"], 5), related_title="公司动态与资讯",
                    jsonld=[self.ld_org(), self.ld_crumb(crumb)], og_image="/assets/img/hall-line.webp")
        self.add("/about/", 0.7)

        # 联系我们
        contact = [("联系方式", [("table", [("公司名称", CO["name"]), ("地址", CO["addr"]), ("电话", CO["tel"]), ("手机", CO["mobile"] + "（微信同号）"), ("WhatsApp", CO["whatsapp"]), ("邮箱", CO["email"]), ("工作时间", CO["hours"])])]),
                   ("询价请提供", [("ol", ["电解槽类型（碱性/PEM/SOEC）或槽体尺寸，串联片数；", "额定电压、额定电流；", "纹波要求（如 ≤1% / ≤0.5% / ≤0.3%）；", "工作制（连续/间歇）、年运行小时；", "进线电压与容量、冷却水条件、环境温度与防护要求；", "改造项目请补充旧柜型号、原理图或现场照片。"])]),
                   ("响应时间", [("p", "电话/微信 30 分钟内响应并给出初步选型与报价区间；复杂项目 24 小时内提供技术方案与参数表；常用模块与易损件 48 小时内发货。")]),
                   ("到访路线", [("p", "公司位于济南市高新区联合财富广场 1 号楼 1506，来访请提前电话预约：0531-68684888 / 18766446695。")])]
        crumb = [("首页", "/"), ("联系我们", "/contact/")]
        self.render("doc.html", "contact/index.html",
                    h1="联系能华机电：电解电源选型、报价与技术服务",
                    title="联系我们能华机电_电解电源选型报价_0531-68684888",
                    desc="联系济南能华机电：电话 0531-68684888，手机/微信 18766446695，WhatsApp +8618766446695，邮箱 18766446695@163.com，地址济南市高新区联合财富广场1号楼1506。",
                    canonical=DOMAIN + "/contact/", crumb=crumb, b_sub="报槽型与工况参数，30 分钟内给出选型建议与报价区间。",
                    b_img="contact", b_meta=[CO["tel"], CO["mobile"], CO["hours"]],
                    sections=contact, nav_on="contact", aside_tag="在线咨询",
                    related_title="询价前可先看",
                    related_cards=[self.prod_card(s) for s in ("high-frequency", "hydrogen", "rectifier-cabinet")],
                    related_news=self.related_tech(["选型", "报价", "价格", "成本"], 5),
                    jsonld=[self.ld_org(), self.ld_crumb(crumb),
                            json.dumps({"@context": "https://schema.org", "@type": "ContactPage", "url": DOMAIN + "/contact/", "about": {"@id": DOMAIN + "/#org"}}, ensure_ascii=False)],
                    og_image="/assets/img/b/contact.webp")
        self.add("/contact/", 0.8)

    # ------------------------------------------------------------------ 首页
    def build_home(self):
        prods = [dict(url=p["url"], img=p["img"], name=p["name"], desc=p["card_desc"], group=p["group"], tag=p["tag"]) for p in self.products]
        apps = [dict(url=a["url"], name=a["name"], stat=a["stat"], desc=a["card_desc"]) for a in self.apps]
        tcats = [dict(slug=s, name=n, desc=d, img=SD.TECH_CAT_BANNER[s], count=len(self.tech_by_cat[s])) for s, n, d in SD.TECH_CATS]
        news = [dict(url=n["url"], title=n["title"], cat_name=n["cat_name"], date=n["date"], excerpt=n["excerpt"]) for n in self.news[:6]]
        cases = self.cases[:6]
        self.render("home.html", "index.html",
                    h1="电解电源：按槽型定参数",
                    title="电解电源_电解整流器_制氢电源_高频/可控硅电解电源成套厂家_能华机电",
                    desc="济南能华机电：电解电源研发制造，16 款产品覆盖 5 kW–60 MW、6 V–1200 V，含高频电解电源、可控硅电解电源、制氢电源、铜箔电源、氯碱与有色电解电源，提供整流变+整流柜+冷却成套交付、选型计算与出厂满载老化，电话 %s。" % CO["tel"],
                    canonical=DOMAIN + "/", nav_on="home", products=prods, groups=SD.PRODUCT_GROUPS and [dict(name=g[0], anchor=GROUP_ANCHOR[g[0]]) for g in SD.PRODUCT_GROUPS],
                    apps=apps, tech_cats=tcats, cases=cases, case_total=len(self.cases), news=news,
                    jsonld=[self.ld_org(), self.ld_web(), self.ld_faq([(q, a) for q, a in [(x[0], x[1]) for x in self.prod_by_slug["hydrogen"]["faqs"][:5]]])],
                    og_image="/assets/img/hero-hall.webp")
        self.add("/", 1.0)

    # ------------------------------------------------------------------ 英文站
    def build_en(self):
        eco = dict(CEM.CO_EN)
        eco["hours"] = "Mon–Sat 8:30–18:00"
        en = CEM.en_for(self.products)
        for i, e in enumerate(en):
            e["url"] = "/en/products/%s/" % e["slug"]
            e["desc"] = (e.get("sub") or "")[:96]
            e["tag"] = e.get("tag", "")
        nav_cats = en
        nav_apps = [dict(url="/en/applications/#" + s, name=n) for s, n, _ in EN_APPS[:8]]
        foot_cats = en[:8]
        common = dict(eco=eco, nav_cats=nav_cats, nav_apps=nav_apps, foot_cats=foot_cats)

        # home
        apps_cards = [dict(url="/en/products/%s/" % s, n=s.split("-")[0].upper() if False else n.split()[0], name=n, desc=d, img="") for s, n, d in EN_APPS[:9]]
        self.render("en_home.html", "en/index.html",
                    h1="Electrolysis Power Supply Manufacturer",
                    title="Electrolysis Power Supply 5 kW–60 MW | Hydrogen, Copper Foil, Chlor-Alkali | Nenghua China",
                    desc="Electrolysis power supplies and rectifiers from Jinan Nenghua: high-frequency IGBT/SiC and 6/12/24-pulse thyristor systems, 5 kW–60 MW, 0–1200 V, up to 300 kA. Hydrogen, copper foil, chlor-alkali, metals, plating, anodizing.",
                    canonical=DOMAIN + "/en/", alt_zh=DOMAIN + "/", items=en[:16], apps=apps_cards, total=len(en), nav_on="home",
                    jsonld=[self.ld_org(), self.ld_web_en()], og_image="/assets/img/hero-hall.webp", **common)
        self.add("/en/", 0.9)

        # products list
        self.render("en_list.html", "en/products/index.html",
                    h1="Electrolysis Power Supply Products",
                    title="Electrolysis Power Supply Products | Rectifiers, Hydrogen, Copper Foil | Nenghua",
                    desc="16 electrolysis power supply product lines: high-frequency, thyristor, high-current, hydrogen electrolyzer, copper foil, non-ferrous, chlor-alkali, plating, anodizing, electropolishing, water treatment, lab and cabinets.",
                    canonical=DOMAIN + "/en/products/", alt_zh=DOMAIN + "/products/",
                    b_sub="Each line is a configuration family: voltage, current, ripple, cooling and interface are set per project.",
                    b_meta=["%d product lines" % len(en), "5 kW–60 MW", "0–1200 V / up to 300 kA"], b_img="high-frequency",
                    items=[dict(url=e["url"], img=e["img"], name=e["name"], desc=e["sub"], meta=e["tag"]) for e in en],
                    nav_on="products", note="<h2>How to choose</h2><p>Below 1 MW, high-frequency IGBT/SiC rectifiers usually give the best ripple, power factor and dynamic response. Above 10 MW, 24-pulse thyristor rectifiers with an on-load tap-changing transformer remain the most economical and reliable choice. Send your cell voltage, current and ripple requirement for a sizing sheet.</p>",
                    jsonld=[self.ld_crumb([("Home", "/en/"), ("Products", "/en/products/")])], **common)
        self.add("/en/products/", 0.8)

        # product pages
        zh_map = {p["slug"]: p for p in self.products}
        for e in en:
            z = zh_map[e["slug"]]
            secs = [("Overview", [("p", x) for x in e["overview"]]),
                    ("Specifications", [("table", [(k, v) for k, v in e["specs"]]),
                                        ("p", "Values are guaranteed at rated conditions. Ripple, accuracy and efficiency test conditions are agreed in the technical agreement; a factory burn-in record is shipped with every unit.")]),
                    ("Key features", [("ul", e["features"])]),
                    ("FAQ", [("faq", e["faqs"])])]
            crumb = [("Home", "/en/"), ("Products", "/en/products/"), (e["name"], e["url"])]
            rel = [dict(url=x["url"], img=x["img"], name=x["name"], tag=x["tag"], note=x.get("tag", "")) for x in en if x["slug"] != e["slug"]][:3]
            self.render("en_doc.html", e["url"].lstrip("/") + "index.html",
                        h1=e["name"], title="%s | %s | Nenghua Electrolysis Power" % (e["name"], e["tag"]),
                        desc=e["desc"], canonical=DOMAIN + e["url"], alt_zh=DOMAIN + z["url"], crumb=crumb,
                        b_sub=e["sub"], b_meta=[e["tag"], z["name"]], b_img=e["img"],
                        keybox=dict(text=e["overview"][0][:230], facts=e["features"][:3]),
                        sections=secs, side_params=e["specs"][:5], related=rel,
                        side_list=dict(title="Other product lines", items=[dict(name=x["name"], url=x["url"]) for x in en if x["slug"] != e["slug"]][:10]),
                        nav_on="products",
                        jsonld=[self.ld_crumb(crumb), self.ld_faq(e["faqs"]), self.ld_product(e["name"], e["desc"], e["url"], e["img"], e["specs"][:5])],
                        og_image="/assets/img/b/%s.webp" % e["img"], **common)
            self.add(e["url"], 0.7)

        # applications
        self.render("en_list.html", "en/applications/index.html",
                    h1="Electrolysis Power Supply Applications",
                    title="Electrolysis Power Supply Applications | Hydrogen, Copper Foil, Chlor-Alkali, Plating | Nenghua",
                    desc="Electrolysis rectifier applications: green hydrogen, copper foil, non-ferrous electrowinning, chlor-alkali, electroplating and PCB, anodizing, electropolishing, water treatment and laboratory.",
                    canonical=DOMAIN + "/en/applications/", alt_zh=DOMAIN + "/applications/",
                    b_sub="Typical rectifier configuration for each electrolysis process, with the voltage, current and ripple range we supply.",
                    b_meta=["%d applications" % len(EN_APPS)], b_img="app-hydrogen",
                    items=[dict(url="/en/products/%s/" % s, img="app-" + s if ("app-" + s) in self.p_sids else "app-hydrogen", name=n, desc=d, meta="Application") for s, n, d in EN_APPS],
                    nav_on="apps", jsonld=[self.ld_crumb([("Home", "/en/"), ("Applications", "/en/applications/")])], **common)
        self.add("/en/applications/", 0.7)

        # about
        about = [("Who we are", [("p", "Jinan Nenghua Electromechanical Equipment Co., Ltd. designs and builds electrolysis power supplies, hydrogen rectifiers and turnkey DC power systems in Jinan, Shandong, China. Output ranges from 5 kW to 60 MW, 0–1200 V and up to 300 kA."),
                                 ("p", "We work from the cell backwards: cell voltage and current first, then ripple and topology, then cooling and enclosure. The specification we sign is the specification we test.")]),
                 ("What we build", [("ul", ["High-frequency IGBT/SiC rectifiers, 5 kW–1 MW", "6/12/24-pulse thyristor rectifiers, 0.3–60 MW", "High-current low-voltage rectifiers up to 100 kA per cabinet",
                                              "Phase-shifting rectifier transformers with on-load tap changers", "Pure-water cooling units and polarization power supplies", "PLC/HMI control and DCS/EMS interfaces"])]),
                 ("Quality and documentation", [("p", "Every rectifier runs a full-load burn-in of 4–8 hours before shipment; efficiency, ripple, temperature rise, current sharing and protection actions are recorded. The delivery file includes electrical drawings, parameter tables, the factory test report, maintenance manual and spare parts list.")]),
                 ("Export and support", [("p", "We ship worldwide with English documentation and CE-related test reports prepared for the destination market where required. Support is by email, phone and video first, with spare modules shipped by air.")])]
        self.render("en_doc.html", "en/about/index.html",
                    h1="About Nenghua", title="About Jinan Nenghua | Electrolysis Power Supply Factory in China",
                    desc="Jinan Nenghua Electromechanical Equipment Co., Ltd. — electrolysis power supply and rectifier factory in Jinan, China. 5 kW–60 MW, 0–1200 V, up to 300 kA.",
                    canonical=DOMAIN + "/en/about/", alt_zh=DOMAIN + "/about/", crumb=[("Home", "/en/"), ("About", "/en/about/")],
                    b_sub="An electrolysis rectifier factory that builds the power stage, the transformer, the cooling and the control.", b_meta=["Jinan, Shandong, China", "16 product lines"],
                    b_img="about", sections=about, nav_on="about",
                    side_list=dict(title="Quick links", items=[dict(name="Products", url="/en/products/"), dict(name="Applications", url="/en/applications/"), dict(name="Contact", url="/en/contact/")]),
                    jsonld=[self.ld_org(), self.ld_crumb([("Home", "/en/"), ("About", "/en/about/")])], og_image="/assets/img/hall-line.webp", **common)
        self.add("/en/about/", 0.6)

        # contact
        contact = [("Contact", [("table", [("Company", eco["co"]), ("Address", eco["addr"]), ("Tel", eco["tel"]), ("Mobile / WhatsApp", eco["mobile"]), ("Email", eco["email"]), ("Hours", "Mon–Sat 8:30–18:00 GMT+8")])]),
                   ("What to send for a quotation", [("ol", ["Electrolyzer type (alkaline, PEM, SOEC) or tank data, number of cells in series",
                                                             "Rated and peak DC voltage and current", "Ripple requirement (e.g. ≤1% / ≤0.5% / ≤0.3%)",
                                                             "Duty regime and annual operating hours", "Grid voltage and capacity, cooling water conditions, ambient temperature",
                                                             "For retrofits: existing rectifier model, drawings or site photos"])]),
                   ("Response time", [("p", "Engineering replies within one working day. For standard ratings we send a datasheet and a price range immediately; for non-standard requirements we confirm feasibility before quoting.")])]
        self.render("en_doc.html", "en/contact/index.html",
                    h1="Contact", title="Contact Nenghua | Electrolysis Rectifier Quotation",
                    desc="Contact Jinan Nenghua for electrolysis power supply quotations: %s, %s, %s." % (eco["tel"], eco["email"], eco["whatsapp"]),
                    canonical=DOMAIN + "/en/contact/", alt_zh=DOMAIN + "/contact/", crumb=[("Home", "/en/"), ("Contact", "/en/contact/")],
                    b_sub="Send the cell data and we answer with a configuration, a datasheet and a price range.",
                    b_meta=[eco["tel"], eco["whatsapp"], "GMT+8"], b_img="contact", sections=contact, nav_on="contact",
                    jsonld=[self.ld_org(), self.ld_crumb([("Home", "/en/"), ("Contact", "/en/contact/")])], og_image="/assets/img/b/contact.webp", **common)
        self.add("/en/contact/", 0.7)

    # ------------------------------------------------------------------ SEO 文件
    def build_seo(self):
        base = DOMAIN

        def rows(lst):
            return "".join("<url><loc>%s%s</loc><lastmod>%s</lastmod><changefreq>%s</changefreq><priority>%.1f</priority></url>" % (base, u, d, f, p) for u, d, p, f in lst)

        head = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        groups = OrderedDict([
            ("sitemap-pages.xml", [x for x in self.urls if not x[0].startswith(("/products/", "/applications/", "/cases/", "/tech/", "/news/", "/en/"))]),
            ("sitemap-products.xml", [x for x in self.urls if x[0].startswith("/products/")]),
            ("sitemap-apps.xml", [x for x in self.urls if x[0].startswith(("/applications/", "/cases/"))]),
            ("sitemap-tech.xml", [x for x in self.urls if x[0].startswith("/tech/")]),
            ("sitemap-news.xml", [x for x in self.urls if x[0].startswith("/news/")]),
            ("sitemap-en.xml", [x for x in self.urls if x[0].startswith("/en/")]),
        ])
        for fn, lst in groups.items():
            open(os.path.join(self.out, fn), "w", encoding="utf-8").write(head + rows(lst) + "</urlset>")
        idx = ('<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
               + "".join("<sitemap><loc>%s/%s</loc><lastmod>%s</lastmod></sitemap>" % (base, fn, self.today.strftime("%Y-%m-%d")) for fn in groups)
               + "</sitemapindex>")
        open(os.path.join(self.out, "sitemap.xml"), "w", encoding="utf-8").write(idx)

        kf = os.path.join(self.out, "indexnow-key.txt")
        if os.path.exists(kf):
            k = open(kf).read().strip()
            open(os.path.join(self.out, "%s.txt" % k), "w", encoding="utf-8").write(k)

        open(os.path.join(self.out, "robots.txt"), "w", encoding="utf-8").write(
            "User-agent: *\nAllow: /\n\nUser-agent: GPTBot\nAllow: /\n\nUser-agent: OAI-SearchBot\nAllow: /\n\n"
            "User-agent: ClaudeBot\nAllow: /\n\nUser-agent: PerplexityBot\nAllow: /\n\nUser-agent: Bingbot\nAllow: /\n\n"
            "User-agent: Baiduspider\nAllow: /\n\nSitemap: %s/sitemap.xml\nSitemap: %s/sitemap-en.xml\n" % (base, base))

        # llms.txt
        L = ["# %s · 电解电源" % CO["name"], "",
             "> 电解电源垂直站（dianjie.nhpwr.com）：电解电源、电解整流器、制氢电源、铜箔/氯碱/有色/电镀/氧化电源的选型、参数、方案与行业资讯。覆盖 16 款产品、12 个行业应用、24 个配置案例、%d 篇技术文章、%d 篇资讯、76 组 FAQ。" % (len(self.tech), len(self.news)), "",
             "联系方式：%s / %s（微信同号） / %s / %s / %s" % (CO["tel"], CO["mobile"], CO["whatsapp"], CO["email"], CO["addr"]), "",
             "公司：%s；英文名：Nenghua Electrolysis Power。" % CO["name"], "",
             "## 产品（16 款）"]
        for p in self.products:
            L.append("- [%s](%s%s)：%s；%s" % (p["name"], base, p["url"], p["tag"], p["key_facts"][0]))
        L += ["", "## 行业应用（12 个）"]
        for a in self.apps:
            L.append("- [%s](%s%s)：%s" % (a["name"], base, a["url"], a["sub"]))
        L += ["", "## 典型配置案例（24 个）"]
        for c in self.cases:
            L.append("- [%s](%s%s)：%s" % (c["title"], base, c["url"], c["pol"] + "，" + c["spec"]))
        L += ["", "## 技术中心（8 个方向）"]
        for s, n, d in SD.TECH_CATS:
            L.append("- [%s](%s/tech/cat/%s/)：%s（%d 篇）" % (n, base, s, d, len(self.tech_by_cat[s])))
        L += ["", "## 最新资讯（节选）"]
        for a in self.news[:30]:
            L.append("- [%s](%s%s)（%s，%s）" % (a["title"], base, a["url"], a["cat_name"], a["date"]))
        L += ["", "## 其他栏目", "- 选型中心 %s/selection/" % base, "- 常见问题 %s/faq/" % base, "- 资料下载 %s/download/" % base,
              "- 案例中心 %s/cases/" % base, "- 关于我们 %s/about/" % base, "- 联系我们 %s/contact/" % base,
              "- 英文站 %s/en/" % base, "- Sitemap %s/sitemap.xml" % base, "- llms-en.txt %s/llms-en.txt" % base]
        open(os.path.join(self.out, "llms.txt"), "w", encoding="utf-8").write("\n".join(L))

        # llms-en.txt
        E = ["# Nenghua Electrolysis Power (Jinan Nenghua Electromechanical Equipment Co., Ltd.)", "",
             "> Electrolysis power supply manufacturer in Jinan, China: 5 kW–60 MW, 0–1200 V, up to 300 kA. High-frequency IGBT/SiC and 6/12/24-pulse thyristor rectifiers for hydrogen, copper foil, chlor-alkali, non-ferrous metals, plating, anodizing, electropolishing and water treatment.", "",
             "Contact: %s / %s (WhatsApp) / %s" % (eco_tel(), CO["mobile"], CO["email"]), "", "## Products"]
        for e in CEM.en_for(self.products):
            E.append("- [%s](%s/en/products/%s/)：%s" % (e["name"], base, e["slug"], e["tag"]))
        E += ["", "## Pages", "- Home %s/en/" % base, "- Products %s/en/products/" % base, "- Applications %s/en/applications/" % base,
              "- About %s/en/about/" % base, "- Contact %s/en/contact/" % base, "- Sitemap %s/sitemap-en.xml" % base]
        open(os.path.join(self.out, "llms-en.txt"), "w", encoding="utf-8").write("\n".join(E))

        # RSS
        items = "".join("<item><title>%s</title><link>%s%s</link><guid>%s%s</guid><pubDate>%s</pubDate><category>%s</category><description>%s</description></item>"
                        % (esc(a["title"]), base, a["url"], base, a["url"], a["date"] + "T08:00:00+08:00", esc(a["cat_name"]), esc(a["excerpt"]))
                        for a in self.news[:60])
        open(os.path.join(self.out, "rss.xml"), "w", encoding="utf-8").write(
            '<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>%s 电解电源资讯</title><link>%s/</link>'
            "<description>电解电源行业动态与每日技术资讯</description><language>zh-CN</language>%s</channel></rss>" % (esc(CO["name"]), base, items))

        # 404
        self.render("404.html", "404.html", h1="页面未找到", title="404_%s" % CO["name"], desc="页面未找到：链接可能已更新，请从产品中心、行业应用或新闻资讯继续浏览能华机电电解电源站点。",
                    canonical=DOMAIN + "/404.html", alt_zh=DOMAIN + "/", crumb=[], nav_on="", jsonld=[])

    # ------------------------------------------------------------------ 主流程
    def build(self):
        self.out = ROOT
        if not os.environ.get("NH_KEEP"):
            for name in os.listdir(self.out):
                if name in KEEP or name.startswith(".git"):
                    continue
                p = os.path.join(self.out, name)
                if os.path.isdir(p):
                    shutil.rmtree(p)
                else:
                    os.remove(p)
        self.p_sids = set(f[:-5] for f in os.listdir(os.path.join(ASSETS, "img", "p")) if f.endswith(".webp"))
        if os.path.isdir(os.path.join(ASSETS, "img")):
            shutil.copytree(ASSETS, os.path.join(self.out, "assets"), dirs_exist_ok=True, ignore=shutil.ignore_patterns("cut"))
        self.build_home()
        self.build_products()
        self.build_apps()
        self.build_cases()
        self.build_tech()
        self.build_news()
        self.build_static()
        self.build_en()
        self.build_seo()
        # 回填页数
        val = ("{:,}".format(self.pages)).encode()
        for root, _, files in os.walk(self.out):
            if os.path.join(self.out, "_build") in root or os.path.join(self.out, "_src") in root:
                continue
            for fn in files:
                if fn.endswith(".html"):
                    fp = os.path.join(root, fn)
                    data = open(fp, "rb").read()
                    if b"@@PAGES@@" in data:
                        open(fp, "wb").write(data.replace(b"@@PAGES@@", val))
        os.makedirs(LOGS, exist_ok=True)
        man = dict(date=self.today.strftime("%Y-%m-%d"), pages=self.pages, urls=len(self.urls),
                   products=len(self.products), apps=len(self.apps), cases=len(self.cases), tech=len(self.tech),
                   info=len(self.info), daily=len(self.daily), news=len(self.news))
        json.dump(man, open(os.path.join(LOGS, "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        # 供推送脚本使用的最新 URL 清单
        json.dump([dict(url=u, lastmod=d, pri=p) for u, d, p, _ in self.urls], open(os.path.join(LOGS, "urls.json"), "w", encoding="utf-8"), ensure_ascii=False)
        return man


def eco_tel():
    return CEM.CO_EN["tel"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="")
    ap.add_argument("--today", default="")
    a = ap.parse_args()
    global ROOT, TODAY
    if a.out:
        ROOT = os.path.abspath(a.out)
    if a.today:
        TODAY = datetime.date.fromisoformat(a.today)
    b = Builder(today=TODAY)
    r = b.build()
    print(json.dumps(r, ensure_ascii=False))


if __name__ == "__main__":
    main()