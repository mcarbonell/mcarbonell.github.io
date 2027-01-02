#!/usr/bin/env python3
"""
Static site generator for mcarbonell.github.io (Lab Notebook theme).
Zero external dependencies (Python 3.9+ stdlib only).

Usage:
    python build.py
"""

from __future__ import annotations

import datetime as dt
import email.utils
import html
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
POSTS_DIR = ROOT / "posts"
DATA_FILE = ROOT / "data" / "research.json"
SITE_URL = "https://mcarbonell.github.io"
AUTHOR = "Mario Raúl Carbonell Martínez"
SITE_TITLE = "mcarbonell.lab"
SITE_DESC = (
    "Independent AI researcher in Valencia. Classical algorithms, hardware-aware "
    "architectures, zeroth-order optimisation, agent control and mechanistic interpretability."
)

# Analytics & Search Console verification
GTM_TAG_ID = "GTM-WPV77VV2"
GSC_VERIFICATION_TOKEN = "DtvA4NK-ix8F1ScNKET9KN4hoJCULSHAsAL4CtKii3A"

KATEX_HEAD = """<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" crossorigin="anonymous">
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js" crossorigin="anonymous"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js" crossorigin="anonymous"
  onload="renderMathInElement(document.body,{delimiters:[{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}],throwOnError:false});"></script>"""


def parse_frontmatter(raw: str) -> tuple[dict[str, str], str]:
    raw = raw.replace("\r\n", "\n")
    if not raw.startswith("---\n"):
        return {}, raw
    end = raw.find("\n---\n", 4)
    if end == -1:
        return {}, raw
    fm_block = raw[4:end]
    body = raw[end + 5 :].lstrip("\n")
    meta: dict[str, str] = {}
    for line in fm_block.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        k, v = line.split(":", 1)
        meta[k.strip().lower()] = v.strip().strip('"').strip("'")
    return meta, body


def parse_tags(raw: str) -> list[str]:
    if not raw:
        return ["notes"]
    cleaned = raw.strip().strip("[]")
    tags = [t.strip().strip('"').strip("'") for t in cleaned.split(",") if t.strip()]
    return tags or ["notes"]


def render_inline(text: str) -> str:
    """Render inline markdown while preserving inline code and $...$ math."""
    placeholders: list[str] = []

    def stash(html_snippet: str) -> str:
        idx = len(placeholders)
        placeholders.append(html_snippet)
        return f"\x00PH{idx}\x00"

    # 1. Inline code
    def repl_code(m: re.Match[str]) -> str:
        return stash(f"<code>{html.escape(m.group(1))}</code>")

    text = re.sub(r"`([^`]+)`", repl_code, text)

    # 2. Inline math $...$ (non-greedy, not starting/ending with space)
    def repl_math(m: re.Match[str]) -> str:
        return stash(html.escape(m.group(0)))

    text = re.sub(r"(?<!\$)\$(?!\s)([^\$\n]+?)(?<!\s)\$(?!\$)", repl_math, text)

    # 3. Images ![alt](url)
    def repl_img(m: re.Match[str]) -> str:
        alt = html.escape(m.group(1), quote=True)
        src = html.escape(m.group(2), quote=True)
        return stash(f'<img src="{src}" alt="{alt}" loading="lazy">')

    text = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", repl_img, text)

    # 4. Links [label](url)
    def repl_link(m: re.Match[str]) -> str:
        label = html.escape(m.group(1))
        href = html.escape(m.group(2), quote=True)
        ext = ' target="_blank" rel="noopener"' if href.startswith("http") else ""
        return stash(f'<a href="{href}"{ext}>{label}</a>')

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, text)

    # Escape remaining HTML
    text = html.escape(text)

    # 5. Bold and italic (use * only for italic so identifiers like V_1p stay intact)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", text)

    # Restore placeholders
    for idx, snippet in enumerate(placeholders):
        text = text.replace(f"\x00PH{idx}\x00", snippet)
    return text


