# scripts

## Overview
Standalone Python standard-library developer utilities for synchronizing the live IDhall API reference metadata (`fetch_idhall_reference.py`), compiling it offline into an OpenAPI 3.1.0 specification and a French Markdown API synthesis (`build_docs_and_openapi.py`), generating the bilingual EN/FR SEO/GEO GitHub Pages static site (`build_seo_site.py` + `seo_site/`), and submitting sitemap URLs to IndexNow (`ping_indexnow.py`).

## Interface
- `[fetch_idhall_reference.py:ROOT]`: Repository root path (`Path(__file__).resolve().parent.parent`).
- `[fetch_idhall_reference.py:ENV_PATH]`: Input dotenv file path (`ROOT / ".env"`).
- `[fetch_idhall_reference.py:OUT_PATH]`: Output and resume-cache JSON path (`ROOT / "docs" / "idhall_api_reference.json"`).
- `[fetch_idhall_reference.py:PLACEHOLDER_BASE_URL]`: Public anonymized placeholder URL (`"https://example.idhall.com"`).
- `[fetch_idhall_reference.py:IDHALL_BASE_URL]` / `[fetch_idhall_reference.py:IDHALL_API_TOKEN]`: Required keys parsed from `.env` for HTTPS base URL and `Authorization: Bearer <token>` header.
- `[fetch_idhall_reference.py:load_env]`: `load_env(path: Path) -> dict[str, str]` parsing `KEY=VALUE` lines from `.env` (skipping blank lines, `#` comments, and lines without `=`, stripping whitespace and surrounding `"`/`'`).
- `[fetch_idhall_reference.py:fetch_json]`: `fetch_json(url: str, headers: dict[str, str], max_retries: int = 6) -> object` executing an HTTPS `GET` with 20s timeout and retry/backoff handling.
- `[fetch_idhall_reference.py:anonymize_text]`: `anonymize_text(text: str, base_url: str, placeholder: str = PLACEHOLDER_BASE_URL) -> str` replacing both the real tenant base URL and bare hostname with the placeholder.
- `[fetch_idhall_reference.py:save_json]`: `save_json(path: Path, data: dict, base_url: str | None = None) -> None` persisting formatted UTF-8 JSON (optionally anonymized against `base_url`) atomically via a `.tmp` sibling file.
- `[fetch_idhall_reference.py:main]`: CLI entry point (`argv: list[str] | None = None`, optional `--refresh` flag) fetching `/api/v1/about`, `/api/v1/reference/endpoints`, and all uncached (or all with `--refresh`) endpoint detail links into `OUT_PATH`.
- `[build_docs_and_openapi.py:ROOT]`: Repository root path (`Path(__file__).resolve().parent.parent`).
- `[build_docs_and_openapi.py:RAW_PATH]`: Input reference path (`ROOT / "docs" / "idhall_api_reference.json"`).
- `[build_docs_and_openapi.py:OPENAPI_PATH]`: Output OpenAPI 3.1.0 JSON path (`ROOT / "docs" / "openapi.json"`).
- `[build_docs_and_openapi.py:SYNTHESE_PATH]`: Output French Markdown synthesis path (`ROOT / "docs" / "IDHALL_API_SYNTHESE.md"`).
- `[build_docs_and_openapi.py:DOMAIN_LABELS]`: `dict[str, str]` mapping 37 IDhall domain keys (including 8 `ideas:<subresource>` keys) to French tag labels.
- `[build_docs_and_openapi.py:classify_tag]`: `classify_tag(path: str) -> str` mapping an API path to a French domain tag label via `DOMAIN_LABELS` (fallback: root segment or `"Autres"`).
- `[build_docs_and_openapi.py:strip_base]`: `strip_base(url: str, base_url: str) -> str` stripping `base_url` or scheme/host prefix from an endpoint URL.
- `[build_docs_and_openapi.py:convert_type]`: `convert_type(type_obj: dict[str, Any] | None, known_classes: set[str]) -> dict[str, Any]` converting IDhall type descriptors (`[]`, `object(ClassName)`, scalars, dates, binary, constraints, enums) into JSON Schema / OpenAPI fragments.
- `[build_docs_and_openapi.py:convert_param_schema]`: `convert_param_schema(param: dict[str, Any], known_classes: set[str]) -> dict[str, Any]` merging primary type and deduplicated `alt_types` via `oneOf`, plus `description` and `default`.
- `[build_docs_and_openapi.py:convert_properties]`: `convert_properties(prop_list: list[dict[str, Any]], known_classes: set[str]) -> tuple[dict[str, Any], list[str]]` returning `(properties_dict, required_names)`.
- `[build_docs_and_openapi.py:collect_classes]`: `collect_classes(details: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]` building sorted `components.schemas` entries and seeding RFC 7807 `ProblemDetails`.
- `[build_docs_and_openapi.py:build_openapi]`: `build_openapi(raw: dict[str, Any]) -> dict[str, Any]` generating the OpenAPI `3.1.0` document with global `bearerAuth`, sorted tags/paths, and component schemas.
- `[build_docs_and_openapi.py:build_synthese]`: `build_synthese(raw: dict[str, Any], openapi: dict[str, Any]) -> str` generating the French Markdown API reference summary.
- `[build_docs_and_openapi.py:main]`: CLI entry point (no flags) reading `RAW_PATH` and writing `OPENAPI_PATH` and `SYNTHESE_PATH`.
- `[build_seo_site.py:main]`: CLI entry point (`--output`, `--base-url`, `--google-verification`, `--bing-verification`, `--indexnow-key`) calling `[seo_site/builder.py:build_site]`.
- `[seo_site/builder.py:build_site]`: Builds bilingual EN/FR HTML pages, Scalar OpenAPI explorer, 10 API domain clusters (all 208 endpoints), 34-tool catalog, AI client guides, rendered Markdown guides, FAQ, `404.html`, `sitemap.xml` (`hreflang`), `robots.txt`, `llms.txt`, `llms-full.txt`, and optional `<indexnow_key>.txt`.
- `[ping_indexnow.py:main]`: CLI entry point (`--sitemap`, `--base-url`, `--key`, `--dry-run`) extracting HTTPS `<loc>` URLs matching the site host and posting them to `https://api.indexnow.org/IndexNow`.

