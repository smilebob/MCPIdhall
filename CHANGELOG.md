# Changelog

All notable changes to **MCPIdhall** are documented in this file.
Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/).

## [0.4.1] — 2026-12-31

### Added
- **9-Layer Exhaustive Test Suite & Hypothesis Fuzzing:** Added comprehensive unit, ASGI/CLI, E2E (all 34 MCP tools against OpenAPI 3.1.0), security property fuzzing, and 20-user concurrency stress tests enforcing >= 95% CI coverage.
- **Bilingual SEO/GEO Static Site & Interactive OpenAPI Explorer:** Added pure-Python static site generator (`scripts/seo_site/`, `scripts/build_seo_site.py`) and SHA-pinned GitHub Pages workflow (`.github/workflows/pages.yml`) deploying EN/FR landing pages, an interactive Scalar OpenAPI 3.1.0 explorer, 10 programmatic API domain cluster pages (all 208 endpoints), a 34-tool catalog, AI client guides (Claude, Cursor/VS Code, Antigravity), rendered Markdown guides, FAQ, `sitemap.xml` with `hreflang`, `robots.txt`, `llms.txt`, `llms-full.txt`, `.well-known/ai-catalog.json`, `.well-known/mcp/server-card.json`, `feed.xml` (Atom 1.0), optional Search Console / Bing verification meta tags, and `scripts/ping_indexnow.py`.
- **Wheel Catalog Bundling & PyPI Workflow Ready:** Added ready-to-enable `.github/workflows/pypi-publish.yml` (OIDC Trusted Publishing), bundled `docs/idhall_api_reference.json` inside wheels via Hatchling `force-include`, and added `BUNDLED_REF_PATH` fallback in `src/mcp_idhall/catalog.py` to support zero-clone `uvx --from git+https://github.com/smilebob/MCPIdhall mcp-idhall` immediately.

### Documentation
- Added colocated EGM architecture contracts (`EGM.md`, `src/EGM.md`, `src/mcp_idhall/EGM.md`, `scripts/EGM.md`) and archived the initial drift audit in `docs/egm/2026-12-31_DRIFT_REPORT.md`.
- Aligned `docs/USER_GUIDE.md` and `docs/GUIDE_UTILISATEUR.md` to full FR/EN parity (all 19 runtime environment variables, `v0.4.0` binary uploads & guardrails, accurate `IDHALL_API_TOKEN` HTTP blocking behavior, on-premise `IDHALL_ALLOW_PRIVATE_NETWORKS=true` example, and deduplicated Docker/NPM instructions pointing to the Docker/Portainer guides).
- Fixed stale `/health` version examples (`0.1.0` -> `0.4.0`), GHCR package slug references (`mcpidhall`), `llms.txt` tool count (`33 + 1`), `CONTRIBUTING.md` lint/coverage commands, and tightened Docker/Portainer Option 1 to `127.0.0.1:8000:8000` with explicit NPM Option 2 / LAN guidance.

### Changed
- Relayed 7 additional security and limit environment variables in `docker-compose.yml` (and documented `IDHALL_MAX_UPLOAD_BYTES` in `.env.docker.example`), completed `server.json` environment variable metadata, ignored `.coverage` and `docs/HANDOVER.md` in `.gitignore`, and extended `tests/test_repo_contract.py` and `tests/test_docker_and_scripts.py`.

## [0.4.0] — 2026-12-15

### Added
- **Targeted Spelling Confirmation Guardrail:** Both the `idhall` agent skill (`skills/idhall/SKILL.md`, `references/workflows.md`) and the MCP server (`FastMCP(instructions=...)` + primary write tool docstrings) now prompt users to confirm unverified proper nouns (company, person, product, brand, site, acronym) and uncertain/dictated words before any free-text write, backed by anti-regression tests.
- **Automatic Action Extraction on Contributions (`W6`):** When adding contributions from meeting notes, emails, or transcripts, the `idhall` skill extracts concrete actions, checks existing tasks in 1 call to avoid duplicates, and proposes task creations/updates for confirmation.
- **TDQS v1.2 Tier A Tool & Parameter Schemas:** Enriched all 34 MCP tool descriptions in structured English and documented 100% (100/100) of parameters with Pydantic `Field(...)` metadata and anti-regression guard (`test_all_tools_meet_tdqs_schema_standards`).
- **Binary File Attachment Uploads:** Added `IDhallClient.upload_file` (`multipart/form-data`, RFC 7578) and the `idhall_upload_resource` MCP tool (34 tools total) covering all 6 `POST .../resources` endpoints (`idea`, `opportunity-analysis`, `action-plan-task`, `plan`, `event`, `risk`), with configurable `IDHALL_MAX_UPLOAD_BYTES` (25 MiB default) and filename path-traversal sanitization.
- **One-Prompt Antigravity Setup & Enterprise Briefs:** Added cross-platform `docs/ANTIGRAVITY_SETUP_PROMPT.md` (remote `streamable-http` + local `stdio`, optional JWT), bilingual `docs/IT_SECURITY_BRIEF.md` / `docs/DSI_SECURITY_BRIEF.md`, `server.json`, `llms.txt`, `glama.json`, `CONTRIBUTING.md`, and `.agents/rules/mcpidhall-hygiene.md`.

