# Security Policy / Politique de sécurité

## Supported Versions / Versions supportées

| Version | Supported / Supportée |
| :--- | :---: |
| `0.3.x` (`main`) | ✅ |
| `< 0.3.0` | ❌ |

## Security Architecture

* **Zero shared credentials:** Every user authenticates with their own IDhall JWT (`Authorization: Bearer <jwt>` in HTTP mode; `IDHALL_API_TOKEN` in local `stdio` mode). HTTP mode strictly refuses environment-variable token fallback by default.
* **SSRF defense-in-depth:**
  * HTTPS on port `443` is strictly enforced (`IDHALL_ALLOW_CUSTOM_PORTS=true` opt-in for non-standard ports); embedded URL credentials, paths, queries, and fragments are rejected.
  * Allowed hosts default to `*.idhall.com` (or strictly `IDHALL_BASE_URL` when configured without `IDHALL_ALLOWED_HOSTS`). `X-IDhall-Base-Url` must match the JWT `iss` host unless `IDHALL_ALLOW_BASE_URL_OVERRIDE=true` is explicitly enabled.
  * Non-global, private, CGNAT (`100.64.0.0/10`), loopback, link-local, and cloud-metadata IP ranges (`127.0.0.0/8`, `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `169.254.0.0/16`, `::1`, `fc00::/7`, `fe80::/10`, `localhost`) are blocked by default (opt-in via `IDHALL_ALLOW_PRIVATE_NETWORKS=true` for internal on-premise deployments only).
  * HTTP redirects are disabled (`follow_redirects=False`) to prevent `Authorization` header leakage.
* **LAN-friendly HTTP transport protection:** In HTTP mode (`streamable-http` / `sse`), browser `Origin` headers are validated against the request `Host` (or `MCP_ALLOWED_ORIGINS`) to mitigate DNS rebinding without blocking native MCP clients on local HTTP networks (`127.0.0.1` / LAN). Incoming request bodies and upstream responses are size-bounded (`MCP_MAX_HTTP_BODY_BYTES`, `IDHALL_MAX_RESPONSE_BYTES`).
* **Path traversal & injection guards:** Relative API paths and `endpoint_id` values are strictly validated; HTTP headers (`Accept-Language`, `IDhall-Timezone`) are sanitized against CR/LF injection; JWT tokens are masked in object representations (`repr=False`).
* **Optional read-only enforcement:** Set `IDHALL_READ_ONLY=true` to block all mutating HTTP methods (`POST`, `PUT`, `PATCH`, `DELETE`) at the server boundary.
* **Container hardening:** Multi-stage non-root image (`mcpuser`), read-only root filesystem, `cap_drop: [ALL]`, `no-new-privileges:true`, CPU/RAM/PID limits, SHA-pinned CI workflows, automated Trivy CVE scanning, SPDX SBOM generation, and GitHub build-provenance attestation.
* **Structured audit logging:** JSON audit events emitted to `stderr` (`MCP_AUDIT_LOG=true` by default) containing only `user_sub`, `method`, `path`, `status`, and `duration_ms` — never tokens or business payloads.
* **Enterprise / DSI review brief:** See [docs/DSI_SECURITY_BRIEF.md](docs/DSI_SECURITY_BRIEF.md) for the 1-page architecture, network matrix, and deployment checklist.

## Reporting a Vulnerability / Signaler une vulnérabilité

* **English:** Please **do not** open a public GitHub issue for security vulnerabilities. Report them privately via **GitHub Security Advisories** (*Security > Advisories > Report a vulnerability*) on this repository. We aim to acknowledge reports within 72 hours.
* **Français :** Merci de **ne pas** ouvrir d'issue publique pour une faille de sécurité. Signalez-la en privé via **GitHub Security Advisories** (*Security > Advisories > Report a vulnerability*) sur ce dépôt. Nous nous engageons à accuser réception sous 72 h.
