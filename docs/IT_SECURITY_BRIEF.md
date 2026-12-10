# Architecture & Security Brief — IDhall MCP Server (`MCPIdhall`)

> **English** | [**Version française (DSI_SECURITY_BRIEF.md)**](DSI_SECURITY_BRIEF.md)

Executive summary intended for IT architecture, cybersecurity, and operations review boards.

## 1. Purpose and Core Design

`MCPIdhall` is a **stateless** gateway implementing the standard Model Context Protocol (MCP) on top of the official **IDhall REST API v1** (Humanperf Software).

- **No database and no local persistence** of business data or authentication tokens.
- **Zero shared service accounts:** each user authenticates with their own personal IDhall JWT token (`My Account > Login & Security > REST API authentication tokens`).
- All permissions (read, create, approve, delete) are strictly enforced per request by IDhall's native RBAC engine.

## 2. Network Flow Diagram

```text
[User Workstation / AI Client]
        │
        │  Mode A (local): stdio (no open network port)
        │  Mode B (shared): HTTPS via corporate reverse proxy (or HTTP on an isolated LAN)
        │                   Header: Authorization: Bearer <personal JWT>
        ▼
[MCPIdhall Container (non-root, read-only root FS, stateless)]
        │
        │  Strict HTTPS (TCP/443) — 30x redirects disabled
        │  Strict host allowlist (*.idhall.com or IDHALL_BASE_URL)
        ▼
[IDhall REST API v1 — https://<tenant>.idhall.com/api/v1/*]
```

## 3. Flow Matrix and Isolation Controls

| Flow | Source | Destination | Protocol / Port | Enforced Controls |
| :--- | :--- | :--- | :--- | :--- |
| MCP client → Server (shared mode) | Workstation / Reverse proxy | `MCPIdhall` | HTTP/HTTPS `8000` (configurable) | Browser `Origin` validation (anti-DNS-rebinding, native LAN HTTP clients unaffected), incoming request body cap (`MCP_MAX_HTTP_BODY_BYTES`). |
| Server → IDhall API | `MCPIdhall` | `https://<tenant>.idhall.com` | HTTPS `443` only | Anti-SSRF (blocks private, CGNAT `100.64.0.0/10`, loopback, and cloud metadata IPs), port `443` enforcement, `X-IDhall-Base-Url` / JWT `iss` consistency, `follow_redirects=False`. |
| Health probe | Orchestrator / Proxy | `MCPIdhall` (`/health`) | HTTP `8000` | Minimal JSON response (`status`, `service`, `version`), no sensitive data. |

## 4. Security Guarantees and Traceability

- **Multi-user isolation:** in HTTP mode, fallback to `IDHALL_API_TOKEN` is blocked by default. Every request instantiates immutable credentials scoped strictly to that call, verified by concurrent multi-user automated tests.
- **Read-only pilot mode:** setting `IDHALL_READ_ONLY=true` blocks all mutating methods (`POST`, `PUT`, `PATCH`, `DELETE`) at the server boundary (`HTTP 403`).
- **Structured JSON audit logging (SIEM-ready):** enabled by default on `stderr` (`MCP_AUDIT_LOG=true`). Each upstream API call emits one JSON line containing only `ts`, `event`, `user_sub` (numeric JWT subject), `method`, normalized `path`, `status`, `duration_ms`, and `ok`. Tokens, query parameters, and business payloads are never logged.
- **Network resilience:** automatic retries on gateway errors (`502`/`503`/`504`) are restricted to idempotent methods (`GET`, `PUT`) to prevent duplicate creations; both uploads and upstream responses are size-bounded.
- **Container and supply-chain hardening (CI/CD):**
  - Multi-stage non-root image (`uid 10001`), read-only root filesystem (`read_only: true`), `cap_drop: [ALL]`, `no-new-privileges:true`, CPU/RAM/PID limits (`docker-compose.yml`).
  - SHA-pinned GitHub Actions pipeline: static security linting (`ruff`), strict typing (`mypy`), unit and isolation tests (`pytest`), Python CVE audit (`pip-audit`), blocking container CVE scan (`Trivy` HIGH/CRITICAL), **SPDX SBOM** generation, and SLSA build-provenance attestation.

## 5. Recommended Enterprise Deployment Prerequisites

1. **Encryption in transit:** outside a trusted local network, expose `MCPIdhall` strictly behind an HTTPS reverse proxy (Nginx Proxy Manager, Traefik, Caddy, or internal WAF) to encrypt JWT headers in transit and enforce per-IP rate limiting.
2. **Tenant lock-down:** set `IDHALL_BASE_URL=https://<your-tenant>.idhall.com` (without `IDHALL_ALLOWED_HOSTS`) to lock all outbound API traffic strictly to your organization's IDhall instance.
3. **Phased rollout:** start pilot deployments with `IDHALL_READ_ONLY=true`, then enable write operations after business validation and SIEM audit-log integration.
