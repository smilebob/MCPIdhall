"""Static site builder generating all EN/FR SEO/GEO pages, assets, sitemap, and llms-full.txt."""

from __future__ import annotations

import html
import json
import re
import shutil
import tomllib
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from seo_site.content import CLIENT_GUIDES, DOMAIN_CLUSTERS, FAQ_ITEMS, MCP_TOOL_CATEGORIES
from seo_site.markdown_render import render_markdown
from seo_site.templates import (
    CRITICAL_CSS,
    FAVICON_SVG,
    GITHUB_REPO_URL,
    GLAMA_URL,
    SCALAR_CDN_URL,
    SiteConfig,
    breadcrumb_ld,
    faq_ld,
    render_page,
    software_app_ld,
    website_ld,
)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_BASE_URL = "https://smilebob.github.io/MCPIdhall"
INDEXNOW_KEY_RE = re.compile(r"^[A-Za-z0-9\-]{8,128}$")

# Maps endpoint path root (or "ideas:<subresource>") to a cluster slug.
_DOMAIN_KEY_TO_CLUSTER: dict[str, str] = {
    key: cluster["slug"]
    for cluster in DOMAIN_CLUSTERS
    for key in cluster["domain_keys"]
}

_GUIDE_SPECS: list[dict[str, str]] = [
    {
        "key": "user-guide",
        "en_src": "docs/USER_GUIDE.md",
        "fr_src": "docs/GUIDE_UTILISATEUR.md",
        "en_rel": "/guides/user-guide/",
        "fr_rel": "/fr/guides/guide-utilisateur/",
        "en_title": "User Guide (Beginner to Pro) — MCPIdhall",
        "fr_title": "Guide Utilisateur (Débutant à Pro) — MCPIdhall",
        "en_meta": "Complete step-by-step guide to install, configure, and use MCPIdhall with the IDhall REST API v1 in local stdio or team HTTP mode.",
        "fr_meta": "Guide complet pas à pas pour installer, configurer et utiliser MCPIdhall avec l'API REST IDhall v1 en mode local stdio ou équipe HTTP.",
    },
    {
        "key": "docker-portainer",
        "en_src": "docs/DOCKER_PORTAINER_GUIDE.md",
        "fr_src": "docs/GUIDE_DOCKER_PORTAINER.md",
        "en_rel": "/guides/docker-portainer/",
        "fr_rel": "/fr/guides/docker-portainer/",
        "en_title": "Docker, Portainer & NPM Guide — MCPIdhall",
        "fr_title": "Guide Docker, Portainer & NPM — MCPIdhall",
        "en_meta": "Deploy MCPIdhall as a hardened multi-user Streamable HTTP server with Docker, Portainer, and Nginx Proxy Manager using per-user JWT RBAC.",
        "fr_meta": "Déployez MCPIdhall en serveur Streamable HTTP multi-utilisateurs durci avec Docker, Portainer et Nginx Proxy Manager.",
    },
    {
        "key": "it-security",
        "en_src": "docs/IT_SECURITY_BRIEF.md",
        "fr_src": "docs/DSI_SECURITY_BRIEF.md",
        "en_rel": "/guides/it-security/",
        "fr_rel": "/fr/guides/securite-dsi/",
        "en_title": "IT Architecture & Security Brief — MCPIdhall",
        "fr_title": "Fiche Architecture & Sécurité DSI — MCPIdhall",
        "en_meta": "One-page IT/CISO security brief covering per-user JWT isolation, anti-SSRF hardening, read-only mode, audit logging, and supply-chain security.",
        "fr_meta": "Fiche sécurité DSI d'une page : isolation JWT par utilisateur, anti-SSRF, mode lecture seule, audit JSON et sécurité supply-chain.",
    },
]


def _classify_domain_key(path: str) -> str:
    rel = re.sub(r"^/api/v1/", "", path).strip("/")
    parts = rel.split("/")
    if not parts or not parts[0]:
        return "about"
    root = parts[0]
    if root == "ideas" and len(parts) >= 3 and parts[1].startswith("{"):
        sub_key = f"ideas:{parts[2]}"
        if sub_key in _DOMAIN_KEY_TO_CLUSTER:
            return sub_key
    return root


def _strip_base(url: str, base_url: str) -> str:
    if url.startswith(base_url):
        return url[len(base_url) :]
    m = re.match(r"^https?://[^/]+(/.*)$", url)
    return m.group(1) if m else url


def _read_version() -> str:
    pyproject = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    return str(pyproject["project"]["version"])


