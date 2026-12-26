# 电解电源垂直站 · dianjie.nhpwr.com

济南能华机电设备有限公司电解电源垂直站（静态站，GitHub Pages 托管，中英双语：中文根目录 + 英文 `/en/`）。

- 线上地址：https://dianjie.nhpwr.com/
- 仓库：`nenghuadianyuan888/dianjie-nhpwr`（main 分支根目录即站点产物）
- 站点规模：16 款产品页 / 12 个行业应用页 / 24 个配置案例 / 258 篇技术文章（8 方向）/ 91 篇行业资讯 / 每日 10 篇技术资讯（`/news/daily/`）/ 76 组 FAQ / 英文站 16 产品页 + 首页·应用·关于·联系

## 目录结构

```
/                    生成后的静态站点（GitHub Pages 直接发布）
├─ index.html …      各栏目页面（products/ applications/ cases/ tech/ news/ faq/ selection/ download/ about/ contact/ en/）
├─ sitemap.xml       站点地图索引（6 个子 sitemap：pages/products/apps/tech/news/en）
├─ llms.txt / llms-en.txt   给 AI 抓取的站点摘要
├─ rss.xml robots.txt 404.html CNAME .nojekyll indexnow-key.txt
├─ .github/workflows/daily.yml   每天 06:30(北京时间) 自动日更 + 重建 + 校验 + IndexNow + 提交
└─ _src/             生成源码（不对外）
   ├─ build.py       站点生成器（Jinja2 → 静态 HTML）
   ├─ daily.py       每日 10 篇技术资讯生成（台账 _src/data/daily.json，幂等）
   ├─ gen_tech.py    258 篇技术文章生成（8 个方向）
   ├─ gen_info.py    91 篇行业资讯生成（6 类）
   ├─ content_products1/2.py  16 个产品页内容
   ├─ content_apps.py         12 个行业应用页内容
   ├─ content_cases.py        24 个配置案例
   ├─ content_en.py           英文页内容
   ├─ gen_assets.py / matte.py  图片：抠图 + 产品卡 + banner + 铭牌合成（素材来自实拍图）
   ├─ check.py       构建校验（内部链接/资源/元信息/JSON-LD/sitemap/孤立页）
   ├─ indexnow.py    IndexNow 推送（Bing 等）
   ├─ publish.py     本地提交推送辅助
   ├─ templates/     Jinja2 模板
   ├─ assets/        样式、logo、图片（p/ 产品卡、b/ banner、cut/ 透明底抠图）
   └─ data/          关键词与台账数据（data_*.py, daily.json）
```

## 本地命令

```bash
pip install -r _src/requirements.txt

# 1) 追加某天 10 篇日更（幂等，可 --catchup 2026-12-26 补历史）
python _src/daily.py --date 2026-12-27 --count 10 --start 2026-12-26

# 2) 全量构建（输出到仓库根目录）
python _src/build.py --out . --today 2026-12-27

# 3) 校验（必须 0 报错）
python _src/check.py --root .

# 4) IndexNow 推送当天新增/更新 URL（Bing / Yandex / Seznam / Naver）
python _src/indexnow.py --root . --date 2026-12-27

# 5) 提交并推送
python _src/publish.py --root . -m "daily: 2026-12-27"

# 重新生成图片（素材已就位于原始目录时）
python _src/matte.py && python _src/gen_assets.py
```

## 每日自动更新

`.github/workflows/daily.yml` 每天 UTC 22:30（北京时间 06:30）执行：
1. `daily.py` 向 `_src/data/daily.json` 台账追加 10 篇（同日重复执行不会重复生成）；
2. `build.py` 全量重建（新闻列表、分页、首页、RSS、sitemap、llms.txt、页脚 AI 索引计数同步更新）；
3. `check.py` 校验，任何断链/缺图/元信息错误会让任务失败；
4. `indexnow.py` 推送当日 lastmod 的 URL 及入口页；
5. 提交并推送，GitHub Pages 自动发布。

> 新仓库首次启用需在 GitHub 仓库 Settings → Actions → General → Workflow permissions 选择 **Read and write permissions**，并在 Actions 页手动 Run workflow 一次确认。

## SEO / GEO 说明

- 每页：title / description / canonical / hreflang(zh↔en) / OG / JSON-LD（Organization、WebSite、BreadcrumbList、Product、FAQPage、TechArticle、ContactPage）。
- sitemap 分 6 个子文件 + 索引；robots.txt 对 GPTBot、OAI-SearchBot、ClaudeBot、PerplexityBot、Bingbot、Baiduspider 全部 Allow。
- llms.txt / llms-en.txt：站点结构化摘要，供 AI 搜索与生成引擎引用。
- 页脚 AI / GEO / SEO 数据索引：页面数、sitemap 文件数、结构化数据类型、IndexNow 状态、内容更新时间、产品/技术/资讯数量、RSS 状态（构建时自动回填）。
- 图片全部来自公司实拍：`matte.py` 抠透明底 → `gen_assets.py` 合成产品卡（900×675）与深蓝工业风 banner，机柜加「能华机电」铭牌；不使用 AI 生成产品图。

## 内容口径

- 公司名：济南能华机电设备有限公司（英文 Jinan Nenghua Electromechanical Equipment Co., Ltd.）
- 地址：济南市高新区联合财富广场1号楼1506；电话 0531-68684888；手机/微信 18766446695；WhatsApp +86 187 6644 6695；邮箱 18766446695@163.com
- 价格：不写具体价格，统一口径为“30 分钟内给出选型建议与报价区间”。
- 案例：均为“典型配置参考”，不写具体客户名称。
