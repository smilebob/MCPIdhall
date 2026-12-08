# Changelog

All notable changes to **MCPIdhall** are documented in this file.
Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Binary file attachment uploads (`multipart/form-data`, RFC 7578) via `IDhallClient.upload_file` and the new `idhall_upload_resource` MCP tool (34 tools total) covering all 6 `POST .../resources` endpoints (`idea`, `opportunity-analysis`, `action-plan-task`, `plan`, `event`, `risk`).
- Configurable upload size cap (`IDHALL_MAX_UPLOAD_BYTES`, default 25 MiB) and filename path-traversal sanitization.
- MCP Registry manifest (`server.json`), AI discovery manifest (`llms.txt`), `CONTRIBUTING.md`, `CHANGELOG.md`, and GitHub issue templates.
- Workspace hygiene rule (`.agents/rules/mcpidhall-hygiene.md`) and updated `idhall` agent skill cheatsheet.

### Changed
- Upgraded `fastmcp` to `4.2.7`, `httpx` to `0.29.0`, and all GitHub Actions to latest major versions (eliminating Node.js 20 deprecation warnings).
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