def _group_endpoints_by_cluster(raw_ref: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    base_url = str(raw_ref["base_url"]).rstrip("/")
    details: dict[str, dict[str, Any]] = raw_ref["endpoint_details"]
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for entry in raw_ref["endpoints_index"]:
        ep_id = str(entry["link"]).rsplit("/", 1)[-1]
        ep = details.get(ep_id)
        if not ep:
            continue
        path = _strip_base(str(ep["url"]), base_url)
        domain_key = _classify_domain_key(path)
        cluster_slug = _DOMAIN_KEY_TO_CLUSTER.get(domain_key)
        if cluster_slug is None:
            raise ValueError(f"Unmapped IDhall API domain key '{domain_key}' for path '{path}'")
        grouped[cluster_slug].append(
            {
                "id": ep_id,
                "method": str(ep["method"]).upper(),
                "path": path,
                "title": str(ep.get("title", ep_id)),
                "description": str(ep.get("description", "")),
                "http_code": str((ep.get("default_response") or {}).get("http_code", 200)),
                "query_params": [str(q["name"]) for q in (ep.get("request_query_params") or []) if "name" in q],
                "payload_params": [
                    str(p["name"]) + ("*" if p.get("required") else "")
                    for fmt in (ep.get("request_payload_formats") or [])
                    for p in (fmt.get("params") or [])
                    if "name" in p
                ],
            }
        )
    for slug in grouped:
        grouped[slug].sort(key=lambda e: (e["path"], e["method"]))
    return grouped


def _write_file(output_dir: Path, rel_path: str, content: str) -> None:
    target = output_dir / rel_path.lstrip("/")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def _rel_to_file(rel_url: str) -> str:
    clean = rel_url.lstrip("/")
    if not clean:
        return "index.html"
    if clean.endswith("/"):
        return f"{clean}index.html"
    return clean


def _build_home_body(cfg: SiteConfig, lang: str, grouped: dict[str, list[dict[str, Any]]]) -> str:
    bp = cfg.base_path
    is_fr = lang == "fr"
    eyebrow = "Serveur MCP Open-Source · FastMCP · OpenAPI 3.1.0" if is_fr else "Open-Source MCP Server · FastMCP · OpenAPI 3.1.0"
    h1 = (
        "Connectez Claude, Cursor & Antigravity à l'API REST IDhall"
        if is_fr
        else "Connect Claude, Cursor & Antigravity to IDhall REST API v1"
    )
    lead = (
        "MCPIdhall expose 34 outils MCP typés et 100 % des 208 endpoints IDhall (Humanperf Software) en lecture/écriture avec RBAC JWT strict par utilisateur, spécification OpenAPI 3.1.0 et image Docker multi-arch durcie."
        if is_fr
        else "MCPIdhall exposes 34 strongly-typed MCP tools covering 100% of all 208 IDhall REST API v1 endpoints (Humanperf Software) with strict per-user JWT RBAC, OpenAPI 3.1.0, and hardened multi-arch Docker."
    )
    cta_api = "Explorer les 208 endpoints" if is_fr else "Explore All 208 Endpoints"
    cta_start = "Guide de démarrage" if is_fr else "Get Started"
    api_href = f"{bp}/fr/api/" if is_fr else f"{bp}/api/"
    guide_href = f"{bp}/fr/guides/guide-utilisateur/" if is_fr else f"{bp}/guides/user-guide/"

    stats = [
        ("208", "Endpoints API REST v1 couverts" if is_fr else "REST API v1 Endpoints Covered"),
        ("34", "Outils MCP typés (TDQS A)" if is_fr else "Typed MCP Tools (TDQS Grade A)"),
        ("125", "Schémas OpenAPI 3.1.0" if is_fr else "OpenAPI 3.1.0 Schemas"),
        ("0", "Secret partagé côté serveur" if is_fr else "Shared Server Credentials"),
    ]
    stats_html = "".join(f'<div class="stat"><strong>{v}</strong><span>{html.escape(lbl)}</span></div>' for v, lbl in stats)

    cluster_cards = []
    for cluster in DOMAIN_CLUSTERS:
        slug = cluster["slug"]
        info = cluster[lang]
        count = len(grouped.get(slug, []))
        href = f"{bp}/fr/api/{slug}/" if is_fr else f"{bp}/api/{slug}/"
        suffix = "endpoints"
        cluster_cards.append(
            f'<a class="card" href="{html.escape(href, quote=True)}">'
            f"<h3>{html.escape(info['nav'])}</h3>"
            f"<p>{html.escape(info['meta'])}</p>"
            f'<div class="card-meta">{count} {suffix} →</div></a>'
        )

    client_cards = []
    for client in CLIENT_GUIDES:
        cinfo = client[lang]
        href = f"{bp}/fr/clients/{client['slug']}/" if is_fr else f"{bp}/clients/{client['slug']}/"
        client_cards.append(
            f'<a class="card" href="{html.escape(href, quote=True)}">'
            f"<h3>{html.escape(cinfo['nav'])}</h3>"
            f"<p>{html.escape(cinfo['meta'])}</p></a>"
        )

    faq_html = "".join(
        f'<details class="faq-item"><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>'
        for q, a in FAQ_ITEMS[lang][:5]
    )
    faq_href = f"{bp}/fr/faq/" if is_fr else f"{bp}/faq/"
    faq_more = "Voir toutes les questions (10) →" if is_fr else "Read full FAQ (10 questions) →"
    qs_title = "Démarrage rapide (uvx & Docker)" if is_fr else "Quick Start (uvx & Docker)"
    domains_title = "Référence API REST IDhall v1 par domaine" if is_fr else "IDhall REST API v1 Reference by Domain"
    clients_title = "Guides d'intégration par client IA" if is_fr else "Integration Guides by AI Client"
    faq_title = "Questions fréquentes" if is_fr else "Frequently Asked Questions"

    return f"""
    <section class="hero">
      <span class="hero-eyebrow">{html.escape(eyebrow)}</span>
      <h1>{html.escape(h1)}</h1>
      <p class="lead">{html.escape(lead)}</p>
      <div class="btn-row">
        <a class="btn btn-primary" href="{html.escape(api_href, quote=True)}">{html.escape(cta_api)}</a>
        <a class="btn" href="{html.escape(guide_href, quote=True)}">{html.escape(cta_start)}</a>
        <a class="btn" href="{GITHUB_REPO_URL}" target="_blank" rel="noopener">GitHub</a>
        <a class="btn" href="{bp}/openapi.json">OpenAPI 3.1.0</a>
      </div>
    </section>
    <div class="stats-grid">{stats_html}</div>
    <section>
      <h2>{html.escape(qs_title)}</h2>
      <div class="card-grid">
        <div class="card">
          <h3>{"Local (stdio — uvx GitHub)" if is_fr else "Local (stdio — uvx GitHub)"}</h3>
          <pre><code>uvx --from git+https://github.com/smilebob/MCPIdhall mcp-idhall</code></pre>
          <p>{"Définissez IDHALL_API_TOKEN avec votre jeton JWT IDhall personnel." if is_fr else "Set IDHALL_API_TOKEN to your personal IDhall JWT token."}</p>
        </div>
        <div class="card">
          <h3>{"Serveur d'équipe (Docker / HTTP)" if is_fr else "Team Server (Docker / HTTP)"}</h3>
          <pre><code>docker run -d -p 127.0.0.1:8000:8000 \\
  -e IDHALL_ALLOWED_HOSTS="*.idhall.com" \\
  ghcr.io/smilebob/mcpidhall:latest</code></pre>
          <p>{"Chaque client transmet son propre en-tête Authorization: Bearer JWT." if is_fr else "Every client passes its own Authorization: Bearer JWT header."}</p>
        </div>
      </div>
    </section>
    <section>
      <h2>{html.escape(domains_title)}</h2>
      <div class="card-grid">{"".join(cluster_cards)}</div>
    </section>
    <section>
      <h2>{html.escape(clients_title)}</h2>
      <div class="card-grid">{"".join(client_cards)}</div>
    </section>
    <section>
      <h2>{html.escape(faq_title)}</h2>
      {faq_html}
      <p><a href="{html.escape(faq_href, quote=True)}">{html.escape(faq_more)}</a></p>
    </section>
    """


def _build_api_index_body(cfg: SiteConfig, lang: str, grouped: dict[str, list[dict[str, Any]]]) -> str:
    bp = cfg.base_path
    is_fr = lang == "fr"
    openapi_rel = f"{bp}/openapi.json"
    title = "Explorateur interactif OpenAPI 3.1.0 — API REST IDhall v1" if is_fr else "Interactive OpenAPI 3.1.0 Explorer — IDhall REST API v1"
    intro = (
        "Naviguez dans les 208 endpoints (128 chemins, 125 schémas typés) de l'API REST IDhall v1 via Scalar ou par domaine thématique indexable."
        if is_fr
        else "Browse all 208 IDhall REST API v1 endpoints (128 paths, 125 typed schemas) interactively with Scalar or by SEO domain cluster."
    )
    cards = []
    for cluster in DOMAIN_CLUSTERS:
        slug = cluster["slug"]
        info = cluster[lang]
        count = len(grouped.get(slug, []))
        href = f"{bp}/fr/api/{slug}/" if is_fr else f"{bp}/api/{slug}/"
        cards.append(
            f'<a class="card" href="{html.escape(href, quote=True)}">'
            f"<h3>{html.escape(info['nav'])}</h3>"
            f"<p>{html.escape(info['meta'])}</p>"
            f'<div class="card-meta">{count} endpoints →</div></a>'
        )
    return f"""
    <section class="hero">
      <span class="hero-eyebrow">OpenAPI 3.1.0 · 208 endpoints · 125 schemas</span>
      <h1>{html.escape(title)}</h1>
      <p class="lead">{html.escape(intro)}</p>
      <div class="btn-row">
        <a class="btn btn-primary" href="{openapi_rel}" download="idhall-openapi-3.1.0.json">{"Télécharger openapi.json" if is_fr else "Download openapi.json"}</a>
        <a class="btn" href="{bp}/{'fr/' if is_fr else ''}tools/">{"Voir les 34 outils MCP" if is_fr else "View 34 MCP Tools"}</a>
      </div>
    </section>
    <section>
      <h2>{"Domaines API REST IDhall v1" if is_fr else "IDhall REST API v1 Domains"}</h2>
      <div class="card-grid">{"".join(cards)}</div>
    </section>
    <section>
      <h2>{"Référence interactive (Scalar)" if is_fr else "Interactive Reference (Scalar)"}</h2>
      <div id="scalar-api-reference" data-url="{openapi_rel}"></div>
      <script id="api-reference" data-url="{openapi_rel}"></script>
      <script src="{SCALAR_CDN_URL}" defer></script>
      <noscript>
        <p>{"Activez JavaScript pour l'explorateur Scalar ou parcourez les pages par domaine ci-dessus." if is_fr else "Enable JavaScript for the interactive Scalar UI or browse the static domain pages above."}</p>
      </noscript>
    </section>
    """


def _build_cluster_body(
    cfg: SiteConfig,
    lang: str,
    cluster: dict[str, Any],
    endpoints: list[dict[str, Any]],
) -> str:
    bp = cfg.base_path
    is_fr = lang == "fr"
    info = cluster[lang]
    rows = []
    for ep in endpoints:
        m = ep["method"]
        badge_cls = f"badge badge-{m.lower()}"
        params = []
        if ep["query_params"]:
            params.append("Query: " + ", ".join(f"<code>{html.escape(p)}</code>" for p in ep["query_params"][:6]))
        if ep["payload_params"]:
            params.append("Body: " + ", ".join(f"<code>{html.escape(p)}</code>" for p in ep["payload_params"][:6]))
        param_html = "<br>".join(params) if params else "—"
        rows.append(
            f"<tr>"
            f'<td><span class="{badge_cls}">{html.escape(m)}</span></td>'
            f"<td><code>{html.escape(ep['path'])}</code></td>"
            f"<td>{html.escape(ep['title'])}</td>"
            f"<td>{param_html}</td>"
            f"<td><code>{html.escape(ep['http_code'])}</code></td>"
            f"</tr>"
        )
    tools_html = " ".join(f"<code>{html.escape(t)}</code>" for t in cluster["mcp_tools"])
    use_cases_html = "".join(f"<li>{html.escape(uc)}</li>" for uc in info["use_cases"])
    api_back = f"{bp}/fr/api/" if is_fr else f"{bp}/api/"
    return f"""
    <section class="hero">
      <span class="hero-eyebrow">{len(endpoints)} endpoints · API REST v1</span>
      <h1>{html.escape(info['title'])}</h1>
      <p class="lead">{html.escape(info['intro'])}</p>
      <div class="btn-row">
        <a class="btn btn-primary" href="{html.escape(api_back, quote=True)}">{"← Tous les domaines API" if is_fr else "← All API Domains"}</a>
        <a class="btn" href="{bp}/openapi.json">openapi.json</a>
      </div>
    </section>
    <section class="prose">
      <h2>{"Outils MCP associés" if is_fr else "Related MCP Tools"}</h2>
      <p>{tools_html}</p>
      <h2>{"Cas d'usage courants" if is_fr else "Common Use Cases"}</h2>
      <ul>{use_cases_html}</ul>
      <h3>{"Exemple de prompt IA" if is_fr else "Example AI Prompt"}</h3>
      <blockquote class="callout">{html.escape(info['prompt'])}</blockquote>
      <h2>{"Liste complète des endpoints" if is_fr else "Complete Endpoint Reference"} ({len(endpoints)})</h2>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>{"Méthode" if is_fr else "Method"}</th>
              <th>{"Chemin" if is_fr else "Path"}</th>
              <th>{"Description" if is_fr else "Summary"}</th>
              <th>{"Paramètres (* = requis)" if is_fr else "Parameters (* = required)"}</th>
              <th>HTTP</th>
            </tr>
          </thead>
          <tbody>{"".join(rows)}</tbody>
        </table>
      </div>
    </section>
    """


def _build_tools_body(lang: str) -> str:
    is_fr = lang == "fr"
    sections = []
    for cat in MCP_TOOL_CATEGORIES:
        heading = cat[lang]
        rows = []
        for tool_name, mode, endpoint, desc_en, desc_fr in cat["tools"]:
            desc = desc_fr if is_fr else desc_en
            rows.append(
                f"<tr>"
                f"<td><code>{html.escape(tool_name)}</code></td>"
                f'<td><span class="badge badge-{html.escape(mode)}">{html.escape(mode)}</span></td>'
                f"<td><code>{html.escape(endpoint)}</code></td>"
                f"<td>{html.escape(desc)}</td>"
                f"</tr>"
            )
        sections.append(
            f'<section><h2>{html.escape(heading)}</h2>'
            f'<div class="table-wrap"><table><thead><tr>'
            f"<th>{'Outil MCP' if is_fr else 'MCP Tool'}</th>"
            f"<th>{'Mode' if is_fr else 'Safety'}</th>"
            f"<th>{'Endpoint REST' if is_fr else 'REST Endpoint'}</th>"
            f"<th>Description</th>"
            f"</tr></thead><tbody>{''.join(rows)}</tbody></table></div></section>"
        )
    return f"""
    <section class="hero">
      <span class="hero-eyebrow">34 MCP Tools · TDQS Grade A (4.1/5.0)</span>
      <h1>{"Catalogue des 34 outils MCP — MCPIdhall" if is_fr else "Complete Catalog of 34 MCP Tools — MCPIdhall"}</h1>
      <p class="lead">{"33 outils métier fortement typés avec annotations MCP 2025 + l'outil universel idhall_api_request couvrant 100 % des 208 endpoints IDhall." if is_fr else "33 strongly-typed domain tools with MCP 2025 safety annotations plus the universal idhall_api_request escape hatch covering all 208 IDhall endpoints."}</p>
    </section>
    {"".join(sections)}
    """


def _build_client_body(cfg: SiteConfig, lang: str, client: dict[str, Any]) -> str:
    bp = cfg.base_path
    is_fr = lang == "fr"
    info = client[lang]
    steps_html = "".join(f"<li><strong>{html.escape(t)}</strong> — {html.escape(d)}</li>" for t, d in info["steps"])
    other_links = []
    for other in CLIENT_GUIDES:
        ohref = f"{bp}/fr/clients/{other['slug']}/" if is_fr else f"{bp}/clients/{other['slug']}/"
        other_links.append(
            f'<a class="card" href="{html.escape(ohref, quote=True)}"><h3>{html.escape(other[lang]["nav"])}</h3>'
            f"<p>{html.escape(other[lang]['meta'])}</p></a>"
        )
    return f"""
    <section class="hero">
      <span class="hero-eyebrow">{"Guide d'intégration client IA" if is_fr else "AI Client Integration Guide"}</span>
      <h1>{html.escape(info['h1'])}</h1>
      <p class="lead">{html.escape(info['lead'])}</p>
      <p><strong>{"Fichier de configuration :" if is_fr else "Configuration file:"}</strong> {html.escape(info['config_path'])}</p>
    </section>
    <section class="prose">
      <h2>{"Installation étape par étape" if is_fr else "Step-by-Step Setup"}</h2>
      <ol>{steps_html}</ol>
      <h2>{"Option 1 — Mode local (stdio / uvx)" if is_fr else "Option 1 — Local Mode (stdio / uvx)"}</h2>
      <pre><code class="language-json">{html.escape(info['local_snippet'])}</code></pre>
      <h2>{"Option 2 — Serveur d'équipe distant (streamable-http)" if is_fr else "Option 2 — Remote Team Server (streamable-http)"}</h2>
      <pre><code>{html.escape(info['remote_snippet'])}</code></pre>
    </section>
    <section>
      <h2>{"Autres clients IA compatibles" if is_fr else "Other Supported AI Clients"}</h2>
      <div class="card-grid">{"".join(other_links)}</div>
    </section>
    """


def _build_faq_body(lang: str) -> str:
    is_fr = lang == "fr"
    items_html = "".join(
        f'<details class="faq-item" open><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>'
        for q, a in FAQ_ITEMS[lang]
    )
    return f"""
    <section class="hero">
      <span class="hero-eyebrow">FAQ · SEO &amp; GEO</span>
      <h1>{"Questions fréquentes — MCPIdhall & API IDhall" if is_fr else "Frequently Asked Questions — MCPIdhall & IDhall API"}</h1>
      <p class="lead">{"Réponses directes sur la connexion IA à IDhall (Humanperf), OpenAPI 3.1.0, Docker, sécurité JWT et déploiement on-premise." if is_fr else "Direct answers on connecting AI assistants to IDhall (Humanperf), OpenAPI 3.1.0, Docker, JWT RBAC security, and on-premise deployments."}</p>
    </section>
    <section>{items_html}</section>
    """


def _build_llms_txt(cfg: SiteConfig, grouped: dict[str, list[dict[str, Any]]]) -> str:
    base = cfg.base_url.rstrip("/")
    lines = [
        "# MCPIdhall",
        "",
        "> Open-source FastMCP Model Context Protocol (MCP) server for the IDhall REST API v1 (Humanperf Software) with per-user JWT RBAC, 34 typed tools, 208 endpoints, OpenAPI 3.1.0, uvx, and multi-arch Docker.",
        "",
        "## Primary Pages",
        f"- [Home (EN)]({base}/)",
        f"- [Accueil (FR)]({base}/fr/)",
        f"- [Interactive OpenAPI 3.1.0 Explorer (EN)]({base}/api/)",
        f"- [Explorateur OpenAPI 3.1.0 (FR)]({base}/fr/api/)",
        f"- [34 MCP Tools Catalog (EN)]({base}/tools/)",
        f"- [OpenAPI 3.1.0 JSON]({base}/openapi.json)",
        f"- [Full Single-File Digest (llms-full.txt)]({base}/llms-full.txt)",
        f"- [FAQ (EN)]({base}/faq/) · [FAQ (FR)]({base}/fr/faq/)",
        "",
        "## API Domain References",
    ]
    for cluster in DOMAIN_CLUSTERS:
        slug = cluster["slug"]
        count = len(grouped.get(slug, []))
        lines.append(f"- [{cluster['en']['nav']} ({count} endpoints)]({base}/api/{slug}/)")
    lines.extend(
        [
            "",
            "## Client Guides & Docs",
            f"- [Claude Desktop & Code]({base}/clients/claude/)",
            f"- [Cursor, Windsurf & VS Code]({base}/clients/cursor-vscode/)",
            f"- [Google Antigravity]({base}/clients/antigravity/)",
            f"- [User Guide (EN)]({base}/guides/user-guide/) · [Guide Utilisateur (FR)]({base}/fr/guides/guide-utilisateur/)",
            f"- [Docker & Portainer (EN)]({base}/guides/docker-portainer/) · [FR]({base}/fr/guides/docker-portainer/)",
            f"- [IT Security Brief (EN)]({base}/guides/it-security/) · [Fiche DSI (FR)]({base}/fr/guides/securite-dsi/)",
            "",
            "## Source & Packages",
            f"- Repository: {GITHUB_REPO_URL}",
            "- Zero-Clone CLI: `uvx --from git+https://github.com/smilebob/MCPIdhall mcp-idhall`",
            "- Container Image: ghcr.io/smilebob/mcpidhall:latest",
            f"- Glama Directory: {GLAMA_URL}",
        ]
    )
    return "\n".join(lines) + "\n"


def _build_llms_full_txt(cfg: SiteConfig, grouped: dict[str, list[dict[str, Any]]]) -> str:
    base = cfg.base_url.rstrip("/")
    lines = [
        f"# MCPIdhall v{cfg.version} — Complete Knowledge Digest (llms-full.txt)",
        "",
        "> Community open-source FastMCP server for the IDhall REST API v1 (Humanperf Software). Not affiliated with Humanperf Software.",
        f"> Website: {base}/ | Repo: {GITHUB_REPO_URL} | OpenAPI: {base}/openapi.json | License: Apache-2.0",
        "",
        "## Quick Start",
        "- Local zero-clone (GitHub): `uvx --from git+https://github.com/smilebob/MCPIdhall mcp-idhall` (env: `IDHALL_API_TOKEN=<your_idhall_jwt_token>`)",
        "- Local source: `git clone https://github.com/smilebob/MCPIdhall.git && cd MCPIdhall && uv sync`",
        "- Docker multi-user HTTP: `docker run -d -p 127.0.0.1:8000:8000 -e IDHALL_ALLOWED_HOSTS='*.idhall.com' ghcr.io/smilebob/mcpidhall:latest`",
        "",
        "## Security Invariants",
        "- Per-user JWT RBAC: zero shared credentials in HTTP/SSE modes.",
        "- Anti-SSRF: HTTPS only, port 443 default, *.idhall.com allowlist, private/CGNAT/loopback/metadata blocked unless IDHALL_ALLOW_PRIVATE_NETWORKS=true.",
        "- Read-only mode: IDHALL_READ_ONLY=true blocks all POST/PUT/PATCH/DELETE (HTTP 403).",
        "- Audit logging: structured JSON to stderr (zero tokens or payloads).",
        "- Supply chain: SHA-pinned GitHub Actions, SPDX SBOM, SLSA build provenance, 0 Trivy CRITICAL/HIGH CVEs.",
        "",
        "## 34 MCP Tools",
    ]
    for cat in MCP_TOOL_CATEGORIES:
        lines.append(f"### {cat['en']}")
        for name, mode, endpoint, desc_en, _ in cat["tools"]:
            lines.append(f"- `{name}` ({mode}) — `{endpoint}`: {desc_en}")
    lines.append("")
    lines.append("## 208 IDhall REST API v1 Endpoints by Domain")
    for cluster in DOMAIN_CLUSTERS:
        eps = grouped.get(cluster["slug"], [])
        lines.append(f"### {cluster['en']['nav']} ({len(eps)} endpoints)")
        lines.append(cluster["en"]["intro"])
        for ep in eps:
            lines.append(f"- `{ep['method']} {ep['path']}` — {ep['title']}")
        lines.append("")
    lines.append("## FAQ (EN)")
    for q, a in FAQ_ITEMS["en"]:
        lines.append(f"### {q}\n{a}\n")
    lines.append("## FAQ (FR)")
    for q, a in FAQ_ITEMS["fr"]:
        lines.append(f"### {q}\n{a}\n")
    return "\n".join(lines)


def _build_sitemap(cfg: SiteConfig, entries: list[tuple[str, str, str]]) -> str:
    """Build XML sitemap with mutual xhtml:link hreflang alternates."""
    base = cfg.base_url.rstrip("/")
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]
    for rel, alt_en, alt_fr in entries:
        lines.append("  <url>")
        lines.append(f"    <loc>{html.escape(base + rel)}</loc>")
        lines.append(f"    <lastmod>{cfg.lastmod}</lastmod>")
        lines.append(f'    <xhtml:link rel="alternate" hreflang="en" href="{html.escape(base + alt_en)}"/>')
        lines.append(f'    <xhtml:link rel="alternate" hreflang="fr" href="{html.escape(base + alt_fr)}"/>')
        lines.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{html.escape(base + alt_en)}"/>')
        lines.append("  </url>")
    lines.append("</urlset>\n")
    return "\n".join(lines)


