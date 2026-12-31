# Complete User Guide — MCPIdhall

> 🇬🇧 **English** | [🇫🇷 **Version française (GUIDE_UTILISATEUR.md)**](GUIDE_UTILISATEUR.md)

> **From Beginner to Professional:** everything you need to install, configure, use daily, and deploy in production the **MCPIdhall** MCP server for the **IDhall** REST API (*Humanperf Software*).

---

## Table of Contents

1. [Overview: How MCPIdhall Works](#1-overview-how-mcpidhall-works)
2. [Beginner Level — Get Started in 10 Minutes (Local `stdio` Mode)](#2-beginner-level--get-started-in-10-minutes-local-stdio-mode)
3. [Intermediate Level — Daily Read & Write Workflows](#3-intermediate-level--daily-read--write-workflows)
4. [Advanced Level — Unlock 100% of All 208 IDhall Endpoints](#4-advanced-level--unlock-100-of-all-208-idhall-endpoints)
5. [Professional Level — Multi-User Deployment & Security](#5-professional-level--multi-user-deployment--security)
6. [Appendix — Environment Variables & Troubleshooting FAQ](#6-appendix--environment-variables--troubleshooting-faq)

---

## 1. Overview: How MCPIdhall Works

**MCPIdhall** is a **Model Context Protocol (MCP)** server built with **FastMCP** that connects AI assistants (Antigravity, Claude Desktop, Cursor, VS Code Copilot, etc.) directly to your **IDhall** instance in read and write mode.

```mermaid
flowchart LR
    U["User + AI Assistant<br/>(MCP Client)"] -->|"Personal JWT Token"| M["MCPIdhall Server<br/>(FastMCP)"]
    M -->|"Authorization: Bearer JWT<br/>HTTPS / REST v1"| I["IDhall Instance<br/>(e.g., my-company.idhall.com)"]
    M -.->|"Instant local search<br/>(0 API calls)"| C["Local Catalog<br/>(208 endpoints)"]
```

### Core Security Principles
* **Per-user JWT token:** Every user supplies their **own IDhall JWT token**. No token is ever shared between users.
* **Strict RBAC enforcement:** Every action performed via AI inherits the exact permissions of the user's IDhall access profile.
* **Automatic instance detection:** Your IDhall instance URL (e.g. `https://my-company.idhall.com`) is automatically inferred from the JWT `iss` claim.

---

## 2. Beginner Level — Get Started in 10 Minutes (Local `stdio` Mode)

### Step 1: Generate Your Personal JWT Token in IDhall

1. Log into your IDhall instance (e.g., `https://my-company.idhall.com`).
2. Click your name in the top-right corner and navigate to:
   **`My Account > Login & Security > REST API authentication tokens`**
   *(direct path: `https://<your-instance>.idhall.com/account-settings.php?tab=security#api-tokens-section`)*.
3. Click **Generate a new token**:
   * Give it a descriptive name (e.g., `MCPIdhall - Workstation`).
   * Set a reasonable **expiration date** (e.g., 3–12 months).
   * *(Optional)* Restrict usage to specific **IP addresses**.
4. **Copy the token immediately** — IDhall displays it **only once**.

> ⚠️ **Security notice:** Treat your JWT token like a password. Never commit it to Git or share it in chat/email.

---

### Step 2: Install Prerequisites & Project

You need **Python ≥ 3.11** and **[`uv`](https://docs.astral.sh/uv/)**.

1. **Install `uv`** (if not already installed):
   * Linux / macOS:
     ```bash
     curl -LsSf https://astral.sh/uv/install.sh | sh
     ```
   * Windows (PowerShell):
     ```powershell
     powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
     ```
2. **Zero-clone option via `uvx` (direct from GitHub)** — recommended for quick desktop setup:
   ```bash
   uvx --from git+https://github.com/smilebob/MCPIdhall mcp-idhall --help
   ```
   *(You can also browse the [interactive OpenAPI 3.1.0 explorer](https://smilebob.github.io/MCPIdhall/api/) online.)*
3. **Or clone from source** (for development or local customization):
   ```bash
   git clone https://github.com/smilebob/MCPIdhall.git
   cd MCPIdhall
   uv sync
   uv run mcp-idhall --help
   ```

---

### Step 3: Connect `MCPIdhall` to Your MCP Client

Add the following entry to your MCP client config (`~/.gemini/config/mcp_config.json` in Antigravity, `claude_desktop_config.json` in Claude Desktop, `.cursor/mcp.json` in Cursor):

```json
{
  "mcpServers": {
    "idhall": {
      "command": "uv",
      "args": [
        "--directory",
        "/path/to/MCPIdhall",
        "run",
        "mcp-idhall"
      ],
      "env": {
        "IDHALL_API_TOKEN": "<your_idhall_jwt_token>"
      }
    }
  }
}
```

Restart or refresh your MCP client.

---

### Step 4: Your First 3 Read-Only Tests

1. **Verify your identity:**
   > *"Who am I in IDhall? Show my name, email, and the IDhall version."*
   *(Calls `idhall_whoami` and `idhall_about`.)*
2. **List plans and initiatives:**
   > *"List the available plans in IDhall, then show the 5 latest initiatives with their title and plan."*
   *(Calls `idhall_list_reference_items` and `idhall_list_ideas`.)*
3. **Count initiatives:**
   > *"How many initiatives exist in the Continuous Improvement plan?"*
   *(Calls `idhall_count_ideas`.)*

---

## 3. Intermediate Level — Daily Read & Write Workflows

### Understanding Field Projection (`props`)

By default, IDhall `GET` endpoints return only minimal fields (`id`, `title`). To retrieve descriptions, authors, stages, or dates, the assistant passes `props=[...]`.

### Creating & Updating Initiatives Safely

* **Start with a draft (`idhall_create_idea_draft`):**
  > *"Create a draft initiative in plan #27 titled 'Monthly Reporting Automation' with this description: ..."*
* **Publish when ready (`idhall_publish_idea_draft`):**
  > *"Publish draft initiative #912."*
* **Partial updates (`idhall_update_idea`):**
  > *"Update the context of initiative #912 to: ..."*
* **Deletion (`idhall_delete_idea`):** always confirm explicitly before deleting.

### Managing Action Plans, Collaboration & Workflow

* **Action plan tasks:** list (`idhall_list_action_plan_tasks`), create (`idhall_create_action_plan_task`), update (`idhall_update_action_plan_task`), update progress (`idhall_update_task_progress`), or delete (`idhall_delete_action_plan_task`).
* **Collaboration:** add contributions (`idhall_add_idea_contribution`), set memos (`idhall_set_idea_memo`), manage tags (`idhall_manage_idea_tags`).
* **Workflow transitions (`idhall_transition_idea_stage`):**
  `standby`, `change-approver`, `request-details`, `request-expertise`, `approve--request-implementation-schedule`, `approve--launch-implementation`, `approve--end-implementation`, `reject`, `end-implementation`, `close`, `cancel`.

### Binary File Attachments & Write Guardrails (`v0.4.0`)

* **Binary attachments (`idhall_upload_resource`):** uploads files in RFC 7578 `multipart/form-data` (up to `25 MiB` by default, configurable via `IDHALL_MAX_UPLOAD_BYTES`) on 6 targets: `idea` (`field` required: `context`, `description`, or `benefits`), `opportunity-analysis`, `action-plan-task` (`task_id` required), `plan`, `event`, and `risk`.
* **Targeted spelling confirmation:** before any free-text write (idea, contribution, memo, task, progress/transition comment, audit), the server instructions and `idhall` skill prompt for a brief confirmation on unverified proper nouns (company, person, product, site, acronym) or uncertain/dictated words.
* **Action extraction on contributions (`W6`):** with the `idhall` skill, adding a contribution from meeting notes, emails, or transcripts extracts concrete actions, checks existing tasks in 1 call to avoid duplicates, and proposes creations/updates for confirmation.

---

## 4. Advanced Level — Unlock 100% of All 208 IDhall Endpoints

For specialized endpoints (audits, stakeholder contacts, opportunity analysis criteria, risks, action-plan templates, registration requests…), the AI follows a 3-step workflow:

1. **`idhall_search_endpoints`** *(local, instant, 0 network calls)* — locates the exact endpoint.
2. **`idhall_get_endpoint_spec`** *(local, instant)* — inspects required parameters, filters, payload fields, and schemas.
3. **`idhall_api_request`** — executes `GET`, `POST`, `PUT`, `PATCH`, or `DELETE` against `/api/v1/...`.

### Refreshing Local Documentation After an IDhall Upgrade

```bash
python3 scripts/fetch_idhall_reference.py
python3 scripts/build_docs_and_openapi.py
```

---

## 5. Professional Level — Multi-User Deployment & Security

For team or enterprise deployments, run **one shared `MCPIdhall` server** in **`streamable-http`** mode so every user authenticates independently with `Authorization: Bearer <jwt>`.

```mermaid
sequenceDiagram
    participant Alice as MCP Client (Alice)
    participant Bob as MCP Client (Bob)
    participant MCP as MCPIdhall Server (HTTP)
    participant IDhall as IDhall API v1

    Alice->>MCP: POST /mcp (Authorization: Bearer JWT_Alice)
    MCP->>IDhall: GET /api/v1/ideas (Authorization: Bearer JWT_Alice)
    IDhall-->>Alice: Filtered by Alice's RBAC permissions

    Bob->>MCP: POST /mcp (Authorization: Bearer JWT_Bob)
    MCP->>IDhall: POST /api/v1/ideas (Authorization: Bearer JWT_Bob)
    IDhall-->>Bob: Logged under Bob's account
```

### Docker, Portainer & Nginx Proxy Manager

See the dedicated beginner-to-pro deployment guide: **[`docs/DOCKER_PORTAINER_GUIDE.md`](DOCKER_PORTAINER_GUIDE.md)**.

### Running Directly Without Docker

```bash
uv run mcp-idhall --transport streamable-http --host 127.0.0.1 --port 8000
```

> 🔒 **Security by default:** In HTTP modes (`streamable-http` / `sse`), `.env` is **never** loaded automatically unless `--load-dotenv` is explicitly passed, and fallback to `IDHALL_API_TOKEN` is **blocked by default** unless `MCP_ALLOW_ENV_TOKEN_IN_HTTP=true`. Always place a TLS reverse proxy (Nginx Proxy Manager, Caddy, Traefik, Nginx) in front of the server.

### On-Premise IDhall Deployments (Private Network)

By default, anti-SSRF protection allows only public HTTPS `*.idhall.com` hosts on port `443` and blocks private/RFC 1918, CGNAT, loopback, and cloud-metadata IPs. For an internal on-premise IDhall instance, explicitly configure:

```bash
export IDHALL_BASE_URL="https://idhall.my-company.internal"
export IDHALL_ALLOWED_HOSTS="idhall.my-company.internal"
export IDHALL_ALLOW_PRIVATE_NETWORKS="true"  # Only for trusted internal on-premise instances
```

---

## 6. Appendix — Environment Variables & Troubleshooting FAQ

### Environment Variables (All 19 Runtime Variables)

| Variable | Category | Default | Description |
| :--- | :--- | :--- | :--- |
| `IDHALL_API_TOKEN` | Auth | — | Personal IDhall JWT for `stdio` mode. **Blocked by default in HTTP modes even if `Authorization` is absent**, unless `MCP_ALLOW_ENV_TOKEN_IN_HTTP=true`. |
| `IDHALL_BASE_URL` | Auth / Tenant | JWT `iss` claim | HTTPS URL of your IDhall instance. Locks outbound traffic to this host when `IDHALL_ALLOWED_HOSTS` is unset. |
| `MCP_ALLOW_ENV_TOKEN_IN_HTTP` | Auth | `false` | Opt-in to allow `IDHALL_API_TOKEN` fallback in HTTP modes (discouraged for multi-user servers). |
| `IDHALL_ALLOWED_HOSTS` | SSRF | `*.idhall.com` | Comma-separated allowed HTTPS hostnames (supports `*.domain` and `*`). |
| `IDHALL_ALLOW_PRIVATE_NETWORKS` | SSRF | `false` | Set `true` **only** for internal on-premise IDhall deployments on private IPs. |
| `IDHALL_ALLOW_CUSTOM_PORTS` | SSRF | `false` | Set `true` to allow non-`443` HTTPS ports on the IDhall base URL. |
| `IDHALL_ALLOW_BASE_URL_OVERRIDE` | SSRF | `false` | Set `true` to allow `X-IDhall-Base-Url` host to differ from the JWT `iss` host. |
| `IDHALL_READ_ONLY` | Access Control | `false` | Set `true` to block all mutating requests (`POST`/`PUT`/`PATCH`/`DELETE` and uploads) with `HTTP 403`. |
| `MCP_TRANSPORT` | Transport | `stdio` (`streamable-http` in Docker) | Active MCP transport: `stdio`, `streamable-http`, or `sse`. |
| `MCP_HOST` | Transport | `127.0.0.1` (`0.0.0.0` in Docker) | HTTP listen address (`streamable-http` / `sse`). |
| `MCP_PORT` | Transport | `8000` | HTTP listen port (`streamable-http` / `sse`). |
| `MCP_ALLOWED_ORIGINS` | HTTP Security | — *(same `Host`)* | Comma-separated browser `Origin` allowlist (supports `*`) for DNS-rebinding middleware. |
| `MCP_MAX_HTTP_BODY_BYTES` | Limits | Derived from upload cap (~35.3 MiB) | Maximum incoming HTTP request body size (`HTTP 413` on overflow). |
| `IDHALL_MAX_UPLOAD_BYTES` | Limits | `26214400` (25 MiB) | Maximum decoded binary attachment size for `idhall_upload_resource`. |
| `IDHALL_MAX_RESPONSE_BYTES` | Limits | `20971520` (20 MiB) | Maximum upstream IDhall HTTP response size (`HTTP 502` on overflow). |
| `IDHALL_LANGUAGE` | Localization | `fr` | Default `Accept-Language` header (`en`, `fr`, …). |
| `IDHALL_TIMEZONE` | Localization | — | Default `IDhall-Timezone` header (e.g., `UTC`, `Europe/Paris`). |
| `IDHALL_REFERENCE_JSON` | Catalog | `docs/idhall_api_reference.json` | Path to local 208-endpoint API reference catalog. |
| `MCP_AUDIT_LOG` | Observability | `true` | Emit structured JSON audit logs on `stderr` (never logs tokens or payloads). |

### Troubleshooting

| Issue | Probable Cause | Fix |
| :--- | :--- | :--- |
| `Aucun jeton JWT IDhall fourni` | Missing `Authorization` header (HTTP) or `IDHALL_API_TOKEN` (`stdio`) | Check your MCP client config (`headers.Authorization` or `env.IDHALL_API_TOKEN`). |
| `Votre jeton JWT IDhall est expiré` | Token `exp` timestamp passed | Generate a new token in IDhall (`My Account > Login & Security`). |
| `HTTP 401` | Revoked token, rotated signing key, or IP restriction | Check IP restrictions in IDhall or generate a new token. |
| `HTTP 403` (IDhall or `IDHALL_READ_ONLY`) | Insufficient RBAC permissions or `IDHALL_READ_ONLY=true` | Check your IDhall profile permissions or disable `IDHALL_READ_ONLY` if writes are intended. |
| `HTTP 403` (`Forbidden origin`) | Browser `Origin` header not matching `Host` | Add the allowed browser origin to `MCP_ALLOWED_ORIGINS`. |
| `HTTP 413` (`Payload Too Large`) | Incoming HTTP body exceeds `MCP_MAX_HTTP_BODY_BYTES` | Reduce attachment size or raise `IDHALL_MAX_UPLOAD_BYTES` / `MCP_MAX_HTTP_BODY_BYTES`. |
| `X-IDhall-Base-Url` rejected | Header host does not match JWT `iss` host | Align the header with your JWT issuer or set `IDHALL_ALLOW_BASE_URL_OVERRIDE=true` behind a rewriting proxy. |
| `HTTP 429 Too Many Requests` | Apache rate limit hit | Built-in exponential backoff retries automatically; use `page_size=100` and `filter`. |
| Only `id` and `title` returned | Default minimal projection in IDhall | Ask for specific fields so the AI passes `props=[...]`. |
