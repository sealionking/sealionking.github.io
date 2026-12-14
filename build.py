#!/usr/bin/env python3
"""dev 开发者档案站构建脚本 — 设计语言照搬 wangjueju-pubentry。

数据单一事实来源: data/projects.yaml + data/self-evals.yaml。
独立模式（默认）: 输出到本仓根目录，域名 dev.wangjueju.cn。
合并模式: python3 build.py --base /personhomepage --out <pubentry>/public/personhomepage
          --domain https://wangjueju.cn —— 生成进 wangjueju-pubentry 静态导出，
          经 Cloudflare Pages + edge-gateway Worker 以 /personhomepage/ 路径发布。
运行: python3 build.py [--base /path] [--out DIR] [--domain https://...]
"""
import argparse
import html
import json
import os
import shutil
from datetime import date
from urllib.parse import quote

import yaml

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(ROOT, "data", "projects.yaml")
SELF_EVALS_FILE = os.path.join(ROOT, "data", "self-evals.yaml")

BASE = ""        # 合并模式子路径前缀，如 /personhomepage
OUT_DIR = ROOT   # 输出目录
DOMAIN = "https://dev.wangjueju.cn"


def bx(path):
    """绝对路径加 base 前缀（合并模式用）。"""
    return BASE + path

E = html.escape

LANGS = ("zh", "en")

STATUS_LABELS = {
    "active": ("活跃", "Active"),
    "development": ("建设中", "In dev"),
    "maintained": ("维护中", "Maintained"),
    "archived": ("已归档", "Archived"),
}

SPONSOR_LABEL = ("寻求赞助", "Seeking sponsor")
KIND_LABELS = {
    "资金 funding": ("资金", "Funding"),
    "算力 compute": ("算力", "Compute"),
    "合作 collaboration": ("合作", "Partnership"),
}

GLOBE_SVG = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/>'
    '<path d="M2 12h20"/></svg>'
)

TERMINAL_LINE_TAIL = [
    "INITIALIZING PROFILE ...",
    "ACCESS GRANTED — dev.wangjueju.cn",
]


def make_terminal_lines(n_projects):
    return [
        "> whoami",
        "wangjueju — DiVo Gen²AI",
        "> cat mission.txt",
        "Understanding is All You Need.",
        "> ls ~/opus/",
        "understanding-is-all-you-need — 6 vols · KDP",
        "> ls capability-layers/",
        "L1 silicon / INFRA / L2 models / L3 agents / L4 services",
        "> find ~/projects -name '*.done' | wc -l",
        "{} projects · 11 fields · zh/EN".format(n_projects),
    ] + TERMINAL_LINE_TAIL


LAYER_SHORT = {
    "l1-chip": "L1",
    "infra": "INFRA",
    "l2-model": "L2",
    "l3-agent": "L3",
    "l4-service": "L4",
}