def _build_robots(cfg: SiteConfig) -> str:
    base = cfg.base_url.rstrip("/")
    return (
        "User-agent: *\nAllow: /\n\n"
        "User-agent: GPTBot\nAllow: /\n\n"
        "User-agent: OAI-SearchBot\nAllow: /\n\n"
        "User-agent: ClaudeBot\nAllow: /\n\n"
        "User-agent: PerplexityBot\nAllow: /\n\n"
        "User-agent: Google-Extended\nAllow: /\n\n"
        f"Sitemap: {base}/sitemap.xml\n"
    )


def _build_server_card(cfg: SiteConfig) -> str:
    """Build static MCP Server Card JSON conforming to server-card.schema.json."""
    base = cfg.base_url.rstrip("/")
    card = {
        "$schema": "https://static.modelcontextprotocol.io/schemas/v1/server-card.schema.json",
        "name": "io.github.smilebob/mcp-idhall",
        "version": cfg.version,
        "title": "MCPIdhall — IDhall REST API v1 MCP Server",
        "description": (
            "Open-source FastMCP read/write MCP server for the IDhall REST API v1 "
            "(Humanperf Software) — 34 typed tools, all 208 endpoints, OpenAPI 3.1.0, "
            "per-user JWT RBAC, and multi-arch Docker."
        ),
        "websiteUrl": f"{base}/",
        "repository": GITHUB_REPO_URL,
        "icons": [{"src": f"{base}/assets/favicon.svg", "mimeType": "image/svg+xml"}],
    }
    return json.dumps(card, ensure_ascii=False, indent=2) + "\n"


