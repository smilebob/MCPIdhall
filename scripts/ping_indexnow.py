#!/usr/bin/env python3
"""Submit all URLs from a local sitemap.xml to the IndexNow API (Bing, ChatGPT Search, Yandex, Naver)."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

INDEXNOW_ENDPOINT = "https://api.indexnow.org/IndexNow"
DEFAULT_BASE_URL = "https://smilebob.github.io/MCPIdhall"
INDEXNOW_KEY_RE = re.compile(r"^[A-Za-z0-9\-]{8,128}$")
_SITEMAP_NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def extract_sitemap_urls(sitemap_path: Path, *, expected_host: str) -> list[str]:
    """Parse <loc> URLs from a trusted local sitemap.xml and enforce HTTPS + host match."""
    raw = sitemap_path.read_text(encoding="utf-8")
    root = ET.fromstring(raw)  # noqa: S314
    urls: list[str] = []
    for loc in root.findall(".//sm:loc", _SITEMAP_NS):
        url = (loc.text or "").strip()
        if not url:
            continue
        parsed = urlparse(url)
        if parsed.scheme != "https" or parsed.netloc.lower() != expected_host.lower():
            raise ValueError(f"Unexpected sitemap URL outside https://{expected_host}: {url}")
        urls.append(url)
    return urls


def build_indexnow_payload(base_url: str, key: str, urls: list[str]) -> dict[str, Any]:
    """Build and validate the JSON payload expected by api.indexnow.org."""
    if not INDEXNOW_KEY_RE.match(key):
        raise ValueError("Invalid IndexNow key: must match ^[A-Za-z0-9\\-]{8,128}$")
    parsed = urlparse(base_url.rstrip("/"))
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError(f"Base URL must be HTTPS: {base_url}")
    return {
        "host": parsed.netloc,
        "key": key,
        "keyLocation": f"{base_url.rstrip('/')}/{key}.txt",
        "urlList": urls,
    }


def submit_indexnow(payload: dict[str, Any], *, timeout: float = 15.0) -> int:
    """POST the IndexNow payload and return the HTTP status code."""
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        INDEXNOW_ENDPOINT,
        data=data,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
        return int(resp.status)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Ping IndexNow with URLs from a local sitemap.xml.")
    parser.add_argument("--sitemap", default="_site/sitemap.xml", help="Path to local sitemap.xml")
    parser.add_argument("--base-url", default=os.environ.get("SITE_BASE_URL", DEFAULT_BASE_URL))
    parser.add_argument("--key", default=os.environ.get("SITE_INDEXNOW_KEY", ""))
    parser.add_argument("--dry-run", action="store_true", help="Print JSON payload without sending HTTP POST")
    args = parser.parse_args(argv)

    if not args.key:
        print("IndexNow key not set; skipping.", file=sys.stderr)
        return 0

    parsed = urlparse(args.base_url.rstrip("/"))
    if parsed.scheme != "https" or not parsed.netloc:
        print(f"Error: base URL must be HTTPS ({args.base_url})", file=sys.stderr)
        return 1

    urls = extract_sitemap_urls(Path(args.sitemap), expected_host=parsed.netloc)
    payload = build_indexnow_payload(args.base_url, args.key, urls)

    if args.dry_run:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    try:
        status = submit_indexnow(payload)
    except urllib.error.HTTPError as exc:
        print(f"IndexNow rejected submission with HTTP {exc.code}: {exc.reason}", file=sys.stderr)
        return 1
    except urllib.error.URLError as exc:
        print(f"IndexNow network error: {exc.reason}", file=sys.stderr)
        return 1

    if status in (200, 202):
        print(f"IndexNow accepted {len(urls)} URLs (HTTP {status}).")
        return 0
    print(f"Unexpected IndexNow status: HTTP {status}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