## Invariants
- `[fetch_idhall_reference.py:fetch_json]`: Rejects any non-HTTPS URL by raising `ValueError` if `not url.startswith("https://")`.
- `[fetch_idhall_reference.py:fetch_json]`: Uses a 20s timeout and up to `max_retries` (`6`) attempts; retries HTTP `429` (sleeping `float(Retry-After)` when `Retry-After.isdigit()`, else exponential backoff from `3.0`s capped at `60.0`s) and `URLError` (exponential backoff capped at `60.0`s, re-raising on final attempt); raises `RuntimeError` immediately on non-`429` `HTTPError` (including up to 300 bytes of body) or when retries are exhausted.
- `[fetch_idhall_reference.py:load_env]` / `[fetch_idhall_reference.py:main]`: Reads credentials exclusively from `ROOT / ".env"` (raising `FileNotFoundError` if absent and `KeyError` if `IDHALL_BASE_URL` or `IDHALL_API_TOKEN` is missing), never from `os.environ`.
- `[fetch_idhall_reference.py:main]`: Requires `GET /api/v1/reference/endpoints` to return a JSON `list` (else `RuntimeError`), derives endpoint IDs from `entry["link"].rsplit("/", 1)[-1]`, skips already-cached IDs loaded from `OUT_PATH["endpoint_details"]` unless `--refresh` is set (falling back to empty cache on `OSError`/`json.JSONDecodeError`), fetches live `link` URLs, paces requests with `0.35`s sleep, checkpoints every 20 newly fetched items and on the last item, and always saves anonymized output (`PLACEHOLDER_BASE_URL`) at completion.
- `[fetch_idhall_reference.py:save_json]` / `[fetch_idhall_reference.py:anonymize_text]`: When `base_url` is provided, replaces both the full tenant URL (without trailing `/`) and bare tenant hostname with `PLACEHOLDER_BASE_URL` / its host before writing atomically via `path.with_suffix(".tmp")` followed by `tmp.replace(path)` with UTF-8 encoding (`ensure_ascii=False`, `indent=2`).
- `[build_docs_and_openapi.py:classify_tag]`: Sub-domain `ideas:<subresource>` matching triggers only when `root == "ideas"`, `len(parts) >= 3`, `parts[1].startswith("{")`, and `"ideas:" + parts[2]` is in `DOMAIN_LABELS`.
- `[build_docs_and_openapi.py:convert_type]` / `[build_docs_and_openapi.py:convert_param_schema]`: Non-`dict` types fall back to `{"type": "string"}`; unknown type names emit `{"type": "string", "x-idhall-type": name}`; `object(ClassName)` emits `$ref` only when `ClassName` is in `known_classes`; constraints, enums, descriptions, and defaults are attached only when `"$ref"` is absent; `oneOf` is emitted only when deduplicated variants exceed 1.
- `[build_docs_and_openapi.py:convert_properties]` / `[build_docs_and_openapi.py:collect_classes]`: Properties without a truthy `name` are skipped; `required` includes only properties with `required is True`; class schemas deduplicate properties first-seen-wins, always include `ProblemDetails`, and are sorted alphabetically.
- `[build_docs_and_openapi.py:build_openapi]`: Emits OpenAPI `"3.1.0"` with `servers[0].url` set to `raw["base_url"].rstrip("/")`, strips `Authorization` header parameters (case-insensitively) in favor of global `bearerAuth`, marks all `path_params` required with `{}` stripped, skips index entries absent from `endpoint_details`, attaches standard error responses (`400`, `401`, `403`, `404`, `429`), omits response `content` on HTTP `204` or missing `content_type`, and falls back to regex `type\s+([A-Z][A-Za-z0-9_]+)` on `content_description` when `content_properties` is absent.
- `[build_docs_and_openapi.py:build_synthese]`: Truncates rendered query parameters at 6, payload parameters at 8, and schema property previews at 10 (with `(+N)` suffix), escapes `|` as `\|` in titles, sorts endpoints by `(path, method)`, and writes the literal heading `## 3. Catalogue complet des 208 endpoints`.
- `[build_seo_site.py:main]` / `[seo_site/builder.py:build_site]`: Validates non-empty `indexnow_key` against `^[A-Za-z0-9\-]{8,128}$` (`ValueError`), raises `ValueError` on any unmapped IDhall API domain key in `_group_endpoints_by_cluster`, recursively deletes existing `output_dir` via `shutil.rmtree(output_dir)` before recreating it, and marks `404.html` `noindex,follow` (excluded from `sitemap.xml`).
- `[ping_indexnow.py:extract_sitemap_urls]` / `[ping_indexnow.py:build_indexnow_payload]` / `[ping_indexnow.py:main]`: Enforces `https` scheme and exact host match on every `<loc>` URL in `sitemap.xml` (`ValueError`), validates `key` against `^[A-Za-z0-9\-]{8,128}$` (`ValueError`), exits `0` without network I/O when `--key`/`SITE_INDEXNOW_KEY` is empty or `--dry-run` is set, and returns exit `0` only on HTTP `200`/`202` (else `1`).