I18N = {
    "zh": {
        "nav_core": "丛书",
        "nav_projects": "项目全集",
        "nav_preface": "总序",
        "nav_main_site": "主站",
        "home": "首页",
        "portal_title": "开发者档案",
        "portal_subtitle": "原创思想丛书 × {n} 个项目 · 层级与领域均可作标签检索",
        "core_kicker": "01 · CORE PROJECT · 最核心项目",
        "core_title": "Understanding is All You Need",
        "core_sub": "六部原创思想丛书——团队最具原创性、脑力投入最重的核心项目",
        "core_quote": "「重要的是理解世界，而不是改造世界。」六部小册子覆盖经济与社会、意识、神经、政治哲学、生命本质、宇宙物理六个层面。人机共创作——人类作者负责核心理论框架、全书结构与逻辑链、关键判断与终审。六部全部已亚马逊 KDP 出版，F_damage 配有英 / 日 / 韩 / 法多语版。",
        "core_cta_archive": "丛书项目档案",
        "core_cta_read": "在线阅读",
        "fields_kicker": "02 · ALL PROJECTS · 项目全集",
        "fields_title": "按领域归档",
        "fields_sub": "全部项目平铺列出，层级（L1 / INFRA / L2 / L3 / L4）作为卡片角标；标签体系可持续扩展。",
        "sponsor_legend": "标注",
        "sponsor_legend2": "的项目欢迎资金 / 算力 / 合作支持——直接来信谈。",
        "status": "状态",
        "field": "领域",
        "layer": "层级",
        "tags": "标签",
        "sponsor_section_title": "SPONSOR · 赞助与合作",
        "sponsor_section_intro": "本项目寻求以下形态的支持：",
        "sponsor_cta": "来信洽谈",
        "highlights_title": "KEY FACTS · 关键事实",
        "self_eval_title": "SELF-REVIEW · 我的自评",
        "tech_title": "TECH STACK · 技术栈",
        "links_title": "LINKS · 相关链接",
        "related_title": "RELATED · 同领域项目",
        "what_title": "ABOUT · 是什么",
        "footer_note": "本站由 data/projects.yaml 单一数据源经 build.py 生成 · 深蓝设计语言照搬 wangjueju-pubentry",
        "page_title_home": "wangjueju · 开发者档案",
        "terminal_title": "DEV PROFILE TERMINAL v1.0",
        "terminal_sysok": "SYS.OK",
        "terminal_prompt": "jueju@dev.wangjueju.cn:~$",
        "book_read": "阅读",
    },
    "en": {
        "nav_core": "Hexalogy",
        "nav_projects": "All Projects",
        "nav_preface": "Preface",
        "nav_main_site": "Main site",
        "home": "Home",
        "portal_title": "Developer Profile",
        "portal_subtitle": "Original treatises × {n} projects — layers and fields both work as tags",
        "core_kicker": "01 · CORE PROJECT",
        "core_title": "Understanding is All You Need",
        "core_sub": "Six original treatises — the team's most original and intellectually invested core project",
        "core_quote": "\"What matters is understanding the world, not transforming it.\" Six booklets span economy & society, consciousness, neurology, political philosophy, the physics of life, and cosmology. Human-AI co-creation — the human author owns the core theoretical framework, book structure, logical chains, key judgments, and final review. All six volumes are published on Amazon KDP; F_damage ships in EN / JA / KR / FR.",
        "core_cta_archive": "Project archive",
        "core_cta_read": "Read online",
        "fields_kicker": "02 · ALL PROJECTS",
        "fields_title": "By Field",
        "fields_sub": "Every project laid out flat; the capability layer (L1 / INFRA / L2 / L3 / L4) rides as a corner tag — the tag system is built to grow.",
        "sponsor_legend": "Projects marked",
        "sponsor_legend2": "welcome funding / compute / partnership — get in touch.",
        "status": "Status",
        "field": "Field",
        "layer": "Layer",
        "tags": "Tags",
        "sponsor_section_title": "SPONSOR · Sponsorship & Partnership",
        "sponsor_section_intro": "This project seeks support in the following forms:",
        "sponsor_cta": "Get in touch",
        "highlights_title": "KEY FACTS",
        "self_eval_title": "SELF-REVIEW",
        "tech_title": "TECH STACK",
        "links_title": "LINKS",
        "related_title": "RELATED PROJECTS",
        "what_title": "ABOUT",
        "footer_note": "Generated from data/projects.yaml by build.py · design language after wangjueju-pubentry",
        "page_title_home": "wangjueju · Developer Profile",
        "terminal_title": "DEV PROFILE TERMINAL v1.0",
        "terminal_sysok": "SYS.OK",
        "terminal_prompt": "jueju@dev.wangjueju.cn:~$",
        "book_read": "Read",
    },
}


def load_data():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    with open(SELF_EVALS_FILE, "r", encoding="utf-8") as f:
        data["self_evals"] = yaml.safe_load(f).get("self_evals", {})
    return data


def lang_suffix(lang):
    return "" if lang == "zh" else "_en"


def t(obj, key, lang):
    return obj.get(key + lang_suffix(lang)) or obj.get(key + "_zh") or ""


def page_path(lang, slug=None):
    if lang == "zh":
        p = "/" if slug is None else "/projects/{}/".format(slug)
    else:
        p = "/en/" if slug is None else "/en/projects/{}/".format(slug)
    return bx(p)


def lang_toggle_href(lang, slug):
    return page_path("en" if lang == "zh" else "zh", slug)


def rel_out_path(lang, slug=None):
    """输出文件的相对路径（去掉 base 前缀，因为 OUT_DIR 已含 base 位置）。"""
    p = page_path(lang, slug)
    if BASE and p.startswith(BASE):
        p = p[len(BASE):]
    return p