def render_markdown(md: str) -> str:
    """Convert Markdown to clean HTML with fenced code, tables, lists, blockquotes and $$ math."""
    lines = md.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Fenced code block
        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            code_lines: list[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1  # consume closing fence
            cls = f' class="language-{html.escape(lang)}"' if lang else ""
            out.append(f"<pre><code{cls}>{html.escape(chr(10).join(code_lines))}</code></pre>")
            continue

        # Display math block $$...$$
        if stripped.startswith("$$"):
            if stripped.endswith("$$") and len(stripped) > 4:
                out.append(f"<p>{html.escape(stripped)}</p>")
                i += 1
                continue
            math_lines = [line]
            i += 1
            while i < n:
                math_lines.append(lines[i])
                if lines[i].strip().endswith("$$"):
                    i += 1
                    break
                i += 1
            out.append(f"<p>{html.escape(chr(10).join(math_lines))}</p>")
            continue

        # Horizontal rule
        if re.fullmatch(r"(-{3,}|\*{3,}|_{3,})", stripped):
            out.append("<hr>")
            i += 1
            continue

        # Headings
        hm = re.match(r"^(#{1,4})\s+(.+)$", stripped)
        if hm:
            level = len(hm.group(1))
            out.append(f"<h{level}>{render_inline(hm.group(2).strip())}</h{level}>")
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            bq_lines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                bq_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            inner = render_markdown("\n".join(bq_lines))
            out.append(f"<blockquote>{inner}</blockquote>")
            continue

        # Table (header | sep | rows)
        if "|" in stripped and i + 1 < n and re.match(r"^\|?[\s:-]+\|[\s|:-]+$", lines[i + 1].strip()):
            def split_row(r: str) -> list[str]:
                r = r.strip().strip("|")
                return [c.strip() for c in r.split("|")]

            headers = split_row(lines[i])
            i += 2
            rows: list[list[str]] = []
            while i < n and "|" in lines[i].strip() and lines[i].strip():
                rows.append(split_row(lines[i]))
                i += 1
            thead = "".join(f"<th>{render_inline(h)}</th>" for h in headers)
            tbody = "".join(
                "<tr>" + "".join(f"<td>{render_inline(c)}</td>" for c in row) + "</tr>"
                for row in rows
            )
            out.append(f"<table><thead><tr>{thead}</tr></thead><tbody>{tbody}</tbody></table>")
            continue

        # Unordered list
        if re.match(r"^[-*]\s+", stripped):
            items: list[str] = []
            while i < n and re.match(r"^[-*]\s+", lines[i].strip()):
                items.append(re.sub(r"^[-*]\s+", "", lines[i].strip()))
                i += 1
            lis = "".join(f"<li>{render_inline(it)}</li>" for it in items)
            out.append(f"<ul>{lis}</ul>")
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < n and re.match(r"^\d+\.\s+", lines[i].strip()):
                items.append(re.sub(r"^\d+\.\s+", "", lines[i].strip()))
                i += 1
            lis = "".join(f"<li>{render_inline(it)}</li>" for it in items)
            out.append(f"<ol>{lis}</ol>")
            continue

        # Paragraph
        para_lines = [stripped]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith("```")
                or nxt.startswith("$$")
                or nxt.startswith("#")
                or nxt.startswith(">")
                or re.match(r"^[-*]\s+", nxt)
                or re.match(r"^\d+\.\s+", nxt)
                or re.fullmatch(r"(-{3,}|\*{3,}|_{3,})", nxt)
            ):
                break
            para_lines.append(nxt)
            i += 1
        out.append(f"<p>{render_inline(' '.join(para_lines))}</p>")

    return "\n".join(out)


def load_posts() -> list[dict]:
    posts: list[dict] = []
    if not POSTS_DIR.exists():
        return posts
    for path in sorted(POSTS_DIR.glob("*.md")):
        raw = path.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(raw)
        if meta.get("draft", "false").lower() == "true":
            continue
        stem = path.stem
        m_date = re.match(r"^(\d{4}-\d{2}-\d{2})-(.+)$", stem)
        default_date = m_date.group(1) if m_date else dt.date.today().isoformat()
        default_slug = m_date.group(2) if m_date else stem

        date_str = meta.get("date", default_date)
        slug = meta.get("slug", default_slug)
        title = meta.get("title", slug.replace("-", " ").title())
        summary = meta.get("summary", "")
        tags = parse_tags(meta.get("tags", ""))
        kind = meta.get("kind", "essay").strip().lower()
        if kind not in ("essay", "log"):
            kind = "essay"
        url_base = "lab" if kind == "log" else "blog"
        words = len(re.findall(r"\w+", body))
        read_min = max(1, math.ceil(words / 220))
        has_math = meta.get("math", "").lower() == "true" or ("$" in body)

        posts.append(
            {
                "title": title,
                "date": date_str,
                "slug": slug,
                "summary": summary,
                "tags": tags,
                "kind": kind,
                "url_base": url_base,
                "read_min": read_min,
                "has_math": has_math,
                "html": render_markdown(body),
                "source": path.name,
            }
        )

    posts.sort(key=lambda p: (p["date"], p["slug"]), reverse=True)
    return posts


