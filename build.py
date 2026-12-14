#!/usr/bin/env python3
"""dev.wangjueju.cn 静态站构建脚本 — 设计语言照搬 wangjueju-pubentry。

数据单一事实来源: data/projects.yaml（公开安全子集）。
输出: 根目录 index.html（中文）、en/（英文镜像）、projects/{slug}/、llms.txt、sitemap.xml。
运行: python3 build.py
"""
import html
import json
import os
from datetime import date
from urllib.parse import quote

import yaml

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(ROOT, "data", "projects.yaml")
DOMAIN = "https://dev.wangjueju.cn"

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
        "> ls capability-layers/",
        "L1 silicon / INFRA / L2 models / L3 agents / L4 services",
        "> find ~/projects -name '*.done' | wc -l",
        "{} projects · 10 fields · zh/EN".format(n_projects),
    ] + TERMINAL_LINE_TAIL

I18N = {
    "zh": {
        "nav_arch": "五层架构",
        "nav_fields": "领域",
        "nav_preface": "总序",
        "nav_main_site": "主站",
        "home": "首页",
        "portal_title": "开发者档案",
        "portal_subtitle": "五层能力架构 × 领域 · {n} 个项目的完整工作档案",
        "fields_kicker": "01 · FIELDS · 十大领域",
        "fields_title": "领域总览",
        "fields_sub": "所有项目按十个领域归档，每个领域标签都链回项目卡片。",
        "arch_kicker": "02 · CAPABILITY STACK · 五层能力架构",
        "arch_title": "从芯片到服务的五层能力",
        "arch_sub": "L1 芯片 → INFRA 基础设施 → L2 模型 → L3 Agent → L4 服务——每层独立成节，层内项目玻璃卡列表。",
        "arch_quote": "理解先于改造：能力栈的每一层都为理解世界而建。Understanding is All You Need.",
        "sponsor_legend": "标注",
        "sponsor_legend2": "的项目欢迎资金 / 算力 / 合作支持——直接来信谈。",
        "status": "状态",
        "field": "领域",
        "layer": "层级",
        "sponsor_section_title": "SPONSOR · 赞助与合作",
        "sponsor_section_intro": "本项目寻求以下形态的支持：",
        "sponsor_cta": "来信洽谈",
        "highlights_title": "KEY FACTS · 关键事实",
        "tech_title": "TECH STACK · 技术栈",
        "links_title": "LINKS · 相关链接",
        "related_title": "RELATED · 同领域项目",
        "what_title": "ABOUT · 是什么",
        "footer_note": "本站由 data/projects.yaml 单一数据源经 build.py 生成 · 深蓝设计语言照搬 wangjueju-pubentry",
        "page_title_home": "wangjueju · 开发者档案",
        "terminal_title": "DEV PROFILE TERMINAL v1.0",
        "terminal_sysok": "SYS.OK",
        "terminal_prompt": "jueju@dev.wangjueju.cn:~$",
    },
    "en": {
        "nav_arch": "5-Layer Stack",
        "nav_fields": "Fields",
        "nav_preface": "Preface",
        "nav_main_site": "Main site",
        "home": "Home",
        "portal_title": "Developer Profile",
        "portal_subtitle": "Five-layer capability architecture × fields — the complete work archive of {n} projects",
        "fields_kicker": "01 · FIELDS",
        "fields_title": "Fields Overview",
        "fields_sub": "Every project is archived under one of ten fields.",
        "arch_kicker": "02 · CAPABILITY STACK · FIVE LAYERS",
        "arch_title": "From Silicon to Services",
        "arch_sub": "L1 Chip → INFRA → L2 Models → L3 Agents → L4 Services — each layer is a section with its projects in glass cards.",
        "arch_quote": "Understanding before transforming: every layer of the stack is built to understand the world.",
        "sponsor_legend": "Projects marked",
        "sponsor_legend2": "welcome funding / compute / partnership — get in touch.",
        "status": "Status",
        "field": "Field",
        "layer": "Layer",
        "sponsor_section_title": "SPONSOR · Sponsorship & Partnership",
        "sponsor_section_intro": "This project seeks support in the following forms:",
        "sponsor_cta": "Get in touch",
        "highlights_title": "KEY FACTS",
        "tech_title": "TECH STACK",
        "links_title": "LINKS",
        "related_title": "RELATED PROJECTS",
        "what_title": "ABOUT",
        "footer_note": "Generated from data/projects.yaml by build.py · design language after wangjueju-pubentry",
        "page_title_home": "wangjueju · Developer Profile",
        "terminal_title": "DEV PROFILE TERMINAL v1.0",
        "terminal_sysok": "SYS.OK",
        "terminal_prompt": "jueju@dev.wangjueju.cn:~$",
    },
}