def render_page(lang, title, description, body, slug=None, canonical=None):
    site = DATA["site"]
    t_ = I18N[lang]
    canon = canonical or page_path(lang, slug)
    home = "/" if lang == "zh" else "/en/"
    lang_label = "EN" if lang == "zh" else "中"
    nav = (
        '<a class="nav-link" href="{home}#sec-core">{core}</a>'
        '<a class="nav-link" href="{home}#sec-fields">{projects}</a>'
        '<a class="nav-link" href="{preface}">{preface_label}</a>'        '<a class="nav-link" href="{main_site}">{main_site_label}</a>'
        '<a class="nav-link" href="{github}">GitHub</a>'
    ).format(
        home=home,
        core=E(t_["nav_core"]),
        projects=E(t_["nav_projects"]),
        preface=bx("/preface/"),
        preface_label=E(t_["nav_preface"]),
        main_site=site["main_site"],
        main_site_label=E(t_["nav_main_site"]),
        github=site["github"],
    )
    return """<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#1b2a46">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{canon_url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:type" content="website">
<link rel="icon" href="{favicon}" type="image/svg+xml">
<link rel="stylesheet" href="{stylesheet}">
</head>
<body class="noise">
<header class="site-header">
<div class="header-inner">
<a class="brand" href="{home}">
<span class="brand-name">wangjueju·dev</span>
<span class="brand-sub">DEV.WANGJUEJU.CN</span>
</a>
<nav class="site-nav">{nav}</nav>
<div class="header-lang-slot">
<a class="nav-lang" href="{toggle}" lang="{toggle_lang}">{globe}<span>{lang_label}</span></a>
</div>
</div>
</header>
{body}
<footer class="site-footer">
<div class="footer-links">
© {year} wangjueju · DiVo Gen²AI — Understanding is All You Need ·
<a href="https://wangjueju.cn">wangjueju.cn</a> ·
<a href="{preface_path}">{preface_label}</a> ·
<a href="{github}">GitHub</a>
</div>
<p class="footer-note">{footer_note}</p>
</footer>
<script src="{script}"></script>
</body>
</html>
""".format(
        lang=lang,
        title=E(title),
        description=E(description),
        canon_url=DOMAIN + canon,
        home=home,
        nav=nav,
        favicon=bx("/assets/favicon.svg"),
        stylesheet=bx("/assets/style.css"),
        script=bx("/assets/script.js"),
        preface_path=bx("/preface/"),
        toggle=lang_toggle_href(lang, slug),
        toggle_lang="en" if lang == "zh" else "zh",
        globe=GLOBE_SVG,
        lang_label=lang_label,
        year=date.today().year,
        preface_label=E(t_["nav_preface"]),
        github=site["github"],
        footer_note=E(t_["footer_note"]),
        body=body,
    )


def status_meta(p, lang):
    label = STATUS_LABELS[p["status"]][0 if lang == "zh" else 1]
    return '<span class="status st-{}">● {}</span>'.format(p["status"], label)


def sponsor_badge(p, lang):
    if p.get("sponsor") != "open":
        return ""
    label = SPONSOR_LABEL[0 if lang == "zh" else 1]
    return '<span class="sponsor-badge" title="{}">◈ {}</span>'.format(
        E(p.get("sponsor_note_" + lang, "")), label
    )


def field_obj(field_id):
    for f in DATA["fields"]:
        if f["id"] == field_id:
            return f
    return {"name_zh": field_id, "name_en": field_id}


def layer_obj(layer_id):
    for l in DATA["layers"]:
        if l["id"] == layer_id:
            return l
    return {"name_zh": layer_id, "name_en": layer_id, "color": "#22d3ee"}