def _build_ai_catalog(cfg: SiteConfig) -> str:
    """Build .well-known/ai-catalog.json for agentic discovery (PulseMCP, AI registries)."""
    base = cfg.base_url.rstrip("/")
    catalog_doc = {
        "specVersion": "1.0",
        "host": {
            "displayName": "MCPIdhall",
            "identifier": "did:web:smilebob.github.io",
        },
        "entries": [
            {
                "identifier": "urn:air:smilebob.github.io:mcp:mcp-idhall",
                "displayName": "MCPIdhall — IDhall REST API v1 MCP Server",
                "type": "application/mcp-server-card+json",
                "url": f"{base}/.well-known/mcp/server-card.json",
                "description": (
                    "Open-source FastMCP read/write MCP server for the IDhall REST API v1 "
                    "(Humanperf Software) covering all 208 endpoints through 34 typed tools "
                    "with strict per-user JWT RBAC, anti-SSRF hardening, and multi-arch Docker."
                ),
                "representativeQueries": [
                    "connect Claude Desktop or Cursor to IDhall REST API",
                    "manage IDhall initiatives and action plan tasks via MCP",
                    "connecter Claude ou Antigravity à l'API REST IDhall Humanperf",
                ],
                "tags": ["mcp", "fastmcp", "idhall", "humanperf", "openapi", "docker", "jwt"],
            },
            {
                "identifier": "urn:air:smilebob.github.io:openapi:idhall-v1",
                "displayName": "IDhall REST API v1 OpenAPI 3.1.0 Specification",
                "type": "application/vnd.oai.openapi+json",
                "url": f"{base}/openapi.json",
                "description": (
                    "Complete OpenAPI 3.1.0 schema covering all 208 IDhall REST API v1 "
                    "endpoints (128 paths and 125 typed schemas)."
                ),
                "representativeQueries": [
                    "IDhall REST API OpenAPI 3.1.0 Swagger specification",
                    "spécification OpenAPI Swagger de l'API REST IDhall v1",
                ],
                "tags": ["openapi", "swagger", "idhall", "rest-api", "humanperf"],
            },
        ],
    }
    return json.dumps(catalog_doc, ensure_ascii=False, indent=2) + "\n"