def load_data():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def lang_suffix(lang):
    return "" if lang == "zh" else "_en"


def t(obj, key, lang):
    return obj.get(key + lang_suffix(lang)) or obj.get(key + "_zh") or ""


def page_path(lang, slug=None):
    if lang == "zh":
        return "/" if slug is None else "/projects/{}/".format(slug)
    return "/en/" if slug is None else "/en/projects/{}/".format(slug)


def lang_toggle_href(lang, slug):
    return page_path("en" if lang == "zh" else "zh", slug)


def render_page(lang, title, description, body, slug=None, canonical=None):
    site = DATA["site"]
    t_ = I18N[lang]
    canon = canonical or page_path(lang, slug)
    home = "/" if lang == "zh" else "/en/"
    lang_label = "EN" if lang == "zh" else "中"
    nav = (
        '<a class="nav-link" href="{home}#sec-arch">{arch}</a>'
        '<a class="nav-link" href="{home}#sec-fields">{fields}</a>'
        '<a class="nav-link" href="/preface.html">{preface}</a>'
        '<a class="nav-link" href="{main_site}">{main_site_label}</a>'
        '<a class="nav-link" href="{github}">GitHub</a>'
    ).format(
        home=home,
        arch=E(t_["nav_arch"]),
        fields=E(t_["nav_fields"]),
        preface=E(t_["nav_preface"]),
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
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/style.css">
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
<a href="/preface.html">{preface_label}</a> ·
<a href="{github}">GitHub</a>
</div>
<p class="footer-note">{footer_note}</p>
</footer>
<script src="/assets/script.js"></script>
</body>
</html>
""".format(
        lang=lang,
        title=E(title),
        description=E(description),
        canon_url=DOMAIN + canon,
        home=home,
        nav=nav,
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
    layers = DATA["layers"]
    projects = DATA["projects"]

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

    # ── Portal 主体 ──
    counts = {f["id"]: 0 for f in fields}
    for p in projects:
        counts[p["field"]] = counts.get(p["field"], 0) + 1
    chips = "".join(
        '<span class="field-chip">{name} <span class="chip-count">{n}</span></span>'.format(
            name=E(t(f, "name", lang)), n=counts[f["id"]]
        )
        for f in fields
        if counts.get(f["id"], 0) > 0
    )

    fields_section = """
<section id="portal">
<div class="portal-head reveal">
<h1>{title}</h1>
<p>{subtitle}</p>
</div>
<section class="section-panel grid-pattern reveal" id="sec-fields" style="--layer-color:#22d3ee;--panel-from:#0b1e30;--panel-to:#071322;">
<p class="section-kicker">{kicker}</p>
<h2 class="section-title">{fields_title}</h2>
<p class="section-sub">{fields_sub}</p>
<div class="field-chips">{chips}</div>
<p class="sponsor-legend">{legend} <span class="sponsor-badge">◈ {sponsor_label}</span> {legend2}</p>
</section>
""".format(
        title=E(t_["portal_title"]),
        subtitle=E(t_["portal_subtitle"]).format(n=len(projects)),
        kicker=E(t_["fields_kicker"]),
        fields_title=E(t_["fields_title"]),
        fields_sub=E(t_["fields_sub"]),
        chips=chips,
        legend=E(t_["sponsor_legend"]),
        sponsor_label=SPONSOR_LABEL[0 if lang == "zh" else 1],
        legend2=E(t_["sponsor_legend2"]),
    )

    # ── 五层架构 sections ──
    arch_head = """
<section class="section-panel reveal" id="sec-arch" style="--layer-color:#f2f6fb;--panel-from:#091a2e;--panel-to:#050e1a;">
<p class="section-kicker" style="color:#7dd3fc">{kicker}</p>
<h2 class="section-title">{title}</h2>
<p class="section-sub">{sub}</p>
<blockquote class="section-quote">{quote}</blockquote>
</section>
""".format(
        kicker=E(t_["arch_kicker"]),
        title=E(t_["arch_title"]),
        sub=E(t_["arch_sub"]),
        quote=E(t_["arch_quote"]),
    )

    sections = []
    for idx, layer in enumerate(layers, start=1):
        cards = []
        for p in projects:
            if p["layer"] != layer["id"]:
                continue
            cards.append(
                """
<a class="project-card reveal" href="{href}">
<div>
<div class="card-top"><span class="card-name">{name}</span>{sponsor}</div>
<p class="card-one-liner">{one_liner}</p>
</div>
<div class="card-meta">
<span class="field-tag">{field}</span>
{status}
</div>
</a>
""".format(
                    href=page_path(lang, p["id"]),
                    name=E(p["name"]),
                    sponsor=sponsor_badge(p, lang),
                    one_liner=E(t(p, "one_liner", lang)),
                    field=E(t(field_obj(p["field"]), "name", lang)),
                    status=status_meta(p, lang),
                )
            )
        sections.append(
            """
<section class="section-panel reveal" id="layer-{id}" style="--layer-color:{color};--panel-from:{pf};--panel-to:{pt};">
<p class="section-kicker">{kicker}</p>
<h2 class="section-title">{name}</h2>
<p class="section-sub">{role}</p>
<div class="card-grid">{cards}</div>
</section>
""".format(
                id=layer["id"],
                color=layer["color"],
                pf=layer.get("panel_from", "#0b1e30"),
                pt=layer.get("panel_to", "#071322"),
                kicker=E(
                    "0{} · CAPABILITY LAYER".format(idx)
                    if lang == "en"
                    else "0{} · 能力层".format(idx)
                ),
                name=E(t(layer, "name", lang)),
                role=E(t(layer, "role", lang)),
                cards="".join(cards),
            )
        )

    return (
        hero
        + '<main class="portal">' + fields_section + arch_head + "".join(sections) + "</main>"
    )


def render_project(p, lang):
    t_ = I18N[lang]
    site = DATA["site"]
    layer = layer_obj(p["layer"])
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

    body = """
<main class="portal">
<section class="project-hero" style="--layer-color:{layer_color}">
<p class="breadcrumb"><a href="{home}">{home_label}</a> › <a href="{home}#layer-{layer_id}">{layer_name}</a> › {name}</p>
<h1>{name}</h1>
<p class="project-one-liner">{one_liner}</p>
<div class="project-meta">
<span class="meta-item"><span class="meta-key">{field_key}</span>{field_name}</span>
<span class="meta-item"><span class="meta-key">{layer_key}</span><span class="layer-badge">{layer_name}</span></span>
<span class="meta-item"><span class="meta-key">{status_key}</span>{status_label}</span>
</div>
<div class="project-meta-badges">{sponsor_badge}</div>
</section>
{about}
{highlights}
{tech}
{links}
{sponsor}
{related}
</main>
""".format(
        layer_color=layer["color"],
        home=home,
        home_label=E(t_["home"]),
        layer_id=p["layer"],
        layer_name=E(t(layer, "name", lang)),
        name=E(p["name"]),
        one_liner=E(t(p, "one_liner", lang)),
        field_key=E(t_["field"]),
        field_name=E(t(field, "name", lang)),
        layer_key=E(t_["layer"]),
        status_key=E(t_["status"]),
        status_label=STATUS_LABELS[p["status"]][0 if lang == "zh" else 1],
        sponsor_badge=sponsor_badge(p, lang),
        about=about,
        highlights=highlights,
        tech=tech,
        links=links,
        sponsor=sponsor,
        related=related_html,
    )
    return body


def write_file(rel_path, content):
    path = os.path.join(ROOT, rel_path)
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
                    page_path(lang, p["id"]).lstrip("/") + "index.html",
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
                DOMAIN + "/#layer-" + l["id"], t(l, "name", "en"), t(l, "role", "en")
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

    written.append(
        write_file(
            "robots.txt",
            "User-agent: *\nAllow: /\nSitemap: {}/sitemap.xml\n".format(DOMAIN),
        )
    )
    written.append(write_file(".nojekyll", ""))

    print("OK: {} files written".format(len(written)))


if __name__ == "__main__":
    DATA = load_data()
    build()