def render_home(lang):
    t_ = I18N[lang]
    site = DATA["site"]
    fields = DATA["fields"]
    projects = DATA["projects"]
    books = DATA.get("books", [])

    # ── Hero：黑底 Matrix 终端（照搬 founder-hero） ──
    hero = """
<section class="hero">
<div class="hero-bg"></div>
<canvas class="hero-matrix"></canvas>
<div class="hero-center">
<div class="terminal-wrap">
<div class="terminal">
<div class="terminal-scan"></div>
<div class="terminal-bar">
<div class="t-dot r"></div><div class="t-dot y"></div><div class="t-dot g"></div>
<span class="terminal-title">{terminal_title}</span>
</div>
<div class="terminal-body"></div>
<div class="terminal-foot"><span>{sysok}</span><span>{prompt}</span></div>
<div class="hero-follow">
<span>FOLLOW THE WHITE RABBIT ↓</span>
<button type="button" class="follow-arrow" aria-label="scroll to portal">
<svg width="40" height="40" viewBox="0 0 56 56" fill="none">
<circle cx="28" cy="28" r="26" fill="rgba(0,255,65,0.08)" stroke="rgba(0,255,65,0.5)" stroke-width="2"/>
<path d="M18 24 L28 36 L38 24" stroke="#00ff96" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
</button>
</div>
</div>
</div>
</div>
<div class="hero-fade"></div>
<script type="application/json" id="terminal-data">{terminal_json}</script>
</section>
""".format(
        terminal_title=E(t_["terminal_title"]),
        sysok=E(t_["terminal_sysok"]),
        prompt=E(t_["terminal_prompt"]),
        terminal_json=json.dumps(make_terminal_lines(len(projects)), ensure_ascii=False),
    )

    # ── 01 核心重点：Understanding is All You Need 六部丛书 ──
    read_url = site.get("main_site", "https://wangjueju.cn") + "/understandingisallyouneed"
    book_cards = []
    for b in books:
        book_cards.append(
            """
<a class="book-card reveal" href="{read_url}" rel="noopener">
<div class="book-top">
<span class="book-vol">{vol}</span>
<span class="book-cip">{cip}</span>
</div>
<h3 class="book-title">{title}</h3>
<p class="book-desc">{desc}</p>
<div class="book-foot">
<span class="book-status">● {status}</span>
<span class="book-read">{read} ↗</span>
</div>
</a>
""".format(
                read_url=read_url,
                vol=E(t(b, "vol", lang)),
                cip=E(b["cip"]),
                title=E(t(b, "title", lang)),
                desc=E(t(b, "desc", lang)),
                status=E(t(b, "status", lang)),
                read=E(t_["book_read"]),
            )
        )
    core_section = """
<section class="section-panel reveal" id="sec-core" style="--layer-color:#7dd3fc;--panel-from:#091a2e;--panel-to:#050e1a;">
<p class="section-kicker">{kicker}</p>
<h2 class="section-title">{title}</h2>
<p class="section-sub">{sub}</p>
<blockquote class="section-quote">{quote}</blockquote>
<div class="book-grid">{books}</div>
<div class="section-cta">
<a class="cta-button" href="{archive}">{cta_archive} →</a>
<a class="cta-button ghost" href="{read_url}" rel="noopener">{cta_read} ↗</a>
</div>
</section>
""".format(
        kicker=E(t_["core_kicker"]),
        title=E(t_["core_title"]),
        sub=E(t_["core_sub"]),
        quote=E(t_["core_quote"]),
        books="".join(book_cards),
        archive=page_path(lang, "understanding-hexalogy"),
        cta_archive=E(t_["core_cta_archive"]),
        cta_read=E(t_["core_cta_read"]),
        read_url=read_url,
    )

    # ── 02 项目全集：按领域平铺，层级做角标 ──
    counts = {f["id"]: 0 for f in fields}
    for p in projects:
        counts[p["field"]] = counts.get(p["field"], 0) + 1
    chips = "".join(
        '<a class="field-chip" href="#field-{fid}">{name} <span class="chip-count">{n}</span></a>'.format(
            fid=f["id"], name=E(t(f, "name", lang)), n=counts[f["id"]]
        )
        for f in fields
        if counts.get(f["id"], 0) > 0
    )
    fields_overview = """
<section class="section-panel grid-pattern reveal" id="sec-fields" style="--layer-color:#22d3ee;--panel-from:#0b1e30;--panel-to:#071322;">
<p class="section-kicker">{kicker}</p>
<h2 class="section-title">{title}</h2>
<p class="section-sub">{sub}</p>
<div class="field-chips">{chips}</div>
<p class="sponsor-legend">{legend} <span class="sponsor-badge">◈ {sponsor_label}</span> {legend2}</p>
</section>
""".format(
        kicker=E(t_["fields_kicker"]),
        title=E(t_["fields_title"]),
        sub=E(t_["fields_sub"]),
        chips=chips,
        legend=E(t_["sponsor_legend"]),
        sponsor_label=SPONSOR_LABEL[0 if lang == "zh" else 1],
        legend2=E(t_["sponsor_legend2"]),
    )

    # ── 领域组：标题 + 卡片平铺（层级角标） ──
    groups = []
    for f in fields:
        items = [p for p in projects if p["field"] == f["id"]]
        if not items:
            continue
        cards = []
        for p in items:
            lid = p.get("layer") or ""
            lobj = layer_obj(lid) if lid else None
            layer_tag = (
                '<span class="layer-tag" title="{}">{}</span>'.format(
                    E(t(lobj, "name", lang)), LAYER_SHORT.get(lid, lid.upper())
                )
                if lobj
                else ""
            )
            cards.append(
                """
<a class="project-card reveal" style="--layer-color:{lc}" href="{href}">
<div>
<div class="card-top"><span class="card-name">{name}</span>{layer_tag}</div>
<p class="card-one-liner">{one_liner}</p>
</div>
<div class="card-meta">
<span class="field-tag">{field}</span>
{status}
{sponsor}
</div>
</a>
""".format(
                    lc=(lobj or {}).get("color", "#22d3ee"),
                    href=page_path(lang, p["id"]),
                    name=E(p["name"]),
                    layer_tag=layer_tag,
                    one_liner=E(t(p, "one_liner", lang)),
                    field=E(t(f, "name", lang)),
                    status=status_meta(p, lang),
                    sponsor=sponsor_badge(p, lang),
                )
            )
        groups.append(
            """
<section class="field-group" id="field-{fid}">
<h2 class="field-heading">{name} <span class="field-count">{n}</span></h2>
<div class="card-grid">{cards}</div>
</section>
""".format(
                fid=f["id"],
                name=E(t(f, "name", lang)),
                n=len(items),
                cards="".join(cards),
            )
        )

    return (
        hero
        + '<main class="portal">'
        + '<div class="portal-head reveal"><h1>'
        + E(t_["portal_title"])
        + "</h1><p>"
        + E(t_["portal_subtitle"]).format(n=len(projects))
        + "</p></div>"
        + core_section
        + fields_overview
        + "".join(groups)
        + "</main>"
    )


