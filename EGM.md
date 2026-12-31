# MCPIdhall Blueprint

## System Overview
`MCPIdhall` (`mcp-idhall` `0.4.1`, Python `>=3.11`) is a FastMCP server and accompanying offline reference-sync and static-site toolchain for the IDhall REST API v1. At runtime, `src/mcp_idhall` exposes 34 MCP tools and a `GET /health` route over `stdio`, `streamable-http`, or `sse`, resolving per-request JWT credentials and anti-SSRF base-URL constraints on every tool invocation, serving local endpoint catalog searches from `docs/idhall_api_reference.json` (or wheel-bundled `mcp_idhall/data/idhall_api_reference.json`), and executing resilient async HTTPS calls with optional read-only gating and structured `stderr` audit logging. Offline developer scripts in `scripts/` fetch the live IDhall reference catalog into `docs/idhall_api_reference.json`, compile it into `docs/openapi.json` (OpenAPI 3.1.0) and `docs/IDHALL_API_SYNTHESE.md`, build the bilingual EN/FR SEO/GEO GitHub Pages static site (`build_seo_site.py` + `scripts/seo_site/`), and submit sitemap URLs to IndexNow (`ping_indexnow.py`).

```mermaid
flowchart LR
    MCPClient["MCP Client (stdio / streamable-http / sse)"]
    Middleware["LANFriendlySecurityMiddleware (Origin + Body Cap)"]
    FastMCP["FastMCP Server (34 MCP Tools + GET /health)"]
    Auth["auth.resolve_credentials (JWT + SSRF + Allowlist)"]
    Catalog["catalog (lru_cache Lookup)"]
    Client["IDhallClient (httpx AsyncClient + Retry + Read-Only)"]
    RefJSON[("docs/idhall_api_reference.json")]
    IDhallAPI["IDhall REST API v1 (HTTPS /api/v1/*)"]
    AuditLog["stderr JSON Audit Log (mcp_idhall.audit)"]
    FetchScript["scripts/fetch_idhall_reference.py (sync urllib)"]
    BuildScript["scripts/build_docs_and_openapi.py"]
    OpenAPIOut[("docs/openapi.json & docs/IDHALL_API_SYNTHESE.md")]

    MCPClient -->|"HTTP / SSE"| Middleware
    Middleware --> FastMCP
    MCPClient -->|"stdio"| FastMCP
    FastMCP -->|"per-call sync"| Auth
    FastMCP -->|"sync local read"| Catalog
    Catalog -->|"reads"| RefJSON
    FastMCP -->|"async HTTP"| Client
    Client -->|"HTTPS /api/v1/*"| IDhallAPI
    Client -->|"JSON lines"| AuditLog
    FetchScript -->|"sync HTTPS GET"| IDhallAPI
    FetchScript -->|"atomic write"| RefJSON
    BuildScript -->|"reads"| RefJSON
    BuildScript -->|"writes"| OpenAPIOut
```

## Subdirectories & System Boundaries
- `src`: [./src/EGM.md](./src/EGM.md) - Source root containing the `mcp_idhall` FastMCP server package ([./src/mcp_idhall/EGM.md](./src/mcp_idhall/EGM.md)).
- `scripts`: [./scripts/EGM.md](./scripts/EGM.md) - Offline Python standard-library scripts for fetching IDhall API reference metadata, generating OpenAPI 3.1.0 and Markdown API reference artifacts, building the bilingual EN/FR SEO/GEO static site (`scripts/seo_site/`), and submitting sitemap URLs to IndexNow.

