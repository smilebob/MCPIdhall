# EGM Drift Report — 2026-12-31

Audited contracts: `EGM.md`, `src/EGM.md`, `src/mcp_idhall/EGM.md`, `scripts/EGM.md` against all 7 source files (`src/mcp_idhall/{__init__,auth,catalog,client,server}.py` and `scripts/{build_docs_and_openapi,fetch_idhall_reference}.py`).

No `High`-priority drift or doc-to-code hallucinations (invented tools, routes, enums, classes, or flags) were detected. All findings below are coverage or wording precision refinements proposed as `Design correction` for human approval.

## src/mcp_idhall/EGM.md

*   **[Medium] Unexplained deviation**: Missing coverage of `IDhallClient._send_with_retry` non-error return payload shapes and imprecise retry-count phrasing (`retries up to max_retries` vs `max_retries` total attempts).
    *   Design: `src/mcp_idhall/EGM.md:102` states `[client.py:IDhallClient._send_with_retry]` "retries up to `max_retries`" and describes error conversion, without documenting non-error response return contracts.
    *   Code: `src/mcp_idhall/client.py:225-248` runs `range(1, self.max_retries + 1)` with `attempt < self.max_retries` (at most `max_retries - 1` retries, i.e., `max_retries` total attempts, default `4`), and `src/mcp_idhall/client.py:285-291` returns `{"status": resp.status_code, "ok": True}` on HTTP `204` or empty body, `resp.json()` when `"json"` appears in lowercased `content-type`, and `{"status": resp.status_code, "content_type": content_type, "text": resp.text}` otherwise.
    *   Priority: Callers and tests relying on retry budgets or HTTP `204`/non-JSON return envelopes could miscompute attempt counts or mishandle response shapes.
    *   Proposed action: Design correction

*   **[Medium] Unexplained deviation**: Missing coverage of base-URL and header fallback precedence and bare-JWT acceptance in `resolve_credentials`.
    *   Design: `src/mcp_idhall/EGM.md:26,94` lists the input headers and environment variables and documents token fallback and `X-IDhall-Base-Url` vs `iss` mismatch, but omits base-URL precedence, `Accept-Language`/`IDhall-Timezone` fallback order, and bare `Authorization` header acceptance.
    *   Code: `src/mcp_idhall/auth.py:216-220` strips a case-insensitive `"bearer "` prefix or accepts a bare JWT in `Authorization`; `src/mcp_idhall/auth.py:265-270` resolves base URL in order `X-IDhall-Base-Url` -> `IDHALL_BASE_URL` -> JWT `iss` (raising `IDhallAuthError` if none are present); `src/mcp_idhall/auth.py:273-282` resolves `Accept-Language` as `header -> IDHALL_LANGUAGE -> "fr"` and `IDhall-Timezone` as `header -> IDHALL_TIMEZONE -> None`.
    *   Priority: Operators configuring multi-tenant overrides or reverse proxies need the exact base-URL and header precedence to avoid misrouting or unexpected `IDhallAuthError` failures.
    *   Proposed action: Design correction

*   **[Medium] Unexplained deviation**: Missing coverage of exact `Origin` validation rules (including absent `Origin` pass-through and `*` wildcard) and default HTTP body-size cap formula.
    *   Design: `src/mcp_idhall/EGM.md:16-17,112` notes that `is_origin_allowed` validates browser `Origin` against `Host`/`MCP_ALLOWED_ORIGINS` and `LANFriendlySecurityMiddleware` enforces `get_max_http_body_bytes()`, without detailing the allowlist rules or default body-size formula.
    *   Code: `src/mcp_idhall/server.py:1438-1443` accepts positive-digit `MCP_MAX_HTTP_BODY_BYTES` or defaults to `((get_max_upload_bytes() + 2) // 3) * 4 + 2 * 1024 * 1024`; `src/mcp_idhall/server.py:1446-1467,1486-1487` permits requests lacking an `Origin` header, rejects schemes outside `{"http", "https"}` or empty netloc when present, allows exact `Host` netloc or hostname match (stripping port unless `Host` starts with `[`), and allows `MCP_ALLOWED_ORIGINS` containing `"*"` or an exact normalized origin.
    *   Priority: Security reviewers and reverse-proxy operators depend on the exact `Origin` bypass conditions and body-cap calculation when configuring LAN/proxy deployments.
    *   Proposed action: Design correction

