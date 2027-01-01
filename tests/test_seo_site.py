"""Tests for the pure-Python SEO/GEO static site generator, IndexNow ping, and wheel catalog fallback."""

from __future__ import annotations

import asyncio
import importlib.util
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import pytest

from mcp_idhall import catalog
from mcp_idhall.server import mcp

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from seo_site.builder import DEFAULT_BASE_URL, build_site  # noqa: E402

_JWT_RE = re.compile(r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")
_TENANT_URL_RE = re.compile(r"https?://([a-zA-Z0-9-]+)\.idhall\.com")
_ALLOWED_TENANTS = {
    "example",
    "mon-entreprise",
    "my-company",
    "your-company",
    "votre-entreprise",
    "demo",
    "tenant-a",
    "tenant-b",
    "acme",
}
_JSON_LD_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.DOTALL)
_ATTR_URL_RE = re.compile(r'(?:href|src)="([^"]+)"')
_TITLE_RE = re.compile(r"<title>(.*?)</title>", re.DOTALL)
_DESC_RE = re.compile(r'<meta name="description" content="([^"]*)"')
_CANON_RE = re.compile(r'<link rel="canonical" href="([^"]+)"')
_HREFLANG_RE = re.compile(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"')


def _url_to_local_file(site_dir: Path, base_path: str, url_or_href: str) -> Path | None:
    parsed = urlparse(url_or_href)
    if parsed.scheme in ("http", "https", "mailto"):
        if not url_or_href.startswith(DEFAULT_BASE_URL):
            return None
        path = parsed.path
    else:
        path = parsed.path
    if not path or path.startswith("#"):
        return None
    if base_path and path.startswith(base_path):
        rel = path[len(base_path) :]
    else:
        rel = path
    rel = rel.lstrip("/")
    if not rel or path.endswith("/"):
        return site_dir / rel / "index.html"
    return site_dir / rel


def test_build_site_seo_hreflang_jsonld_links_and_coverage(tmp_path: Path) -> None:
    """Validate every generated HTML page, hreflang target, JSON-LD block, internal link, and 208/34 coverage."""
    stats = build_site(tmp_path, base_url=DEFAULT_BASE_URL)
    assert stats["clusters"] == 10
    assert stats["endpoints"] == 208
    assert stats["pages"] >= 36

    base_path = urlparse(DEFAULT_BASE_URL).path.rstrip("/")

    # Static & GEO artifacts exist
    for rel in (
        ".nojekyll",
        "assets/style.css",
        "assets/favicon.svg",
        "assets/social-preview.png",
        "openapi.json",
        "robots.txt",
        "sitemap.xml",
        "llms.txt",
        "llms-full.txt",
        ".well-known/mcp/server-card.json",
        ".well-known/ai-catalog.json",
        "feed.xml",
        "404.html",
    ):
        assert (tmp_path / rel).is_file(), f"Missing generated artifact: {rel}"

    # Check sitemap XML & exclusions
    sitemap_root = ET.fromstring((tmp_path / "sitemap.xml").read_text(encoding="utf-8"))  # noqa: S314
    ns = {
        "sm": "http://www.sitemaps.org/schemas/sitemap/0.9",
        "xhtml": "http://www.w3.org/1999/xhtml",
    }
    locs = [el.text for el in sitemap_root.findall(".//sm:loc", ns) if el.text]
    assert len(locs) == stats["pages"]
    assert all("404.html" not in loc for loc in locs)
    assert len(sitemap_root.findall(".//xhtml:link", ns)) == len(locs) * 3

    # Validate every indexable HTML page
    html_files = sorted(p for p in tmp_path.rglob("*.html") if p.name != "404.html")
    assert len(html_files) == stats["pages"]

    for page_path in html_files:
        text = page_path.read_text(encoding="utf-8")
        rel = page_path.relative_to(tmp_path)

        # Title & description lengths
        m_title = _TITLE_RE.search(text)
        assert m_title is not None and 10 <= len(m_title.group(1).strip()) <= 85, f"Bad title in {rel}"
        m_desc = _DESC_RE.search(text)
        assert m_desc is not None and 50 <= len(m_desc.group(1).strip()) <= 185, f"Bad description in {rel}"
        assert _CANON_RE.search(text) is not None, f"Missing canonical in {rel}"

        # Mutual hreflang alternates resolve to generated files
        hreflangs = dict(_HREFLANG_RE.findall(text))
        assert set(hreflangs.keys()) == {"en", "fr", "x-default"}, f"Incomplete hreflang in {rel}"
        for alt_lang, alt_url in hreflangs.items():
            target = _url_to_local_file(tmp_path, base_path, alt_url)
            assert target is not None and target.is_file(), f"Broken hreflang {alt_lang} in {rel}: {alt_url}"

        # Valid JSON-LD blocks
        ld_blocks = _JSON_LD_RE.findall(text)
        assert ld_blocks, f"Missing JSON-LD in {rel}"
        for block in ld_blocks:
            parsed = json.loads(block.replace("<\\/", "</"))
            assert parsed.get("@context") == "https://schema.org"
            assert parsed.get("@type"), f"JSON-LD missing @type in {rel}"

        # Zero broken internal links/assets
        for href in _ATTR_URL_RE.findall(text):
            if href.startswith("#"):
                continue
            target = _url_to_local_file(tmp_path, base_path, href)
            if target is not None:
                assert target.is_file(), f"Broken internal link in {rel}: {href} -> {target}"

        # Zero tenant/secret leakage & explicit non-affiliation disclaimer
        assert not _JWT_RE.search(text), f"JWT leaked in {rel}"
        for sub in _TENANT_URL_RE.findall(text):
            assert sub.lower() in _ALLOWED_TENANTS, f"Suspicious tenant URL in {rel}: {sub}.idhall.com"
        assert "Humanperf Software" in text, f"Missing non-affiliation notice in {rel}"

    # Verify all 34 registered MCP tools appear on EN and FR tools pages
    registered_tools = {t.name for t in asyncio.run(mcp.list_tools())}
    assert len(registered_tools) == 34
    for tools_rel in ("tools/index.html", "fr/tools/index.html"):
        tools_html = (tmp_path / tools_rel).read_text(encoding="utf-8")
        missing = registered_tools - {t for t in registered_tools if f">{t}<" in tools_html}
        assert not missing, f"Missing MCP tools on {tools_rel}: {sorted(missing)}"

    # Verify llms-full.txt, .well-known AI discovery files, and Atom feed
    llms_full = (tmp_path / "llms-full.txt").read_text(encoding="utf-8")
    assert "GET /api/v1/ideas" in llms_full
    assert "idhall_upload_resource" in llms_full

    server_card = json.loads((tmp_path / ".well-known/mcp/server-card.json").read_text(encoding="utf-8"))
    assert server_card["$schema"] == "https://static.modelcontextprotocol.io/schemas/v1/server-card.schema.json"
    assert server_card["name"] == "io.github.smilebob/mcp-idhall"

    ai_catalog = json.loads((tmp_path / ".well-known/ai-catalog.json").read_text(encoding="utf-8"))
    assert ai_catalog["specVersion"] == "1.0"
    assert len(ai_catalog["entries"]) == 2

    atom_root = ET.fromstring((tmp_path / "feed.xml").read_text(encoding="utf-8"))  # noqa: S314
    atom_entries = atom_root.findall("{http://www.w3.org/2005/Atom}entry")
    assert len(atom_entries) >= 8


def test_build_site_verification_tags_and_indexnow_key(tmp_path: Path) -> None:
    """Google/Bing verification meta tags and IndexNow key file are injected cleanly when provided."""
    key = "abcd1234-ef56-7890"
    build_site(
        tmp_path,
        base_url=DEFAULT_BASE_URL,
        google_verification="google-token-xyz",
        bing_verification="bing-token-abc",
        indexnow_key=key,
    )
    home = (tmp_path / "index.html").read_text(encoding="utf-8")
    assert 'name="google-site-verification" content="google-token-xyz"' in home
    assert 'name="msvalidate.01" content="bing-token-abc"' in home
    assert (tmp_path / f"{key}.txt").read_text(encoding="utf-8") == key

    with pytest.raises(ValueError, match="Invalid IndexNow key"):
        build_site(tmp_path / "bad", indexnow_key="bad/key!")


def test_ping_indexnow_dry_run_and_submission(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """Validate scripts/ping_indexnow.py payload extraction, dry-run output, and mocked HTTP POST."""
    build_site(tmp_path, base_url=DEFAULT_BASE_URL, indexnow_key="valid-indexnow-key-123")
    script_path = SCRIPTS_DIR / "ping_indexnow.py"
    spec = importlib.util.spec_from_file_location("ping_indexnow", script_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    rc = mod.main(["--sitemap", str(tmp_path / "sitemap.xml"), "--key", "valid-indexnow-key-123", "--dry-run"])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["host"] == "smilebob.github.io"
    assert payload["keyLocation"] == f"{DEFAULT_BASE_URL}/valid-indexnow-key-123.txt"
    assert len(payload["urlList"]) >= 36

    class _FakeResp:
        status = 202

        def __enter__(self) -> _FakeResp:
            return self

        def __exit__(self, *args: Any) -> None:
            return None

    monkeypatch.setattr(mod.urllib.request, "urlopen", lambda req, timeout=15.0: _FakeResp())
    rc2 = mod.main(["--sitemap", str(tmp_path / "sitemap.xml"), "--key", "valid-indexnow-key-123"])
    assert rc2 == 0
    assert "HTTP 202" in capsys.readouterr().out


def test_catalog_bundled_ref_path_fallback(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """When IDHALL_REFERENCE_JSON is unset and repo docs file is absent, catalog falls back to BUNDLED_REF_PATH."""
    bundled = tmp_path / "bundled.json"
    bundled.write_text(
        json.dumps(
            {
                "endpoints_index": [
                    {
                        "method": "GET",
                        "url": "https://example.idhall.com/api/v1/about",
                        "title": "About",
                        "link": "https://example.idhall.com/api/v1/reference/endpoints/GET__about",
                    }
                ],
                "endpoint_details": {"GET__about": {"method": "GET", "url": "https://example.idhall.com/api/v1/about"}},
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.delenv("IDHALL_REFERENCE_JSON", raising=False)
    monkeypatch.setattr(catalog, "DEFAULT_REF_PATH", tmp_path / "missing.json")
    monkeypatch.setattr(catalog, "BUNDLED_REF_PATH", bundled)
    catalog._load_reference.cache_clear()
    try:
        results = catalog.search_endpoints("about")
        assert len(results) == 1
        assert results[0]["endpoint_id"] == "GET__about"
    finally:
        catalog._load_reference.cache_clear()