def page_shell(
    *,
    title: str,
    description: str,
    active_tab: str,
    prefix: str,
    body_html: str,
    og_type: str = "website",
    og_url: str = SITE_URL + "/",
    extra_head: str = "",
) -> str:
    tabs = [
        ("blog", "01/essays", prefix if prefix else "./"),
        ("lab", "02/lab-log", f"{prefix}lab/"),
        ("research", "03/research", f"{prefix}research/"),
        ("about", "04/about", f"{prefix}about/"),
    ]
    nav_html = "\n        ".join(
        f'<a class="nav-tab{" active" if tid == active_tab else ""}" href="{href}">{label}</a>'
        for tid, label, href in tabs
    )
    gsc_tag = (
        f'<meta name="google-site-verification" content="{html.escape(GSC_VERIFICATION_TOKEN, quote=True)}">\n'
        if GSC_VERIFICATION_TOKEN
        else ""
    )
    ga_tag = (
        f"""<script async src="https://www.googletagmanager.com/gtm.js?id={html.escape(GTM_TAG_ID, quote=True)}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());</script>\n"""
        if GTM_TAG_ID
        else ""
    )
    footer_note = "Static site" if GTM_TAG_ID else "Static, zero trackers"
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description, quote=True)}">
{gsc_tag}{ga_tag}<meta property="og:title" content="{html.escape(title, quote=True)}">
<meta property="og:description" content="{html.escape(description, quote=True)}">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{html.escape(og_url, quote=True)}">
<meta name="twitter:card" content="summary">
<link rel="alternate" type="application/rss+xml" title="{SITE_TITLE} RSS" href="{prefix}feed.xml">
<link rel="stylesheet" href="{prefix}styles.css">
<script src="{prefix}theme.js"></script>
{extra_head}
</head>
<body>
<header class="site-header">
  <div class="header-inner">
    <a class="brand" href="{prefix if prefix else './'}">
      <span class="brand-dot" aria-hidden="true"></span>
      <span class="brand-name">{SITE_TITLE}</span>
      <span class="brand-sub">// independent AI research</span>
    </a>
    <nav class="nav-tabs" aria-label="Primary">
        {nav_html}
      <span class="nav-sep" aria-hidden="true"></span>
      <a class="nav-tab" href="https://github.com/mcarbonell" target="_blank" rel="noopener">github ↗</a>
      <a class="nav-tab" href="{prefix}feed.xml">rss</a>
      <button id="theme-toggle" class="theme-btn" type="button" aria-label="Toggle theme">☾</button>
    </nav>
  </div>
</header>

<main class="container">
{body_html}
</main>

<footer class="site-footer">
  <div class="footer-inner">
    <span>© {dt.date.today().year} {AUTHOR} · {footer_note}</span>
    <div class="footer-links">
      <a href="{prefix}feed.xml">RSS</a>
      <a href="https://github.com/mcarbonell" target="_blank" rel="noopener">GitHub</a>
      <a href="mailto:marioraulcarbonell@gmail.com">Email</a>
    </div>
  </div>