### Security
- **Cyber Hardening:** Blocked CGNAT (`100.64.0.0/10`) and non-standard HTTPS ports by default (`IDHALL_ALLOW_CUSTOM_PORTS` opt-in), locked host allowlist to `IDHALL_BASE_URL` when configured, enforced `X-IDhall-Base-Url` / JWT `iss` coherence (`IDHALL_ALLOW_BASE_URL_OVERRIDE` opt-in), disabled retries on non-idempotent `POST` timeouts, bounded incoming HTTP bodies & upstream responses, added LAN-friendly anti-DNS-rebinding `Origin` middleware, and enabled structured JSON audit logging (`stderr`, zero tokens/payloads).
- **Supply Chain & Container Patching:** SHA-pinned GitHub Actions (including `astral-sh/setup-uv` v10.4.2), SPDX SBOM generation, and Debian Bookworm `util-linux` patch (`CVE-2026-53613`).

### Changed
- Upgraded `fastmcp` to `4.2.7`, `httpx` to `0.29.0`, and enforced full FR/EN parity across all user-facing documentation.
- Grouped Dependabot `github-actions` updates and generalized Docker runtime system `pip`/`setuptools` cleanup to `/usr/local/lib/python*/site-packages/`.

## [0.3.0] — 2026-12-08

### Added
- Unified, token-optimized canonical `idhall` agent skill (`skills/idhall/`) with `idhall_concepts.md`, `templates_and_errors.md`, and automated integrity tests (`tests/test_skill_integrity.py`).
- Compact default responses on `idhall_get_endpoint_spec` (`include_headers=False`) and optimized default pagination.

### Security
- Refreshed Docker Debian Bookworm OS security patch layer (`zlib1g` CVE-2026-85091).

## [0.2.0] — 2026-11-27

### Added
- MCP 2025 `ToolAnnotations` (`read_only_hint`, `destructive_hint`, `idempotent_hint`, `open_world_hint`) on all tools.
- Optional server-side read-only mode (`IDHALL_READ_ONLY=true`).
- Full DevSecOps CI pipeline: `ruff` (lint + Bandit `S` rules), `mypy`, `pip-audit`, `pytest`, **Trivy** (`CRITICAL,HIGH`) Docker scan, Dependabot, and `SECURITY.md`.

### Security
- SSRF defense-in-depth: HTTPS enforcement, default `*.idhall.com` allowlist, DNS/IP blocking of private/loopback/metadata networks (opt-in via `IDHALL_ALLOW_PRIVATE_NETWORKS=true`), and `follow_redirects=False`.
- Strict HTTP isolation (disables `IDHALL_API_TOKEN` env fallback in HTTP modes), path-traversal guards, header sanitization, JWT size/`exp`/`nbf` validation, and `repr=False` token masking.
- Patched OS packages and removed unused system `pip`/`setuptools`/`wheel` in Docker runtime stage (0 Trivy `CRITICAL`/`HIGH` CVEs).

## [0.1.0] — 2026-11-22

### Added
- Initial release of **MCPIdhall** under Apache License 2.0.
- 33 curated MCP tools + universal `idhall_api_request` covering all 208 IDhall REST API v1 endpoints.
- Complete anonymized API reference, OpenAPI 3.1.0 specification (128 paths, 125 schemas), and bilingual EN/FR documentation (`USER_GUIDE.md`, `DOCKER_PORTAINER_GUIDE.md`).
- Hardened multi-arch (`linux/amd64`, `linux/arm64`) Docker image published to GHCR with SLSA build-provenance attestation.
