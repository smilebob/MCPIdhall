# mcp_idhall

## Overview
Core Python package implementing the `MCPIdhall` FastMCP server (`mcp-idhall` CLI entry point, version `0.4.0`), exposing 34 MCP tools and a `/health` HTTP route over the IDhall REST API v1. The package separates per-request JWT/base-URL/SSRF credential resolution (`auth.py`), local OpenAPI/reference catalog lookup (`catalog.py`), async HTTP transport with retry, size caps, read-only enforcement, and JSON audit logging (`client.py`), and FastMCP tool/ASGI middleware orchestration (`server.py`).

## Interface

### Package Metadata & Entry Point
- `[__init__.py:__version__]`: Package version constant (`"0.4.0"`).
- `[server.py:mcp]`: Global `FastMCP` server instance named `"MCPIdhall"`.
- `[server.py:main]`: CLI entry point (`mcp-idhall = "mcp_idhall.server:main"`) supporting `--transport` (`stdio`, `streamable-http`, `sse`; default `MCP_TRANSPORT` or `"stdio"`), `--host` (default `MCP_HOST` or `"127.0.0.1"`), `--port` (default `MCP_PORT` or `8000`), and `--load-dotenv`.
- `[server.py:health_check]`: Custom HTTP route `GET /health` returning `{"status": "ok", "service": "mcp-idhall", "version": __version__}`.

### HTTP Security Middleware & Helpers
- `[server.py:LANFriendlySecurityMiddleware]`: ASGI middleware enforcing browser `Origin` allowlisting (HTTP `403`) and HTTP request body size limits (HTTP `413`) on non-`stdio` transports.
- `[server.py:is_origin_allowed]`: `is_origin_allowed(origin: str, host_header: str) -> bool` validating browser `Origin` against `Host` and `MCP_ALLOWED_ORIGINS` (requires scheme in `{"http", "https"}` and non-empty `netloc`; allows exact `Host` netloc or hostname match — stripping `:port` unless `Host` starts with `[` — or `MCP_ALLOWED_ORIGINS` containing `"*"` or an exact normalized `strip().lower().rstrip("/")` origin).
- `[server.py:get_max_http_body_bytes]`: `get_max_http_body_bytes() -> int` returning positive-digit `MCP_MAX_HTTP_BODY_BYTES` or defaulting to `((get_max_upload_bytes() + 2) // 3) * 4 + 2 * 1024 * 1024`.

### Authentication & Credential Resolution (`auth.py`)
- `[auth.py:DEFAULT_ALLOWED_SUFFIX]`: `".idhall.com"`; `[auth.py:MAX_JWT_BYTES]`: `8192`; `[auth.py:CLOCK_SKEW_SECONDS]`: `30`.
- `[auth.py:IDhallAuthError]`: `ValueError` subclass raised for JWT, header, base-URL, allowlist, or SSRF validation failures.
- `[auth.py:IDhallCredentials]`: Frozen dataclass (`token: str` with `repr=False`, `base_url: str`, `language: str = "fr"`, `timezone: str | None = None`, `claims: dict[str, Any] | None = None`).
- `[auth.py:set_active_transport]` / `[auth.py:get_active_transport]`: Sets (lowercased/stripped) and reads module-level `_ACTIVE_TRANSPORT` (default `"stdio"`).
- `[auth.py:decode_jwt_payload]`: `decode_jwt_payload(token: str) -> dict[str, Any]` base64url-decoding JWT segment 1 without cryptographic signature verification.
- `[auth.py:validate_base_url]`: `validate_base_url(url: str, configured_base_url: str | None = None) -> str` validating HTTPS scheme, port, host allowlist, and anti-SSRF rules.
- `[auth.py:resolve_credentials]`: `resolve_credentials() -> IDhallCredentials` resolving credentials from FastMCP HTTP headers (`Authorization` accepting a case-insensitive `"bearer "` prefix or bare JWT, `X-IDhall-Base-Url`, `Accept-Language`, `IDhall-Timezone`) and environment variables (`MCP_ALLOW_ENV_TOKEN_IN_HTTP`, `IDHALL_API_TOKEN`, `IDHALL_BASE_URL`, `IDHALL_ALLOW_BASE_URL_OVERRIDE`, `IDHALL_LANGUAGE`, `IDHALL_TIMEZONE`).