</footer>
</body>
</html>
"""


def build_blog_index(essays: list[dict], lab_logs: list[dict], research_data: dict) -> str:
    all_tags: list[str] = []
    for p in essays:
        for t in p["tags"]:
            tl = t.lower()
            if tl not in all_tags:
                all_tags.append(tl)

    filter_buttons = ['<button class="filter-btn active" type="button" data-filter-tag="all">all</button>']
    for t in all_tags:
        filter_buttons.append(
            f'<button class="filter-btn" type="button" data-filter-tag="{html.escape(t, quote=True)}">{html.escape(t)}</button>'
        )

    rows: list[str] = []
    for p in essays:
        tag_slugs = ",".join(t.lower() for t in p["tags"])
        primary_tag = p["tags"][0].lower()
        rows.append(
            f"""  <article class="post-row" data-post-tags="{html.escape(tag_slugs, quote=True)}">
    <div class="post-date">{html.escape(p["date"])}</div>
    <div class="post-tag">[{html.escape(primary_tag)}]</div>
    <div class="post-body">
      <h2><a href="blog/{html.escape(p["slug"])}/">{html.escape(p["title"])}</a></h2>
      <p class="post-summary">{html.escape(p["summary"])}</p>
      <div class="post-meta-line">{p["read_min"]} min read · {", ".join(html.escape(t) for t in p["tags"])}</div>
    </div>
  </article>"""
        )

    if not rows:
        rows.append('  <div class="post-row"><div class="post-body"><p class="post-summary">No essays published yet.</p></div></div>')

    recent_lab_html = ""
    if lab_logs:
        lab_rows: list[str] = []
        for p in lab_logs[:3]:
            primary_tag = p["tags"][0].lower()
            lab_rows.append(
                f"""  <article class="post-row">
    <div class="post-date">{html.escape(p["date"])}</div>
    <div class="post-tag">[log/{html.escape(primary_tag)}]</div>
    <div class="post-body">
      <h2><a href="lab/{html.escape(p["slug"])}/">{html.escape(p["title"])}</a></h2>
      <p class="post-summary">{html.escape(p["summary"])}</p>
      <div class="post-meta-line">{p["read_min"]} min read · lab log</div>
    </div>
  </article>"""
            )
        recent_lab_html = f"""
<section class="notebook-list" style="margin-top: 2.5rem;" aria-label="Recent lab log entries">
  <div style="display:flex;justify-content:space-between;align-items:baseline;margin-bottom:0.75rem;">
    <h2 class="group-title" style="margin:0;">Recent Lab Log</h2>
    <a class="back-link" style="margin:0;" href="lab/">all lab notes ({len(lab_logs)}) →</a>
  </div>
{chr(10).join(lab_rows)}
</section>"""

    focus = html.escape(research_data.get("focus", ""))
    repo_count = research_data.get("repo_count", 44)

    body = f"""<div class="status-bar">
  <div><span class="status-label">FOCUS:</span>{focus}</div>
  <div class="status-meta">Valencia, ES · {repo_count} public repos</div>
</div>

<div class="filter-bar" role="group" aria-label="Filter essays by tag">
  {"".join(filter_buttons)}
</div>

<section class="notebook-list" aria-label="Research essays">
{chr(10).join(rows)}
</section>{recent_lab_html}"""

    return page_shell(
        title=f"{AUTHOR} — {SITE_TITLE}",
        description=SITE_DESC,
        active_tab="blog",
        prefix="",
        body_html=body,
        og_url=f"{SITE_URL}/",
    )


def build_lab_index(lab_logs: list[dict]) -> str:
    all_tags: list[str] = []
    for p in lab_logs:
        for t in p["tags"]:
            tl = t.lower()
            if tl not in all_tags:
                all_tags.append(tl)

    filter_buttons = ['<button class="filter-btn active" type="button" data-filter-tag="all">all</button>']
    for t in all_tags:
        filter_buttons.append(
            f'<button class="filter-btn" type="button" data-filter-tag="{html.escape(t, quote=True)}">{html.escape(t)}</button>'
        )

    rows: list[str] = []
    for p in lab_logs:
        tag_slugs = ",".join(t.lower() for t in p["tags"])
        primary_tag = p["tags"][0].lower()
        rows.append(
            f"""  <article class="post-row" data-post-tags="{html.escape(tag_slugs, quote=True)}">
    <div class="post-date">{html.escape(p["date"])}</div>
    <div class="post-tag">[log/{html.escape(primary_tag)}]</div>
    <div class="post-body">
      <h2><a href="{html.escape(p["slug"])}/">{html.escape(p["title"])}</a></h2>
      <p class="post-summary">{html.escape(p["summary"])}</p>
      <div class="post-meta-line">{p["read_min"]} min read · {", ".join(html.escape(t) for t in p["tags"])}</div>
    </div>
  </article>"""
        )

    if not rows:
        rows.append('  <div class="post-row"><div class="post-body"><p class="post-summary">No lab notes published yet.</p></div></div>')

    body = f"""<header class="page-head">
  <h1>Lab Log</h1>
  <p>Timestamped experimental notes, GPU ablations, quick prototypes, and honest negative results. For longer timeless pieces, see <a href="../">01/essays</a>.</p>