def render_project(p, lang):
    t_ = I18N[lang]
    site = DATA["site"]
    lid = p.get("layer") or ""
    layer = layer_obj(lid) if lid else None
    layer_color = layer["color"] if layer else "#22d3ee"
    field = field_obj(p["field"])
    home = "/" if lang == "zh" else "/en/"

    desc_key = "description" + lang_suffix(lang)
    paragraphs = "".join(
        "<p>{}</p>".format(E(para.strip()))
        for para in (p.get(desc_key) or "").split("\n")
        if para.strip()
    )

    about = (
        '<section class="project-block project-desc reveal"><div class="block-kicker">{}</div>{}</section>'.format(
            E(t_["what_title"]), paragraphs
        )
    )

    # 我的自评 — data/self-evals.yaml，第一人称
    self_eval_html = ""
    se_text = (DATA.get("self_evals", {}).get(p["id"]) or {}).get(lang, "")
    if se_text:
        se_paras = "".join(
            "<p>{}</p>".format(E(para.strip()))
            for para in se_text.split("\n")
            if para.strip()
        )
        self_eval_html = (
            '<section class="project-block reveal"><div class="block-kicker">{}</div>'
            '<blockquote class="self-eval">{}</blockquote></section>'.format(
                E(t_["self_eval_title"]), se_paras
            )
        )

    highlights = ""
    if p.get("highlights"):
        items = "".join(
            "<li>{}</li>".format(E(h.get(lang) or h.get("zh") or h.get("en") or ""))
            for h in p["highlights"]
        )
        highlights = (
            '<section class="project-block reveal"><div class="block-kicker">{}</div>'
            '<ul class="highlights">{}</ul></section>'.format(
                E(t_["highlights_title"]), items
            )
        )

    tech = ""
    if p.get("tech_stack"):
        chips = "".join(
            '<span class="tech-chip">{}</span>'.format(E(x)) for x in p["tech_stack"]
        )
        tech = (
            '<section class="project-block reveal"><div class="block-kicker">{}</div>'
            '<div class="tech-chips">{}</div></section>'.format(
                E(t_["tech_title"]), chips
            )
        )

    links = ""
    if p.get("links"):
        items = "".join(
            '<li><a href="{}" rel="noopener">{} ↗</a></li>'.format(E(l["url"]), E(l["label"]))
            for l in p["links"]
        )
        links = (
            '<section class="project-block reveal"><div class="block-kicker">{}</div>'
            '<ul class="link-list">{}</ul></section>'.format(
                E(t_["links_title"]), items
            )
        )

    sponsor = ""
    if p.get("sponsor") == "open":
        kinds = " · ".join(
            KIND_LABELS.get(k, (k, k))[0 if lang == "zh" else 1]
            for k in p.get("sponsor_kinds", [])
        )
        note = E(p.get("sponsor_note" + lang_suffix(lang), ""))
        subject = quote("Sponsor: " + p["name"])
        sponsor = """
<section class="sponsor-block reveal">
<div class="block-kicker">{title}</div>
<p>{intro}</p>
<p class="sponsor-kinds">◈ {kinds}</p>
<p>{note}</p>
<p><a class="sponsor-cta" href="mailto:{email}?subject={subject}">{cta} → {email}</a></p>
</section>
""".format(
            title=E(t_["sponsor_section_title"]),
            intro=E(t_["sponsor_section_intro"]),
            kinds=kinds,
            note=note,
            email=site["email"],
            subject=subject,
            cta=E(t_["sponsor_cta"]),
        )

    related = [q for q in DATA["projects"] if q["field"] == p["field"] and q["id"] != p["id"]][:6]
    related_html = ""
    if related:
        items = "".join(
            '<a class="related-item" href="{}">{}</a>'.format(
                page_path(lang, q["id"]), E(q["name"])
            )
            for q in related
        )
        related_html = (
            '<section class="project-block reveal"><div class="block-kicker">{}</div>'
            '<div class="related-list">{}</div></section>'.format(
                E(t_["related_title"]), items
            )
        )

    # 层级可选（纯写作项目无层级）；tags 持续可扩展
    if layer:
        crumb_layer = ' › <a href="{home}#field-{fid}">{lname}</a>'.format(
            home=home, fid=p["field"], lname=E(t(layer, "name", lang))
        )
        meta_layer = (
            '<span class="meta-item"><span class="meta-key">{key}</span>'
            '<span class="layer-badge">{short}</span></span>'
        ).format(key=E(t_["layer"]), short=LAYER_SHORT.get(lid, lid.upper()))
    else:
        crumb_layer = ""
        meta_layer = ""

    tags_html = ""
    if p.get("tags"):
        chips = "".join(
            '<span class="tag-chip"># {}</span>'.format(E(x)) for x in p["tags"]
        )
        tags_html = (
            '<section class="project-block reveal"><div class="block-kicker">{}</div>'
            '<div class="tag-chips">{}</div></section>'.format(
                E(t_["tags"]), chips
            )
        )

    body = """
<main class="portal">
<section class="project-hero" style="--layer-color:{layer_color}">
<p class="breadcrumb"><a href="{home}">{home_label}</a> › <a href="{home}#field-{fid}">{fname}</a>{crumb_layer} › {name}</p>
<h1>{name}</h1>
<p class="project-one-liner">{one_liner}</p>
<div class="project-meta">
<span class="meta-item"><span class="meta-key">{field_key}</span>{field_name}</span>
{meta_layer}
<span class="meta-item"><span class="meta-key">{status_key}</span>{status_label}</span>
</div>
<div class="project-meta-badges">{sponsor_badge}</div>
</section>
{about}
{self_eval}
{tags_block}
{highlights}
{tech}
{links}
{sponsor}
{related}
</main>
""".format(
        layer_color=layer_color,
        home=home,
        home_label=E(t_["home"]),
        fid=p["field"],
        fname=E(t(field, "name", lang)),
        crumb_layer=crumb_layer,
        name=E(p["name"]),
        one_liner=E(t(p, "one_liner", lang)),
        field_key=E(t_["field"]),
        field_name=E(t(field, "name", lang)),
        meta_layer=meta_layer,
        status_key=E(t_["status"]),
        status_label=STATUS_LABELS[p["status"]][0 if lang == "zh" else 1],
        sponsor_badge=sponsor_badge(p, lang),
        about=about,
        self_eval=self_eval_html,
        tags_block=tags_html,
        highlights=highlights,
        tech=tech,
        links=links,
        sponsor=sponsor,
        related=related_html,
    )
    return body


