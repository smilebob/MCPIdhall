"""HTML5, CSS, SVG favicon, SEO <head>, JSON-LD, and Scalar OpenAPI templates."""

from __future__ import annotations

import html
import json
from dataclasses import dataclass
from typing import Any

SITE_NAME = "MCPIdhall"
GITHUB_REPO_URL = "https://github.com/smilebob/MCPIdhall"
GLAMA_URL = "https://glama.ai/mcp/servers/smilebob/MCPIdhall"
SCALAR_CDN_URL = "https://cdn.jsdelivr.net/npm/@scalar/api-reference@1.25.128"

FAVICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="MCPIdhall">
  <rect width="64" height="64" rx="14" fill="#0f172a"/>
  <path d="M16 44V20l16 14 16-14v24" fill="none" stroke="#38bdf8" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="32" cy="46" r="4" fill="#a78bfa"/>
</svg>
"""

CRITICAL_CSS = """:root {
  color-scheme: light dark;
  --bg: #f8fafc;
  --surface: #ffffff;
  --surface-alt: #f1f5f9;
  --text: #0f172a;
  --muted: #475569;
  --border: #e2e8f0;
  --accent: #0284c7;
  --accent-strong: #0369a1;
  --accent-soft: #e0f2fe;
  --code-bg: #0f172a;
  --code-text: #f8fafc;
  --get: #059669;
  --post: #2563eb;
  --put: #d97706;
  --patch: #7c3aed;
  --delete: #dc2626;
  --radius: 10px;
  --max-w: 1120px;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #0b1120;
    --surface: #111827;
    --surface-alt: #1e293b;
    --text: #f1f5f9;
    --muted: #94a3b8;
    --border: #334155;
    --accent: #38bdf8;
    --accent-strong: #7dd3fc;
    --accent-soft: #0c4a6e;
    --code-bg: #020617;
    --code-text: #e2e8f0;
  }
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.65;
}
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }
.skip-link {
  position: absolute; left: -9999px; top: 0;
  background: var(--accent); color: #fff; padding: .5rem 1rem; z-index: 100;
}
.skip-link:focus { left: .5rem; top: .5rem; }
.container { max-width: var(--max-w); margin: 0 auto; padding: 0 1.25rem; }
.site-header {
  position: sticky; top: 0; z-index: 50;
  background: var(--surface); border-bottom: 1px solid var(--border);
}
.nav-inner {
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
  gap: .75rem 1rem; padding: .85rem 0;
}
.brand {
  display: inline-flex; align-items: center; gap: .5rem;
  font-weight: 800; font-size: 1.05rem; color: var(--text);
}
.brand img { width: 28px; height: 28px; border-radius: 6px; }
.nav-links { display: flex; flex-wrap: wrap; align-items: center; gap: .5rem 1rem; font-size: .92rem; }
.nav-links a { color: var(--text); font-weight: 500; }
.nav-links a:hover { color: var(--accent); }
.lang-switch {
  border: 1px solid var(--border); border-radius: 999px;
  padding: .2rem .65rem; font-size: .82rem; font-weight: 600; background: var(--surface-alt);
}
main { padding: 2rem 0 4rem; }
.breadcrumbs {
  font-size: .86rem; color: var(--muted); margin-bottom: 1.25rem;
  display: flex; flex-wrap: wrap; gap: .35rem;
}
.hero {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: 14px; padding: 2.25rem 2rem; margin-bottom: 2rem;
}
.hero-eyebrow {
  display: inline-block; background: var(--accent-soft); color: var(--accent-strong);
  font-size: .8rem; font-weight: 700; padding: .2rem .65rem; border-radius: 999px;
  margin-bottom: .75rem;
}
.hero h1 { font-size: clamp(1.75rem, 3.2vw, 2.5rem); line-height: 1.18; margin: 0 0 .85rem; }
.hero p.lead { font-size: 1.1rem; color: var(--muted); margin: 0 0 1.4rem; max-width: 72ch; }
.btn-row { display: flex; flex-wrap: wrap; gap: .75rem; }
.btn {
  display: inline-block; padding: .6rem 1.15rem; border-radius: 8px;
  font-weight: 600; font-size: .95rem; border: 1px solid var(--border);
  background: var(--surface-alt); color: var(--text);
}
.btn-primary { background: var(--accent); color: #fff; border-color: var(--accent); }
.btn-primary:hover { background: var(--accent-strong); text-decoration: none; }
.stats-grid, .card-grid {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
  gap: 1rem; margin: 1.5rem 0 2rem;
}
.card, .stat {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: var(--radius); padding: 1.2rem;
}
.stat strong { display: block; font-size: 1.55rem; color: var(--accent); }
.stat span { font-size: .9rem; color: var(--muted); }
.card h3 { margin: 0 0 .4rem; font-size: 1.05rem; }
.card p { margin: 0; color: var(--muted); font-size: .94rem; }
.card .card-meta { margin-top: .6rem; font-size: .82rem; font-weight: 600; color: var(--accent); }
section { margin: 2.25rem 0; }
h2 { font-size: 1.45rem; margin: 1.75rem 0 .75rem; border-bottom: 1px solid var(--border); padding-bottom: .35rem; }
h3 { font-size: 1.15rem; margin: 1.35rem 0 .5rem; }
pre {
  background: var(--code-bg); color: var(--code-text);
  padding: 1rem 1.15rem; border-radius: var(--radius); overflow-x: auto; font-size: .88rem;
  line-height: 1.5; border: 1px solid var(--border);
}
pre.mermaid-diagram { font-size: .82rem; opacity: .92; }
code {
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: .9em; background: var(--surface-alt); padding: .1rem .32rem; border-radius: 4px;
}
pre code { background: transparent; padding: 0; }
.table-wrap { overflow-x: auto; margin: 1rem 0; }
table { width: 100%; border-collapse: collapse; background: var(--surface); border: 1px solid var(--border); font-size: .9rem; }
th, td { text-align: left; padding: .6rem .75rem; border-bottom: 1px solid var(--border); vertical-align: top; }
th { background: var(--surface-alt); font-weight: 700; }
.badge {
  display: inline-block; padding: .15rem .45rem; border-radius: 5px;
  font-size: .74rem; font-weight: 800; color: #fff; text-transform: uppercase; letter-spacing: .02em;
}
.badge-get { background: var(--get); }
.badge-post { background: var(--post); }
.badge-put { background: var(--put); }
.badge-patch { background: var(--patch); }
.badge-delete { background: var(--delete); }
.badge-read-only, .badge-local { background: #0f766e; }
.badge-write { background: #1d4ed8; }
.badge-destructive { background: #b91c1c; }
.callout {
  margin: 1rem 0; padding: .9rem 1.1rem; border-left: 4px solid var(--accent);
  background: var(--surface-alt); border-radius: 0 var(--radius) var(--radius) 0;
}
.faq-item {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: var(--radius); padding: .9rem 1.15rem; margin-bottom: .75rem;
}
.faq-item summary { font-weight: 700; cursor: pointer; }
.faq-item p { margin: .6rem 0 0; color: var(--muted); }
.prose { background: var(--surface); border: 1px solid var(--border); border-radius: 14px; padding: 1.75rem 2rem; }
.site-footer {
  border-top: 1px solid var(--border); background: var(--surface);
  padding: 2rem 0; font-size: .88rem; color: var(--muted);
}
.footer-grid { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 1rem; }
.footer-links { display: flex; flex-wrap: wrap; gap: .5rem 1.1rem; }
.disclaimer { margin-top: 1rem; font-size: .84rem; color: var(--muted); }
@media (max-width: 640px) {
  .hero, .prose { padding: 1.35rem 1.1rem; }
}
"""


@dataclass(frozen=True)
class SiteConfig:
    """Build-time configuration for canonical URLs and search-engine verification."""

    base_url: str
    base_path: str
    version: str
    lastmod: str
    google_verification: str = ""
    bing_verification: str = ""
    indexnow_key: str = ""


def _safe_json_ld(data: dict[str, Any]) -> str:
    dumped = json.dumps(data, ensure_ascii=False)
    return dumped.replace("</", "<\\/")


def render_page(
    *,
    cfg: SiteConfig,
    lang: str,
    title: str,
    description: str,
    canonical_rel: str,
    alt_en_rel: str,
    alt_fr_rel: str,
    body_html: str,
    breadcrumbs: list[tuple[str, str]] | None = None,
    json_ld: list[dict[str, Any]] | None = None,
    og_type: str = "website",
    robots: str = "index,follow,max-image-preview:large,max-snippet:-1",
    extra_head: str = "",
) -> str:
    """Wrap page content in a complete, SEO/GEO-optimized HTML5 document."""
    base = cfg.base_url.rstrip("/")
    bp = cfg.base_path
    canonical_url = f"{base}{canonical_rel}"
    alt_en_url = f"{base}{alt_en_rel}"
    alt_fr_url = f"{base}{alt_fr_rel}"
    og_image_url = f"{base}/assets/social-preview.png"
    og_locale = "fr_FR" if lang == "fr" else "en_US"
    og_locale_alt = "en_US" if lang == "fr" else "fr_FR"

    verify_tags: list[str] = []
    if cfg.google_verification:
        verify_tags.append(
            f'<meta name="google-site-verification" content="{html.escape(cfg.google_verification, quote=True)}">'
        )
    if cfg.bing_verification:
        verify_tags.append(
            f'<meta name="msvalidate.01" content="{html.escape(cfg.bing_verification, quote=True)}">'
        )

    ld_blocks = "\n".join(
        f'<script type="application/ld+json">{_safe_json_ld(item)}</script>'
        for item in (json_ld or [])
    )

    if lang == "fr":
        home_href = f"{bp}/fr/"
        nav_items = [
            (f"{bp}/fr/", "Accueil"),
            (f"{bp}/fr/api/", "API OpenAPI"),
            (f"{bp}/fr/tools/", "34 Outils"),
            (f"{bp}/fr/clients/claude/", "Clients IA"),
            (f"{bp}/fr/guides/guide-utilisateur/", "Guides"),
            (f"{bp}/fr/faq/", "FAQ"),
        ]
        switch_href = f"{bp}{alt_en_rel}"
        switch_label = "EN"
        switch_aria = "English version"
        skip_label = "Aller au contenu principal"
        footer_note = "Projet communautaire open-source sous licence Apache 2.0 — non affilié à Humanperf Software."
    else:
        home_href = f"{bp}/"
        nav_items = [
            (f"{bp}/", "Home"),
            (f"{bp}/api/", "API Explorer"),
            (f"{bp}/tools/", "34 Tools"),
            (f"{bp}/clients/claude/", "AI Clients"),
            (f"{bp}/guides/user-guide/", "Guides"),
            (f"{bp}/faq/", "FAQ"),
        ]
        switch_href = f"{bp}{alt_fr_rel}"
        switch_label = "FR"
        switch_aria = "Version française"
        skip_label = "Skip to main content"
        footer_note = "Community open-source project under Apache 2.0 — not affiliated with Humanperf Software."

    nav_html = "".join(f'<a href="{html.escape(href, quote=True)}">{html.escape(label)}</a>' for href, label in nav_items)

    crumb_html = ""
    if breadcrumbs:
        parts = []
        for idx, (label, href) in enumerate(breadcrumbs):
            if idx > 0:
                parts.append('<span aria-hidden="true">/</span>')
            if idx == len(breadcrumbs) - 1:
                parts.append(f'<span aria-current="page">{html.escape(label)}</span>')
            else:
                parts.append(f'<a href="{html.escape(href, quote=True)}">{html.escape(label)}</a>')
        crumb_html = f'<nav class="breadcrumbs" aria-label="Breadcrumb">{"".join(parts)}</nav>'

    hreflang_block = ""
    if robots.startswith("index"):
        hreflang_block = (
            f'<link rel="alternate" hreflang="en" href="{html.escape(alt_en_url, quote=True)}">\n'
            f'  <link rel="alternate" hreflang="fr" href="{html.escape(alt_fr_url, quote=True)}">\n'
            f'  <link rel="alternate" hreflang="x-default" href="{html.escape(alt_en_url, quote=True)}">'
        )

    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(description, quote=True)}">
  <meta name="robots" content="{html.escape(robots, quote=True)}">
  <link rel="canonical" href="{html.escape(canonical_url, quote=True)}">
  {hreflang_block}
  <link rel="icon" type="image/svg+xml" href="{bp}/assets/favicon.svg">
  <link rel="stylesheet" href="{bp}/assets/style.css">
  <link rel="alternate" type="application/atom+xml" title="MCPIdhall Feed" href="{bp}/feed.xml">
  <meta property="og:type" content="{html.escape(og_type, quote=True)}">
  <meta property="og:site_name" content="{SITE_NAME}">
  <meta property="og:title" content="{html.escape(title, quote=True)}">
  <meta property="og:description" content="{html.escape(description, quote=True)}">
  <meta property="og:url" content="{html.escape(canonical_url, quote=True)}">
  <meta property="og:image" content="{html.escape(og_image_url, quote=True)}">
  <meta property="og:image:alt" content="MCPIdhall — FastMCP Server for IDhall REST API v1">
  <meta property="og:locale" content="{og_locale}">
  <meta property="og:locale:alternate" content="{og_locale_alt}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(title, quote=True)}">
  <meta name="twitter:description" content="{html.escape(description, quote=True)}">
  <meta name="twitter:image" content="{html.escape(og_image_url, quote=True)}">
  {"".join(verify_tags)}
  {extra_head}
  {ld_blocks}
</head>
<body>
  <a class="skip-link" href="#main">{html.escape(skip_label)}</a>
  <header class="site-header">
    <div class="container nav-inner">
      <a class="brand" href="{html.escape(home_href, quote=True)}">
        <img src="{bp}/assets/favicon.svg" alt="MCPIdhall" width="28" height="28">
        <span>MCPIdhall</span>
      </a>
      <nav class="nav-links" aria-label="Main navigation">
        {nav_html}
        <a href="{GITHUB_REPO_URL}" target="_blank" rel="noopener">GitHub</a>
        <a class="lang-switch" href="{html.escape(switch_href, quote=True)}" aria-label="{html.escape(switch_aria, quote=True)}">{switch_label}</a>
      </nav>
    </div>
  </header>
  <main id="main" class="container">
    {crumb_html}
    {body_html}
  </main>
  <footer class="site-footer">
    <div class="container">
      <div class="footer-grid">
        <div><strong>MCPIdhall v{html.escape(cfg.version)}</strong> — FastMCP &amp; OpenAPI 3.1.0</div>
        <div class="footer-links">
          <a href="{GITHUB_REPO_URL}" target="_blank" rel="noopener">GitHub</a>
          <a href="{GLAMA_URL}" target="_blank" rel="noopener">Glama</a>
          <a href="{bp}/openapi.json">openapi.json</a>
          <a href="{bp}/llms.txt">llms.txt</a>
          <a href="{bp}/llms-full.txt">llms-full.txt</a>
          <a href="{bp}/sitemap.xml">sitemap.xml</a>
          <a href="{bp}/feed.xml">Atom</a>
          <a href="{bp}/.well-known/ai-catalog.json">ai-catalog.json</a>
        </div>
      </div>
      <p class="disclaimer">{html.escape(footer_note)}</p>
    </div>
  </footer>
</body>
</html>
"""


def breadcrumb_ld(base_url: str, items: list[tuple[str, str]]) -> dict[str, Any]:
    """Build a Schema.org BreadcrumbList JSON-LD object."""
    base = base_url.rstrip("/")
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": idx + 1,
                "name": name,
                "item": f"{base}{rel}",
            }
            for idx, (name, rel) in enumerate(items)
        ],
    }


def software_app_ld(cfg: SiteConfig, description: str, lang: str) -> dict[str, Any]:
    """Build a Schema.org SoftwareApplication JSON-LD object."""
    return {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": "MCPIdhall",
        "applicationCategory": "DeveloperApplication",
        "operatingSystem": "Linux, macOS, Windows, Docker",
        "softwareVersion": cfg.version,
        "inLanguage": lang,
        "url": cfg.base_url.rstrip("/") + ("/fr/" if lang == "fr" else "/"),
        "downloadUrl": GITHUB_REPO_URL,
        "license": "https://www.apache.org/licenses/LICENSE-2.0",
        "description": description,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
    }


def website_ld(cfg: SiteConfig) -> dict[str, Any]:
    """Build a Schema.org WebSite JSON-LD object."""
    return {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": "MCPIdhall",
        "url": cfg.base_url.rstrip("/") + "/",
        "inLanguage": ["en", "fr"],
        "publisher": {
            "@type": "Organization",
            "name": "MCPIdhall Open-Source Project",
            "url": GITHUB_REPO_URL,
        },
    }


def faq_ld(items: list[tuple[str, str]]) -> dict[str, Any]:
    """Build a Schema.org FAQPage JSON-LD object."""
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in items
        ],
    }