</header>

<div class="filter-bar" role="group" aria-label="Filter lab log entries by tag">
  {"".join(filter_buttons)}
</div>

<section class="notebook-list" aria-label="Lab log entries">
{chr(10).join(rows)}
</section>"""

    return page_shell(
        title=f"Lab Log — {SITE_TITLE}",
        description="Timestamped AI research lab log, GPU ablations, and experimental notes by Mario Raúl Carbonell Martínez.",
        active_tab="lab",
        prefix="../",
        body_html=body,
        og_url=f"{SITE_URL}/lab/",
    )


def build_post_page(post: dict, prev_post: dict | None, next_post: dict | None) -> str:
    tags_str = " · ".join(f"[{html.escape(t.lower())}]" for t in post["tags"])
    is_log = post["kind"] == "log"
    back_href = "../" if is_log else "../../"
    back_label = "← back to 02/lab-log" if is_log else "← back to 01/essays"
    active_tab = "lab" if is_log else "blog"
    url_base = post["url_base"]

    prev_html = (
        f'<a href="../{html.escape(prev_post["slug"])}/">← {html.escape(prev_post["title"])}</a>'
        if prev_post
        else "<span></span>"
    )
    next_html = (
        f'<a href="../{html.escape(next_post["slug"])}/">{html.escape(next_post["title"])} →</a>'
        if next_post
        else "<span></span>"
    )

    body = f"""<a class="back-link" href="{back_href}">{back_label}</a>

<article>
  <header class="article-header">
    <div class="article-meta">
      <span>{html.escape(post["date"])}</span>
      <span>·</span>
      <span>{post["read_min"]} min read</span>
      <span>·</span>
      <span class="tag-accent">{tags_str}</span>
    </div>
    <h1>{html.escape(post["title"])}</h1>
    {f'<p class="article-lead">{html.escape(post["summary"])}</p>' if post["summary"] else ''}
  </header>

  <div class="prose">
{post["html"]}
  </div>

  <nav class="post-nav" aria-label="Post navigation">
    {prev_html}
    {next_html}
  </nav>
</article>"""

    return page_shell(
        title=f'{post["title"]} — {SITE_TITLE}',
        description=post["summary"] or SITE_DESC,
        active_tab=active_tab,
        prefix="../../",
        body_html=body,
        og_type="article",
        og_url=f'{SITE_URL}/{url_base}/{post["slug"]}/',
        extra_head=KATEX_HEAD if post["has_math"] else "",
    )


def build_research_page(research_data: dict) -> str:
    groups = research_data.get("groups", [])
    cat_buttons = ['<button class="filter-btn active" type="button" data-filter-cat="all">all</button>']
    for g in groups:
        cat_buttons.append(
            f'<button class="filter-btn" type="button" data-filter-cat="{html.escape(g["id"], quote=True)}">{html.escape(g["id"])}</button>'
        )

    sections: list[str] = []
    for g in groups:
        rows: list[str] = []
        for it in g["items"]:
            extra = ""
            if it.get("extra_links"):
                links = " ".join(
                    f'<a href="{html.escape(l["url"], quote=True)}" target="_blank" rel="noopener">{html.escape(l["label"])} ↗</a>'
                    for l in it["extra_links"]
                )
                extra = f'<div class="repo-links"><a href="{html.escape(it["url"], quote=True)}" target="_blank" rel="noopener">repo ↗</a> {links}</div>'
            else:
                extra = f'<div class="repo-links"><a href="{html.escape(it["url"], quote=True)}" target="_blank" rel="noopener">repo ↗</a></div>'

            rows.append(
                f"""    <div class="repo-row">
      <div>
        <div class="repo-name"><a href="{html.escape(it["url"], quote=True)}" target="_blank" rel="noopener">{html.escape(it["name"])}</a></div>
        <div class="repo-metric">{html.escape(it["metric"])}</div>
        <div class="repo-lang">{html.escape(it["lang"])}</div>
      </div>
      <div>
        <p class="repo-desc">{html.escape(it["desc"])}</p>
        {extra}
      </div>
    </div>"""
            )

        sections.append(
            f"""<section class="research-group" data-research-cat="{html.escape(g["id"], quote=True)}">
  <h2 class="group-title">{html.escape(g["label"])}</h2>
  <div class="research-list">
{chr(10).join(rows)}
  </div>