def _build_atom_feed(cfg: SiteConfig) -> str:
    """Build Atom 1.0 feed (feed.xml) listing key bilingual SEO/GEO pages."""
    base = cfg.base_url.rstrip("/")
    updated = f"{cfg.lastmod}T00:00:00Z"
    entries = [
        ("/", "MCPIdhall — FastMCP Server for IDhall REST API v1", "34 typed MCP tools, 208 endpoints, OpenAPI 3.1.0, per-user JWT RBAC, uvx & multi-arch Docker."),
        ("/fr/", "MCPIdhall — Serveur FastMCP pour l'API REST IDhall v1", "34 outils MCP typés, 208 endpoints, OpenAPI 3.1.0, RBAC JWT, uvx et Docker multi-arch."),
        ("/api/", "IDhall REST API v1 OpenAPI 3.1.0 Explorer", "Interactive Scalar explorer for all 208 IDhall REST API v1 endpoints (128 paths, 125 schemas)."),
        ("/fr/api/", "Explorateur OpenAPI 3.1.0 API REST IDhall v1", "Explorateur interactif Scalar des 208 endpoints de l'API REST IDhall v1."),
        ("/tools/", "34 MCP Tools Catalog — MCPIdhall", "Complete catalog of 33 domain tools + universal idhall_api_request covering 208 endpoints."),
        ("/guides/it-security/", "IT Architecture & Security Brief", "Per-user JWT isolation, anti-SSRF hardening, read-only mode, audit logs, and supply-chain security."),
        ("/guides/docker-portainer/", "Docker, Portainer & NPM Deployment Guide", "Hardened multi-user Streamable HTTP deployment behind Nginx Proxy Manager."),
        ("/clients/claude/", "Connect Claude Desktop & Claude Code to IDhall", "Step-by-step setup via uvx from GitHub or remote Streamable HTTP."),
        ("/clients/cursor-vscode/", "Connect Cursor, Windsurf & VS Code to IDhall", "Configure MCPIdhall in .cursor/mcp.json and .vscode/mcp.json."),
        ("/clients/antigravity/", "Connect Google Antigravity to IDhall (+ Skill)", "One-prompt setup with the canonical idhall agent skill."),
    ]
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<feed xmlns="http://www.w3.org/2005/Atom">',
        "  <title>MCPIdhall — IDhall REST API v1 &amp; MCP Server</title>",
        f"  <id>{html.escape(base)}/</id>",
        f"  <updated>{updated}</updated>",
        f'  <link href="{html.escape(base)}/feed.xml" rel="self" type="application/atom+xml"/>',
        f'  <link href="{html.escape(base)}/" rel="alternate" type="text/html"/>',
        "  <author><name>MCPIdhall Open-Source Project</name></author>",
    ]
    for rel, title, summary in entries:
        url = f"{base}{rel}"
        lines.extend(
            [
                "  <entry>",
                f"    <title>{html.escape(title)}</title>",
                f"    <id>{html.escape(url)}</id>",
                f'    <link href="{html.escape(url)}"/>',
                f"    <updated>{updated}</updated>",
                f"    <summary>{html.escape(summary)}</summary>",
                "  </entry>",
            ]
        )
    lines.append("</feed>\n")
    return "\n".join(lines)