def write_file(rel_path, content):
    path = os.path.join(OUT_DIR, rel_path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return rel_path


def build():
    written = []
    for lang in LANGS:
        t_ = I18N[lang]
        written.append(
            write_file(
                "index.html" if lang == "zh" else "en/index.html",
                render_page(
                    lang,
                    t_["page_title_home"],
                    "DiVo Gen²AI — Understanding is All You Need. Five-layer capability architecture: L1 Chip → INFRA → L2 Models → L3 Agents → L4 Services.",
                    render_home(lang),
                ),
            )
        )
        for p in DATA["projects"]:
            written.append(
                write_file(
                    rel_out_path(lang, p["id"]).lstrip("/") + "index.html",
                    render_page(
                        lang,
                        "{} · wangjueju".format(p["name"]),
                        t(p, "one_liner", lang),
                        render_project(p, lang),
                        slug=p["id"],
                    ),
                )
            )

    # llms.txt — AI 可发现性
    lines = [
        "# wangjueju · Developer Profile (DiVo Gen²AI)",
        "",
        "> Understanding is All You Need. Five-layer capability architecture: L1 Chip → INFRA → L2 Models → L3 Agents → L4 Services.",
        "",
        "## Layers",
    ]
    for l in DATA["layers"]:
        lines.append(
            "- [{}] {}: {}".format(
                DOMAIN + bx("/#layer-" + l["id"]), t(l, "name", "en"), t(l, "role", "en")
            )
        )
    lines.append("")
    lines.append("## Projects")
    for p in DATA["projects"]:
        entry = "- [{}] {}: {}".format(
            DOMAIN + page_path("en", p["id"]), p["name"], t(p, "one_liner", "en")
        )
        if p.get("sponsor") == "open":
            entry += " [SEEKING SPONSOR]"
        lines.append(entry)
    lines.append("")
    lines.append("## Contact")
    lines.append("- Email: {}".format(DATA["site"]["email"]))
    lines.append("- GitHub: {}".format(DATA["site"]["github"]))
    lines.append("- Main site: {}".format(DATA["site"]["main_site"]))
    written.append(write_file("llms.txt", "\n".join(lines) + "\n"))

    # sitemap.xml
    urls = []
    for lang in LANGS:
        urls.append(DOMAIN + page_path(lang))
        for p in DATA["projects"]:
            urls.append(DOMAIN + page_path(lang, p["id"]))
    today = date.today().isoformat()
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(
            "<url><loc>{}</loc><lastmod>{}</lastmod></url>\n".format(u, today)
            for u in urls
        )
        + "</urlset>\n"
    )
    written.append(write_file("sitemap.xml", sitemap))

    # 站点根文件（robots / .nojekyll）只在独立模式输出；合并模式下域名归 pubentry 管
    if not BASE:
        written.append(
            write_file(
                "robots.txt",
                "User-agent: *\nAllow: /\nSitemap: {}/sitemap.xml\n".format(DOMAIN),
            )
        )
        written.append(write_file(".nojekyll", ""))

    # 静态资源 + 总序页复制到输出目录
    src_assets = os.path.join(ROOT, "assets")
    dst_assets = os.path.join(OUT_DIR, "assets")
    if os.path.abspath(src_assets) != os.path.abspath(dst_assets):
        if os.path.isdir(dst_assets):
            shutil.rmtree(dst_assets)
        shutil.copytree(src_assets, dst_assets)

    src_preface = os.path.join(ROOT, "preface.html")
    if os.path.isfile(src_preface):
        preface = open(src_preface, encoding="utf-8").read()
        # 合并模式下站内绝对链接补 base 前缀
        preface = preface.replace('href="/"', 'href="{}"'.format(bx("/")))
        # 目录式 URL（preface/index.html）——规避 Worker 补斜杠与 Pages clean-URL 的 308 循环
        os.makedirs(os.path.join(OUT_DIR, "preface"), exist_ok=True)
        with open(os.path.join(OUT_DIR, "preface", "index.html"), "w", encoding="utf-8") as f:
            f.write(preface)
        written.append("preface/index.html")

    print("OK: {} files written -> {}".format(len(written), OUT_DIR))
    print("base={} domain={}".format(BASE or "(root)", DOMAIN))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="dev 开发者档案站构建")
    ap.add_argument("--base", default="", help="合并模式子路径前缀，如 /personhomepage")
    ap.add_argument("--out", default=ROOT, help="输出目录（默认本仓根目录）")
    ap.add_argument("--domain", default="https://dev.wangjueju.cn", help="canonical 域名")
    args = ap.parse_args()

    BASE = args.base.rstrip("/")
    OUT_DIR = os.path.abspath(args.out)
    DOMAIN = args.domain.rstrip("/")

    DATA = load_data()
    build()