</section>"""
        )

    body = f"""<header class="page-head">
  <h1>Research &amp; Code</h1>
  <p>Selected lines from {research_data.get("repo_count", 44)} public repositories — grouped by research theme, including audited negative results. Full list on <a href="https://github.com/mcarbonell?tab=repositories" target="_blank" rel="noopener">GitHub ↗</a>.</p>
</header>

<div class="filter-bar" role="group" aria-label="Filter research lines">
  {"".join(cat_buttons)}
</div>

{chr(10).join(sections)}"""

    return page_shell(
        title=f"Research — {SITE_TITLE}",
        description="Research lines and open-source repositories by Mario Raúl Carbonell Martínez.",
        active_tab="research",
        prefix="../",
        body_html=body,
        og_url=f"{SITE_URL}/research/",
    )


def build_about_page() -> str:
    body = """<header class="page-head">
  <h1>About</h1>
  <p>Mario Raúl Carbonell Martínez — independent AI researcher and computer scientist based in Valencia, Spain.</p>
</header>

<section class="about-section">
  <h2>Background</h2>
  <p>My foundation is <strong>classical algorithms, heuristic search, and low-level systems engineering</strong>. I hold a degree in Computer Science (Licenciatura en Informática) and cut my teeth reading every issue of the <em>ICCA Journal</em>, building chess engines from scratch, and programming the AI for <strong>PC Fútbol</strong>.</p>
  <p>Over three decades I worked on early Spanish internet infrastructure (<strong>ozú.es</strong>), technology startups, and independent software engineering. Today I work full-time as an <strong>independent AI researcher</strong>, bringing that algorithmic and hardware-first perspective to modern neural architectures, black-box optimisation, autonomous agent control, and mechanistic interpretability.</p>
</section>

<section class="about-section">
  <h2>Trajectory</h2>
  <ul class="timeline">
    <li><span class="timeline-period">Foundations</span><span>Computer Science degree · Chess engines &amp; complete <em>ICCA Journal</em> study · Game AI programmer for <strong>PC Fútbol</strong>.</span></li>
    <li><span class="timeline-period">Industry</span><span>Engineering at <strong>ozú.es</strong>, multiple internet startups, and independent freelance systems &amp; software development.</span></li>
    <li><span class="timeline-period">Now</span><span>Independent AI researcher: L1-resident architectures, zeroth-order optimisation, long-horizon agent governance (SOMA), and mechanistic interpretability of functional valence.</span></li>
  </ul>
</section>

<section class="about-section">
  <h2>Method — Falsification-First</h2>
  <p>Research practice built for self-deception resistance:</p>
  <ul>
    <li><strong>Refutation conditions in advance:</strong> every hypothesis states what will kill it before the first experiment runs.</li>
    <li><strong>Multi-seed discipline:</strong> ≥ 5 seeds with standard errors; no claim declared below 2·SE.</li>
    <li><strong>Alternative-cause checklists:</strong> before accepting or discarding a result, systematically rule out bugs, weak baselines, preprocessing artefacts, and sample size.</li>
    <li><strong>Published negative results:</strong> audits that break a hypothesis are documented and published in full (see <em>SpecWave</em>).</li>
    <li><strong>Human-directed, agent-executed:</strong> experiments run through governed LLM agent loops backed by an immutable JSONL ledger.</li>
  </ul>
</section>

<section class="about-section">
  <h2>Speaking</h2>
  <p><strong>Invited seminar</strong> — Instituto VRAIN, Universitat Politècnica de València (September 2026): agent architectures, evaluation methodology, and the causal chain of this research programme (<a href="https://github.com/mcarbonell/vrain-presentation" target="_blank" rel="noopener">slides &amp; materials ↗</a>).</p>
</section>

<section class="about-section">
  <h2>Contact</h2>
  <div class="contact-links">
    <a href="mailto:marioraulcarbonell@gmail.com">marioraulcarbonell@gmail.com</a>
    <a href="https://github.com/mcarbonell" target="_blank" rel="noopener">github.com/mcarbonell ↗</a>
    <a href="https://chessprogramming.org/Mario_Carbonell_Martinez" target="_blank" rel="noopener">Chessprogramming Wiki ↗</a>
    <a href="../feed.xml">RSS Feed</a>
  </div>
