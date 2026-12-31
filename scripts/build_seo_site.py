#!/usr/bin/env python3
"""CLI entry point to build the bilingual (EN/FR) SEO/GEO GitHub Pages site for MCPIdhall."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from seo_site.builder import DEFAULT_BASE_URL, build_site  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the MCPIdhall bilingual SEO/GEO static site.")
    parser.add_argument("--output", default="_site", help="Output directory (default: _site)")
    parser.add_argument(
        "--base-url",
        default=os.environ.get("SITE_BASE_URL", DEFAULT_BASE_URL),
        help="Canonical site base URL",
    )
    parser.add_argument(
        "--google-verification",
        default=os.environ.get("SITE_GOOGLE_SITE_VERIFICATION", ""),
        help="Optional Google Search Console verification token",
    )
    parser.add_argument(
        "--bing-verification",
        default=os.environ.get("SITE_BING_SITE_VERIFICATION", ""),
        help="Optional Bing Webmaster verification token",
    )
    parser.add_argument(
        "--indexnow-key",
        default=os.environ.get("SITE_INDEXNOW_KEY", ""),
        help="Optional IndexNow key (creates <key>.txt in output root)",
    )
    args = parser.parse_args(argv)

    stats = build_site(
        Path(args.output),
        base_url=args.base_url,
        google_verification=args.google_verification,
        bing_verification=args.bing_verification,
        indexnow_key=args.indexnow_key,
    )
    print(
        f"Built MCPIdhall SEO/GEO site in {args.output}: "
        f"{stats['pages']} pages, {stats['clusters']} API clusters, {stats['endpoints']} endpoints."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
