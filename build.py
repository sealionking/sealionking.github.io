#!/usr/bin/env python3
"""dev.wangjueju.cn 静态站构建脚本。

数据单一事实来源: data/projects.yaml（公开安全子集）。
输出: 根目录 index.html（中文）、en/（英文镜像）、projects/{slug}/、llms.txt、sitemap.xml。
运行: python3 build.py
"""
import html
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
    "development": ("建设中", "In development"),
    "maintained": ("维护中", "Maintained"),
    "archived": ("已归档", "Archived"),
}

SPONSOR_LABEL = ("寻求赞助", "Seeking sponsor")
KIND_LABELS = {
    "资金 funding": ("资金", "Funding"),
    "算力 compute": ("算力", "Compute"),
    "合作 collaboration": ("合作", "Partnership"),
}

I18N = {
    "zh": {
        "tagline": "开发者档案 · DiVo Gen²AI",
        "fields_title": "领域",
        "layers_title": "五层能力架构",
        "sponsor_legend": "标注〔寻求赞助〕的项目，欢迎资金、算力或合作形态的支持——直接来信谈。",
        "status": "状态",
        "field": "领域",
        "layer": "层级",
        "sponsor_section_title": "赞助与合作",
        "sponsor_section_intro": "本项目寻求以下形态的支持：",
        "sponsor_cta": "来信洽谈",
        "highlights_title": "关键事实",
        "tech_title": "技术栈",
        "links_title": "相关链接",
        "related_title": "同领域项目",
        "home": "首页",
        "preface": "总序",
        "main_site": "主站",
        "footer_note": "本站由 data/projects.yaml 单一数据源经 build.py 生成。",
        "page_title_home": "wangjueju · 开发者档案",
        "what": "是什么",
    },
    "en": {
        "tagline": "Developer Profile · DiVo Gen²AI",
        "fields_title": "Fields",
        "layers_title": "Five-Layer Capability Architecture",
        "sponsor_legend": "Projects marked \"Seeking sponsor\" welcome funding, compute, or partnership — get in touch.",
        "status": "Status",
        "field": "Field",
        "layer": "Layer",
        "sponsor_section_title": "Sponsor & Partnership",
        "sponsor_section_intro": "This project seeks support in the following forms:",
        "sponsor_cta": "Get in touch",
        "highlights_title": "Key facts",
        "tech_title": "Tech stack",
        "links_title": "Links",
        "related_title": "Related projects",
        "home": "Home",
        "preface": "Preface",
        "main_site": "Main site",
        "footer_note": "Generated from data/projects.yaml by build.py.",
        "page_title_home": "wangjueju · Developer Profile",
        "what": "What",
    },
}


def load_data():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def lang_suffix(lang):
    return "" if lang == "zh" else "_en"