### Local Endpoint Catalog (`catalog.py`)
- `[catalog.py:DEFAULT_REF_PATH]`: Default JSON catalog path (`<repo>/docs/idhall_api_reference.json`), overridable via `IDHALL_REFERENCE_JSON`.
- `[catalog.py:BUNDLED_REF_PATH]`: Wheel-bundled fallback JSON catalog path (`mcp_idhall/data/idhall_api_reference.json`) included via Hatchling `force-include` for `uvx`/`pip` installs.
- `[catalog.py:search_endpoints]`: `search_endpoints(query: str = "", method: str | None = None, limit: int = 25) -> list[dict[str, str]]` returning matching `{endpoint_id, method, path, title}` entries.
- `[catalog.py:get_endpoint_spec]`: `get_endpoint_spec(endpoint_id: str) -> dict[str, Any] | None` returning the cached endpoint detail dictionary.

### Async HTTP Client (`client.py`)
- `[client.py:DEFAULT_MAX_UPLOAD_BYTES]` (`25 * 1024 * 1024`) and `[client.py:DEFAULT_MAX_RESPONSE_BYTES]` (`20 * 1024 * 1024`).
- `[client.py:get_max_upload_bytes]` / `[client.py:get_max_response_bytes]`: Parse `IDHALL_MAX_UPLOAD_BYTES` and `IDHALL_MAX_RESPONSE_BYTES` with defaults.
- `[client.py:sanitize_upload_filename]`: `sanitize_upload_filename(filename: str) -> str` stripping directory components and rejecting unsafe filenames.
- `[client.py:normalize_api_path]`: `normalize_api_path(path: str) -> str` validating and normalizing paths strictly under `/api/v1/`.
- `[client.py:IDhallAPIError]`: `RuntimeError` subclass carrying `status_code: int` and `problem: dict[str, Any]`.
- `[client.py:IDhallClient]`: Async HTTP client (`timeout=30.0`, `max_retries=4`, optional `transport`) providing:
  - `request(method, path, *, query_params=None, json_body=None, extra_headers=None) -> Any`
  - `upload_file(path, *, filename, content, content_type=None, field_name="file", form_fields=None, query_params=None) -> Any`

### MCP Tool Annotations & Literal Types (`server.py`)
- `[server.py:READ_ONLY_ANNOTATIONS]`, `[server.py:LOCAL_READ_ANNOTATIONS]`, `[server.py:WRITE_ANNOTATIONS]`, `[server.py:WRITE_IDEMPOTENT_ANNOTATIONS]`, `[server.py:DESTRUCTIVE_ANNOTATIONS]`: `ToolAnnotations` presets applied to registered MCP tools.
- `[server.py:REFERENCE_RESOURCES]`: `Literal['plans', 'perspectives', 'categories', 'classes', 'sites', 'organizations', 'processes', 'products', 'risks', 'risk-types', 'stakeholders', 'stakeholder-types', 'events', 'event-types', 'eval-scales', 'eval-units', 'user-profiles', 'action-plan-templates', 'phases-templates', 'idea-selections', 'idea-rejection-reasons', 'idea-submission-guidances', 'countries']`.
- `[server.py:STAGE_TRANSITIONS]`: `Literal['standby', 'change-approver', 'request-details', 'request-expertise', 'approve--request-implementation-schedule', 'approve--launch-implementation', 'approve--end-implementation', 'reject', 'end-implementation', 'close', 'cancel']`.
- `[server.py:RESOURCE_TARGETS]`: `Literal['idea', 'opportunity-analysis', 'action-plan-task', 'plan', 'event', 'risk']`.

### Registered MCP Tools (34 Tools in `server.py`)
- **Meta & Catalog**:
  - `[server.py:idhall_about]` (`READ_ONLY_ANNOTATIONS`): `GET /api/v1/about`.
  - `[server.py:idhall_whoami]` (`READ_ONLY_ANNOTATIONS`): Decodes JWT claims and invokes `GET /api/v1/users/{sub}` when `sub` is present.
  - `[server.py:idhall_search_endpoints]` (`LOCAL_READ_ANNOTATIONS`): Local lookup via `search_endpoints`.
  - `[server.py:idhall_get_endpoint_spec]` (`READ_ONLY_ANNOTATIONS`): Local lookup via `get_endpoint_spec` with fallback `GET /api/v1/reference/endpoints/{cleaned}`.
