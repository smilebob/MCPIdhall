"""Pure-Python SEO/GEO static site generator for MCPIdhall (GitHub Pages)."""

from __future__ import annotations

from seo_site.builder import DEFAULT_BASE_URL, build_site
from seo_site.content import DOMAIN_CLUSTERS

__all__ = ["DEFAULT_BASE_URL", "DOMAIN_CLUSTERS", "build_site"]