*   **[Low] Unexplained deviation**: Missing coverage of non-structured query-parameter serialization in `IDhallClient.request` and case-insensitive fallback lookup in `catalog.get_endpoint_spec`.
    *   Design: `src/mcp_idhall/EGM.md:31,97-98,100` documents structured JSON-body merging in `IDhallClient.request` and `catalog.search_endpoints`, without documenting URL query encoding for `props`/booleans or `get_endpoint_spec` fallback matching.
    *   Code: `src/mcp_idhall/client.py:330,342-348` drops `None` query values, joins `props` lists with spaces (`" ".join(str(x) for x in v if x)`), and encodes `bool` values as `"true"`/`"false"`; `src/mcp_idhall/catalog.py:61-68` checks exact key lookup in `endpoint_details` first and falls back to stripped case-insensitive key matching (returning only `dict` values).
    *   Priority: Only affects low-level wire formatting and direct helper callers without altering documented public signatures.
    *   Proposed action: Design correction

*   **[Low] Unexplained deviation**: Missing coverage of Pydantic field bounds on action-plan task, progress, contribution, and tag MCP tools.
    *   Design: `src/mcp_idhall/EGM.md:108-111` documents parameter bounds for list, idea-creation, stage-transition, and upload tools, but omits bounds on the remaining ID-bearing and write tools.
    *   Code: `src/mcp_idhall/server.py:362-1203` enforces `>= 1` on entity IDs (`idea_id`, `task_id`, `user_id`, `owner`, `phase`), `0 <= percent <= 100` (`server.py:718,880`), `1 <= len(title) <= 255` on task creation (`server.py:789`), `text` `min_length=1` on contributions (`server.py:980`), and `tags` `min_length=1` on tag management (`server.py:1071`).
    *   Priority: FastMCP advertises these Pydantic constraints directly in tool JSON Schemas, so omitting them from prose invariants is a minor documentation gap.
    *   Proposed action: Design correction

## scripts/EGM.md

*   **[Low] Unexplained deviation**: Implies `query_params` truncation in `build_synthese` appends a `(+N)` suffix alongside `payload_params` and schema property previews, whereas `query_params` is sliced silently.
    *   Design: `scripts/EGM.md:40` states `[build_docs_and_openapi.py:build_synthese]` "Truncates rendered query parameters at 6, payload parameters at 8, and schema property previews at 10 (with `(+N)` suffix)".
    *   Code: `scripts/build_docs_and_openapi.py:502-507,520-522` appends `(+N)` only for `payload_params` (`> 8`, line 506) and schema property previews (`> 10`, lines 521-522), while `query_params` (line 503) slices `e["query_params"][:6]` with no `(+N)` suffix.
    *   Priority: Only affects wording about human-readable Markdown table truncation; OpenAPI generation and runtime code are unaffected.
    *   Proposed action: Design correction

*   **[Low] Unexplained deviation**: Omits fixed `Accept: application/json` and `Accept-Language: fr` HTTP headers sent by `fetch_idhall_reference.py:main`.
    *   Design: `scripts/EGM.md:10,45` notes that `fetch_idhall_reference.py` sends the `Authorization: Bearer <token>` header, without mentioning the fixed `Accept` and `Accept-Language` headers.
    *   Code: `scripts/fetch_idhall_reference.py:84-88` sends fixed headers `Authorization`, `Accept: application/json`, and `Accept-Language: fr` on all reference fetch requests.
    *   Priority: Explains French localization in the exported reference catalog but does not impact callers.
    *   Proposed action: Design correction

## src/EGM.md

No drift detected.

## EGM.md

*   **[Low] Unexplained deviation**: `Global Side Effects` omits local `.env` disk reads performed by `src/mcp_idhall/server.py:main` and `scripts/fetch_idhall_reference.py:load_env`.
    *   Design: `EGM.md:47-50` documents remote IDhall HTTP traffic, `docs/` reference artifacts, network listener/DNS, and `stderr` audit logging under `Global Side Effects`, while `.env` loading appears only under `Global Invariants` (`EGM.md:45`).
    *   Code: `src/mcp_idhall/server.py:1556-1557` calls `load_dotenv()` (reading `.env` into process environment variables) when `args.transport == "stdio"` or `--load-dotenv` is passed, and `scripts/fetch_idhall_reference.py:19,23-33,81` reads `<repo>/.env` directly from disk.
    *   Priority: Minor organizational completeness gap because `.env` loading behavior is already stated in `Global Invariants`.
    *   Proposed action: Design correction
