# -*- coding: utf-8 -*-
"""电解电源垂直站（dianjie.nhpwr.com）站点级配置。"""

DOMAIN = "https://dianjie.nhpwr.com"
SITE_START = "2026-12-26"

CO = dict(
    name="济南能华机电设备有限公司",
    short="能华机电",
    brand="能华电解电源",
    en="NENGHUA ELECTROLYSIS POWER",
    addr="济南市高新区联合财富广场1号楼1506",
    tel="0531-68684888",
    mobile="18766446695",
    whatsapp="+8618766446695",
    email="18766446695@163.com",
    hours="周一至周六 8:30–18:00",
    province="山东",
    city="济南",
)

# 产品分类（6 大类 16 个产品页）
PRODUCT_GROUPS = [
    ("技术路线", "按主电路拓扑划分：高频开关（IGBT/SiC）与晶闸管（可控硅）两条主线", [
        "high-frequency", "thyristor"]),
    ("大功率与柜体", "面向 1000A–100000A 的大电流整流、整柜集成与整流变压器等配套", [
        "high-current", "rectifier-cabinet", "accessories"]),
    ("制氢与新能源", "电解水制氢整流电源与防止停槽电极腐蚀的极化电源", [
        "hydrogen", "polarization"]),
    ("有色金属与化工", "电解铜箔、电解铜/锌/镍/锰等冶炼及氯碱离子膜电解", [
        "copper-foil", "nonferrous", "chlor-alkali"]),
    ("表面处理", "电镀、阳极氧化、电解抛光与脉冲/换向波形的专用电源", [
        "electroplating", "anodizing", "electropolishing", "pulse-reverse"]),
    ("水处理与科研", "电絮凝/电催化氧化电源与可编程实验室电解电源", [
        "water-treatment", "lab"]),
]

# 行业应用（12）
APPS = [
    dict(slug="hydrogen", key="A_H2", name="电解水制氢", img="app-hydrogen"),
    dict(slug="copper-foil", key="A_CU", name="电解铜箔", img="app-copper-foil"),
    dict(slug="nonferrous-metals", key="A_NF", name="有色金属电解冶炼", img="app-nonferrous-metals"),
    dict(slug="chlor-alkali", key="A_CA", name="氯碱化工", img="app-chlor-alkali"),
    dict(slug="electroplating", key="A_PL", name="电镀与PCB", img="app-electroplating"),
    dict(slug="anodizing", key="A_AN", name="阳极氧化", img="app-anodizing"),
    dict(slug="electropolishing", key="A_EP", name="电解抛光", img="app-electropolishing"),
    dict(slug="electrochemical-water-treatment", key="A_WT", name="电化学水处理", img="app-electrochemical-water-treatment"),
    dict(slug="disinfection-chlorine", key="A_DIS", name="消毒与制氯", img="app-disinfection-chlorine"),
    dict(slug="green-energy", key="A_GE", name="新能源与绿氢", img="app-green-energy"),
    dict(slug="lab-pilot", key="A_LAB", name="科研与中试", img="app-lab-pilot"),
    dict(slug="electrolysis-gas", key="A_GAS", name="电解气体", img="app-electrolysis-gas"),
]
APP_BY_SLUG = {a["slug"]: a for a in APPS}

# 技术文章分类
TECH_CATS = [
    ("principle", "原理科普", "电解电源工作原理、整流电路、恒流控制与保护"),
    ("selection", "选型计算", "功率/电流/电压计算、拓扑与冷却方式选择、容量余量"),
    ("index", "指标解读", "纹波、效率、功率因数、稳流精度、谐波等指标的含义与取值"),
    ("process", "工艺科普", "制氢、铜箔、氯碱、电镀、氧化、电抛等工艺对电源的要求"),
    ("fault", "故障维护", "过流、过热、烧管、异响等常见故障的排查与保养"),
    ("compare", "技术对比", "高频与可控硅、水冷与风冷、脉波数、改造方案对比"),
    ("standard", "标准认证", "标准规范、能效、谐波限值、防护等级与验收"),
    ("cost", "成本经济", "设备报价构成、电耗核算、节能收益与投资回收期"),
]
TECH_CAT_BY_DIR = {c[1]: c[0] for c in TECH_CATS}
TECH_CAT_BANNER = {
    "principle": "tech-principle", "selection": "tech-selection", "index": "tech-index",
    "process": "tech-process", "fault": "tech-fault", "compare": "tech-compare",
    "standard": "tech-standard", "cost": "tech-cost",
}

# 新闻资讯分类
NEWS_CATS = [
    ("industry", "行业资讯", "电解电源行业趋势、市场数据、政策标准与技术前沿"),
    ("daily", "每日技术资讯", "每天 10 篇电解电源选型、工艺与运维干货，持续更新"),
]

# 导航下拉（产品按大类的 6 个入口用前两个产品 + 更多）
NAV_PRODUCT_SUB = [
    ("/products/", "全部产品（16）"),
    ("/products/high-frequency/", "高频电解电源"),
    ("/products/thyristor/", "可控硅电解电源"),
    ("/products/high-current/", "大功率低压大电流电源"),
    ("/products/hydrogen/", "制氢电源"),
    ("/products/copper-foil/", "电解铜箔电源"),
    ("/products/chlor-alkali/", "氯碱电解电源"),
    ("/products/rectifier-cabinet/", "电解电源柜"),
    ("/selection/", "选型中心"),
    ("/products/accessories/", "配套与配件"),
]
NAV_APP_SUB = [
    ("/applications/", "全部应用（12）"),
    ("/applications/hydrogen/", "电解水制氢"),
    ("/applications/copper-foil/", "电解铜箔"),
    ("/applications/nonferrous-metals/", "有色金属冶炼"),
    ("/applications/chlor-alkali/", "氯碱化工"),
    ("/applications/electroplating/", "电镀与PCB"),
    ("/applications/anodizing/", "阳极氧化"),
    ("/applications/electrochemical-water-treatment/", "电化学水处理"),
    ("/applications/green-energy/", "新能源与绿氢"),
]
NAV_TECH_SUB = [("/tech/", "全部技术文章")] + [("/tech/cat/%s/" % s, n) for s, n, _ in TECH_CATS]
NAV_NEWS_SUB = [("/news/", "全部资讯"), ("/news/industry/", "行业资讯"), ("/news/daily/", "每日技术资讯")]