def build_site(
    output_dir: Path,
    *,
    base_url: str = DEFAULT_BASE_URL,
    google_verification: str = "",
    bing_verification: str = "",
    indexnow_key: str = "",
) -> dict[str, int]:
    """Generate the complete bilingual SEO/GEO static site into output_dir."""
    if indexnow_key and not INDEXNOW_KEY_RE.match(indexnow_key):
        raise ValueError("Invalid IndexNow key: must match ^[A-Za-z0-9\\-]{8,128}$")

    parsed = urlparse(base_url.rstrip("/"))
    base_path = parsed.path.rstrip("/")
    version = _read_version()
    lastmod = datetime.now(UTC).strftime("%Y-%m-%d")
    cfg = SiteConfig(
        base_url=base_url.rstrip("/"),
        base_path=base_path,
        version=version,
        lastmod=lastmod,
        google_verification=google_verification.strip(),
        bing_verification=bing_verification.strip(),
        indexnow_key=indexnow_key.strip(),
    )

    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    raw_ref = json.loads((REPO_ROOT / "docs" / "idhall_api_reference.json").read_text(encoding="utf-8"))
    grouped = _group_endpoints_by_cluster(raw_ref)
    total_endpoints = sum(len(v) for v in grouped.values())

    # Static assets
    _write_file(output_dir, "assets/style.css", CRITICAL_CSS)
    _write_file(output_dir, "assets/favicon.svg", FAVICON_SVG)
    shutil.copy2(REPO_ROOT / "docs" / "assets" / "social-preview.png", output_dir / "assets" / "social-preview.png")
    shutil.copy2(REPO_ROOT / "docs" / "openapi.json", output_dir / "openapi.json")
    _write_file(output_dir, ".nojekyll", "")

    sitemap_entries: list[tuple[str, str, str]] = []

    def emit(
        *,
        lang: str,
        rel: str,
        alt_en: str,
        alt_fr: str,
        title: str,
        description: str,
        body_html: str,
        breadcrumbs: list[tuple[str, str]] | None = None,
        json_ld: list[dict[str, Any]] | None = None,
        og_type: str = "website",
    ) -> None:
        html_doc = render_page(
            cfg=cfg,
            lang=lang,
            title=title,
            description=description,
            canonical_rel=rel,
            alt_en_rel=alt_en,
            alt_fr_rel=alt_fr,
            body_html=body_html,
            breadcrumbs=breadcrumbs,
            json_ld=json_ld,
            og_type=og_type,
        )
        _write_file(output_dir, _rel_to_file(rel), html_doc)
        sitemap_entries.append((rel, alt_en, alt_fr))

    # 1. Home pages
    en_home_desc = "Open-source FastMCP server for the IDhall REST API v1 (Humanperf): 34 MCP tools, 208 endpoints, OpenAPI 3.1.0, per-user JWT RBAC, uvx & Docker."
    fr_home_desc = "Serveur FastMCP open-source pour l'API REST IDhall v1 (Humanperf) : 34 outils MCP, 208 endpoints, OpenAPI 3.1.0, RBAC JWT, uvx et Docker."
    emit(
        lang="en",
        rel="/",
        alt_en="/",
        alt_fr="/fr/",
        title="MCPIdhall — FastMCP Server for IDhall REST API v1 & OpenAPI",
        description=en_home_desc,
        body_html=_build_home_body(cfg, "en", grouped),
        json_ld=[website_ld(cfg), software_app_ld(cfg, en_home_desc, "en"), faq_ld(FAQ_ITEMS["en"][:5])],
    )
    emit(
        lang="fr",
        rel="/fr/",
        alt_en="/",
        alt_fr="/fr/",
        title="MCPIdhall — Serveur FastMCP pour l'API REST IDhall v1",
        description=fr_home_desc,
        body_html=_build_home_body(cfg, "fr", grouped),
        json_ld=[website_ld(cfg), software_app_ld(cfg, fr_home_desc, "fr"), faq_ld(FAQ_ITEMS["fr"][:5])],
    )

    # 2. Interactive OpenAPI Explorer
    api_en_desc = "Interactive Scalar OpenAPI 3.1.0 explorer for all 208 IDhall REST API v1 endpoints (128 paths, 125 schemas) with direct JSON download."
    api_fr_desc = "Explorateur interactif Scalar OpenAPI 3.1.0 des 208 endpoints de l'API REST IDhall v1 (128 chemins, 125 schémas) avec téléchargement JSON."
    emit(
        lang="en",
        rel="/api/",
        alt_en="/api/",
        alt_fr="/fr/api/",
        title="IDhall REST API v1 OpenAPI 3.1.0 Explorer — MCPIdhall",
        description=api_en_desc,
        body_html=_build_api_index_body(cfg, "en", grouped),
        breadcrumbs=[("Home", f"{base_path}/"), ("API Explorer", f"{base_path}/api/")],
        json_ld=[
            {"@context": "https://schema.org", "@type": "WebAPI", "name": "IDhall REST API v1", "documentation": f"{cfg.base_url}/api/", "description": api_en_desc},
            breadcrumb_ld(cfg.base_url, [("Home", "/"), ("API Explorer", "/api/")]),
        ],
    )
    emit(
        lang="fr",
        rel="/fr/api/",
        alt_en="/api/",
        alt_fr="/fr/api/",
        title="Explorateur OpenAPI 3.1.0 API REST IDhall v1 — MCPIdhall",
        description=api_fr_desc,
        body_html=_build_api_index_body(cfg, "fr", grouped),
        breadcrumbs=[("Accueil", f"{base_path}/fr/"), ("API OpenAPI", f"{base_path}/fr/api/")],
        json_ld=[
            {"@context": "https://schema.org", "@type": "WebAPI", "name": "API REST IDhall v1", "documentation": f"{cfg.base_url}/fr/api/", "description": api_fr_desc},
            breadcrumb_ld(cfg.base_url, [("Accueil", "/fr/"), ("API OpenAPI", "/fr/api/")]),
        ],
    )

    # 3. 10 EN + 10 FR API Domain Cluster pages
    for cluster in DOMAIN_CLUSTERS:
        slug = cluster["slug"]
        eps = grouped.get(slug, [])
        en_rel, fr_rel = f"/api/{slug}/", f"/fr/api/{slug}/"
        for lang, rel, home_lbl, api_lbl in (
            ("en", en_rel, "Home", "API Explorer"),
            ("fr", fr_rel, "Accueil", "API OpenAPI"),
        ):
            info = cluster[lang]
            home_rel = "/" if lang == "en" else "/fr/"
            api_rel = "/api/" if lang == "en" else "/fr/api/"
            emit(
                lang=lang,
                rel=rel,
                alt_en=en_rel,
                alt_fr=fr_rel,
                title=info["title"],
                description=info["meta"],
                body_html=_build_cluster_body(cfg, lang, cluster, eps),
                breadcrumbs=[(home_lbl, f"{base_path}{home_rel}"), (api_lbl, f"{base_path}{api_rel}"), (info["nav"], f"{base_path}{rel}")],
                json_ld=[
                    {"@context": "https://schema.org", "@type": "TechArticle", "headline": info["title"], "description": info["meta"], "inLanguage": lang},
                    {"@context": "https://schema.org", "@type": "WebAPI", "name": info["title"], "documentation": f"{cfg.base_url}{rel}"},
                    breadcrumb_ld(cfg.base_url, [(home_lbl, home_rel), (api_lbl, api_rel), (info["nav"], rel)]),
                ],
                og_type="article",
            )

    # 4. 34 MCP Tools Catalog
    tools_en_desc = "Browse all 34 strongly-typed MCPIdhall tools (read-only, write, destructive, local) covering 100% of the 208 IDhall REST API v1 endpoints."
    tools_fr_desc = "Consultez les 34 outils MCPIdhall fortement typés (lecture, écriture, destructif, local) couvrant 100 % des 208 endpoints API REST IDhall v1."
    emit(
        lang="en",
        rel="/tools/",
        alt_en="/tools/",
        alt_fr="/fr/tools/",
        title="34 MCP Tools Catalog for IDhall REST API — MCPIdhall",
        description=tools_en_desc,
        body_html=_build_tools_body("en"),
        breadcrumbs=[("Home", f"{base_path}/"), ("34 Tools", f"{base_path}/tools/")],
        json_ld=[software_app_ld(cfg, tools_en_desc, "en"), breadcrumb_ld(cfg.base_url, [("Home", "/"), ("34 Tools", "/tools/")])],
    )
    emit(
        lang="fr",
        rel="/fr/tools/",
        alt_en="/tools/",
        alt_fr="/fr/tools/",
        title="Catalogue des 34 outils MCP IDhall — MCPIdhall",
        description=tools_fr_desc,
        body_html=_build_tools_body("fr"),
        breadcrumbs=[("Accueil", f"{base_path}/fr/"), ("34 Outils", f"{base_path}/fr/tools/")],
        json_ld=[software_app_ld(cfg, tools_fr_desc, "fr"), breadcrumb_ld(cfg.base_url, [("Accueil", "/fr/"), ("34 Outils", "/fr/tools/")])],
    )

    # 5. 3 EN + 3 FR AI Client Guides
    for client in CLIENT_GUIDES:
        slug = client["slug"]
        en_rel, fr_rel = f"/clients/{slug}/", f"/fr/clients/{slug}/"
        for lang, rel, home_lbl in (("en", en_rel, "Home"), ("fr", fr_rel, "Accueil")):
            info = client[lang]
            home_rel = "/" if lang == "en" else "/fr/"
            howto = {
                "@context": "https://schema.org",
                "@type": "HowTo",
                "name": info["h1"],
                "description": info["meta"],
                "step": [
                    {"@type": "HowToStep", "position": idx + 1, "name": step_t, "text": step_d}
                    for idx, (step_t, step_d) in enumerate(info["steps"])
                ],
            }
            emit(
                lang=lang,
                rel=rel,
                alt_en=en_rel,
                alt_fr=fr_rel,
                title=info["title"],
                description=info["meta"],
                body_html=_build_client_body(cfg, lang, client),
                breadcrumbs=[(home_lbl, f"{base_path}{home_rel}"), (info["nav"], f"{base_path}{rel}")],
                json_ld=[
                    howto,
                    {"@context": "https://schema.org", "@type": "TechArticle", "headline": info["h1"], "description": info["meta"], "inLanguage": lang},
                    breadcrumb_ld(cfg.base_url, [(home_lbl, home_rel), (info["nav"], rel)]),
                ],
                og_type="article",
            )

    # 6. 3 EN + 3 FR Guides rendered from Markdown docs
    for spec in _GUIDE_SPECS:
        for lang, src_rel, rel, title_k, meta_k, home_lbl in (
            ("en", spec["en_src"], spec["en_rel"], "en_title", "en_meta", "Home"),
            ("fr", spec["fr_src"], spec["fr_rel"], "fr_title", "fr_meta", "Accueil"),
        ):
            md_text = (REPO_ROOT / src_rel).read_text(encoding="utf-8")
            rendered = render_markdown(md_text, lang=lang, base_path=base_path)
            home_rel = "/" if lang == "en" else "/fr/"
            body = f'<article class="prose"><h1>{html.escape(spec[title_k])}</h1>{rendered}</article>'
            emit(
                lang=lang,
                rel=rel,
                alt_en=spec["en_rel"],
                alt_fr=spec["fr_rel"],
                title=spec[title_k],
                description=spec[meta_k],
                body_html=body,
                breadcrumbs=[(home_lbl, f"{base_path}{home_rel}"), (spec[title_k].split(" — ")[0], f"{base_path}{rel}")],
                json_ld=[
                    {"@context": "https://schema.org", "@type": "TechArticle", "headline": spec[title_k], "description": spec[meta_k], "inLanguage": lang},
                    breadcrumb_ld(cfg.base_url, [(home_lbl, home_rel), (spec[title_k].split(" — ")[0], rel)]),
                ],
                og_type="article",
            )

    # 7. FAQ pages
    faq_en_desc = "Frequently asked questions about MCPIdhall, IDhall REST API v1 OpenAPI 3.1.0, Claude/Cursor/Antigravity setup, JWT RBAC, Docker, and on-premise SSRF."
    faq_fr_desc = "Questions fréquentes sur MCPIdhall, la spec OpenAPI 3.1.0 de l'API REST IDhall v1, Claude/Cursor/Antigravity, JWT RBAC, Docker et on-premise."
    emit(
        lang="en",
        rel="/faq/",
        alt_en="/faq/",
        alt_fr="/fr/faq/",
        title="FAQ — MCPIdhall & IDhall REST API v1",
        description=faq_en_desc,
        body_html=_build_faq_body("en"),
        breadcrumbs=[("Home", f"{base_path}/"), ("FAQ", f"{base_path}/faq/")],
        json_ld=[faq_ld(FAQ_ITEMS["en"]), breadcrumb_ld(cfg.base_url, [("Home", "/"), ("FAQ", "/faq/")])],
    )
    emit(
        lang="fr",
        rel="/fr/faq/",
        alt_en="/faq/",
        alt_fr="/fr/faq/",
        title="FAQ — MCPIdhall & API REST IDhall v1",
        description=faq_fr_desc,
        body_html=_build_faq_body("fr"),
        breadcrumbs=[("Accueil", f"{base_path}/fr/"), ("FAQ", f"{base_path}/fr/faq/")],
        json_ld=[faq_ld(FAQ_ITEMS["fr"]), breadcrumb_ld(cfg.base_url, [("Accueil", "/fr/"), ("FAQ", "/fr/faq/")])],
    )

    # 8. 404.html (excluded from sitemap)
    not_found_body = f"""
    <section class="hero">
      <span class="hero-eyebrow">HTTP 404</span>
      <h1>Page not found / Page introuvable</h1>
      <p class="lead">The requested documentation page does not exist. La page demandée n'existe pas.</p>
      <div class="btn-row">
        <a class="btn btn-primary" href="{base_path}/">English Home</a>
        <a class="btn" href="{base_path}/fr/">Accueil français</a>
        <a class="btn" href="{base_path}/api/">API Explorer</a>
      </div>
    </section>
    """
    _write_file(
        output_dir,
        "404.html",
        render_page(
            cfg=cfg,
            lang="en",
            title="404 — Page Not Found | MCPIdhall",
            description="Page not found on the MCPIdhall documentation site.",
            canonical_rel="/404.html",
            alt_en_rel="/",
            alt_fr_rel="/fr/",
            body_html=not_found_body,
            robots="noindex,follow",
        ),
    )

    # 9. Crawler, GEO, AI catalog & Atom feed files
    _write_file(output_dir, "sitemap.xml", _build_sitemap(cfg, sitemap_entries))
    _write_file(output_dir, "robots.txt", _build_robots(cfg))
    _write_file(output_dir, "llms.txt", _build_llms_txt(cfg, grouped))
    _write_file(output_dir, "llms-full.txt", _build_llms_full_txt(cfg, grouped))
    _write_file(output_dir, ".well-known/mcp/server-card.json", _build_server_card(cfg))
    _write_file(output_dir, ".well-known/ai-catalog.json", _build_ai_catalog(cfg))
    _write_file(output_dir, "feed.xml", _build_atom_feed(cfg))
    if cfg.indexnow_key:
        _write_file(output_dir, f"{cfg.indexnow_key}.txt", cfg.indexnow_key)

    return {"pages": len(sitemap_entries), "endpoints": total_endpoints, "clusters": len(DOMAIN_CLUSTERS)}
