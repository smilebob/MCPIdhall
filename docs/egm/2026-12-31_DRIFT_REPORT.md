# EGM Drift Report — 2026-12-31 (v0.4.1 @ `8521a2c` — 0 High, 0 Medium)

Audited contracts: `EGM.md`, `src/EGM.md`, `src/mcp_idhall/EGM.md`, `scripts/EGM.md` against all 14 source files (`src/mcp_idhall/{__init__,auth,catalog,client,server}.py`, `scripts/{build_docs_and_openapi,fetch_idhall_reference,build_seo_site,ping_indexnow}.py`, and `scripts/seo_site/{__init__,builder,content,markdown_render,templates}.py`).

**Summary:**
- `High`: **0** (no doc-to-code hallucinations — invented tools, routes, enums, classes, or flags).
- `Medium`: **0** across all 4 contracts (`src/mcp_idhall/EGM.md`, `scripts/EGM.md`, `EGM.md`, and `src/EGM.md` are fully aligned with live code at `8521a2c`, including `v0.4.1` and `fetch_idhall_reference.py` `--refresh` / `PLACEHOLDER_BASE_URL` / `anonymize_text` / `save_json`).
- `Low`: **5** minor documentation omissions previously accepted via `/grill-me`.

---

## src/mcp_idhall/EGM.md

**0 `High`, 0 `Medium`.**

*   **[Low] Unexplained deviation *(accepted via `/grill-me`)*:** Missing coverage of non-structured query-parameter serialization in `IDhallClient.request` and case-insensitive fallback lookup in `catalog.get_endpoint_spec`.
    *   Design: `src/mcp_idhall/EGM.md:32,98-99,101` documents structured JSON-body merging in `IDhallClient.request` and `catalog.search_endpoints`, without documenting URL query encoding for `props`/booleans or `get_endpoint_spec` fallback matching.
    *   Code: `src/mcp_idhall/client.py:330,342-348` drops `None` query values, joins `props` lists with spaces (`" ".join(str(x) for x in v if x)`), and encodes `bool` values as `"true"`/`"false"`; `src/mcp_idhall/catalog.py:64-75` checks exact key lookup in `endpoint_details` first and falls back to stripped case-insensitive key matching (returning only `dict` values).
    *   Priority: Minor serialization and lookup fallback detail that does not mislead callers integrating against the documented contract.
    *   Proposed action: Accept deviation

*   **[Low] Unexplained deviation *(accepted via `/grill-me`)*:** Missing coverage of Pydantic field bounds on action-plan task, progress, contribution, and tag MCP tools.
    *   Design: `src/mcp_idhall/EGM.md:109-112` documents parameter bounds for list, idea-creation, stage-transition, and upload tools, but omits bounds on the remaining ID-bearing and write tools.
    *   Code: `src/mcp_idhall/server.py:362-1203` enforces `>= 1` on entity IDs (`idea_id`, `task_id`, `user_id`, `owner`, `phase`), `0 <= percent <= 100` (`server.py:718,880`), `1 <= len(title) <= 255` on task creation (`server.py:789`), `text` `min_length=1` on contributions (`server.py:980`), and `tags` `min_length=1` on tag management (`server.py:1071`).
    *   Priority: Low-risk omission because runtime JSON schemas exposed by FastMCP advertise every bound directly to callers.
    *   Proposed action: Accept deviation

---

## scripts/EGM.md

**0 `High`, 0 `Medium`.** (`build_seo_site.py`, `seo_site/builder.py`, `ping_indexnow.py`, and `fetch_idhall_reference.py` `--refresh` / `anonymize_text` / `PLACEHOLDER_BASE_URL` / `save_json` are aligned with live code at `8521a2c`.)

*   **[Low] Unexplained deviation *(accepted via `/grill-me`)*:** Implies `query_params` truncation in `build_synthese` appends a `(+N)` suffix alongside `payload_params` and schema property previews, whereas `query_params` is sliced silently.
    *   Design: `scripts/EGM.md:45` states `[build_docs_and_openapi.py:build_synthese]` "Truncates rendered query parameters at 6, payload parameters at 8, and schema property previews at 10 (with `(+N)` suffix)".
    *   Code: `scripts/build_docs_and_openapi.py:502-507,520-522` appends `(+N)` only for `payload_params` (`> 8`, line 506) and schema property previews (`> 10`, lines 521-522), while `query_params` (line 503) slices `e["query_params"][:6]` with no `(+N)` suffix.
    *   Priority: Cosmetic formatting nuance in generated Markdown documentation with no runtime or API impact.
    *   Proposed action: Accept deviation

*   **[Low] Unexplained deviation *(accepted via `/grill-me`)*:** Omits fixed `Accept: application/json` and `Accept-Language: fr` HTTP headers sent by `fetch_idhall_reference.py:main`.
    *   Design: `scripts/EGM.md:11,52` notes that `fetch_idhall_reference.py` sends the `Authorization: Bearer <token>` header, without mentioning the fixed `Accept` and `Accept-Language` headers.
    *   Code: `scripts/fetch_idhall_reference.py:110-114` sends fixed headers `Authorization`, `Accept: application/json`, and `Accept-Language: fr` on all reference fetch requests.
    *   Priority: Minor header omission that does not break callers or change script invocation.
    *   Proposed action: Accept deviation

---

## src/EGM.md

No drift detected (**0 `High`, 0 `Medium`, 0 `Low`**).

---

## EGM.md

**0 `High`, 0 `Medium`.** (Root `System Overview`, `Subdirectories & System Boundaries`, `Global Invariants`, and `Global Side Effects` are aligned with `src/mcp_idhall/EGM.md` and `scripts/EGM.md`.)

*   **[Low] Unexplained deviation *(accepted via `/grill-me`)*:** `Global Side Effects` omits local `.env` disk reads performed by `src/mcp_idhall/server.py:main` and `scripts/fetch_idhall_reference.py:load_env`.
    *   Design: `EGM.md:47-50` documents external HTTP traffic, shared reference & site artifacts, network listener/DNS, and `stderr` audit logging under `Global Side Effects`, while `.env` loading appears only under `Global Invariants` (`EGM.md:45`).
    *   Code: `src/mcp_idhall/server.py:1556-1557` calls `load_dotenv()` (reading `.env` into process environment variables) when `args.transport == "stdio"` or `--load-dotenv` is passed, and `scripts/fetch_idhall_reference.py:20,25-35,107` reads `<repo>/.env` directly from disk.
    *   Priority: Pure cross-section duplication omission since `.env` loading is already accurately documented under `Global Invariants`.
    *   Proposed action: Accept deviation
