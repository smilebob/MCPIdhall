# Security Policy / Politique de sécurité

## Supported Versions / Versions supportées

| Version | Supported / Supportée |
| :--- | :---: |
| `0.3.x` (`main`) | Yes / Oui |
| `< 0.3.0` | No / Non |

---

## Security Architecture (English)

* **Zero shared credentials:** Every user authenticates with their own IDhall JWT (`Authorization: Bearer <jwt>` in HTTP mode; `IDHALL_API_TOKEN` in local `stdio` mode). HTTP mode strictly refuses environment-variable token fallback by default.
* **SSRF defense-in-depth:**
  * HTTPS on port `443` is strictly enforced (`IDHALL_ALLOW_CUSTOM_PORTS=true` opt-in for non-standard ports); embedded URL credentials, paths, queries, and fragments are rejected.
  * Allowed hosts default to `*.idhall.com` (or strictly `IDHALL_BASE_URL` when configured without `IDHALL_ALLOWED_HOSTS`). `X-IDhall-Base-Url` must match the JWT `iss` host unless `IDHALL_ALLOW_BASE_URL_OVERRIDE=true` is explicitly enabled.
  * Non-global, private, CGNAT (`100.64.0.0/10`), loopback, link-local, and cloud-metadata IP ranges (`127.0.0.0/8`, `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `169.254.0.0/16`, `::1`, `fc00::/7`, `fe80::/10`, `localhost`) are blocked by default (opt-in via `IDHALL_ALLOW_PRIVATE_NETWORKS=true` for internal on-premise deployments only).
  * HTTP redirects are disabled (`follow_redirects=False`) to prevent `Authorization` header leakage.
* **LAN-friendly HTTP transport protection:** In HTTP mode (`streamable-http` / `sse`), browser `Origin` headers are validated against the request `Host` (or `MCP_ALLOWED_ORIGINS`) to mitigate DNS rebinding without blocking native MCP clients on local HTTP networks (`127.0.0.1` / LAN). Incoming request bodies and upstream responses are size-bounded (`MCP_MAX_HTTP_BODY_BYTES`, `IDHALL_MAX_RESPONSE_BYTES`).
* **Path traversal & injection guards:** Relative API paths and `endpoint_id` values are strictly validated; HTTP headers (`Accept-Language`, `IDhall-Timezone`) are sanitized against CR/LF injection; JWT tokens are masked in object representations (`repr=False`).
* **Optional read-only enforcement:** Set `IDHALL_READ_ONLY=true` to block all mutating HTTP methods (`POST`, `PUT`, `PATCH`, `DELETE`) at the server boundary.
* **Structured audit logging:** JSON audit events emitted to `stderr` (`MCP_AUDIT_LOG=true` by default) containing only `user_sub`, `method`, `path`, `status`, and `duration_ms` — never tokens or business payloads.
* **Container & supply-chain hardening:** Multi-stage non-root image (`mcpuser`), read-only root filesystem, `cap_drop: [ALL]`, `no-new-privileges:true`, CPU/RAM/PID limits, SHA-pinned CI workflows, automated Trivy CVE scanning, SPDX SBOM generation, and GitHub build-provenance attestation.
* **Enterprise / IT review brief:** See [`docs/IT_SECURITY_BRIEF.md`](docs/IT_SECURITY_BRIEF.md).

---

## Architecture de sécurité (Français)

* **Zéro secret partagé :** chaque utilisateur s'authentifie avec son propre jeton JWT IDhall (`Authorization: Bearer <jwt>` en mode HTTP ; `IDHALL_API_TOKEN` en mode local `stdio`). Le mode HTTP refuse par défaut tout repli sur une variable d'environnement.
* **Défense en profondeur anti-SSRF :**
  * HTTPS sur le port `443` obligatoire (`IDHALL_ALLOW_CUSTOM_PORTS=true` en opt-in si port personnalisé) ; identifiants intégrés dans l'URL, chemins, paramètres et fragments rejetés.
  * Hôtes autorisés limités par défaut à `*.idhall.com` (ou strictement à `IDHALL_BASE_URL` s'il est configuré sans `IDHALL_ALLOWED_HOSTS`). `X-IDhall-Base-Url` doit correspondre au claim `iss` du JWT sauf `IDHALL_ALLOW_BASE_URL_OVERRIDE=true`.
  * Plages IP non globales, privées, CGNAT (`100.64.0.0/10`), loopback, link-local et metadata cloud bloquées par défaut (`IDHALL_ALLOW_PRIVATE_NETWORKS=true` uniquement pour un déploiement on-premise interne).
  * Redirections HTTP désactivées (`follow_redirects=False`) pour éviter toute fuite de l'en-tête `Authorization`.
* **Protection HTTP compatible réseau local (LAN) :** en mode HTTP (`streamable-http` / `sse`), les en-têtes navigateur `Origin` sont validés contre `Host` (ou `MCP_ALLOWED_ORIGINS`) contre le DNS rebinding, sans bloquer les clients MCP natifs en HTTP local (`127.0.0.1` / LAN). Taille des requêtes entrantes et réponses sortantes bornée (`MCP_MAX_HTTP_BODY_BYTES`, `IDHALL_MAX_RESPONSE_BYTES`).
* **Protection contre la traversée de chemin et l'injection :** validation stricte des chemins relatifs et `endpoint_id`, assainissement des en-têtes (`Accept-Language`, `IDhall-Timezone`), masquage des JWT (`repr=False`).
* **Mode lecture seule optionnel :** `IDHALL_READ_ONLY=true` bloque côté serveur tout `POST`, `PUT`, `PATCH`, `DELETE` (`HTTP 403`).
* **Journalisation d'audit structurée :** événements JSON sur `stderr` (`MCP_AUDIT_LOG=true` par défaut) contenant uniquement `user_sub`, `method`, `path`, `status` et `duration_ms` — jamais de jeton ni de donnée métier.
* **Durcissement conteneur et CI/CD :** image multi-étapes non-root (`mcpuser`), FS racine en lecture seule, `cap_drop: [ALL]`, `no-new-privileges:true`, limites CPU/RAM/PIDs, workflows CI épinglés par SHA, scan Trivy CVE, génération SBOM SPDX et attestation SLSA.
* **Fiche de synthèse DSI (1 page) :** voir [`docs/DSI_SECURITY_BRIEF.md`](docs/DSI_SECURITY_BRIEF.md).

---

## Reporting a Vulnerability / Signaler une vulnérabilité

* **English:** Please **do not** open a public GitHub issue for security vulnerabilities. Report them privately via **GitHub Security Advisories** (*Security > Advisories > Report a vulnerability*) on this repository. We aim to acknowledge reports within 72 hours.
* **Français :** Merci de **ne pas** ouvrir d'issue publique pour une faille de sécurité. Signalez-la en privé via **GitHub Security Advisories** (*Security > Advisories > Report a vulnerability*) sur ce dépôt. Nous nous engageons à accuser réception sous 72 h.