def t(obj, key, lang):
    """取双语字段：zh 用 key_zh，en 用 key_en。"""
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
    lang_label = "English" if lang == "zh" else "中文"
    nav = (
        '<a class="nav-link" href="{}">{}</a>'
        '<a class="nav-link" href="/preface.html">{}</a>'
        '<a class="nav-link" href="{}">{}</a>'
        '<a class="nav-link" href="{}">GitHub</a>'
        '<a class="nav-lang" href="{}" lang="{}">{}</a>'
    ).format(
        "/" if lang == "zh" else "/en/",
        t_["home"],
        t_["preface"],
        site["main_site"],
        t_["main_site"],
        site["github"],
        lang_toggle_href(lang, slug),
        "en" if lang == "zh" else "zh",
        lang_label,
    )
    return """<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{canon_url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:type" content="website">
<link rel="stylesheet" href="/assets/style.css">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
</head>
<body>
<header class="site-header">
<div class="container header-inner">
<a class="brand" href="{home}">wangjueju<span class="brand-dot">·</span>dev</a>
<nav class="site-nav">{nav}</nav>
</div>
</header>
<main class="container">
{body}
</main>
<footer class="site-footer">
<div class="container">
<p>© {year} wangjueju · DiVo Gen²AI — Understanding is All You Need</p>
<p class="footer-note">{footer_note}</p>
</div>
</footer>
</body>
</html>
""".format(
        lang=lang,
        title=E(title),
        description=E(description),
        canon_url=DOMAIN + canon,
        nav=nav,
        home="/" if lang == "zh" else "/en/",
        year=date.today().year,
        footer_note=t_["footer_note"],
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


def field_label(field_id):
    for f in DATA["fields"]:
        if f["id"] == field_id:
            return f
    return {"name_zh": field_id, "name_en": field_id}


def layer_obj(layer_id):
    for l in DATA["layers"]:
        if l["id"] == layer_id:
            return l
    return {"name_zh": layer_id, "name_en": layer_id, "color": "#333333"}


def render_home(lang):
    t_ = I18N[lang]
    site = DATA["site"]
    fields = DATA["fields"]
    layers = DATA["layers"]
    projects = DATA["projects"]

    # 领域总览（含项目计数）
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

    hero = """
<section class="hero">
<h1>{name}</h1>
<p class="hero-tagline">{tagline}</p>
<p class="hero-motto">{motto}</p>
<p class="hero-brand">{brand}</p>
<p class="hero-links">
<a href="mailto:{email}">{email}</a>
<a href="{github}">GitHub</a>
<a href="{main_site}">wangjueju.cn</a>
</p>
</section>
""".format(
        name="wangjueju",
        tagline=E(t_["tagline"]),
        motto=E(t(site, "motto", lang)),
        brand=E(t(site, "brand", lang)),
        email=site["email"],
        github=site["github"],
        main_site=site["main_site"],
    )

    fields_section = """
<section class="fields">
<h2>{title}</h2>
<div class="field-chips">{chips}</div>
<p class="sponsor-legend">{legend}</p>
</section>
""".format(
        title=E(t_["fields_title"]), chips=chips, legend=E(t_["sponsor_legend"])
    )

    # 五层能力架构
    sections = []
    for layer in layers:
        cards = []
        for p in projects:
            if p["layer"] != layer["id"]:
                continue
            cards.append(
                """
<a class="project-card" href="{href}">
<div class="card-head"><span class="card-name">{name}</span>{sponsor}</div>
<p class="card-one-liner">{one_liner}</p>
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
                    field=E(t(field_label(p["field"]), "name", lang)),
                    status=status_meta(p, lang),
                )
            )
        sections.append(
            """
<section class="layer-section" id="layer-{id}" style="--layer-color:{color}">
<h2 class="layer-title">{name}</h2>
<p class="layer-role">{role}</p>
<div class="card-grid">{cards}</div>
</section>
""".format(
                id=layer["id"],
                color=layer["color"],
                name=E(t(layer, "name", lang)),
                role=E(t(layer, "role", lang)),
                cards="".join(cards),
            )
        )

    body = """
<div class="page-title-row"><h2 class="page-section-title">{title}</h2></div>
{sections}
""".format(
        title=E(t_["layers_title"]), sections="".join(sections)
    )

    return hero + fields_section + body


def render_project(p, lang):
    t_ = I18N[lang]
    site = DATA["site"]
    layer = layer_obj(p["layer"])
    field = field_label(p["field"])

    desc_key = "description" + lang_suffix(lang)
    paragraphs = "".join(
        "<p>{}</p>".format(E(para.strip()))
        for para in (p.get(desc_key) or "").split("\n")
        if para.strip()
    )

    # highlights
    highlights = ""
    if p.get("highlights"):
        items = "".join(
            "<li>{}</li>".format(E(h.get(lang) or h.get("zh") or h.get("en") or ""))
            for h in p["highlights"]
        )
        highlights = (
            '<section class="project-block"><h3>{}</h3><ul class="highlights">{}</ul></section>'.format(
                E(t_["highlights_title"]), items
            )
        )

    tech = ""
    if p.get("tech_stack"):
        chips = "".join(
            '<span class="tech-chip">{}</span>'.format(E(x)) for x in p["tech_stack"]
        )
        tech = '<section class="project-block"><h3>{}</h3><div class="tech-chips">{}</div></section>'.format(
            E(t_["tech_title"]), chips
        )

    links = ""
    if p.get("links"):
        items = "".join(
            '<li><a href="{}">{}</a></li>'.format(E(l["url"]), E(l["label"]))
            for l in p["links"]
        )
        links = '<section class="project-block"><h3>{}</h3><ul class="link-list">{}</ul></section>'.format(
            E(t_["links_title"]), items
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
<section class="sponsor-block">
<h3>{title}</h3>
<p>{intro}</p>
<p class="sponsor-kinds">{kinds}</p>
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

    related = [
        q
        for q in DATA["projects"]
        if q["field"] == p["field"] and q["id"] != p["id"]
    ][:6]
    related_html = ""
    if related:
        items = "".join(
            '<a class="related-item" href="{}">{}</a>'.format(
                page_path(lang, q["id"]), E(q["name"])
            )
            for q in related
        )
        related_html = '<section class="project-block"><h3>{}</h3><div class="related-list">{}</div></section>'.format(
            E(t_["related_title"]), items
        )

    body = """
<section class="project-hero">
<p class="breadcrumb"><a href="{home}">{home_label}</a> › <a href="{home}#layer-{layer_id}">{layer_name}</a> › {name}</p>
<h1>{name}</h1>
<p class="project-one-liner">{one_liner}</p>
<div class="project-meta">
<span class="meta-item"><span class="meta-key">{field_key}</span>{field_name}</span>
<span class="meta-item"><span class="meta-key">{layer_key}</span>{layer_name}</span>
<span class="meta-item"><span class="meta-key">{status_key}</span>{status_label}</span>
</div>
<div class="project-meta-badges">{sponsor_badge}</div>
</section>
<section class="project-block project-desc">{paragraphs}</section>
{highlights}
{tech}
{links}
{sponsor}
{related}
""".format(
        home="/" if lang == "zh" else "/en/",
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
        paragraphs=paragraphs,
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
        home_body = render_home(lang)
        written.append(
            write_file(
                "index.html" if lang == "zh" else "en/index.html",
                render_page(
                    lang,
                    t_["page_title_home"],
                    "DiVo Gen²AI — Understanding is All You Need. 五层能力架构 / Five-layer capability architecture.",
                    home_body,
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
        lines.append("- [{}] {}: {}".format(
            DOMAIN + "/#layer-" + l["id"], t(l, "name", "en"), t(l, "role", "en")
        ))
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

    # robots.txt
    written.append(
        write_file(
            "robots.txt",
            "User-agent: *\nAllow: /\nSitemap: {}/sitemap.xml\n".format(DOMAIN),
        )
    )
    written.append(write_file(".nojekyll", ""))

    print("OK: {} files written".format(len(written)))
    for w in written:
        print("  " + w)


if __name__ == "__main__":
    DATA = load_data()
    build()