## Side Effects
- `[fetch_idhall_reference.py:load_env]`: Reads `ROOT / ".env"` from disk.
- `[fetch_idhall_reference.py:main]`: Reads existing `docs/idhall_api_reference.json` for resume caching, blocks via `time.sleep(0.35)` between calls, and logs progress/warnings to `sys.stdout` and `sys.stderr`.
- `[fetch_idhall_reference.py:fetch_json]`: Sends outbound HTTPS `GET` requests with Bearer token via `urllib.request.urlopen` to `<IDHALL_BASE_URL>/api/v1/about`, `<IDHALL_BASE_URL>/api/v1/reference/endpoints`, and each uncached endpoint `link`, sleeping on retries and logging retries to `sys.stderr`.
- `[fetch_idhall_reference.py:save_json]`: Creates `docs/` if missing, writes anonymized `docs/idhall_api_reference.tmp`, and atomically replaces `docs/idhall_api_reference.json` with `base_url` set to `PLACEHOLDER_BASE_URL` and UTC `exported_at`.
- `[build_docs_and_openapi.py:main]`: Reads `docs/idhall_api_reference.json`, writes/overwrites `docs/openapi.json` and `docs/IDHALL_API_SYNTHESE.md`, and prints generated file paths and counts to `sys.stdout`.
- `[build_seo_site.py:main]` / `[seo_site/builder.py:build_site]`: Reads `pyproject.toml`, `docs/idhall_api_reference.json`, `docs/openapi.json`, `docs/assets/social-preview.png`, and 6 bilingual Markdown guides under `docs/`, deletes and recreates `output_dir` (default `_site/`), writes all HTML, CSS, SVG, OpenAPI, `sitemap.xml`, `robots.txt`, `llms.txt`, `llms-full.txt`, and optional `<indexnow_key>.txt` files, and prints build counts to `sys.stdout`.
- `[ping_indexnow.py:main]` / `[ping_indexnow.py:submit_indexnow]`: Reads local `sitemap.xml` (default `_site/sitemap.xml`), sends an outbound HTTPS `POST` (15s timeout) to `https://api.indexnow.org/IndexNow` unless `--dry-run` or empty `--key`, and logs status or errors to `sys.stdout`/`sys.stderr`.

## Verification
- Run: `pytest`