- **Ideas / Initiatives**:
  - `[server.py:idhall_list_ideas]` (`READ_ONLY_ANNOTATIONS`): `GET /api/v1/ideas`.
  - `[server.py:idhall_count_ideas]` (`READ_ONLY_ANNOTATIONS`): `GET /api/v1/ideas/count`.
  - `[server.py:idhall_get_idea]` (`READ_ONLY_ANNOTATIONS`): `GET /api/v1/ideas/{idea_id}`.
  - `[server.py:idhall_get_idea_input_availability]` (`READ_ONLY_ANNOTATIONS`): `GET /api/v1/ideas/post-input-availability` or `GET /api/v1/ideas/{idea_id}/patch-input-availability`.
  - `[server.py:idhall_create_idea]` (`WRITE_ANNOTATIONS`): `POST /api/v1/ideas`.
  - `[server.py:idhall_create_idea_draft]` (`WRITE_ANNOTATIONS`): `POST /api/v1/ideas/draft`.
  - `[server.py:idhall_publish_idea_draft]` (`WRITE_ANNOTATIONS`): `POST /api/v1/ideas/{idea_id}/publish`.
  - `[server.py:idhall_update_idea]` (`WRITE_IDEMPOTENT_ANNOTATIONS`): `PATCH /api/v1/ideas/{idea_id}`.
  - `[server.py:idhall_delete_idea]` (`DESTRUCTIVE_ANNOTATIONS`): `DELETE /api/v1/ideas/{idea_id}`.
- **Stages & Implementation**:
  - `[server.py:idhall_get_idea_stage]` (`READ_ONLY_ANNOTATIONS`): `GET /api/v1/ideas/{idea_id}/stages/current`.
  - `[server.py:idhall_transition_idea_stage]` (`DESTRUCTIVE_ANNOTATIONS`): `DELETE /api/v1/ideas/{idea_id}/stages/current` (when `action == "cancel"`) or `POST /api/v1/ideas/{idea_id}/stages/{action}`.
  - `[server.py:idhall_get_idea_implementation]` (`READ_ONLY_ANNOTATIONS`): `GET /api/v1/ideas/{idea_id}/implementation`.
  - `[server.py:idhall_update_idea_implementation_progress]` (`WRITE_ANNOTATIONS`): `POST /api/v1/ideas/{idea_id}/implementation/progress`.
- **Action Plan Tasks**:
  - `[server.py:idhall_list_action_plan_tasks]` (`READ_ONLY_ANNOTATIONS`): `GET /api/v1/ideas/{idea_id}/action-plan/tasks`.
  - `[server.py:idhall_create_action_plan_task]` (`WRITE_ANNOTATIONS`): `POST /api/v1/ideas/{idea_id}/action-plan/tasks`.
  - `[server.py:idhall_update_action_plan_task]` (`WRITE_IDEMPOTENT_ANNOTATIONS`): `PATCH /api/v1/ideas/{idea_id}/action-plan/tasks/{task_id}`.
  - `[server.py:idhall_update_task_progress]` (`WRITE_ANNOTATIONS`): `POST /api/v1/ideas/{idea_id}/action-plan/tasks/{task_id}/progress`.
  - `[server.py:idhall_delete_action_plan_task]` (`DESTRUCTIVE_ANNOTATIONS`): `DELETE /api/v1/ideas/{idea_id}/action-plan/tasks/{task_id}`.
- **Contributions, Memo, Tags & Opportunity Analysis**:
  - `[server.py:idhall_list_idea_contributions]` (`READ_ONLY_ANNOTATIONS`): `GET /api/v1/ideas/{idea_id}/contributions`.
  - `[server.py:idhall_add_idea_contribution]` (`WRITE_ANNOTATIONS`): `POST /api/v1/ideas/{idea_id}/contributions`.
  - `[server.py:idhall_get_idea_memo]` (`READ_ONLY_ANNOTATIONS`): `GET /api/v1/ideas/{idea_id}/memo`.
  - `[server.py:idhall_set_idea_memo]` (`WRITE_IDEMPOTENT_ANNOTATIONS`): `PUT /api/v1/ideas/{idea_id}/memo`.
  - `[server.py:idhall_get_idea_tags]` (`READ_ONLY_ANNOTATIONS`): `GET /api/v1/ideas/{idea_id}/tags`.
  - `[server.py:idhall_manage_idea_tags]` (`WRITE_ANNOTATIONS`): `POST` (`add`), `PUT` (`replace`), or `DELETE` (`remove`) `/api/v1/ideas/{idea_id}/tags`.
  - `[server.py:idhall_get_opportunity_analysis]` (`READ_ONLY_ANNOTATIONS`): `GET /api/v1/ideas/{idea_id}/opportunity-analysis`.