## Global Invariants
- **Shared Reference Catalog Contract**: `[scripts/fetch_idhall_reference.py:OUT_PATH]` writes `docs/idhall_api_reference.json` with `endpoints_index` and `endpoint_details` keyed by `entry["link"].rsplit("/", 1)[-1]`, which is the exact schema consumed at runtime by `[src/mcp_idhall/catalog.py:_load_reference]` (`IDHALL_REFERENCE_JSON` -> `docs/idhall_api_reference.json` -> wheel-bundled `BUNDLED_REF_PATH`) and offline by `[scripts/build_docs_and_openapi.py:build_openapi]`, `[scripts/build_docs_and_openapi.py:build_synthese]`, and `[scripts/seo_site/builder.py:build_site]`.
- **HTTPS-Only Upstream Transport**: Both the runtime MCP server (`[src/mcp_idhall/auth.py:validate_base_url]`) and the offline reference fetcher (`[scripts/fetch_idhall_reference.py:fetch_json]`) reject non-`https://` upstream URLs.
- **Per-Request Credential Isolation & No Secret Leakage**: `[src/mcp_idhall/server.py:_get_client]` resolves caller credentials fresh per tool call via `[src/mcp_idhall/auth.py:resolve_credentials]`; HTTP/SSE modes never fall back to `IDHALL_API_TOKEN` unless `MCP_ALLOW_ENV_TOKEN_IN_HTTP` is truthy, `IDhallCredentials.token` is excluded from `repr()` (`[src/mcp_idhall/auth.py:IDhallCredentials]`), redirects are disabled (`[src/mcp_idhall/client.py:IDhallClient._send_with_retry]`), and structured audit logs omit tokens and payloads (`[src/mcp_idhall/client.py:_emit_audit_log]`).
- **Strict API Path & Security Boundaries**: All runtime requests are constrained to normalized `/api/v1/...` paths (`[src/mcp_idhall/client.py:normalize_api_path]`), host allowlists and anti-SSRF IP/DNS checks (`[src/mcp_idhall/auth.py:validate_base_url]`), browser `Origin` and body-size middleware on HTTP/SSE transports (`[src/mcp_idhall/server.py:LANFriendlySecurityMiddleware]`), and optional global read-only blocking of non-`GET`/`HEAD`/`OPTIONS` calls (`[src/mcp_idhall/client.py:_is_read_only_mode]`).
- **Isolated `.env` Loading Policy**: `[src/mcp_idhall/server.py:main]` loads `.env` only in `stdio` mode or when `--load-dotenv` is explicitly passed, whereas `[scripts/fetch_idhall_reference.py:load_env]` reads credentials strictly from `<repo>/.env` without consulting `os.environ`.

## Global Side Effects
- **External HTTP Traffic**: Runtime MCP tools (`[src/mcp_idhall/client.py:IDhallClient._send_with_retry]`) read, create, update, transition, upload attachments to, and delete resources on remote IDhall `/api/v1/*` endpoints; `[scripts/fetch_idhall_reference.py:fetch_json]` issues synchronous `GET` requests against `/api/v1/about`, `/api/v1/reference/endpoints`, and individual endpoint detail URLs; `[scripts/ping_indexnow.py:submit_indexnow]` sends outbound HTTPS `POST` requests to `https://api.indexnow.org/IndexNow` when an IndexNow key is provided without `--dry-run`.
- **Shared On-Disk Reference & Site Artifacts**: `[scripts/fetch_idhall_reference.py:save_json]` atomically updates `docs/idhall_api_reference.json` via a `.tmp` sibling file; `[scripts/build_docs_and_openapi.py:main]` overwrites `docs/openapi.json` and `docs/IDHALL_API_SYNTHESE.md`; `[scripts/seo_site/builder.py:build_site]` deletes and rebuilds `output_dir` (default `_site/`) from `docs/idhall_api_reference.json`, `docs/openapi.json`, and bilingual guides; `[src/mcp_idhall/catalog.py:_load_reference]` reads and caches `IDHALL_REFERENCE_JSON`, `docs/idhall_api_reference.json`, or wheel-bundled `mcp_idhall/data/idhall_api_reference.json` in memory.
- **Network Listener, DNS & Audit Logging**: `[src/mcp_idhall/server.py:main]` binds a local HTTP/SSE listener (or runs `stdio`); `[src/mcp_idhall/auth.py:_check_ssrf_network]` performs synchronous DNS resolution via `socket.getaddrinfo` unless `IDHALL_ALLOW_PRIVATE_NETWORKS` is enabled; `[src/mcp_idhall/client.py:_emit_audit_log]` writes JSON audit records to `stderr` when `MCP_AUDIT_LOG` is enabled.

## System Verification
- Run: `pytest`