</section>"""

    return page_shell(
        title=f"About — {SITE_TITLE}",
        description="Background, research method and contact information for Mario Raúl Carbonell Martínez.",
        active_tab="about",
        prefix="../",
        body_html=body,
        og_url=f"{SITE_URL}/about/",
    )


def build_rss(posts: list[dict]) -> str:
    items: list[str] = []
    for p in posts:
        try:
            d = dt.datetime.strptime(p["date"], "%Y-%m-%d").replace(tzinfo=dt.timezone.utc)
        except ValueError:
            d = dt.datetime.now(dt.timezone.utc)
        pub_date = email.utils.format_datetime(d)
        link = f'{SITE_URL}/{p["url_base"]}/{p["slug"]}/'
        items.append(
            f"""    <item>
      <title>{html.escape(p["title"])}</title>
      <link>{link}</link>
      <guid>{link}</guid>
      <pubDate>{pub_date}</pubDate>
      <description>{html.escape(p["summary"])}</description>
    </item>"""
        )

    now_rfc = email.utils.format_datetime(dt.datetime.now(dt.timezone.utc))
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{SITE_TITLE} — {AUTHOR}</title>
    <link>{SITE_URL}/</link>
    <atom:link href="{SITE_URL}/feed.xml" rel="self" type="application/rss+xml" />
    <description>{html.escape(SITE_DESC)}</description>
    <language>en</language>
    <lastBuildDate>{now_rfc}</lastBuildDate>
{chr(10).join(items)}
  </channel>
</rss>
"""


def build_sitemap(posts: list[dict]) -> str:
    today = dt.date.today().isoformat()
    urls = [
        (f"{SITE_URL}/", today, "1.0"),
        (f"{SITE_URL}/lab/", today, "0.9"),
        (f"{SITE_URL}/research/", today, "0.9"),
        (f"{SITE_URL}/about/", today, "0.7"),
    ]
    for p in posts:
        urls.append((f'{SITE_URL}/{p["url_base"]}/{p["slug"]}/', p["date"], "0.8"))
    entries = "\n".join(
        f"  <url><loc>{html.escape(loc)}</loc><lastmod>{lastmod}</lastmod><priority>{prio}</priority></url>"
        for loc, lastmod, prio in urls
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{entries}
</urlset>
"""


def build_robots() -> str:
    return f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n"


def main() -> None:
    research_data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    posts = load_posts()
    essays = [p for p in posts if p["kind"] == "essay"]
    lab_logs = [p for p in posts if p["kind"] == "log"]

    # 1. Home page (01/essays)
    (ROOT / "index.html").write_text(build_blog_index(essays, lab_logs, research_data), encoding="utf-8")

    # 2. Lab Log index (02/lab-log)
    lab_dir = ROOT / "lab"
    lab_dir.mkdir(parents=True, exist_ok=True)
    (lab_dir / "index.html").write_text(build_lab_index(lab_logs), encoding="utf-8")

    # 3. Individual essays and lab log entries
    for group in (essays, lab_logs):
        for idx, post in enumerate(group):
            post_dir = ROOT / post["url_base"] / post["slug"]
            post_dir.mkdir(parents=True, exist_ok=True)
            prev_post = group[idx + 1] if idx + 1 < len(group) else None
            next_post = group[idx - 1] if idx > 0 else None
            (post_dir / "index.html").write_text(
                build_post_page(post, prev_post, next_post), encoding="utf-8"
            )

    # 4. Research page (03/research)
    research_dir = ROOT / "research"
    research_dir.mkdir(parents=True, exist_ok=True)
    (research_dir / "index.html").write_text(build_research_page(research_data), encoding="utf-8")

    # 5. About page (04/about)
    about_dir = ROOT / "about"
    about_dir.mkdir(parents=True, exist_ok=True)
    (about_dir / "index.html").write_text(build_about_page(), encoding="utf-8")

    # 6. RSS feed, sitemap.xml, robots.txt
    (ROOT / "feed.xml").write_text(build_rss(posts), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(build_sitemap(posts), encoding="utf-8")
    (ROOT / "robots.txt").write_text(build_robots(), encoding="utf-8")

    print(
        f"Built site: {len(essays)} essay(s), {len(lab_logs)} lab log(s), "
        f"research index, about page, feed.xml, sitemap.xml, and robots.txt."
    )


if __name__ == "__main__":
    main()