- **Users, Reference Data, Uploads & Generic API**:
  - `[server.py:idhall_list_users]` (`READ_ONLY_ANNOTATIONS`): `GET /api/v1/users`.
  - `[server.py:idhall_get_user]` (`READ_ONLY_ANNOTATIONS`): `GET /api/v1/users/{user_id}`.
  - `[server.py:idhall_list_reference_items]` (`READ_ONLY_ANNOTATIONS`): `GET /api/v1/{resource}`.
  - `[server.py:idhall_upload_resource]` (`WRITE_ANNOTATIONS`): Multipart `POST` to `/api/v1/ideas/{target_id}/resources?field={field}`, `/api/v1/ideas/{target_id}/opportunity-analysis/resources`, `/api/v1/ideas/{target_id}/action-plan/tasks/{task_id}/resources`, `/api/v1/plans/{target_id}/resources`, `/api/v1/events/{target_id}/resources`, or `/api/v1/risks/{target_id}/resources`.
  - `[server.py:idhall_api_request]` (`DESTRUCTIVE_ANNOTATIONS`): Raw `GET`/`POST`/`PUT`/`PATCH`/`DELETE` passthrough via `IDhallClient.request`.

## Invariants
- `[auth.py:IDhallCredentials]`: Frozen dataclass; `token` is excluded from `repr()` via `field(repr=False)`.
- `[auth.py:decode_jwt_payload]`: Does not verify JWT cryptographic signatures locally; rejects tokens exceeding `MAX_JWT_BYTES` (`8192`), containing `\r`/`\n`/`\x00`, lacking exactly 3 `.`-separated segments, or whose base64url-decoded segment 1 is not a JSON `dict`.
- `[auth.py:resolve_credentials]`: Token resolution checks HTTP `Authorization` header first (stripping a case-insensitive `"bearer "` prefix or accepting a bare JWT), falling back to `IDHALL_API_TOKEN` only when `_ACTIVE_TRANSPORT == "stdio"` or `MCP_ALLOW_ENV_TOKEN_IN_HTTP` is truthy (`default=False`); numeric JWT `exp` must be `>= now - 30` and numeric `nbf` must be `<= now + 30`; `X-IDhall-Base-Url` host mismatches against JWT `iss` host raise `IDhallAuthError` unless `IDHALL_ALLOW_BASE_URL_OVERRIDE` is truthy (`default=False`); base URL resolves in order `X-IDhall-Base-Url` -> `IDHALL_BASE_URL` -> JWT `iss` (raising `IDhallAuthError` if all three are absent); `Accept-Language` resolves as `header -> IDHALL_LANGUAGE -> "fr"` and `IDhall-Timezone` resolves as `header -> IDHALL_TIMEZONE -> None`.
- `[auth.py:_sanitize_header_value]`: Rejects `\r`, `\n`, `\x00`, or values not matching `^[A-Za-z0-9_./+\-,;= ]{1,64}$` with `IDhallAuthError` on forwarded `Accept-Language` and `IDhall-Timezone` headers.
- `[auth.py:validate_base_url]`: Enforces `https` scheme, non-empty hostname, no embedded userinfo, path in `{"", "/"}`, empty query/fragment, port in `(None, 443)` unless `IDHALL_ALLOW_CUSTOM_PORTS` is truthy, host allowlist precedence (`IDHALL_ALLOWED_HOSTS` -> `configured_base_url` host -> `*.idhall.com`), and anti-SSRF network checks (blocking `localhost`, `ip6-localhost`, `ip6-loopback`, `*.localhost`, non-public literal IPs, and DNS resolutions to non-public IPs unless `IDHALL_ALLOW_PRIVATE_NETWORKS` is truthy; DNS `OSError` does not block).
- `[catalog.py:_load_reference]`: Checks `IDHALL_REFERENCE_JSON` strictly first, then `DEFAULT_REF_PATH`, then `BUNDLED_REF_PATH`; caches the loaded catalog via `@lru_cache(maxsize=1)` and returns `{"endpoints_index": [], "endpoint_details": {}}` if the resolved file does not exist.
- `[catalog.py:search_endpoints]`: Clamps `limit` to `[1, 100]`, matches all whitespace-separated lowercase tokens across `method`, `url`, `title`, and `endpoint_id`, and prefixes returned `path` values with `"/api/v1"`.
- `[client.py:normalize_api_path]`: Rejects empty paths, absolute/scheme-relative URLs, `?`/`#`/`\`/`@`/`\r`/`\n`/`\x00`, raw or URL-decoded `..` segments, `//`, and bare `"/api/v1"`; enforces `^/api/v1/[A-Za-z0-9._~/()\-]+$`.
- `[client.py:IDhallClient.request]`: Permits only `GET`, `POST`, `PUT`, `PATCH`, `DELETE`; when `IDHALL_READ_ONLY` is truthy, blocks any method outside `{"GET", "HEAD", "OPTIONS"}` with `IDhallAPIError(403, ...)`. When `json_body is not None` or any non-`None` query param is a `dict` or a non-`props` `list`, merges query params into the JSON body via `setdefault` rather than URL query parameters.
- `[client.py:IDhallClient._build_headers]`: Drops any caller-supplied `extra_headers` entry with lowercase key `"authorization"`.
- `[client.py:IDhallClient._send_with_retry]`: Disables redirects (`follow_redirects=False`); executes up to `max_retries` total attempts (at most `max_retries - 1` retries; default `4` attempts / `3` retries) on HTTP `429` (all methods) and HTTP `502`/`503`/`504` only for `{"GET", "HEAD", "OPTIONS", "PUT"}` using numeric `Retry-After` or exponential backoff starting at `2.0`s capped at `30.0`s; enforces `len(resp.content) <= get_max_response_bytes()` (raising `IDhallAPIError(502, ...)`); converts HTTP `>= 400` responses via RFC 7807 `_format_problem`; for non-error responses returns `{"status": resp.status_code, "ok": True}` on HTTP `204` or empty body, `resp.json()` when `"json"` appears in lowercased `content-type`, and `{"status": resp.status_code, "content_type": content_type, "text": resp.text}` otherwise.
- `[client.py:IDhallClient.upload_file]`: Blocked with `IDhallAPIError(403, ...)` when `IDHALL_READ_ONLY` is truthy; rejects empty bytes or payloads exceeding `get_max_upload_bytes()`; enforces `sanitize_upload_filename` (no empty, `.`, `..`, control chars, quotes, or `> 255` chars) and `_resolve_content_type` MIME regex; always sends `POST` with timeout `max(self.timeout, 60.0)`.
- `[client.py:_emit_audit_log]`: Emits structured JSON containing only `ts`, `event`, `user_sub`, `method`, `path`, `status`, `duration_ms`, and `ok` (never tokens or request/response bodies); enabled by default unless `MCP_AUDIT_LOG` is falsy.
- `[server.py:_get_client]`: Resolves credentials fresh per tool invocation via `resolve_credentials()` without cross-request client/credential caching.
- `[server.py:idhall_get_endpoint_spec]`: Validates `endpoint_id` against `^[A-Z]+__[A-Za-z0-9_()\-]+$` before catalog lookup or API fallback, copies cached local dicts with `dict(local)` before stripping `request_headers` (unless `include_headers=True`).
- `[server.py:idhall_whoami]`: Projects only `{sub, name, iss, exp, idhall:appver}` from JWT claims and fetches `GET /api/v1/users/{sub}` only when `sub` is non-`None`.
- `[server.py:idhall_list_ideas]` / `[server.py:idhall_list_users]` / `[server.py:idhall_list_reference_items]`: Enforce `offset >= 0` and clamp `page_size` to `[1, 100]`; `idhall_list_reference_items` forces `query_params=None` when `resource == "countries"`.
- `[server.py:idhall_create_idea]` / `[server.py:idhall_create_idea_draft]`: Enforce `1 <= len(title) <= 150`, `plan >= 1` (required on create, optional on draft), and merge `extra_fields` last via `payload.update(extra_fields)`.
- `[server.py:idhall_transition_idea_stage]`: Requires `action` in `STAGE_TRANSITIONS`; `action == "cancel"` always sends `DELETE /api/v1/ideas/{idea_id}/stages/current` without `payload`.
- `[server.py:idhall_upload_resource]`: Strips whitespace from `content_base64`, rejects Base64 strings exceeding `((get_max_upload_bytes() + 2) // 3) * 4 + 16` before strict `base64.b64decode(..., validate=True)`, and requires `field` when `target == "idea"` and `task_id` when `target == "action-plan-task"`.
- `[server.py:LANFriendlySecurityMiddleware]`: Passes non-`http` ASGI scopes and HTTP requests lacking an `Origin` header through without `Origin` rejection; rejects HTTP requests whose non-empty `Origin` fails `is_origin_allowed` (requiring scheme in `{"http", "https"}` and non-empty `netloc`, allowing exact `Host` netloc/hostname matches — stripping `:port` unless `Host` starts with `[` — or `MCP_ALLOWED_ORIGINS` containing `"*"` or an exact `strip().lower().rstrip("/")` origin) with HTTP `403`, and enforces `get_max_http_body_bytes()` (positive-digit `MCP_MAX_HTTP_BODY_BYTES`, else `((get_max_upload_bytes() + 2) // 3) * 4 + 2 * 1024 * 1024`) on both `Content-Length` and streamed `http.request` body chunks with HTTP `413`.
- `[server.py:main]`: Loads `.env` via `load_dotenv()` only when `transport == "stdio"` or `--load-dotenv` is passed; always mounts `LANFriendlySecurityMiddleware` on `streamable-http` and `sse` transports.

## Side Effects
- `[auth.py:set_active_transport]`: Mutates module-level global `_ACTIVE_TRANSPORT`.
- `[auth.py:_check_ssrf_network]`: Executes synchronous DNS resolution via `socket.getaddrinfo(hostname, 443, type=socket.SOCK_STREAM)` for non-IP hostnames unless `IDHALL_ALLOW_PRIVATE_NETWORKS` is enabled.
- `[auth.py:resolve_credentials]`: Reads FastMCP HTTP request headers, wall-clock time (`time.time()`), and authentication/SSRF environment variables.
- `[catalog.py:_load_reference]`: Reads the catalog JSON file from disk (`IDHALL_REFERENCE_JSON`, `docs/idhall_api_reference.json`, or wheel-bundled `mcp_idhall/data/idhall_api_reference.json`) and caches it in process memory.
- `[client.py:_AUDIT_LOGGER]` / `[client.py:_emit_audit_log]`: Configures logger `"mcp_idhall.audit"` on import (attaching a `stderr` `StreamHandler` with `propagate = False`) and emits JSON audit records to `stderr` on each API call when `MCP_AUDIT_LOG` is enabled.
- `[client.py:IDhallClient._send_with_retry]`: Performs outbound async HTTPS calls to the IDhall API via `httpx.AsyncClient` and awaits `asyncio.sleep(...)` during retry backoff.
- `[server.py:mcp]`: Module import instantiates `FastMCP` and registers all 34 MCP tools and the `GET /health` custom route.
- `[server.py:_get_client]` / `[client.py:IDhallClient.request]` / `[client.py:IDhallClient.upload_file]`: All registered MCP tools except local-only `[server.py:idhall_search_endpoints]` perform outbound IDhall API calls — read-only tools issue `GET` requests (including `[server.py:idhall_get_endpoint_spec]` on local catalog miss and `[server.py:idhall_whoami]` when JWT `sub` is present), while write and destructive tools mutate or delete remote IDhall resources via `POST`, `PUT`, `PATCH`, `DELETE`, and multipart uploads.
- `[server.py:LANFriendlySecurityMiddleware]`: Writes HTTP `403` or `413` JSON responses directly to the ASGI `send` channel on policy violations.
- `[server.py:main]`: Parses `sys.argv`, reads `MCP_TRANSPORT`/`MCP_HOST`/`MCP_PORT`, updates `_ACTIVE_TRANSPORT`, optionally loads `.env` into process environment variables via `load_dotenv()`, and runs a blocking `stdio` loop or binds an HTTP listener on `(host, port)`.

## Verification
- Run: `pytest`
